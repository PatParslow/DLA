# Chapter 3: The Event Log and the Sequencer

The event-service is the DLA's only writer of the log (ADR-005). This chapter gives its core in PatLang: canonical JSON, the SHA-256 hash chain, Ed25519 signature checking, the sequencer loop with its round-robin fan-in over outboxes, validation in the order Volume 5 prescribes, producer-key de-duplication, fan-out with held topics during a freeze, segment files, the restart procedure, chain verification and snapshots. It reproduces the worked values of Volume 5, chapter 1, section 1.12 byte for byte, and it measures the sequencer and the verifier at four sizes.

The design is ADD chapter 6; the contract is Volume 5, chapters 1 and 8. Where this chapter and Volume 5 differ, Volume 5 governs, and the difference is a defect in the code shown here.

## 3.1 Storage layout and the shape of a record

The log lives under `data/log/` (ADD chapter 6, section 6.1.1):

```
data/log/
  segment-0000000001.evl     records 1 .. 10000
  segment-0000010001.evl     records 10001 .. 20000
  segment-0000000001.evl.sha256   sidecar of a closed segment (rebuildable)
  head                       highest committed sequence number
  producer-keys              producer event key -> sequence number
  index/by-type/, index/by-subject/   rebuildable indexes
```

A record is the canonical JSON of a complete envelope followed by one line feed (Volume 5, EVT-ENV-06). Because canonical JSON escapes every control character inside strings, a record never contains a raw line feed, and `split_lines` on a segment recovers the records exactly. The file name of a segment is the sequence number of its first record, zero-padded to ten digits, so a record's segment is a function of its sequence number alone:

```
first = floor((seq - 1) / segment_size) * segment_size + 1
```

The code below takes `segment_size` from the `Sequencer` object (10,000 by default); the demonstration sets it to 4, so that a short run crosses segment boundaries and shows the chain running across them (Volume 5, section 1.8.2).

## 3.2 Envelopes as PatLang values

An envelope is held in the tagged form of `self_hosting/lib/json.patlang`: `["obj", [[key, value], ...]]`, `["arr", [...]]`, `["str", s]`, `["num", n]`, `["bool", b]`, `["null"]`. Using the library's representation means that values parsed by either parser can be handled by the same accessors. A small set of helpers builds and edits envelopes: `cj_s` and `cj_n` make strings and integers, `cj_rat` writes a rational in the wire form `"n/d"` (Volume 5, chapter 2, section 2.2, where zero is `"0/1"`), `cj_get` reads a field (giving `["absent"]` for a missing one), `cj_with` replaces or adds a field, and `cj_without` removes fields. The sequencer adds its four fields with `cj_with` and the signature checker removes five with `cj_without`.

## 3.3 Canonical JSON and rationals

### 3.3.1 Why the DLA writes its own serialiser

Volume 5, EVT-ENV-04 defines canonical JSON by ten rules: UTF-8 without a byte order mark; no insignificant whitespace; keys sorted by code point; no duplicate keys; integers only, in the range ±(2⁵³ − 1); rationals as `"n/d"` strings in lowest terms; a fixed set of string escapes; lower-case literals; default-valued optional fields omitted; set-valued arrays sorted. The hash chain and the signatures are computed over these bytes, so the serialiser must produce exactly one byte sequence for each value on every machine.

PatLang's `json.patlang` was written to build API request bodies and parse API responses, and it does neither job to this standard:

- `json_stringify` writes object keys in the order given, not sorted;
- `json_escape` escapes only quotation mark, reverse solidus, line feed and carriage return; tab and the other control characters are written raw, which would also break the one-record-per-line framing;
- `json_parse` silently drops the escapes `\b` and `\f`, does not combine surrogate pairs, accepts duplicate keys (`json_get` then finds the first and ignores the rest, so two parsers could read one message differently), reads `0.5` as a float, and, most seriously, does not terminate on some malformed input: the PatLang model client documents that it "HANGS (not crashes, not a clean parse failure) on truncated JSON like an object with an unterminated string" (`self_hosting/lib/ollama.patlang`, the comment above `ollama_chat_once`);
- `json_escape` indexes the string by character, which is costly on long non-ASCII text (chapter 1, section 1.12).

A sequencer that hangs on a malformed outbox message stops the whole DLA. The DLA therefore has its own module, `cj.patlang`, with a canonical writer and a parser that is total: it returns `["ok", value]` or `["err", reason, byte offset]` for every input and never loops. Both work on `bytes` values, so every byte is read in constant time whatever the text contains. The gap is GAP-05.

### 3.3.2 The module

```patlang
# cj.patlang: canonical JSON (Volume 5, EVT-ENV-04) for DLA envelopes.
# Values use json.patlang's tagged form: ["obj", [[k, v], ...]], ["arr", [...]],
# ["str", s], ["num", n], ["bool", b], ["null"].
# Text is handled as UTF-8 bytes throughout: every scan indexes a bytes value,
# which is constant time per byte whatever the text holds.

# ---- writing ----

make a function called cj_hexdig takes n returns c
  if n < 10 then
    return 48 + n
  end
  return 87 + n
end

make a function called cj_push_ascii takes out, text returns out2
  let tb = bytes_from_str(text)
  let i = 0
  let n = bytes_len(tb)
  let o = out
  while i < n do
    let o = bytes_push(o, bytes_get(tb, i))
    let i = i + 1
  end
  return o
end

# A string, quoted and escaped by rule 7: quotation mark, reverse solidus, the five
# named control characters, \u00xx for the rest below U+0020; nothing else escaped.
make a function called cj_push_string takes out, s returns out2
  let b = bytes_from_str(s)
  let n = bytes_len(b)
  let o = bytes_push(out, 34)
  let i = 0
  while i < n do
    let c = bytes_get(b, i)
    if c == 34 then
      let o = bytes_push(bytes_push(o, 92), 34)
    elif c == 92 then
      let o = bytes_push(bytes_push(o, 92), 92)
    elif c == 8 then
      let o = bytes_push(bytes_push(o, 92), 98)
    elif c == 12 then
      let o = bytes_push(bytes_push(o, 92), 102)
    elif c == 10 then
      let o = bytes_push(bytes_push(o, 92), 110)
    elif c == 13 then
      let o = bytes_push(bytes_push(o, 92), 114)
    elif c == 9 then
      let o = bytes_push(bytes_push(o, 92), 116)
    elif c < 32 then
      let o = cj_push_ascii(o, "\\u00")
      let o = bytes_push(o, cj_hexdig(floor(c / 16)))
      let o = bytes_push(o, cj_hexdig(c % 16))
    else
      let o = bytes_push(o, c)
    end
    let i = i + 1
  end
  return bytes_push(o, 34)
end

# Merge sort of [key, value] pairs by key (byte order = code-point order).
make a function called cj_sort_pairs takes pairs returns sorted
  let n = list_len(pairs)
  if n <= 1 then
    return pairs
  end
  let mid = floor(n / 2)
  let left = []
  let right = []
  let i = 0
  while i < n do
    if i < mid then
      let left = list_push(left, pairs[i])
    else
      let right = list_push(right, pairs[i])
    end
    let i = i + 1
  end
  let left = cj_sort_pairs(left)
  let right = cj_sort_pairs(right)
  let out = []
  let a = 0
  let z = 0
  while (a < list_len(left)) or (z < list_len(right)) do
    if z >= list_len(right) then
      let out = list_push(out, left[a])
      let a = a + 1
    elif a >= list_len(left) then
      let out = list_push(out, right[z])
      let z = z + 1
    elif left[a][0] <= right[z][0] then
      let out = list_push(out, left[a])
      let a = a + 1
    else
      let out = list_push(out, right[z])
      let z = z + 1
    end
  end
  return out
end

make a function called cj_push_value takes out, v returns out2
  let tag = v[0]
  if tag == "str" then
    return cj_push_string(out, v[1])
  elif tag == "num" then
    require (type_of(v[1]) == "int") or (type_of(v[1]) == "bigint")
    return cj_push_ascii(out, "" + v[1])
  elif tag == "bool" then
    if v[1] then
      return cj_push_ascii(out, "true")
    end
    return cj_push_ascii(out, "false")
  elif tag == "null" then
    return cj_push_ascii(out, "null")
  elif tag == "arr" then
    let o = bytes_push(out, 91)
    let items = v[1]
    let i = 0
    while i < list_len(items) do
      if i > 0 then
        let o = bytes_push(o, 44)
      end
      let o = cj_push_value(o, items[i])
      let i = i + 1
    end
    return bytes_push(o, 93)
  end
  require tag == "obj"
  let pairs = cj_sort_pairs(v[1])
  let o = bytes_push(out, 123)
  let k = 0
  while k < list_len(pairs) do
    if k > 0 then
      require pairs[k][0] != pairs[k - 1][0]
      let o = bytes_push(o, 44)
    end
    let o = cj_push_string(o, pairs[k][0])
    let o = bytes_push(o, 58)
    let o = cj_push_value(o, pairs[k][1])
    let k = k + 1
  end
  return bytes_push(o, 125)
end

# Canonical bytes, and the same as a string.
make a function called cj_bytes takes v returns b
  return cj_push_value(bytes_new(0), v)
end

make a function called canonical takes v returns s
  return bytes_to_str(cj_bytes(v))
end

# ---- constructors ----

make a function called cj_s takes s returns v
  return ["str", s]
end

make a function called cj_n takes n returns v
  return ["num", n]
end

# An exact number: an int stays a JSON integer, a rational becomes "n/d".
make a function called cj_exact takes x returns v
  if type_of(x) == "rational" then
    return ["str", "" + x]
  end
  require (type_of(x) == "int") or (type_of(x) == "bigint")
  return ["num", x]
end

# A rational in the wire form of Volume 5 chapter 2: always "n/d", "0/1" for zero.
make a function called cj_rat takes x returns v
  if type_of(x) == "rational" then
    return ["str", "" + x]
  end
  return ["str", "" + x + "/1"]
end

make a function called cj_get takes obj, key returns v
  let pairs = obj[1]
  let i = 0
  while i < list_len(pairs) do
    if pairs[i][0] == key then
      return pairs[i][1]
    end
    let i = i + 1
  end
  return ["absent"]
end

make a function called cj_without takes obj, keys returns out
  let pairs = obj[1]
  let kept = []
  let i = 0
  while i < list_len(pairs) do
    let drop = false
    let j = 0
    while j < list_len(keys) do
      if pairs[i][0] == keys[j] then
        let drop = true
      end
      let j = j + 1
    end
    if not drop then
      let kept = list_push(kept, pairs[i])
    end
    let i = i + 1
  end
  return ["obj", kept]
end

make a function called cj_with takes obj, key, value returns out
  return ["obj", list_push(cj_without(obj, [key])[1], [key, value])]
end

# ---- reading: a total parser that never loops on bad input ----
# cj_parse(text) gives ["ok", value] or ["err", reason, byte_offset].
# Only integers are accepted as numbers (rule 5); a fraction or exponent is an error.

make a function called cj_ws takes b, p returns q
  let q = p
  while q < bytes_len(b) do
    let c = bytes_get(b, q)
    if (c == 32) or (c == 9) or (c == 10) or (c == 13) then
      let q = q + 1
    else
      return q
    end
  end
  return q
end

make a function called cj_hexval takes c returns v
  if (c >= 48) and (c <= 57) then
    return c - 48
  end
  if (c >= 97) and (c <= 102) then
    return c - 87
  end
  if (c >= 65) and (c <= 70) then
    return c - 55
  end
  return 0 - 1
end

make a function called cj_utf8 takes o, cp returns o2
  if cp < 128 then
    return bytes_push(o, cp)
  elif cp < 2048 then
    return bytes_push(bytes_push(o, 192 + floor(cp / 64)), 128 + (cp % 64))
  elif cp < 65536 then
    let o1 = bytes_push(o, 224 + floor(cp / 4096))
    return bytes_push(bytes_push(o1, 128 + (floor(cp / 64) % 64)), 128 + (cp % 64))
  end
  let o1 = bytes_push(o, 240 + floor(cp / 262144))
  let o1 = bytes_push(o1, 128 + (floor(cp / 4096) % 64))
  return bytes_push(bytes_push(o1, 128 + (floor(cp / 64) % 64)), 128 + (cp % 64))
end

make a function called cj_u4 takes b, p returns v
  if (p + 4) > bytes_len(b) then
    return 0 - 1
  end
  let v = 0
  let i = 0
  while i < 4 do
    let h = cj_hexval(bytes_get(b, p + i))
    if h < 0 then
      return 0 - 1
    end
    let v = v * 16 + h
    let i = i + 1
  end
  return v
end

# A string starting at the quotation mark at p: ["ok", text, next] or ["err", why, at].
make a function called cj_pstring takes b, p returns r
  let n = bytes_len(b)
  let o = bytes_new(0)
  let q = p + 1
  while q < n do
    let c = bytes_get(b, q)
    if c == 34 then
      return ["ok", bytes_to_str(o), q + 1]
    elif c < 32 then
      return ["err", "control character in string", q]
    elif c == 92 then
      if (q + 1) >= n then
        return ["err", "unterminated string", q]
      end
      let e = bytes_get(b, q + 1)
      let q = q + 2
      if e == 34 then
        let o = bytes_push(o, 34)
      elif e == 92 then
        let o = bytes_push(o, 92)
      elif e == 47 then
        let o = bytes_push(o, 47)
      elif e == 98 then
        let o = bytes_push(o, 8)
      elif e == 102 then
        let o = bytes_push(o, 12)
      elif e == 110 then
        let o = bytes_push(o, 10)
      elif e == 114 then
        let o = bytes_push(o, 13)
      elif e == 116 then
        let o = bytes_push(o, 9)
      elif e == 117 then
        let cp = cj_u4(b, q)
        if cp < 0 then
          return ["err", "bad \\u escape", q]
        end
        let q = q + 4
        if (cp >= 55296) and (cp <= 56319) then
          if ((q + 6) > n) or (bytes_get(b, q) != 92) or (bytes_get(b, q + 1) != 117) then
            return ["err", "lone surrogate", q]
          end
          let lo = cj_u4(b, q + 2)
          if (lo < 56320) or (lo > 57343) then
            return ["err", "lone surrogate", q]
          end
          let cp = 65536 + (cp - 55296) * 1024 + (lo - 56320)
          let q = q + 6
        elif (cp >= 56320) and (cp <= 57343) then
          return ["err", "lone surrogate", q]
        end
        let o = cj_utf8(o, cp)
      else
        return ["err", "bad escape", q - 1]
      end
    else
      let o = bytes_push(o, c)
      let q = q + 1
    end
  end
  return ["err", "unterminated string", n]
end

make a function called cj_pnumber takes b, p returns r
  let n = bytes_len(b)
  let q = p
  let neg = false
  if bytes_get(b, q) == 45 then
    let neg = true
    let q = q + 1
  end
  let start = q
  let v = 0
  while (q < n) and (bytes_get(b, q) >= 48) and (bytes_get(b, q) <= 57) do
    let v = v * 10 + (bytes_get(b, q) - 48)
    let q = q + 1
  end
  if q == start then
    return ["err", "bad number", p]
  end
  if (q < n) and ((bytes_get(b, q) == 46) or (bytes_get(b, q) == 101) or (bytes_get(b, q) == 69)) then
    return ["err", "non-integer number", q]
  end
  if neg then
    let v = 0 - v
  end
  return ["ok", ["num", v], q]
end

make a function called cj_lit takes b, p, word returns ok
  let w = bytes_from_str(word)
  if (p + bytes_len(w)) > bytes_len(b) then
    return false
  end
  let i = 0
  while i < bytes_len(w) do
    if bytes_get(b, p + i) != bytes_get(w, i) then
      return false
    end
    let i = i + 1
  end
  return true
end

make a function called cj_pvalue takes b, p, depth returns r
  if depth > 64 then
    return ["err", "nested too deeply", p]
  end
  let p = cj_ws(b, p)
  if p >= bytes_len(b) then
    return ["err", "unexpected end", p]
  end
  let c = bytes_get(b, p)
  if c == 34 then
    let s = cj_pstring(b, p)
    if s[0] == "err" then
      return s
    end
    return ["ok", ["str", s[1]], s[2]]
  elif c == 123 then
    let pairs = []
    let q = cj_ws(b, p + 1)
    if (q < bytes_len(b)) and (bytes_get(b, q) == 125) then
      return ["ok", ["obj", pairs], q + 1]
    end
    while true do
      let q = cj_ws(b, q)
      if (q >= bytes_len(b)) or (bytes_get(b, q) != 34) then
        return ["err", "expected a key", q]
      end
      let k = cj_pstring(b, q)
      if k[0] == "err" then
        return k
      end
      let j = 0
      while j < list_len(pairs) do
        if pairs[j][0] == k[1] then
          return ["err", "duplicate key " + k[1], q]
        end
        let j = j + 1
      end
      let q = cj_ws(b, k[2])
      if (q >= bytes_len(b)) or (bytes_get(b, q) != 58) then
        return ["err", "expected a colon", q]
      end
      let v = cj_pvalue(b, q + 1, depth + 1)
      if v[0] == "err" then
        return v
      end
      let pairs = list_push(pairs, [k[1], v[1]])
      let q = cj_ws(b, v[2])
      if q >= bytes_len(b) then
        return ["err", "unexpected end", q]
      end
      if bytes_get(b, q) == 125 then
        return ["ok", ["obj", pairs], q + 1]
      end
      if bytes_get(b, q) != 44 then
        return ["err", "expected a comma", q]
      end
      let q = q + 1
    end
  elif c == 91 then
    let items = []
    let q = cj_ws(b, p + 1)
    if (q < bytes_len(b)) and (bytes_get(b, q) == 93) then
      return ["ok", ["arr", items], q + 1]
    end
    while true do
      let v = cj_pvalue(b, q, depth + 1)
      if v[0] == "err" then
        return v
      end
      let items = list_push(items, v[1])
      let q = cj_ws(b, v[2])
      if q >= bytes_len(b) then
        return ["err", "unexpected end", q]
      end
      if bytes_get(b, q) == 93 then
        return ["ok", ["arr", items], q + 1]
      end
      if bytes_get(b, q) != 44 then
        return ["err", "expected a comma", q]
      end
      let q = q + 1
    end
  elif cj_lit(b, p, "true") then
    return ["ok", ["bool", true], p + 4]
  elif cj_lit(b, p, "false") then
    return ["ok", ["bool", false], p + 5]
  elif cj_lit(b, p, "null") then
    return ["ok", ["null"], p + 4]
  end
  return cj_pnumber(b, p)
end

make a function called cj_parse takes text returns r
  let b = bytes_from_str(text)
  let v = cj_pvalue(b, 0, 0)
  if v[0] == "err" then
    return v
  end
  let q = cj_ws(b, v[2])
  if q != bytes_len(b) then
    return ["err", "content after the value", q]
  end
  return ["ok", v[1]]
end
```

### 3.3.3 Properties of the module

**Totality.** Every loop in the parser advances its position or returns, and nesting is bounded at 64 levels, so `cj_parse` terminates on every input. Section 3.4 and chapter 8, section 8.4 run it on truncated, non-JSON and duplicate-key inputs.

**Canonical by construction, checked by comparison.** The writer sorts keys at every level and refuses a duplicate key with a `require`: two equal keys in a value the DLA built itself is a programming defect, so stopping is right. The sequencer's check 2 (`not_canonical`) is implemented as Volume 5 suggests, by parsing the received message and comparing `canonical(parsed)` with the received text: any difference (a space after a colon, an unsorted key, an unnecessary escape) is a rejection.

**Numbers.** The writer accepts only `int` and `bigint` as JSON numbers (another `require`), and the parser rejects fractions and exponents. A rational is always written through `cj_rat` or `cj_exact` as a string. The parser does not check the ±(2⁵³ − 1) range; the sequencer's schema check (check 5) does, because it knows which fields are integers.

**Rationals on the wire.** `cj_rat(11560537/49579537)` gives `"11560537/49579537"`, and PatLang's `to_num` reads it back as the same rational; zero is written `"0/1"` and an integer opinion component `"1/1"`. This is the representation chapter 4, section 4.1 relies on, and an opinion in a payload is the object `{"a": ..., "b": ..., "d": ..., "u": ...}` of four such strings (Volume 5, chapter 2).

## 3.4 Reproducing Volume 5's examples

### 3.4.1 The hash of a committed record

Volume 5, section 1.12.1 gives Ben's utterance as committed record 20512 and states that its canonical encoding is 956 bytes with SHA-256 `79124977...43edb7`. The program below builds the same envelope from its fields, in an arbitrary order, and hashes the canonical bytes:

```patlang
include "D:/PatLang/packages/sha256/sha256.patlang"
include "cj.patlang"

# Volume 5, section 1.12.1: Ben's utterance, sequenced as record 20512.
let obs = ["obj", [
  ["actor", cj_s("dla.pat-01/person/0000000219")],
  ["category", cj_s("observation")],
  ["correlation_id", cj_s("act-0000020510")],
  ["disclosure", cj_s("personal")],
  ["event_id", cj_s("dla.pat-01/event/0000020512")],
  ["occurred_at", cj_n(1794049262140)],
  ["payload", ["obj", [
    ["activity", cj_s("dla.pat-01/activity/0000020510")],
    ["addressed_to", ["arr", [cj_s("dla.pat-01/dla/0000000001")]]],
    ["channel", cj_s("dla-chat")],
    ["in_reply_to", cj_s("dla.pat-01/event/0000020511")],
    ["lang", cj_s("en")],
    ["speaker", cj_s("dla.pat-01/person/0000000219")],
    ["text", cj_s("If I do b = a and change b.name, a changes too? I thought b was a copy.")],
    ["turn_index", cj_n(3)]]]],
  ["prev_hash", cj_s("92b52be1e798d94b6b921c23264b8cf503e43febb85b1e61db1fc598323adea3")],
  ["producer", ["obj", [["service", cj_s("interaction-service")], ["instance", cj_s("is-1")]]]],
  ["producer_event_key", cj_s("interaction-service/is-1.e1/000000008841")],
  ["provenance", ["obj", [["sources", ["arr", [cj_s("dla.pat-01/person/0000000219")]]], ["origin", cj_s("observed")]]]],
  ["recorded_at", cj_n(1794049262151)],
  ["seq", cj_n(20512)],
  ["subjects", ["arr", [cj_s("dla.pat-01/activity/0000020510"), cj_s("dla.pat-01/person/0000000219")]]],
  ["type", cj_s("UtteranceReceived")],
  ["type_version", cj_s("1.0")]]]
let rec = cj_bytes(obs)
print("bytes:  " + bytes_len(rec))
print("sha256: " + sha256_hex(bytes_to_list(rec)))
let text = bytes_to_str(rec)
print(substr(text, 0, 120))
let back = cj_parse(text)
print("parse:  " + back[0])
print("round trip identical: " + (canonical(back[1]) == text))
print(cj_parse("{\"a\":1,\"a\":2}"))
print(cj_parse("{\"x\":0.5}"))
print(cj_parse("{\"incomplete"))
print(cj_parse("[1,2] x"))
print(canonical(["obj", [["t", cj_s("tab\there, bell" + chr(7) + ", caf" + chr(233) + "")]]]))
```

Output:

```
bytes:  956
sha256: 79124977b1959166d9d35c5e4ba082ebf71913d7b60bd1b9cc53d16aa943edb7
{"actor":"dla.pat-01/person/0000000219","category":"observation","correlation_id":"act-0000020510","disclosure":"persona
parse:  ok
round trip identical: true
[err, duplicate key a, 7]
[err, non-integer number, 6]
[err, unterminated string, 12]
[err, content after the value, 6]
{"t":"tab\there, bell\u0007, café"}
```

Length and hash agree with Volume 5 exactly, so record 20513's `prev_hash` computed by this code is the value Volume 5 gives. The `producer` and `provenance` objects were deliberately written with their keys out of order; the writer sorted them. The round trip (serialise, parse, serialise) is byte-identical, which is the P0 acceptance criterion "canonical serialisation round-trips" of ADD chapter 13, section 13.2. The last line shows rule 7: the tab becomes `\t`, the bell character U+0007 becomes `\u0007`, and `é` is written literally as UTF-8.

### 3.4.2 The signing input and the signature

Volume 5, section 1.12.4 gives Sam's signed freeze: the signing input is the domain separator `DLA-EVT-SIG-v1`, a line feed, and the canonical JSON of the envelope without `event_id`, `seq`, `recorded_at`, `prev_hash` and `signature` (EVT-ENV-25); it is 669 bytes with SHA-256 `7db11fd9...ba98b`, and the signature was made with the key whose seed is RFC 8032's first test vector.

```patlang
include "D:/PatLang/packages/sha256/sha256.patlang"
include "D:/PatLang/packages/curve25519/curve25519.patlang"
include "cj.patlang"

# Volume 5, section 1.12.4: Sam's signed freeze, as the audit-service publishes it.
let sig_obj = ["obj", [["alg", cj_s("ed25519")],
  ["public_key", cj_s("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")],
  ["sig", cj_s("0d7e05aa83d5a9fe199b5438af5a5ebd89bbc49108f96c7515a9cd4d3f5216ba1d7e3d3fca2d14a807c53512add72c7c93300ef607b74eb3c9cf70c97cf37a06")],
  ["signer", cj_s("dla.pat-01/person/0000000203")]]]
let msg = ["obj", [
  ["actor", cj_s("dla.pat-01/person/0000000203")],
  ["category", cj_s("state")],
  ["disclosure", cj_s("internal")],
  ["occurred_at", cj_n(1794135600000)],
  ["payload", ["obj", [
    ["reason", cj_s("Coordination signature: 14 previously unseen sources proposed the same copy-on-assignment claim within 40 minutes.")],
    ["requested_by", cj_s("dla.pat-01/person/0000000203")],
    ["scope", ["obj", [["domains", ["arr", [cj_s("dla.pat-01/concept/0000000903")]]], ["scope_kind", cj_s("domain")]]]]]]],
  ["producer", ["obj", [["instance", cj_s("au-1")], ["service", cj_s("audit-service")]]]],
  ["producer_event_key", cj_s("audit-service/au-1.e1/000000000412")],
  ["provenance", ["obj", [["origin", cj_s("assigned")], ["sources", ["arr", [cj_s("dla.pat-01/person/0000000203")]]]]]],
  ["signature", sig_obj],
  ["subjects", ["arr", [cj_s("dla.pat-01/concept/0000000903")]]],
  ["type", cj_s("LearningFrozen")],
  ["type_version", cj_s("1.0")]]]

# EVT-ENV-25: the domain separator, a line feed, then the canonical JSON
# without the four sequencer fields and the signature.
make a function called signing_input takes env returns bytes
  let body = cj_bytes(cj_without(env, ["event_id", "seq", "recorded_at", "prev_hash", "signature"]))
  let out = bytes_push(cj_push_ascii(bytes_new(0), "DLA-EVT-SIG-v1"), 10)
  let i = 0
  while i < bytes_len(body) do
    let out = bytes_push(out, bytes_get(body, i))
    let i = i + 1
  end
  return out
end

make a function called as_mod_bytes takes b returns out
  let xs = vec_new()
  let i = 0
  while i < bytes_len(b) do
    vec_push(xs, cv_byte(bytes_get(b, i)))
    let i = i + 1
  end
  return vec_to_list(xs)
end

let input = signing_input(msg)
print("signing input: " + bytes_len(input) + " bytes, sha256 " + sha256_hex(bytes_to_list(input)))
let m = as_mod_bytes(input)
let pk = cv_hex_bytes(cj_get(sig_obj, "public_key")[1])
let sig = cv_hex_bytes(cj_get(sig_obj, "sig")[1])
let t0 = clock_ms()
print("signature verifies: " + ed25519_verify(pk, m, sig))
let t1 = clock_ms()
# The sequencer's check fails if anything signed is changed: here the scope.
let altered = cj_with(msg, "subjects", ["arr", [cj_s("dla.pat-01/concept/0000000904")]])
print("altered envelope verifies: " + ed25519_verify(pk, as_mod_bytes(signing_input(altered)), sig))
# Re-signing with RFC 8032's first test seed reproduces the published signature.
let seed = cv_hex_bytes("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
let t2 = clock_ms()
let mine = ed25519_sign(seed, m)
let t3 = clock_ms()
print("re-signed equals published: " + (cv_hex(mine) == cj_get(sig_obj, "sig")[1]))
print("ms: verify " + (t1 - t0) + ", sign " + (t3 - t2))
```

Output:

```
signing input: 669 bytes, sha256 7db11fd99552675a9f7bd5fcbb81db9bcc71083eb765b0d43194aed2148ba98b
signature verifies: true
altered envelope verifies: false
re-signed equals published: true
ms: verify 2648, sign 1861
```

The signing input, the verification and the signature itself all agree with Volume 5. The `curve25519` package takes messages as lists of byte modints (it runs on modints so that signing passes PatLang's constant-time check), so the bytes are converted with `cv_byte` before signing or verifying. In the interpreter one verification took 2.6 seconds. Only the event types EVT-ENV-24 lists are signed, and they are rare (reviewer commands, attestations, federated messages), so the cost is acceptable; a compiled event-service is faster.

## 3.5 The sequencer

### 3.5.1 State

The `Sequencer` object holds the head (highest committed sequence number), the hash of the record at head, the last `recorded_at`, the segment size, the list of outbox topics in their current rotation, a registry store (event types with their category and permitted producer, subscriptions, the owner that receives each proposal type), the producer-key index (a rule store keyed by producer event key, so a lookup costs the same however many keys there are), and the types currently held by a freeze. Everything except the registry is rebuilt from disk on restart (section 3.7); the registry is configuration and schema, loaded at start.

### 3.5.2 The loop

`seq_step` is one turn of the loop of ADD chapter 6, section 6.4:

1. **Consume** with `queue_consume_multi` over the outbox topics, then rotate the list by one position (Volume 5, EVT-SUB-02).
2. **Validate**, applying the checks of Volume 5, section 1.13 in order and stopping at the first failure. The code implements checks 1 to 8 (malformed, not canonical, sequencer field present, too large, required fields, known type, category and producer, duplicate key); checks 9 to 14 (payload schema, subjects, ownership, causation, timestamps, signature) follow the same pattern and need the schema registry of Volume 5, chapter 10, which is beyond this chapter.
3. **De-duplicate**: a known producer key is a redelivery; it is acknowledged, and fan-out of that record is re-run in a full implementation (EVT-SUB-07).
4. **Assign** `seq`, `event_id`, `recorded_at = max(clock, previous)` and `prev_hash`.
5. **Append** the canonical record and a line feed to the segment.
6. **Commit**: write `head`, append the key to `producer-keys`, add it to the index.
7. **Fan out** to every subscriber's inbox, or, during a freeze, to the owner's held topic, while non-owner subscribers still receive the proposal (EVT-SUB-10).
8. **Acknowledge** the outbox message.

A rejection publishes a report with the fields EVT-SUB-15 requires (`check`, `detail`, `message_sha256`, `producer_event_key`, `reason`, `rejected_at`) to the producer's rejection topic, never into the log, and acknowledges the message.

```patlang
# seq.patlang: the event-service's sequencer core (ADD 6.4; Volume 5 chapter 1).
include "D:/PatLang/packages/sha256/sha256.patlang"
include "D:/PatLang/self_hosting/lib/queue.patlang"
include "cj.patlang"

class Sequencer {
  field dla = "dla.pat-01"
  field dir = ""
  field head = 0
  field last_hash = ""
  field last_recorded = 0
  field segment_size = 10000
  field topics = []
  field registry = 0
  field keys = 0
  field frozen_types = []
  field fake_clock = 0
  field rotate = true
}

make a function called zeros64 returns z
  let b = sb_new()
  let i = 0
  while i < 64 do
    sb_push(b, "0")
    let i = i + 1
  end
  return sb_str(b)
end

make a function called pad_n takes n, width returns s
  let s = "" + n
  while str_len(s) < width do
    let s = "0" + s
  end
  return s
end

make a function called segment_for takes sq, seq returns path
  let first = floor((seq - 1) / sq.segment_size) * sq.segment_size + 1
  return sq.dir + "/segment-" + pad_n(first, 10) + ".evl"
end

make a function called seq_new takes dir, services returns sq
  let sq = new("Sequencer")
  sq.dir = dir
  sq.last_hash = zeros64()
  sq.registry = logic_store_new()
  sq.keys = logic_store_new()
  let topics = []
  let i = 0
  while i < list_len(services) do
    let topics = list_push(topics, "dla." + services[i] + ".outbox")
    let i = i + 1
  end
  sq.topics = topics
  return sq
end

# registry: type, category, permitted producer; subscriptions: type -> service
make a function called register takes sq, type_name, category, producer returns done
  rule_add_to(sq.registry, "type", [type_name, category, producer], [])
  return true
end

make a function called subscribe takes sq, type_name, service returns done
  rule_add_to(sq.registry, "sub", [type_name, service], [])
  return true
end

make a function called field_str takes env, key returns s
  let v = cj_get(env, key)
  if v[0] == "str" then
    return v[1]
  end
  return ""
end

make a function called producer_service takes env returns s
  let p = cj_get(env, "producer")
  if p[0] != "obj" then
    return ""
  end
  return field_str(p, "service")
end

# Checks 1 to 8 of Volume 5 section 1.13, in order. Gives ["ok", env],
# ["duplicate", seq] or ["reject", reason, check, key].
make a function called validate takes sq, text returns verdict
  let parsed = cj_parse(text)
  if parsed[0] == "err" then
    return ["reject", "malformed", 1, ""]
  end
  let env = parsed[1]
  if canonical(env) != text then
    return ["reject", "not_canonical", 2, field_str(env, "producer_event_key")]
  end
  let present = ["event_id", "seq", "recorded_at", "prev_hash"]
  let i = 0
  while i < 4 do
    if cj_get(env, present[i])[0] != "absent" then
      return ["reject", "sequencer_field_present", 3, field_str(env, "producer_event_key")]
    end
    let i = i + 1
  end
  if (str_len(text) + 256) > 65536 then
    return ["reject", "too_large", 4, field_str(env, "producer_event_key")]
  end
  let required = ["type", "type_version", "category", "occurred_at", "producer", "producer_event_key", "actor", "subjects", "payload", "provenance", "disclosure"]
  let k = 0
  while k < list_len(required) do
    if cj_get(env, required[k])[0] == "absent" then
      return ["reject", "envelope_invalid", 5, field_str(env, "producer_event_key")]
    end
    let k = k + 1
  end
  let t = field_str(env, "type")
  let reg = solve_in(sq.registry, "type", [t, logic_var("C"), logic_var("P")])
  if list_len(reg) == 0 then
    return ["reject", "unknown_type", 6, field_str(env, "producer_event_key")]
  end
  if reg[0][1] != field_str(env, "category") then
    return ["reject", "category_mismatch", 7, field_str(env, "producer_event_key")]
  end
  if (reg[0][2] != "*") and (reg[0][2] != producer_service(env)) then
    return ["reject", "producer_not_permitted", 7, field_str(env, "producer_event_key")]
  end
  let seen = solve_up_to_in(sq.keys, "key", [field_str(env, "producer_event_key"), logic_var("S")], 1)
  if list_len(seen) > 0 then
    return ["duplicate", seen[0][1]]
  end
  return ["ok", env]
end

make a function called recorded_now takes sq returns ms
  # a real sequencer reads clock_ms(); the demonstration uses a fixed clock
  let now = sq.fake_clock
  if now < sq.last_recorded then
    let now = sq.last_recorded
  end
  return now
end

# A write that guards an effect is put on the disk before the effect. A sync
# the system refuses halts the event-service (the contract fails), so nothing
# is acknowledged on an unsynced record.
make a function called must_sync takes path returns done
  let done = file_sync(path)
  if not done then
    print("file_sync failed: " + path)
  end
  ensure done
  return done
end

# Steps 4 to 6: assign, append, sync, commit. Gives the committed record's text.
make a function called commit takes sq, env returns line
  let seq = sq.head + 1
  let recorded = recorded_now(sq)
  let rec = cj_with(cj_with(cj_with(cj_with(env, "seq", cj_n(seq)), "event_id", cj_s(sq.dla + "/event/" + pad_n(seq, 10))), "recorded_at", cj_n(recorded)), "prev_hash", cj_s(sq.last_hash))
  let b = cj_bytes(rec)
  let line = bytes_to_str(b)
  let seg = segment_for(sq, seq)
  append_file(seg, line + chr(10))
  must_sync(seg)
  if (seq - 1) % sq.segment_size == 0 then
    # a new segment file: sync its directory so the file itself survives a power cut
    must_sync(sq.dir)
  end
  sq.head = seq
  sq.last_hash = sha256_hex(bytes_to_list(b))
  sq.last_recorded = recorded
  write_file(sq.dir + "/head", "" + seq)
  must_sync(sq.dir + "/head")
  let key = field_str(env, "producer_event_key")
  append_file(sq.dir + "/producer-keys", key + " " + seq + chr(10))
  must_sync(sq.dir + "/producer-keys")
  rule_add_to(sq.keys, "key", [key, seq], [])
  return line
end

# Step 7: fan-out to subscribers' inboxes, or to the held topic in a freeze.
make a function called fan_out takes sq, env, line returns routes
  let t = field_str(env, "type")
  let subs = solve_in(sq.registry, "sub", [t, logic_var("S")])
  let held = (field_str(env, "category") == "proposal") and list_contains(sq.frozen_types, t)
  let routes = []
  let i = 0
  while i < list_len(subs) do
    if held and (list_len(solve_up_to_in(sq.registry, "owner", [t, subs[i][1]], 1)) > 0) then
      queue_publish("dla." + subs[i][1] + ".held", line)
      let routes = list_push(routes, subs[i][1] + ".held")
    else
      queue_publish("dla." + subs[i][1] + ".inbox", line)
      let routes = list_push(routes, subs[i][1] + ".inbox")
    end
    let i = i + 1
  end
  return routes
end

make a function called list_contains takes xs, x returns yes
  let i = 0
  while i < list_len(xs) do
    if xs[i] == x then
      return true
    end
    let i = i + 1
  end
  return false
end

# One turn of the loop (steps 1 to 8). Gives a line describing what happened,
# or "" when every outbox is empty.
make a function called seq_step takes sq returns report
  let got = queue_consume_multi(sq.topics)
  if got[0] == "" then
    return ""
  end
  let topic = got[0]
  # queue_consume gives no message id; q_first_pending finds it from the head
  let msg_id = q_first_pending(topic)
  # round robin (EVT-SUB-02): rotate the list by one position after each consume
  if sq.rotate then
    let rotated = []
    let i = 1
    while i < list_len(sq.topics) do
      let rotated = list_push(rotated, sq.topics[i])
      let i = i + 1
    end
    sq.topics = list_push(rotated, sq.topics[0])
  end
  let v = validate(sq, got[1])
  let report = ""
  if v[0] == "reject" then
    let service = substr(topic, 4, str_len(topic) - 11)
    queue_publish("dla." + service + ".rejected", canonical(["obj", [["check", cj_n(v[2])], ["detail", cj_s("")], ["message_sha256", cj_s(sha256_string_hex(got[1]))], ["producer_event_key", cj_s(v[3])], ["reason", cj_s(v[1])], ["rejected_at", cj_n(recorded_now(sq))]]]))
    let report = "rejected from " + service + ": " + v[1]
  elif v[0] == "duplicate" then
    let report = "redelivery of seq " + v[1] + " acknowledged"
  else
    let line = commit(sq, v[1])
    let routes = fan_out(sq, v[1], line)
    let report = "seq " + sq.head + " " + field_str(v[1], "type") + " -> " + str_join(routes, ", ")
  end
  queue_ack(topic, msg_id)
  return report
end
```

### 3.5.3 Decisions in the code

**Hashing the bytes that were written.** `commit` serialises the record once, appends exactly those bytes, and hashes exactly those bytes. Serialising twice (once to write, once to hash) would be correct only as long as the serialiser is deterministic; using one buffer for both removes the question.

**Order of the durable writes.** The record is appended and synced before `head` is written, and `head` is synced before the producer key is recorded and synced. A record that opens a new segment also syncs the directory, so that the new file's entry survives a power cut. `seq_step` acknowledges the outbox message only after `commit` has returned, so nothing is acknowledged that is not on the disk (ADD chapter 6, section 6.4, step 5). A crash or power cut between any two writes leaves a state the restart procedure can recognise: a whole record beyond `head` (completed), a torn record (truncated), or a key missing from `producer-keys` (rebuilt from the records, which carry their keys). `must_sync` makes a refused sync a contract failure, which halts the event-service: a refused sync means the storage cannot be trusted, which is a condition for an operator, not a case to handle (chapter 1, section 1.5; GAP-21). The demonstration commits one record per turn; the event-service syncs once per commit batch (ADD chapter 6, section 6.4.1).

**The clock.** `recorded_now` takes `max(clock, previous recorded_at)`, so `recorded_at` never decreases even if the host clock steps backwards (EVT-ENV-30). The demonstration uses a fixed clock so that its output is repeatable; the event-service reads `clock_ms()`.

**Round robin.** Rotating by one position after every consume serves the outboxes in turn when all have messages. With 14 outboxes and one busy producer, every other producer waits at most 13 turns. Section 3.6 compares a run with and without rotation.

### 3.5.4 Commit batching

`seq_step` commits one message per turn, which is clearest to read and is what the demonstration in section 3.6 uses. Under load the event-service batches commits (ADD chapter 6, section 6.4.1). It takes up to a batch of messages in turn and validates each, assigning and chaining its record in memory. It then appends the batch per segment, syncs once, and writes `head` and the key index once, and only then fans out and acknowledges. Nothing is acknowledged before the batch's syncs return, so the guarantee of ADR-020 holds for every message in the batch.

```patlang
# Commit batching (ADD 6.4.1; ADR-020): take up to max messages in turn,
# validate each, assign and chain their records in memory, append them per
# segment, then sync once and write head and the key index once, and only
# then fan out and acknowledge. Gives the number of messages taken.
make a function called seq_batch takes sq, max returns taken
  let taken = 0
  let segs = []
  let bufs = []
  let keys_sb = sb_new()
  let done_items = []
  let acks = []
  let new_dir = false
  let stop = false
  while (taken < max) and (not stop) do
    let got = queue_consume_multi(sq.topics)
    if got[0] == "" then
      let stop = true
    else
      let topic = got[0]
      let msg_id = q_first_pending(topic)
      if sq.rotate then
        let rotated = []
        let i = 1
        while i < list_len(sq.topics) do
          let rotated = list_push(rotated, sq.topics[i])
          let i = i + 1
        end
        sq.topics = list_push(rotated, sq.topics[0])
      end
      let v = validate(sq, got[1])
      if v[0] == "reject" then
        let service = substr(topic, 4, str_len(topic) - 11)
        queue_publish("dla." + service + ".rejected", canonical(["obj", [["check", cj_n(v[2])], ["detail", cj_s("")], ["message_sha256", cj_s(sha256_string_hex(got[1]))], ["producer_event_key", cj_s(v[3])], ["reason", cj_s(v[1])], ["rejected_at", cj_n(recorded_now(sq))]]]))
        queue_ack(topic, msg_id)
      elif v[0] == "duplicate" then
        queue_ack(topic, msg_id)
      else
        let env = v[1]
        let seq = sq.head + 1
        let recorded = recorded_now(sq)
        let rec = cj_with(cj_with(cj_with(cj_with(env, "seq", cj_n(seq)), "event_id", cj_s(sq.dla + "/event/" + pad_n(seq, 10))), "recorded_at", cj_n(recorded)), "prev_hash", cj_s(sq.last_hash))
        let b = cj_bytes(rec)
        let line = bytes_to_str(b)
        let seg = segment_for(sq, seq)
        if (seq - 1) % sq.segment_size == 0 then
          let new_dir = true
        end
        let k = list_len(segs) - 1
        if (k < 0) or (segs[k] != seg) then
          let segs = list_push(segs, seg)
          let bufs = list_push(bufs, sb_new())
          let k = list_len(segs) - 1
        end
        sb_push(bufs[k], line + chr(10))
        sq.head = seq
        sq.last_hash = sha256_hex(bytes_to_list(b))
        sq.last_recorded = recorded
        let key = field_str(env, "producer_event_key")
        sb_push(keys_sb, key + " " + seq + chr(10))
        rule_add_to(sq.keys, "key", [key, seq], [])
        let done_items = list_push(done_items, [env, line])
        let acks = list_push(acks, [topic, msg_id])
      end
      let taken = taken + 1
    end
  end
  if list_len(done_items) > 0 then
    # durable writes for the whole batch, in the order of the single-event path
    let i = 0
    while i < list_len(segs) do
      append_file(segs[i], sb_str(bufs[i]))
      must_sync(segs[i])
      let i = i + 1
    end
    if new_dir then
      must_sync(sq.dir)
    end
    write_file(sq.dir + "/head", "" + sq.head)
    must_sync(sq.dir + "/head")
    append_file(sq.dir + "/producer-keys", sb_str(keys_sb))
    must_sync(sq.dir + "/producer-keys")
    let j = 0
    while j < list_len(done_items) do
      fan_out(sq, done_items[j][0], done_items[j][1])
      queue_ack(acks[j][0], acks[j][1])
      let j = j + 1
    end
  end
  return taken
end
```

A batched run and a one-at-a-time run over the same messages produce byte-identical segments, `head` and key index, and the same fan-out. This was checked with 25 messages, a segment size of 7 and batches of 10, so that batches cross segment boundaries, with a redelivery and a malformed message in the stream. A rejected or duplicate message is acknowledged at once, since nothing is committed for it.

The check is `examples/vol06/seq_batch_equivalence.patlang`. Output:

```
single [25, 00b0100b4007d36071bf0649425b954fac76910fac3e9a650f1f1db4d9574eee, ok]
batch  [25, 00b0100b4007d36071bf0649425b954fac76910fac3e9a650f1f1db4d9574eee, ok]
segments identical: true; head 25 / 25; keys identical: true; fan-out 25 / 25
```

## 3.6 A run of the sequencer

The demonstration registers three producers and their types, subscribes the model-service, reflection-service, trust-service and audit-service, and publishes five proposals from the perception-gateway, one state change from the model-service, one observation from the reflection-service, and four faulty messages: a non-canonical message, a message carrying a sequencer field, a state change from a service that does not own the type, and a redelivery of a committed proposal. It then imposes a freeze, verifies the chain, simulates a crash, restarts, tampers with a closed segment, and finally repeats the first phase without rotation. The setup functions (`mk`, which builds an envelope, and `setup`/`configure`, which register types and subscriptions and empty the demonstration directory) are routine and omitted; the driver is:

```patlang
queue_use_driver("vfs")
let sq = setup("es-demo")
let i = 1
while i <= 5 do
  queue_publish("dla.perception-gateway.outbox", canonical(mk("ClaimProposed", "proposal", "perception-gateway", "pg-1", i, "claim " + i)))
  let i = i + 1
end
queue_publish("dla.model-service.outbox", canonical(mk("ClaimRecorded", "state", "model-service", "ms-1", 1, "recorded")))
queue_publish("dla.reflection-service.outbox", canonical(mk("TrustObserved", "observation", "reflection-service", "rs-1", 1, "outcome")))
# four faulty messages
queue_publish("dla.perception-gateway.outbox", "{\"type\": \"ClaimProposed\"}")
queue_publish("dla.model-service.outbox", canonical(cj_with(mk("ClaimRecorded", "state", "model-service", "ms-1", 2, "x"), "seq", cj_n(99))))
queue_publish("dla.reflection-service.outbox", canonical(mk("ClaimRecorded", "state", "reflection-service", "rs-1", 2, "not mine")))
queue_publish("dla.perception-gateway.outbox", canonical(mk("ClaimProposed", "proposal", "perception-gateway", "pg-1", 3, "claim 3")))

print("-- sequencing with round robin")
let r = seq_step(sq)
while r != "" do
  print(r)
  let r = seq_step(sq)
end
print("rejection report: " + queue_consume("dla.perception-gateway.rejected"))
print("inbox of model-service: " + list_len(queue_pending("dla.model-service.inbox")) + " events")

print("-- a learning freeze on ClaimProposed")
sq.frozen_types = ["ClaimProposed"]
queue_publish("dla.perception-gateway.outbox", canonical(mk("ClaimProposed", "proposal", "perception-gateway", "pg-1", 6, "claim 6")))
print(seq_step(sq))

print("-- verification")
let segs = segment_names("es-demo")
print(segs)
print(verify_log("es-demo", segs))
```

Output of this part:

```
-- sequencing with round robin
seq 1 ClaimProposed -> model-service.inbox, audit-service.inbox
seq 2 ClaimRecorded -> reflection-service.inbox, audit-service.inbox
seq 3 TrustObserved -> trust-service.inbox
seq 4 ClaimProposed -> model-service.inbox, audit-service.inbox
rejected from model-service: sequencer_field_present
rejected from reflection-service: producer_not_permitted
seq 5 ClaimProposed -> model-service.inbox, audit-service.inbox
seq 6 ClaimProposed -> model-service.inbox, audit-service.inbox
seq 7 ClaimProposed -> model-service.inbox, audit-service.inbox
rejected from perception-gateway: not_canonical
redelivery of seq 5 acknowledged
rejection report: {"check":2,"detail":"","message_sha256":"dab8280d7568e044c3ea022995093bbe18dfbcb034a36ea21f7f4e990dec8bf5","producer_event_key":"","reason":"not_canonical","rejected_at":1794049263000}
inbox of model-service: 5 events
-- a learning freeze on ClaimProposed
seq 8 ClaimProposed -> model-service.held, audit-service.inbox
-- verification
[segment-0000000001.evl, segment-0000000005.evl]
[8, ccd864d5c4b41cd1bf8eef7092ce5382d72257a46def899643ab17e77f5c3ea2, ok]
```

The three producers are served in turn (sequence 1, 2, 3) until the model-service and reflection-service outboxes hold only faulty messages; then the perception-gateway's backlog is drained. The redelivered proposal with key `...000000000003` is recognised as already committed at sequence 5 and acknowledged without a new record. The rejection report for the non-canonical message carries no producer key because that message had none, and it carries the hash of the message, never its content. During the freeze the proposal is committed (sequence 8) and delivered to the audit-service, but the model-service, its owner, receives it in its held topic. With a segment size of 4, eight records occupy two segments, and the chain verifies across the boundary.

## 3.7 Restart and verification

### 3.7.1 The restart procedure

ADD chapter 6, section 6.4 describes the restart: read `head`; complete a whole valid record found beyond it; truncate a torn one. `seq_recover` does that, and also rebuilds the producer-key index and the last hash from the records:

```patlang
# The restart procedure (ADD 6.4): truncate a torn trailing record, rebuild the
# key index and the chain to head, then complete a whole record found beyond head.
make a function called seq_recover takes sq returns report
  let dir = sq.dir
  let head = to_num(read_file(dir + "/head"))
  let segs = segment_names(dir)
  let notes = []
  let last = dir + "/" + segs[list_len(segs) - 1]
  let b = bytes_from_str(read_file(last))
  if (bytes_len(b) > 0) and (bytes_get(b, bytes_len(b) - 1) != 10) then
    let cut = bytes_len(b) - 1
    while (cut >= 0) and (bytes_get(b, cut) != 10) do
      let cut = cut - 1
    end
    write_file(last + ".tmp", bytes_to_str(bytes_slice(b, 0, cut + 1)))
    must_sync(last + ".tmp")
    try_rename_file(last + ".tmp", last)
    must_sync(dir)
    let notes = list_push(notes, "truncated a torn record of " + (bytes_len(b) - cut - 1) + " bytes")
  end
  let expect = zeros64()
  let s = 0
  while s < list_len(segs) do
    let lines = split_lines(read_file(dir + "/" + segs[s]))
    let i = 0
    while i < list_len(lines) do
      if lines[i] != "" then
        let rec = cj_parse(lines[i])[1]
        let n = cj_get(rec, "seq")[1]
        let ok = field_str(rec, "prev_hash") == expect
        if n <= head then
          rule_add_to(sq.keys, "key", [field_str(rec, "producer_event_key"), n], [])
        elif (n == head + 1) and ok then
          let head = n
          write_file(dir + "/head", "" + n)
          must_sync(dir + "/head")
          rule_add_to(sq.keys, "key", [field_str(rec, "producer_event_key"), n], [])
          let routes = fan_out(sq, rec, lines[i])
          let notes = list_push(notes, "completed seq " + n + " and re-ran its fan-out to " + str_join(routes, ", "))
        end
        let expect = sha256_hex(bytes_to_list(bytes_from_str(lines[i])))
        sq.last_recorded = cj_get(rec, "recorded_at")[1]
      end
      let i = i + 1
    end
    let s = s + 1
  end
  sq.head = head
  sq.last_hash = expect
  return notes
end
```

A torn record is recognised by the segment not ending in a line feed, which is exact: a whole record always ends with one. The truncation writes the good prefix to a temporary file and renames it over the segment, so a crash during recovery leaves either the old file or the new one, never a mixture. A production recovery reads only the last segment and the closed segments' sidecars rather than every record; this version reads everything, which is what a nightly verification replay does anyway.

### 3.7.2 Chain verification

```patlang
# Read every segment in order and check the chain. Gives [records, last_hash, problem].
make a function called verify_log takes dir, segments returns result
  let expect = zeros64()
  let expect_seq = 1
  let s = 0
  while s < list_len(segments) do
    let lines = split_lines(read_file(dir + "/" + segments[s]))
    let i = 0
    while i < list_len(lines) do
      let line = lines[i]
      if line != "" then
        let p = cj_parse(line)
        if p[0] == "err" then
          return [expect_seq - 1, expect, segments[s] + " line " + (i + 1) + " is not a whole record"]
        end
        if field_str(p[1], "prev_hash") != expect then
          return [expect_seq - 1, expect, "chain break at seq " + expect_seq]
        end
        if cj_get(p[1], "seq")[1] != expect_seq then
          return [expect_seq - 1, expect, "sequence gap at seq " + expect_seq]
        end
        let expect = sha256_hex(bytes_to_list(bytes_from_str(line)))
        let expect_seq = expect_seq + 1
      end
      let i = i + 1
    end
    let s = s + 1
  end
  return [expect_seq - 1, expect, "ok"]
end

make a function called segment_names takes dir returns names
  let all = list_dir(dir)
  let out = []
  let i = 0
  while i < list_len(all) do
    if str_ends_with(all[i], ".evl") then
      let out = list_push(out, all[i])
    end
    let i = i + 1
  end
  return out
end
```

`list_dir` returns names in sorted order, and the ten-digit zero padding makes that the order of the segments. The verifier does not yet apply the erasure exception of EVT-ENV-23 (a break accounted for by an `ErasureCompleted` record); it reports every break.

### 3.7.3 The crash, the restart and the tampering

The second part of the demonstration simulates the crash ADD chapter 6 worries about most: the sequencer takes a message, appends the record, and dies before writing `head`, fanning out or acknowledging. A torn partial record is then appended to stand for a second write cut off mid-way. A fresh `Sequencer` is configured on the same directory and recovered.

```patlang
print("-- a crash between append and commit, then a torn write")
queue_publish("dla.model-service.outbox", canonical(mk("ClaimRecorded", "state", "model-service", "ms-1", 3, "recorded again")))
# the sequencer takes the message, appends the next record, and dies before writing head,
# fanning out or acknowledging
let pending = queue_consume_multi(["dla.model-service.outbox"])
commit(sq, validate(sq, pending[1])[1])
write_file("es-demo/head", "" + (sq.head - 1))
append_file(segment_for(sq, sq.head + 1), "{\"actor\":\"dla.pat-01/dla/0000000001\",\"categ")
print("on disk: head file says " + read_file("es-demo/head") + "; " + segment_for(sq, sq.head + 1) + " ends in a torn record")
# the restarted sequencer: same configuration, state rebuilt from disk
let sq2 = configure(seq_new("es-demo", ["perception-gateway", "model-service", "reflection-service"]))
print(seq_recover(sq2))
print("head " + sq2.head + "; next turn: " + seq_step(sq2))
print(verify_log("es-demo", segment_names("es-demo")))

print("-- tampering with a closed segment")
let lines = split_lines(read_file("es-demo/segment-0000000005.evl"))
let forged = cj_parse(lines[1])[1]
let forged = cj_with(forged, "payload", ["obj", [["text", cj_s("claim 5, altered")]]])
write_file("es-demo/segment-0000000005.evl", lines[0] + chr(10) + canonical(forged) + chr(10) + lines[2] + chr(10) + lines[3] + chr(10))
print(verify_log("es-demo", segment_names("es-demo")))

print("-- the same outboxes without rotation")
let sq3 = setup("es-fixed")
sq3.rotate = false
let j = 1
while j <= 5 do
  queue_publish("dla.perception-gateway.outbox", canonical(mk("ClaimProposed", "proposal", "perception-gateway", "pg-2", j, "claim " + j)))
  let j = j + 1
end
queue_publish("dla.model-service.outbox", canonical(mk("ClaimRecorded", "state", "model-service", "ms-2", 1, "recorded")))
queue_publish("dla.reflection-service.outbox", canonical(mk("TrustObserved", "observation", "reflection-service", "rs-2", 1, "outcome")))
let order = []
let r3 = seq_step(sq3)
while r3 != "" do
  let order = list_push(order, r3)
  let r3 = seq_step(sq3)
end
print(str_join(order, " | "))
```

Output of this part:

```
-- a crash between append and commit, then a torn write
on disk: head file says 8; es-demo/segment-0000000009.evl ends in a torn record
[truncated a torn record of 43 bytes, completed seq 9 and re-ran its fan-out to reflection-service.inbox, audit-service.inbox]
head 9; next turn: redelivery of seq 9 acknowledged
[9, 88e7c134a53f4255577f9acc6cd4b55d841e2587e69283fcbdb801a4fbe7e408, ok]
-- tampering with a closed segment
[6, 225a01a40e3cf48d160e7f2e5781fcdc9e35e299bc7822971aefd90d7b085c81, chain break at seq 7]
-- the same outboxes without rotation
seq 1 ClaimProposed -> model-service.inbox, audit-service.inbox | seq 2 ClaimProposed -> model-service.inbox, audit-service.inbox | seq 3 ClaimProposed -> model-service.inbox, audit-service.inbox | seq 4 ClaimProposed -> model-service.inbox, audit-service.inbox | seq 5 ClaimProposed -> model-service.inbox, audit-service.inbox | seq 6 ClaimRecorded -> reflection-service.inbox, audit-service.inbox | seq 7 TrustObserved -> trust-service.inbox
```

The recovery truncates the 43-byte fragment, finds record 9 whole and correctly chained beyond `head` 8, commits it and re-runs its fan-out. The outbox message that produced record 9 was never acknowledged, so the restarted sequencer's first turn receives it again; the key index, rebuilt from the records, recognises it as sequence 9 and acknowledges it. Exactly one event was committed and fanned out (at least once), which is the guarantee of ADD chapter 6, section 6.4.

Altering the payload of record 6 in a closed segment is detected at record 7, whose `prev_hash` no longer matches the hash of the altered record 6: the verifier reports six good records and the break. A forger who also rewrote record 7's `prev_hash` would break record 8, and so on to the head; repairing the chain requires rewriting every later record and the head hash that the snapshot records and the nightly verification remember.

Without rotation, the five proposals at the front of the list are all served before the model-service's state change and the reflection-service's observation. With a continuously busy perception-gateway the others would wait indefinitely.

## 3.8 Producer keys, held topics and rejection topics in practice

**Producer-key index.** `producer-keys` is an append-only file of `key seq` lines, mirrored in a rule store whose first argument is the key, so a lookup is a first-argument-indexed solve (chapter 5, section 5.9). At the reference scale of 1.5 million events a year (ADD chapter 4, section 4.3) the index holds 1.5 million facts after a year. Holding that in memory is feasible but not free; the event-service keeps the full index on disk and in memory only the keys of the last few segments, falling back to the on-disk index for older keys, which only a producer restored from a very old backup could present.

**Held topics.** The hold decision is a deterministic function of the log up to the proposal's sequence number (EVT-SUB-12): the freezes in force at that point and the proposal's payload. The demonstration's `frozen_types` list stands for the scope evaluation of EVT-SUB-10, which matches by domain, source, kind or person. Release does not re-deliver held proposals at their original sequence numbers, which would fall below the owner's watermark; the owner reads them from the log as part of applying `HeldProposalsReleased` (EVT-SUB-11).

**Rejection topics.** One per producer service, written only by the event-service. The producer reads its own to learn of its defects; the audit-service reads all of them. A `not_owner` rejection also raises an alert through the signals channel (EVT-SUB-14).

## 3.9 Performance

The sequencer is the one component every event passes through, and the benchmark discipline of ADD chapter 4, section 4.3 requires its costs to be measured at four or more sizes before they are relied on. The program `seq_bench.patlang` publishes `n` realistic proposals (about 600 bytes each) to the perception-gateway's outbox, drains them through `seq_step` into a fresh log, and then verifies the whole chain, for `n` = 500, 1,000, 2,000 and 4,000, in the interpreter with the `vfs` queue driver.

The first version of `seq_step` found the consumed message's identifier with `queue_pending(topic)[0]`, as the queue library's documentation suggests. Its results:

```
n=500 sequenced in 19313 ms (38626 us/event); verified 500 records (ok) in 5294 ms (10588 us/record)
n=1000 sequenced in 49222 ms (49222 us/event); verified 1000 records (ok) in 10076 ms (10076 us/record)
n=2000 sequenced in 201108 ms (100554 us/event); verified 2000 records (ok) in 24634 ms (12317 us/record)
n=4000 sequenced in 713752 ms (178438 us/event); verified 4000 records (ok) in 49649 ms (12412 us/record)
```

The cost per event grew with the backlog: 39 ms at 500, 178 ms at 4,000, nearly doubling with each doubling of `n`, so the total grew as `n²`. The cause is that `queue_pending` lists every pending message on every call, and in a drain every message after the current one is pending. The version shown in section 3.5 uses `q_first_pending`, which reads from the topic's head. Rerun:

```
n=500 sequenced in 8209 ms (16418 us/event); verified 500 records (ok) in 5492 ms (10984 us/record)
n=1000 sequenced in 15470 ms (15470 us/event); verified 1000 records (ok) in 11044 ms (11044 us/record)
n=2000 sequenced in 33035 ms (16517 us/event); verified 2000 records (ok) in 21592 ms (10796 us/record)
n=4000 sequenced in 67260 ms (16815 us/event); verified 4000 records (ok) in 42205 ms (10551 us/record)
```

Both phases are now linear: about 16 ms per event to sequence and 11 ms per record to verify, constant across an eightfold range. The before-and-after pair confirms the diagnosis: changing only the identifier lookup removed the growth. The finding is recorded against the queue's consume interface (GAP-12).

The figures above were taken before `commit` synced its writes. The version in section 3.5 makes three `file_sync` calls per commit. The two versions were then run back to back on the same machine:

```
without file_sync
n=500 sequenced in 10665 ms (21330 us/event); verified 500 records (ok) in 7098 ms (14196 us/record)
n=1000 sequenced in 18981 ms (18981 us/event); verified 1000 records (ok) in 12430 ms (12430 us/record)
n=2000 sequenced in 51937 ms (25968 us/event); verified 2000 records (ok) in 28661 ms (14330 us/record)
n=4000 sequenced in 66920 ms (16730 us/event); verified 4000 records (ok) in 49419 ms (12354 us/record)
with file_sync
n=500 sequenced in 11049 ms (22098 us/event); verified 500 records (ok) in 5473 ms (10946 us/record)
n=1000 sequenced in 18894 ms (18894 us/event); verified 1000 records (ok) in 10568 ms (10568 us/record)
n=2000 sequenced in 37792 ms (18896 us/event); verified 2000 records (ok) in 21025 ms (10512 us/record)
n=4000 sequenced in 77488 ms (19372 us/event); verified 4000 records (ok) in 109268 ms (27317 us/record)
```

The machine was also running other work, and the variation between runs is larger than the cost of syncing. Verification makes no syncs, yet its cost per record ranged from 10.5 to 27.3 ms. Both versions stay linear, between 17 and 26 ms per event. The microbenchmark in chapter 9 (GAP-25) gives the cost more precisely, about 1.1 ms per sync and so about 3.3 ms per single-event commit. Syncing therefore does not change the conclusion below: the interpreted sequencer sustains roughly 45 to 60 events a second.

The absolute figures are interpreter figures and are dominated by the per-byte work of canonical serialisation, parsing and SHA-256 written in PatLang. At 16 ms per event the interpreted sequencer sustains about 60 events a second, against the reference average of under one a second and bursts of a few hundred (ADD chapter 6, section 6.4.1). The same benchmark compiled with `v2.exe` (`v2.exe seq_bench.patlang seq_bench.exe`), run twice with the `file_sync` calls of section 3.5 and twice with a copy of `seq.patlang` that has none, on the reference workstation's SSD:

```
sync run 1
n=500 sequenced in 3774 ms (7548 us/event); verified 500 records (ok) in 471 ms (942 us/record)
n=1000 sequenced in 7871 ms (7871 us/event); verified 1000 records (ok) in 1143 ms (1143 us/record)
n=2000 sequenced in 15974 ms (7987 us/event); verified 2000 records (ok) in 2152 ms (1076 us/record)
n=4000 sequenced in 31563 ms (7890 us/event); verified 4000 records (ok) in 4685 ms (1171 us/record)
nosync run 1
n=500 sequenced in 2251 ms (4502 us/event); verified 500 records (ok) in 522 ms (1044 us/record)
n=1000 sequenced in 4983 ms (4983 us/event); verified 1000 records (ok) in 1376 ms (1376 us/record)
n=2000 sequenced in 8505 ms (4252 us/event); verified 2000 records (ok) in 1984 ms (992 us/record)
n=4000 sequenced in 18137 ms (4534 us/event); verified 4000 records (ok) in 4008 ms (1002 us/record)
sync run 2
n=500 sequenced in 4191 ms (8382 us/event); verified 500 records (ok) in 481 ms (962 us/record)
n=1000 sequenced in 8061 ms (8061 us/event); verified 1000 records (ok) in 1056 ms (1056 us/record)
n=2000 sequenced in 15384 ms (7692 us/event); verified 2000 records (ok) in 1929 ms (964 us/record)
n=4000 sequenced in 31249 ms (7812 us/event); verified 4000 records (ok) in 3939 ms (984 us/record)
nosync run 2
n=500 sequenced in 1645 ms (3290 us/event); verified 500 records (ok) in 521 ms (1042 us/record)
n=1000 sequenced in 4347 ms (4347 us/event); verified 1000 records (ok) in 981 ms (981 us/record)
n=2000 sequenced in 8075 ms (4037 us/event); verified 2000 records (ok) in 1962 ms (981 us/record)
n=4000 sequenced in 16114 ms (4028 us/event); verified 4000 records (ok) in 3990 ms (997 us/record)
```

Compiled, both phases stay linear across the four sizes:
- **Sequencing** costs about 7.7 to 8.4 ms per event with syncs, about 125 events a second, and 3.3 to 5.0 ms without. The three syncs per commit now make up close to half the cost per event, as ADR-020 anticipated for compiled builds.
- **Verification** costs about 1 ms per record, ten times faster than interpreted.

The demonstration commits one event per turn. The event-service's commit batching (up to 100 events or 20 ms, ADD chapter 6, section 6.4.1) shares one set of syncs across a batch, which brings throughput under load towards the unsynced figure of roughly 200 to 300 events a second. That covers the reference bursts of a few hundred a second with batching, though not without it.

A compiled profile of the stages of one sequenced event (1,000, 2,000 and 4,000 events, all linear) gives these costs per operation:
- `file_sync`: about 840 µs, and a commit makes three;
- an append or small write: about 330 µs (segment, key index, `head`);
- consuming and acknowledging one queue message: about 600 µs;
- SHA-256 of a 600-byte record: about 420 µs;
- canonical serialisation: about 190 µs, done twice, once to validate and once to commit;
- parsing: about 170 µs.

With `seq_batch` (section 3.5.4) and batches of 100, the compiled benchmark (`seq_bench.exe vfs 100`) gives, over two runs:

```
n=500 sequenced in 2087 ms (4174 us/event); verified 500 records (ok) in 560 ms (1120 us/record)
n=1000 sequenced in 3544 ms (3544 us/event); verified 1000 records (ok) in 904 ms (904 us/record)
n=2000 sequenced in 6769 ms (3384 us/event); verified 2000 records (ok) in 1784 ms (892 us/record)
n=4000 sequenced in 14322 ms (3580 us/event); verified 4000 records (ok) in 4503 ms (1125 us/record)
n=500 sequenced in 1639 ms (3278 us/event); verified 500 records (ok) in 498 ms (996 us/record)
n=1000 sequenced in 3780 ms (3780 us/event); verified 1000 records (ok) in 825 ms (825 us/record)
n=2000 sequenced in 6856 ms (3428 us/event); verified 2000 records (ok) in 1844 ms (922 us/record)
n=4000 sequenced in 15383 ms (3845 us/event); verified 4000 records (ok) in 3972 ms (993 us/record)
```

Batched, the sequencer stays linear at about 3.3 to 4.2 ms per event, about 280 events a second. That is 2.2 times the one-at-a-time rate and the same as the unsynced run, so batching removes the cost of syncs and writes entirely. A further compiled profile measured the remaining stages, each per event:
- `validate` as a whole: about 0.6 ms, mostly the parse and the canonical comparison; its field lookups, registry solve and key-index solve take about 0.1 ms between them;
- consume and acknowledge: about 0.6 ms, whether the sequencer polls one outbox or four;
- SHA-256: about 0.4 ms;
- the commit's serialisation: about 0.2 ms;
- fan-out and the key index: about 0.1 ms.

These account for about 1.9 ms. The other 1.6 ms is not yet attributed, and is most likely record assembly: `cj_with` copies, byte and string conversions, and segment naming. It is the next thing to profile, followed by the queue's consume path, hashing and the duplicate serialisation (DLA-PER-016).

Verifying a year's log (1.5 million records) at 11 ms per record would take about four and a half hours interpreted, and about 25 minutes compiled; the nightly verification therefore checks only segments closed since the last verified checkpoint, using the sidecar hashes for the rest (Volume 5, section 1.8.2), and a full verification is a weekly job.

## 3.10 Snapshots

Snapshots follow the three-step protocol of ADD chapter 6, section 6.8.2, which the PatLang pieces already shown implement:

1. The event-service publishes `SnapshotRequested`; it is committed at sequence `s`.
2. Each service, on applying it, writes its projection as canonical JSON (`canonical`, section 3.3) to `data/snapshots/<s>/<service>.json`, including its watermark (`s`) and, for rule stores, every fact as a list of arguments, and publishes `SnapshotPartWritten` with the file's SHA-256 (`sha256_file_hex` from the `sha256` package).
3. When every part is present, the event-service checks each file's hash and records `SnapshotTaken` with the list of parts and hashes.

A rule store cannot be serialised directly: PatLang has no call that writes a store's contents (GAP-20). A service therefore serialises the facts it put into each store by querying them (for each predicate it maintains, `solve_in(store, pred, [logic_var(...), ...])`), and loads them back with `rule_add_to`. Rules are not serialised: they are code, added at start-up before the snapshot is loaded. The snapshot in chapter 2, section 2.6 is a small instance of this, with two predicates. Because the snapshot is canonical JSON, two replays to the same sequence number produce byte-identical parts with identical hashes, which is how the nightly verification compares a replayed projection with the live one cheaply (Volume 5, EVT-SUB-21).

## 3.11 Agreement with Volume 5

| Volume 5 clause | Shown in | Result |
|---|---|---|
| EVT-ENV-04 canonical JSON | 3.3, 3.4.1 | 956 bytes, SHA-256 `79124977...43edb7`, as published |
| EVT-ENV-06 record framing | 3.5.2, 3.7.1 | one record per line; torn record detected and truncated |
| EVT-ENV-07 sequencer fields absent | 3.6 | `sequencer_field_present` |
| EVT-ENV-08 category and producer | 3.6 | `producer_not_permitted` |
| EVT-ENV-17 redelivery | 3.6, 3.7.3 | acknowledged without a new record |
| EVT-ENV-21, 22 hash chain | 3.5.2, 3.7.2 | genesis of 64 zeros; chain across segments; tampering detected |
| EVT-ENV-25, 26 signatures | 3.4.2 | 669-byte input, SHA-256 `7db11fd9...ba98b`; signature verifies and is reproduced |
| EVT-ENV-30 `recorded_at` | 3.5.3 | non-decreasing by construction |
| EVT-ENV-31 order of checks | 3.5.2 | checks 1 to 8 in order |
| EVT-SUB-02 rotation | 3.6 | round robin; starvation without it |
| EVT-SUB-10 held topics | 3.6 | owner's held topic; non-owners still receive |
| EVT-SUB-15 rejection reports | 3.6 | report with hash, no payload |
