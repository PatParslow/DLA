"""Build JSON Schemas (draft 2020-12) for every event payload in Volume 5.

The payload tables of Volume 5, chapters 3 to 7, are the definition of each
payload (chapter 2, section 2.1). This script reads them and writes one schema
per event type to schemas/v1/payload/<Type>-<version>.json, with the common
types of chapter 2 as schemas/v1/<Name>.json, so that the sequencer, the
contract tests and the test doubles of Volume 10 validate payloads against the
same artefact the documentation defines.

Sources, in the order the generator uses them:

- the JSON Schemas written out in chapter 2 (common types) and in the event
  sections (a whole payload, or a named part of one under #/$defs/<Name>);
- each event section's payload table (Field | Type | Req | Meaning);
- named parts defined in the text, either as "**Name:**" followed by a table
  or by a list of `field` (Type, R|O|N) entries, or inline in a Meaning cell
  as {"field": Type, "other": Type (O)};
- the shared enumerations of chapter 2, section 2.14.

A Type the generator cannot resolve is never guessed: it becomes
{"type": "object"} and is reported as loose, and the test suite requires that
no field is loose.

Usage (from the repository root):
    python tools/payload_schemas.py --check   # exit 1 if schemas/ is stale or anything is loose
    python tools/payload_schemas.py --write   # regenerate schemas/
    python tools/payload_schemas.py           # report coverage and example conformance
"""
import copy
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://dla.example/schema/v1/"
DIALECT = "https://json-schema.org/draft/2020-12/schema"
JSON_TYPES = {"string", "integer", "boolean", "object"}
KINDS = ("claim|stance|evidence|trust|goal|question|gap|method|investigation|contradiction|person|dla|"
         "community|concept|resource|organisation|role|relationship|participation|activity|event|explanation")


def default_docs():
    return os.path.join(ROOT, "docs")


# ---------------------------------------------------------------------------
# Context: what the generator knows while it resolves types

class Context:
    def __init__(self, common=None, enums=None, defs=None, events=None):
        self.common = common if common is not None else dict.fromkeys(_COMMON_NAMES)
        self.enums = enums if enums is not None else dict(_DEFAULT_ENUMS)
        self.defs = defs or {}        # named parts: Name -> schema
        self.events = events or {}    # event type -> {field: (type cell, req)}
        self.loose = []
        self.free_form = []
        self.current_event = None


# Names chapter 2 defines with a schema; replaced by the real list when docs are read.
_COMMON_NAMES = ["Rational", "SignedRational", "Opinion", "EvidenceWeights", "ElementRef", "PendingRef",
                 "ExternalRef", "Provenance", "Proposition", "DisclosureClass", "ContentRef", "Cost",
                 "ExplanationRecord", "ValidityInterval", "LabelAssignment", "Condition", "Sealed"]
_DEFAULT_ENUMS = {"Claim `classification`": ["foundational", "operational", "ephemeral"]}


# ---------------------------------------------------------------------------
# Type expressions

def _split_top(s, sep):
    """Split s on sep where sep is outside <>, [], {}, () and backticks."""
    out, depth, tick, cur, i = [], 0, False, "", 0
    while i < len(s):
        c = s[i]
        if c == "`":
            tick = not tick
        elif not tick and c in "<[{(":
            depth += 1
        elif not tick and c in ">]})":
            depth -= 1
        if not tick and depth == 0 and s.startswith(sep, i):
            out.append(cur)
            cur, i = "", i + len(sep)
            continue
        cur += c
        i += 1
    out.append(cur)
    return [x.strip() for x in out]


def _kinds_pattern(kinds):
    k = "|".join(kinds)
    return ("^(@self(:(" + k + "))?|dla\\.[a-z0-9][a-z0-9-]{0,61}/(" + k + ")/[0-9]{10}(#[a-z_]+)?)$")


def type_schema(expr, ctx, where=""):
    """The JSON Schema for one Type cell of a payload table."""
    expr = expr.replace("\\|", "|").strip()
    alts = _split_top(expr, "|")
    if len(alts) > 1:
        lits = [a for a in alts if re.fullmatch(r"`[^`]*`|\"[^\"]*\"", a)]
        if len(lits) == len(alts) and any("<" in a for a in alts):
            out = []
            for a in alts:
                v = a.strip("`\"")
                if "<" in v:
                    pat = re.escape(v)
                    pat = re.sub(r"<([a-z]+)\\ ref>", lambda k: "dla\\.[a-z0-9][a-z0-9-]{0,61}/" + k.group(1) + "/[0-9]{10}", pat)
                    out.append({"type": "string", "pattern": "^" + pat + "$"})
                else:
                    out.append({"const": v})
            return {"anyOf": out}
        if len(lits) == len(alts):
            return {"enum": [a.strip("`").strip('"') for a in alts]} if len(alts) > 1 else {"const": alts[0].strip("`\"")}
        parts = []
        for a in alts:
            parts.append(type_schema(a, ctx, where))
        enum_vals = [v for p in parts if set(p) == {"const"} for v in [p["const"]]]
        rest = [p for p in parts if set(p) != {"const"}]
        if enum_vals:
            rest.append({"enum": enum_vals} if len(enum_vals) > 1 else {"const": enum_vals[0]})
        return {"anyOf": rest}
    a = alts[0]
    m = re.fullmatch(r"`\"?([^`\"]*)\"?`|\"([^\"]*)\"", a)
    if m:
        return {"const": m.group(1) if m.group(1) is not None else m.group(2)}
    m = re.fullmatch(r"string \(\u2264 ([0-9,]+)\)", a)
    if m:
        return {"type": "string", "maxLength": int(m.group(1).replace(",", ""))}
    if a.startswith("[") and a.endswith("]"):
        return {"type": "array", "items": type_schema(a[1:-1], ctx, where)}
    if a.startswith("{") and a.endswith("}"):
        return {"type": "array", "items": type_schema(a[1:-1], ctx, where), "uniqueItems": True, "x-set": True}
    a = re.sub(r"\s*\((foreign allowed[^)]*)\)$", "", a)
    if a in JSON_TYPES:
        return {"type": a}
    if a == "any":
        return {}
    m = re.fullmatch(r"ElementRef(?:<([a-z|]+)>)?", a)
    if m:
        if not m.group(1):
            return {"$ref": BASE + "ElementRef"}
        return {"allOf": [{"$ref": BASE + "ElementRef"},
                          {"pattern": _kinds_pattern(m.group(1).split("|"))}]}
    if a in ctx.enums:
        return {"enum": list(ctx.enums[a])}
    m = re.fullmatch(r"(\w+ `\w+`) enumeration", a)
    if m and m.group(1) in ctx.enums:
        return {"enum": list(ctx.enums[m.group(1)])}
    m = re.fullmatch(r"as (?:in )?`([A-Za-z]+)`", a)
    if m or a == "as proposed":
        return _copied(m.group(1) if m else None, ctx, where)
    if a in ctx.defs:
        return copy.deepcopy(ctx.defs[a])
    if a in ctx.common:
        return {"$ref": BASE + a}
    ctx.loose.append(f"{where}: {a}")
    return {"type": "object"}


def _copied(source_event, ctx, where):
    """A field typed 'as proposed' or 'as in `X`' takes the type of the same field elsewhere."""
    field = where.split("<-")[0].rsplit(".", 1)[-1]
    if source_event is None:
        cur = ctx.current_event or ""
        stem = re.sub(r"(Recorded|Revised|Attached|Classified)$", "", cur)
        candidates = [t for t, f in ctx.events.items() if t.endswith("Proposed") and field in f
                      and (t == stem + "Proposed" or t.startswith(stem))]
        if len(candidates) != 1:
            candidates = [t for t, f in ctx.events.items() if t.endswith("Proposed") and field in f]
        source_event = candidates[0] if len(candidates) == 1 else None
    row = ctx.events.get(source_event, {}).get(field) if source_event else None
    if row and row[0].startswith("as ") and where.count("<-") < 3:
        ctx.current_event, saved = source_event, ctx.current_event
        try:
            return type_schema(row[0], ctx, f"{where}<-{source_event}")
        finally:
            ctx.current_event = saved
    if not row or row[0].startswith("as "):
        ctx.loose.append(f"{where}: as {source_event or 'proposed'} (no such field to copy)")
        return {"type": "object"}
    return type_schema(row[0], ctx, f"{where}<-{source_event}")


# ---------------------------------------------------------------------------
# Payload tables and named parts

ROW = re.compile(r"^\| (`[a-z_0-9]+`(?:, `[a-z_0-9]+`)*) \| (.*?) \| ([RON]?) \| (.*)\|\s*$")


def parse_table(lines):
    """Rows of a Field | Type | Req | Meaning table: [(field, type, req, meaning)]."""
    rows = []
    for ln in lines:
        m = ROW.match(ln)
        if m:
            for field in re.findall(r"`([a-z_0-9]+)`", m.group(1)):
                rows.append((field, m.group(2).strip(), m.group(3), m.group(4).strip()))
    return rows


def _table_after(text, start):
    """The table starting at the first '| Field | Type | Req | Meaning |' header at or after start."""
    m = re.compile(r"^\| Field \| Type \| Req \| Meaning \|", re.M).search(text, start)
    if not m:
        return None, start
    lines, pos = [], m.start()
    for ln in text[pos:].split("\n"):
        if not ln.startswith("|"):
            break
        lines.append(ln)
    return parse_table(lines), pos


INLINE_FIELD = re.compile(r"`([a-z_0-9]+)` \(([^()]*?(?:\([^()]*\)[^()]*?)*?), ([RON])(?=[):,])")


def parse_listed_part(text):
    """Rows from '`field` (Type, R); `other` (Type, O: note)' prose."""
    return [(f, t.strip(), r, "") for f, t, r in INLINE_FIELD.findall(text)]


def parse_inline_object(meaning):
    """Rows from an inline object form {"a": Type, "b": Type (O)} in a Meaning cell, or None.

    Several forms joined by "or" ({"participant": ElementRef} or {"pseudonym": string})
    give a list of row lists, one per alternative."""
    forms = re.findall(r"`\{(\".*?)\}`", meaning)
    if not forms:
        return None
    alts = []
    for body in forms:
        rows = []
        for part in _split_top(body, ","):
            pm = re.fullmatch(r"\"([a-z_0-9]+)\": (.*?)(?: \(([RON])\))?", part.strip())
            if not pm:
                return None
            rows.append((pm.group(1), pm.group(2), pm.group(3) or "R", ""))
        alts.append(rows)
    if len(alts) > 1 and re.search(r"\}` or `\{", meaning):
        return ("anyOf", alts)
    return alts[0]


def _rows_schema(rows, ctx, where):
    if isinstance(rows, tuple) and rows[0] == "anyOf":
        return {"anyOf": [object_schema(r, ctx, where) for r in rows[1]]}
    return object_schema(rows, ctx, where)


def object_schema(rows, ctx, where):
    props, required = {}, []
    for field, typ, req, meaning in rows:
        if typ == "(envelope)":
            continue
        w = f"{where}.{field}"
        # An inline form defines the field only when the Meaning opens with it; a Meaning
        # such as "Kind-specific detail: for an exercise, {...}" describes one case of a
        # free-form object and does not define the field.
        defines = meaning.startswith("`{")
        inline = parse_inline_object(meaning) if defines and typ in ("object", "[object]") else None
        if typ in ("object", "[object]") and not defines:
            ctx.free_form.append(f"{where}.{field}")
        if inline is not None:
            s = _rows_schema(inline, ctx, w)
            if typ.startswith("["):
                s = {"type": "array", "items": s}
        else:
            s = type_schema(typ, ctx, w)
        if req == "N":
            s = {"anyOf": [s, {"type": "null"}]}
        if req in ("R", "N"):
            required.append(field)
        props[field] = s
    out = {"type": "object", "additionalProperties": False, "properties": props}
    if required:
        out["required"] = sorted(required)
    return out


def _pending_names(ctx):
    return getattr(ctx, "pending_names", set())


# ---------------------------------------------------------------------------
# Reading the volume

def _json_blocks(text):
    for m in re.finditer(r"```json\n(.*?)```", text, re.S):
        try:
            yield m.start(), json.loads(m.group(1))
        except ValueError:
            continue


def _absolute_refs(o):
    """Resolve the relative $refs a hand-written schema uses against the v1 base."""
    if isinstance(o, dict):
        return {k: (_abs(v) if k == "$ref" else _absolute_refs(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [_absolute_refs(v) for v in o]
    return o


def _abs(ref):
    if ref.startswith("http") or ref.startswith("#"):
        return ref
    return BASE + ref.replace("../", "")


def _sections(md):
    """(event type, section text) for every ### heading naming an event type."""
    parts = re.split(r"^### \d+\.\d+\.\d+ `([A-Za-z]+)`.*$", md, flags=re.M)
    return list(zip(parts[1::2], parts[2::2]))


def read_volume(docs):
    vol5 = os.path.join(docs, "05-interfaces")
    ch2 = io.open(os.path.join(vol5, "02-common-types.md"), encoding="utf-8").read()
    common = {}
    for _, d in _json_blocks(ch2):
        if isinstance(d, dict) and d.get("$id", "").startswith(BASE):
            common[d["$id"][len(BASE):]] = d
    enums = {}
    m = re.search(r"^## 2\.14 .*?$(.*?)^\*\*EVT-TYP", ch2, re.M | re.S)
    for ln in (m.group(1) if m else "").split("\n"):
        cm = re.match(r"^\| (\w+ `\w+`) \| (.*?) \| (.*?) \|", ln)
        if cm and "`" in cm.group(2) and not cm.group(2).startswith("as in"):
            enums[cm.group(1)] = re.findall(r"`([^`]+)`", cm.group(2))
    chapters = {}
    for f in sorted(glob.glob(os.path.join(vol5, "0[3-7]-*.md"))):
        chapters[os.path.basename(f)] = io.open(f, encoding="utf-8").read()
    return common, enums, chapters


def build_all(docs):
    common, enums, chapters = read_volume(docs)
    ctx = Context(common=common, enums=enums)
    tables, written, part_texts = {}, {}, {}
    for name, md in chapters.items():
        for ev, body in _sections(md):
            rows, pos = _table_after(body, 0)
            tables[ev] = rows or []
            for _, d in _json_blocks(body):
                if isinstance(d, dict) and "$id" not in d and d.get("title") and "producer_event_key" not in d:
                    part_texts[d["title"]] = ("schema", _absolute_refs(
                        {k: v for k, v in d.items() if k not in ("$schema", "title")}))
                elif isinstance(d, dict) and d.get("$id", "").startswith(BASE + "payload/"):
                    tail = d["$id"][len(BASE + "payload/"):]
                    if "#/$defs/" in tail:
                        part_texts[tail.split("#/$defs/")[1]] = ("schema", _absolute_refs(d))
                    else:
                        written[ev] = _absolute_refs(d)
            # named parts: "**Name:**" + table, or "**Name:**" + listed fields
            for pm in re.finditer(r"^\*\*([A-Z][A-Za-z]+)\*\* has the fields of `([A-Za-z]+)`(.*)$", body, re.M):
                ex = re.search(r" except ((?:`[a-z_]+`(?:, | and )?)+)", pm.group(3))
                part_texts.setdefault(pm.group(1), ("copy", (pm.group(2), re.findall(r"`([a-z_]+)`", ex.group(1) if ex else ""))))
            for pm in re.finditer(r"^\*\*([A-Z][A-Za-z]+)(?::\*\*|\*\* \([^)]*\):)(.*)$", body, re.M):
                pname, rest = pm.group(1), pm.group(2).strip()
                if pname in part_texts:
                    continue
                if rest:
                    part_texts[pname] = ("rows", parse_listed_part(rest))
                else:
                    prow, _ = _table_after(body, pm.end())
                    if prow:
                        part_texts[pname] = ("rows", prow)
    ctx.events = {t: {r[0]: (r[1], r[2]) for r in rows} for t, rows in tables.items()}
    for pname, (kind, val) in list(part_texts.items()):
        if kind == "copy":
            src, excluded = val
            part_texts[pname] = ("rows", [r for r in tables.get(src, []) if r[0] not in excluded])
    # inline-defined parts: a bare Name typed field whose Meaning gives {"...": ...}
    for ev, rows in tables.items():
        for field, typ, req, meaning in rows:
            bare = typ.strip("[]")
            if re.fullmatch(r"[A-Z][A-Za-z]+", bare) and bare not in common and bare not in part_texts:
                inline = parse_inline_object(meaning)
                if inline is not None:
                    part_texts[bare] = ("rows", inline)
    # resolve named parts (they may refer to each other; resolve until stable)
    ctx.pending_names = set(part_texts)
    todo = dict(part_texts)
    for _ in range(5):
        for pname, (kind, val) in list(todo.items()):
            before = len(ctx.loose)
            s = val if kind == "schema" else _rows_schema(val, ctx, pname)
            if len(ctx.loose) == before:
                ctx.defs[pname] = s
                del todo[pname]
            else:
                del ctx.loose[before:]
    for pname, (kind, val) in todo.items():
        ctx.defs[pname] = val if kind == "schema" else _rows_schema(val, ctx, pname)
    schemas = {}
    for ev, rows in tables.items():
        ctx.current_event = ev
        s = written.get(ev)
        if s is None:
            s = object_schema(rows, ctx, ev)
            if not rows:
                ctx.loose.append(f"{ev}: no payload table")
        sid = BASE + f"payload/{ev}-1.0"
        out = {"$schema": DIALECT, "$id": sid, "title": ev}
        out.update({k: v for k, v in s.items() if k not in ("$schema", "$id")})
        schemas[ev] = out
    ctx.common_schemas = common
    build_all.last_common = common
    build_all.free_form = sorted(set(ctx.free_form))
    return schemas, ctx.loose


# ---------------------------------------------------------------------------
# Validation

def _registry(common, payloads=None):
    from referencing import Registry, Resource
    from referencing.jsonschema import DRAFT202012
    res = []
    for name, s in common.items():
        res.append((BASE + name, Resource.from_contents(s, default_specification=DRAFT202012)))
    for s in (payloads or {}).values():
        res.append((s["$id"], Resource.from_contents(s, default_specification=DRAFT202012)))
    return Registry().with_resources(res)


def _set_keyword(validator, value, instance, schema):
    from jsonschema.exceptions import ValidationError
    if value and isinstance(instance, list):
        keys = [json.dumps(x, sort_keys=True, separators=(",", ":")) for x in instance]
        if keys != sorted(keys):
            yield ValidationError("set not sorted (Volume 5, chapter 1, section 1.2, rule 10)")


def validator(schema, common=None):
    from jsonschema import Draft202012Validator, validators
    cls = validators.extend(Draft202012Validator, {"x-set": _set_keyword})
    if common is None:
        common = getattr(build_all, "last_common", None) or read_volume(default_docs())[0]
        build_all.last_common = common
    return cls(schema, registry=_registry(common))


def examples(docs):
    """Every envelope example in Volumes 5 to 9, with "_where" naming its file."""
    out = []
    for f in sorted(glob.glob(os.path.join(docs, "0[5-9]-*", "*.md"))):
        name = os.path.relpath(f, docs).replace("\\", "/")
        for _, d in _json_blocks(io.open(f, encoding="utf-8").read()):
            if isinstance(d, dict) and "producer_event_key" in d and "payload" in d:
                d["_where"] = name
                out.append(d)
    return out


def canonical_errors(value):
    """The canonical-form findings of validate_events.py (sorted keys, no floats, reduced rationals)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from validate_events import check_value
    errs = []
    check_value(value, "payload", errs)
    return errs


def check_examples(docs, schemas):
    """Every envelope example's payload checked against its type's schema: a list of failures."""
    common = read_volume(docs)[0]
    failures = []
    for d in examples(docs):
            name = d["_where"]
            s = schemas.get(d.get("type"))
            if s is None:
                failures.append(f"{name}: {d.get('type')}: no schema")
                continue
            v = validator(s, common)
            for e in sorted(v.iter_errors(d["payload"]), key=lambda e: list(e.absolute_path)):
                path = "/".join(str(p) for p in e.absolute_path) or "(payload)"
                failures.append(f"{name}: {d['type']}: {path}: {e.message[:160]}")
    return failures


# ---------------------------------------------------------------------------
# Files

def _dump(s):
    return json.dumps(s, indent=2, sort_keys=False, ensure_ascii=False) + "\n"


def files_for(schemas, common):
    out = {}
    for name, s in common.items():
        out[os.path.join("schemas", "v1", name + ".json")] = _dump(s)
    for ev, s in schemas.items():
        out[os.path.join("schemas", "v1", "payload", f"{ev}-1.0.json")] = _dump(s)
    return out


def main(argv):
    docs = default_docs()
    schemas, loose = build_all(docs)
    common = build_all.last_common
    for s in list(schemas.values()) + list(common.values()):
        from jsonschema import Draft202012Validator
        Draft202012Validator.check_schema(s)
    files = files_for(schemas, common)
    if "--write" in argv:
        target = os.path.join(ROOT, "schemas")
        for root, _, names in os.walk(target):
            for n in names:
                rel = os.path.relpath(os.path.join(root, n), ROOT)
                if n.endswith(".json") and rel not in files:
                    os.remove(os.path.join(root, n))
        for rel, text in files.items():
            p = os.path.join(ROOT, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            io.open(p, "w", encoding="utf-8", newline="\n").write(text)
        print(f"wrote {len(files)} schemas")
    failures = check_examples(docs, schemas)
    free = build_all.free_form
    print(f"{len(schemas)} payload schemas, {len(common)} common types, {len(loose)} loose fields, "
          f"{len(free)} free-form object fields, {len(failures)} example failures")
    if "--free-form" in argv:
        for x in free:
            print("  free-form: " + x)
    for x in loose + failures:
        print("  " + x)
    stale = []
    if "--check" in argv:
        for rel, text in files.items():
            p = os.path.join(ROOT, rel)
            if not os.path.exists(p) or io.open(p, encoding="utf-8").read() != text:
                stale.append(rel)
        if stale:
            print(f"{len(stale)} schema files out of date; run with --write")
    if loose or failures or stale:
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
