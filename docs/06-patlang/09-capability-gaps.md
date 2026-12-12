# Chapter 9: PatLang Capability Gaps

This chapter is the authoritative register of what the DLA needs and PatLang does not provide today. ADD chapter 14, section 14.2 summarises it; every other volume cites gaps by the identifiers given here. Each entry states the need, what PatLang has (with file references in the PatLang repository, [github.com/PatParslow/PatLang](https://github.com/PatParslow/PatLang), checked out at `D:\PatLang` for the runs in this volume), the impact on the DLA, the workaround the design adopts, and the change that would close the gap. Statements about PatLang are about the v2 toolchain as checked for this volume; where a statement rests on a test run in this volume, the chapter and section are given.

The register is numbered GAP-01 to GAP-28. Volume 7 used GAP-04 to GAP-10 and GAP-13 to GAP-15 as working numbers for federation gaps; this register adopts those numbers for the same gaps, so Volume 7's citations remain valid. Section 9.4 lists what is not a gap, including capabilities older documentation describes as missing. GAP-01, GAP-02, GAP-08 and GAP-25 are closed; their entries are kept, with their numbers, so that citations elsewhere stay valid, and each says what closed it and how the DLA uses the new capability.

## 9.1 Summary

| Gap | Title | Severity for the DLA | Phase first affected | Upstream issue |
|---|---|---|---|---|
| GAP-01 | No listener reachable from another machine | closed | | — |
| GAP-02 | No TLS server | closed | | — |
| GAP-03 | No networked queue driver | medium | multi-machine deployment | — |
| GAP-04 | No HTTP server-side request handling | medium | P4, P7 | — |
| GAP-05 | JSON library: no canonical writer; parser not total | high (workaround in place) | P0 | — |
| GAP-06 | Trust package record kinds and transition-making | medium | P7 | — |
| GAP-07 | No protected key store | medium | P5 (reviewer keys), P7 | — |
| GAP-08 | No public authenticated-encryption interface | closed | | [PatLang#291](https://github.com/PatParslow/PatLang/issues/291) |
| GAP-09 | No differential privacy primitives | low in version 1 | P6, P7 | — |
| GAP-10 | No coordinator for multi-party computation rounds | low in version 1 | P7 | — |
| GAP-11 | One writer per queue topic | low (designed around) | P0 | — |
| GAP-12 | Queue consume interface: fixed order, no message id | medium (workaround in place) | P0 | — |
| GAP-13 | No homomorphic encryption | none in version 1 | later | — |
| GAP-14 | No vetted deterministic random bit generator | low | P7 | — |
| GAP-15 | No deterministic graph clustering library | medium | P6 | — |
| GAP-16 | No sandbox | medium | P3 (simulation, benchmarking Methods) | — |
| GAP-17 | Ollama client: no embeddings, no options, no token counts | medium | P4 | — |
| GAP-18 | `ollama.patlang` and `http_client.patlang` cannot be used together | low (workaround in place) | P4 | — |
| GAP-19 | RDBMS library unsuited to an event store | none (not used) | | — |
| GAP-20 | Rule stores in memory only | medium | P1 | — |
| GAP-21 | A failed contract halts the program | low (designed around) | P0 | — |
| GAP-22 | Logic syntax in the TUTORIAL differs from the interpreter | low | P0 | — |
| GAP-23 | No cycle-safe recursion in rule stores | medium (workaround in place) | P2 | — |
| GAP-24 | Actions and goals belong to the world; no store-scoped numeric planning | low (workaround in place) | P3 | — |
| GAP-25 | No call to flush a file to stable storage | closed | | [PatLang#290](https://github.com/PatParslow/PatLang/issues/290) |
| GAP-26 | Hashing, serialisation and queue primitives too slow for the sequencer's throughput target | medium | P1 (DLA-PER-016) | — |
| GAP-27 | Authenticated encryption slow beside hashing | medium | P5 (crypto-shredding), P7 | — |
| GAP-28 | TLS server handshakes cost about 3 seconds each | low (designed around) | P4, P7 (only if a service terminates TLS) | — |
| GAP-29 | No property-based testing library | low (worked around) | P0 | — |

The upstream column links the issue on PatLang's public tracker ([github.com/PatParslow/PatLang](https://github.com/PatParslow/PatLang/issues)) where one exists; "—" means none has been filed. When an upstream issue is filed or closed, this table is updated with it. Severity reflects the gap's effect after the workaround: "high" means the workaround leaves a real limitation or risk; "low" means the design has absorbed it; "closed" means PatLang now provides the capability.

## 9.2 The register

### GAP-01. No listener reachable from another machine

**Need.** Learners and reviewers on other machines reach the interaction-service and the reviewer console; peer DLAs deliver federation messages to the federation-gateway's inbox (ADD chapter 12, sections 12.5.2 and 12.5.4; Volume 7, chapter 4).

**Status.** Closed. A program that declares `tcp_allow_incoming()` can make a listener on every address with `tcp_listen_incoming(port)` or `tcp_try_listen_incoming(port)`; either stops a program that has not made the declaration. `tcp_listen` and `tcp_try_listen` still bind 127.0.0.1 whatever is declared. `tcp_disallow_incoming()` withdraws the declaration: no further incoming listeners can be made, and one already listening closes a connection from another machine as it accepts it, while still taking connections from 127.x.x.x (`docs/spec/values-and-memory.md`, section 1.8, the TCP paragraph; the PatLang scenario "a listener takes connections from other machines only when made with tcp_listen_incoming after tcp_allow_incoming()"). A probe for this volume declared the permission, made an incoming listener on a free port, withdrew the permission and ran to completion on `v2_interp.exe`.

**How the DLA uses it.** The decision to be reachable is explicit in the source, as this entry's proposed change asked. Two rules apply:

- Only the federation-gateway and the interaction-service may call `tcp_allow_incoming()`, and each does so only when its deployment configuration names an external port. Code review and a build check reject the call in any other service; every other service listens on 127.0.0.1 only (ADR-019).
- A listener reachable from other machines carries no plaintext personal data. PatLang's TLS server (GAP-02) is not used for it (ADR-019; GAP-28), so learner and reviewer traffic still arrives through the TLS-terminating transport bridge (ADD chapter 12, section 12.1), which forwards to loopback ports. The federation-gateway may take peer connections directly once it seals federation payloads end to end (Volume 7, chapter 4, section 4.8.5), which the `aead` package now makes possible (GAP-08); until the gateway does, peer traffic also arrives through the bridge.

Incident response uses the withdrawal. When an operator takes the DLA off the network during an incident, the federation-gateway and the interaction-service call `tcp_disallow_incoming()`. Connections from other machines are then refused at once, while the bridge's loopback connections and each service's signals port keep working, so the reviewer console stays available.

**Former workaround.** Before the capability existed, the bridge was needed for every inbound connection, whether or not it carried TLS.

### GAP-02. No TLS server

**Need.** Inbound connections from other machines must be encrypted and authenticated.

**Status.** Closed. The `tls` package (0.2.6, `packages/tls/README.md`; PatLang#293) has a TLS 1.3 server, `server13.patlang`, beside its client:

- `tls_server_credentials(chain_pem, key_pem)` reads an unencrypted P-256 or RSA key and its certificates, leaf first, and refuses a key that does not match the leaf;
- `tls13_server_new(io, creds)` and `tls13_server_handshake(s)` make the handshake over a connection from `tcp_accept`, after which `tls13_recv`, `tls13_send` and `tls13_close` are the client's.

It offers ChaCha20-Poly1305 and AES-128-GCM, x25519 and P-256, and signs with ECDSA P-256 or RSA-PSS; it reads SNI and ALPN. It has no session tickets, no resumption, no 0-RTT and no client certificates. A probe for this volume served 2, 4, 8 and 16 consecutive connections on loopback from Python's `ssl` module, which trusted the test root, with a P-256 leaf and its intermediate: every handshake completed, and each side read the other's message.

**How the DLA uses it.** Not in version 1. TLS from browsers and peers stays terminated at the transport bridge (ADD chapter 12, section 12.1), as ADR-019 decides, because each handshake costs the server about 3 seconds and there is no resumption (GAP-28), and because PatLang has no HTTP server side (GAP-04). Whether the interaction-service and the federation-gateway should terminate TLS themselves is open question OQ-15 (ADD chapter 14).

**Former workaround.** The bridge was the only way to encrypt an inbound connection. It now terminates TLS by decision rather than by necessity.

### GAP-03. No networked queue driver

**Need.** Moving DLA services to different hosts while keeping one fabric (ADD chapter 12, section 12.5.3).

**What PatLang has.** `self_hosting/lib/queue.patlang` has a file driver (`fs`, a directory per topic under `PATLANG_QUEUE_DIR`) and an in-memory driver (`vfs`); nothing else.

**Impact.** All services sharing the fabric must share a file system, so the DLA's services run on one host. Ollama, the isolated runner and the bridge can be elsewhere.

**Workaround.** Single-host deployment of services (ADR-016).

**Proposed change.** A queue driver over TCP and TLS (GAP-01 and GAP-02 are closed) or a topic relay that mirrors topics between hosts while preserving per-topic single-writer discipline and inbox order.

### GAP-04. No HTTP server-side request handling

**Need.** The interaction-service's HTTP interface and the federation inbox behind the bridge parse HTTP requests (Volume 7, chapter 4, sections 4.8.1 and 4.8.2).

**What PatLang has.** A full HTTP/1.1 *client*, `self_hosting/lib/http_client.patlang`: `http_request(method, url, headers, body, options)` with POST bodies, headers, redirects, chunked responses, size and time limits, and HTTPS through the `tls` package. There is no request parser or response writer for a server, and `self_hosting/lib/event_loop.patlang` only accepts connections and hands them to a callback.

**Impact.** Each service that serves HTTP must parse requests itself. Volume 7's statement that the TLS package exposes only `tls_https_get` and that an HTTPS POST is missing describes the `tls` package alone; `http_client.patlang` provides the POST, so the client half of this gap is closed.

**Workaround.** A small request parser in the DLA's shared library, working on `bytes` (request line, headers, `Content-Length` body), behind the bridge, which enforces size limits and authentication before forwarding.

**Proposed change.** A server-side companion to `http_client.patlang`: request parsing with limits, response writing, keep-alive off by default.

### GAP-05. JSON library: no canonical writer; parser not total

**Need.** Canonical JSON for the log, signatures and federation (Volume 5, EVT-ENV-04; Volume 7, chapter 4, section 4.2.2), and a parser that cannot hang on malformed input (sequencer check 1; model output validation).

**What PatLang has.** `self_hosting/lib/json.patlang`: `json_stringify` writes keys in the given order; `json_escape` escapes only `"`, `\`, line feed and carriage return; `json_parse` drops `\b` and `\f`, does not combine surrogate pairs, accepts duplicate keys, reads decimals as floats, and does not terminate on some truncated input (documented in `self_hosting/lib/ollama.patlang`, above `ollama_chat_once`).

**Impact.** Without a canonical writer, hashes and signatures would differ between implementations; with a non-total parser, one malformed outbox message or model reply could hang the sequencer or the broker.

**Workaround.** The DLA's `cj.patlang` (chapter 3, section 3.3): a canonical writer and a total, integer-only parser over `bytes`, which reproduces Volume 5's published hash and signing input byte for byte (chapter 3, section 3.4).

**Proposed change.** A canonical mode in `json.patlang` (sorted keys, full escapes, integers only) and a total parser returning an error value with an offset, both scanning bytes.

### GAP-06. Trust package record kinds and transition-making

**Need.** DLA identity records and group membership changes for federation (Volume 7, chapter 2, sections 2.3.1, 2.3.2 and 2.8.4).

**What PatLang has.** The `trust` package's records (view, genesis, transition, release, withdrawal) are designed for package publishers: the `package` field accepts only lower-case letters, digits and underscores, and `pkg` can check membership transitions but not make them ("a group keeps its founding members", `packages/README.md`, "What is not built yet").

**Impact.** A DLA identifier must be written in package-name form (`dla_pat_01`), and a federation group cannot change its members.

**Workaround.** The name mapping fixed by Volume 7; transition records made by the federation-gateway's own code, checked by the package's verifier.

**Proposed change.** A record kind for non-package identities, and a transition-making function in the package.

### GAP-07. No protected key store

**Need.** Reviewer keys, the DLA's instance and federation keys, and the generator seed must be protected at rest (Volume 7, chapter 2, section 2.2.3; ADD chapter 12, section 12.2).

**What PatLang has.** Key files hold the secret seed "in plain hex, with no passphrase: anyone who reads it can sign releases as you" (`packages/README.md`, "Look after your key"). There is no passphrase-based key derivation for files and no interface to an operating-system key store.

**Impact.** Key protection rests on file permissions and on keeping recovery keys offline.

**Workaround.** `data/keys/` readable only by the event-service and the federation-gateway; recovery keys never on the host; encrypted backups (ADD chapter 12, section 12.7).

**Proposed change.** Passphrase-protected key files (a memory-hard key derivation and the AEAD of GAP-08), and an optional binding to the Windows key store.

### GAP-08. No public authenticated-encryption interface

**Need.** Per-person encryption of personal payloads so that erasure can destroy a key instead of rewriting segments (crypto-shredding; ADD chapter 11, section 11.4.4; ADR-022); encryption of federation payloads end to end and of secret-sharing channels (Volume 7, chapter 3, section 3.8.2; chapter 4, section 4.8.4); encrypted backups.

**Status.** Closed. The `aead` package (0.1.0, `packages/aead/README.md`; PatLang#291) holds the authenticated encryption that was inside the `tls` package, which now depends on it:

- `chacha20_poly1305_seal(key, nonce, aad, plaintext)` takes a 32-byte key and a 12-byte nonce and gives the ciphertext followed by a 16-byte tag;
- `chacha20_poly1305_open(key, nonce, aad, sealed)` gives the plaintext, or `false` when the tag does not match;
- `chacha20_poly1305_check` gives the tag's verdict alone, and `aes128_gcm_seal`, `aes128_gcm_open` and `aes128_gcm_check` do the same with AES-128-GCM.

Keys, nonces, associated data and texts are lists of bytes; results are modints modulo 256, turned into ints with `mod_reveal` for writing. Sealing and opening pass the constant-time check, with the tag's verdict the one declared reveal, and are checked against RFC 8439's and the GCM specification's known answers. The package has no key derivation: HKDF stays in the `tls` package (`tls_hkdf_extract` and `tls_hkdf_expand` in `kdf.patlang`), and X25519 is `x25519(k, u)` in the `curve25519` package. A probe for this volume sealed a 16-byte field under a key from `random_bytes(32)` and opened it, and opening returned `false` when a ciphertext byte, the associated data or the key was changed.

**How the DLA uses it.**

- **Crypto-shredding** by the cut-over of ADR-022: each personal field sealed with ChaCha20-Poly1305 under its subject's key, the nonce from `random_bytes(12)`, and the event's canonical envelope without its payload as associated data (Volume 5, chapter 2, section 2.15).
- **Federation sealing**: X25519 and HKDF-SHA-256 for the directional keys, ChaCha20-Poly1305 for each body (Volume 7, chapter 4, section 4.8.4), which the direct inbox of ADR-019 requires.
- **Encrypted backups** and passphrase-protected key files (GAP-07), with a key derivation still to be chosen for passphrases.

ChaCha20-Poly1305 is the DLA's one cipher; AES-128-GCM is not used. The package is far slower than hashing, which limits how much the DLA seals (GAP-27). Adoption is a P5 task (ADD chapter 13).

**Former workaround.** Erasure by segment rewrite with chain-repair records, which stays the mechanism for events before the cut-over; federation payloads protected by the transport only.

### GAP-09. No differential privacy primitives

**Need.** Private release of aggregate counts from communities to federated peers (Volume 7, chapter 3, section 3.8.1).

**What PatLang has.** Exact rationals and bigints, which make an exact implementation of the two-sided geometric mechanism with rational `α` possible, and `random_bytes`; no library.

**Impact.** Version 1 shares only consented counts.

**Workaround.** Consent-based sharing; any noise draws are recorded in the event that releases them, so replay does not redraw (Volume 5, EVT-SUB-20).

**Proposed change.** A library: geometric and discrete Laplace sampling from uniform random bytes by exact rejection, and a privacy budget ledger.

### GAP-10. No coordinator for multi-party computation rounds

**Need.** Joint computation of sums among several DLAs (Volume 7, chapter 3, section 3.8.2).

**What PatLang has.** Arithmetic modulo n (spec section 1.14) for additive secret sharing; no round coordination (fixing the participant list, the round identifier and the time-outs).

**Impact.** Secure aggregation is limited to the protocol Volume 7 specifies, coordinated by the requesting DLA's federation-gateway.

**Workaround.** The coordinator is part of the federation-gateway, with rounds as federation sessions.

**Proposed change.** None required in PatLang; a reusable coordinator could become a package once a second user exists.

### GAP-11. One writer per queue topic

**Need.** A durable fabric where several producers' events reach one consumer.

**What PatLang has.** The queue library's message counter is "a single read-then-write value"; two concurrent writers to one topic can allocate the same identifier. The library's own mitigation is "give each writer its own topic" (`queue.patlang`, header and the section on multi-topic reads). PatLang has no lock (`CLAUDE.md`, section 2.6).

**Impact.** Every service writes only its own outbox; only the event-service writes inboxes, held and rejection topics; a second instance of a service writes its own outbox topic (Volume 5, EVT-SUB-01 and section 8.1.1).

**Workaround.** The topic design above, which is the design anyway (ADR-005).

**Proposed change.** None needed for the DLA. An atomic create-if-absent file operation would let the library allocate identifiers safely with several writers.

### GAP-12. Queue consume interface: fixed order, no message id

**Need.** Fair service across outboxes, and cheap acknowledgement of the consumed message.

**What PatLang has.** `queue_consume_multi(topics)` returns `[topic, payload]` from the first topic in list order with anything pending; `queue_consume(topic)` returns the payload only, so acknowledging requires the message identifier from elsewhere; both return `""` for "nothing pending", which an empty payload would imitate (`queue.patlang`, `queue_consume`, `queue_consume_multi`). Chapter 1, section 1.9 shows a fixed list returning the same first message repeatedly.

**Impact.** A fixed topic list lets a busy producer starve the others (ADD chapter 6, section 6.4, step 1). Looking up the identifier with `queue_pending(topic)[0]`, which lists every pending message, made the sequencer quadratic in its backlog: 39 ms per event at 500 messages, 178 ms at 4,000 (chapter 3, section 3.9).

**Workaround.** The sequencer rotates its topic list by one after each consume (EVT-SUB-02). Consumers find the identifier with the library's `q_first_pending(topic)`, which reads from the topic's head; with it the sequencer ran at a constant 16 ms per event from 500 to 4,000 (chapter 3, section 3.9). No DLA message is empty.

**Proposed change.** `queue_consume` and `queue_consume_multi` returning the message identifier with the payload, a distinct "none" value, and an optional rotating or round-robin form of the multi-topic consume.

### GAP-13. No homomorphic encryption

**Need.** None in version 1; a possible future alternative to secret sharing for aggregates (Volume 7, chapter 3, section 3.8.3).

**What PatLang has.** No library.

**Impact.** None now.

**Workaround.** Not needed; the aggregation interface is defined by inputs and outputs, so an implementation could be substituted later.

**Proposed change.** Not proposed.

### GAP-14. No vetted deterministic random bit generator

**Need.** Unpredictable values derived from a seed with a reseeding discipline (nonces, masks, noise; Volume 7, chapter 2, section 2.2.2), and generator state that survives restarts without reuse.

**What PatLang has.** `random_bytes(n)` gives bytes from the operating system's random source (`BCryptGenRandom` on Windows; `self_hosting/v2/runtime/os_windows.patlang`; spec section 1.8), verified in chapter 1, section 1.11 and used by the signals package for its tokens. `hmac_sha256` is in the `sha256` package. There is no library generator construction with reseeding and persisted state.

**Impact.** Small: the operating system's source can supply every secret directly. A seeded generator is wanted where Volume 7's protocols prefer derived values (for example a counter-mode HMAC generator whose state is journalled).

**Workaround.** `random_bytes` for keys and nonces; where a derived stream is wanted, Volume 7's HMAC-SHA-256 counter generator, seeded from `random_bytes` at installation, with its counter persisted before use. Every random value that affects model state is recorded in the event it influences, so replay never draws again.

**Proposed change.** A library generator (for example HMAC-DRBG) with reseeding from `random_bytes` and a documented persistence pattern.

### GAP-15. No deterministic graph clustering library

**Need.** Community detection by weighted modularity clustering, deterministic for replay and incremental for weekly windows (Ontology chapter 6, section 6.6.2; Volume 7, chapter 5, section 5.3.9; OQ-04).

**What PatLang has.** No graph library.

**Impact.** The community-service carries its own clustering code.

**Workaround.** A deterministic Louvain-style implementation in the community-service, with a fixed node order and exact rational modularity, benchmarked at four sizes.

**Proposed change.** A graph package with deterministic modularity clustering.

### GAP-16. No sandbox

**Need.** Running untrusted code (a learner's program for the `simulation` or `benchmarking` Methods, an exercise checker) without risk to the DLA (ADD chapter 11, section 11.5.4).

**What PatLang has.** Worlds isolate state, not authority: "code in it can do whatever the program running it can (files, processes, sockets, time), and a step budget bounds only interpreted loops and calls" (spec section 1.15; `docs/guides/closures-threads-fibers-worlds.md`, section 4). The PatLang README states "No sandbox".

**Impact.** No untrusted code runs inside any DLA service.

**Workaround.** An isolated runner under a separate operating-system account with no access to `data/` (ADD chapter 11, section 11.5.4); worlds are used only to contain defects in trusted code (chapter 7, section 7.2.4).

**Proposed change.** A capability-restricted world (no files outside a given directory, no processes, no sockets), enforced by the runtime.

### GAP-17. Ollama client: no embeddings, no options, no token counts

**Need.** Low-temperature, repeatable extraction (ADD chapter 10, section 10.4.1); JSON-constrained output; token counts in `ModelCallCompleted` (Volume 5, chapter 7, section 7.2.2); embeddings if retrieval ever uses them (ADD chapter 10, section 10.7).

**What PatLang has.** `ollama_chat_once(ctx, model, system_prompt, user_content)` with fixed settings (`stream: false`, `think: false`), returning reply text only; `http_post(ctx, path, body)` for other endpoints (`self_hosting/lib/ollama.patlang`). No embeddings function.

**Impact.** Through `ollama_chat_once` the broker cannot set temperature, seed or output format, and cannot record token counts.

**Workaround.** The broker calls `/api/chat` through `http_client.patlang` with a body carrying `options` and `format`, and reads token counts from the full response (chapter 8, section 8.1). Embeddings are reachable with `http_post(ctx, "/api/embed", ...)` (a trial returned 768 floats; chapter 8, section 8.8) but are not used, and could only ever be a derived index outside the log.

**Proposed change.** `ollama_chat(ctx, model, messages, options)` returning the parsed response with counts, and `ollama_embed(ctx, model, inputs)`.

### GAP-18. `ollama.patlang` and `http_client.patlang` cannot be used together

**Need.** The broker calls Ollama and Claude from one program.

**What PatLang has.** Both libraries define `http_get` and `http_post`; including both stops the program before it runs with `error: declared twice: [http_get, http_post]` (checked for this volume).

**Impact.** A program must choose one library.

**Workaround.** The broker uses `http_client.patlang` for both endpoints (chapter 8, section 8.1).

**Proposed change.** Prefix the Ollama library's helpers (`ollama_http_get`, `ollama_http_post`), or build it on `http_client.patlang`.

### GAP-19. RDBMS library unsuited to an event store

**Need.** None directly; the log, indexes and snapshots are files by design. The gap is recorded because the question "why not a database?" recurs.

**What PatLang has.** `self_hosting/lib/rdbms.patlang`: CSV-backed tables over the virtual filesystem, one open transaction at a time, column types `int` and `string` only, no quoting (values cannot contain commas or newlines), commit flushing to a fixed directory (`portfolio/build/rdbms_data`), whole-table reads.

**Impact.** Not usable for events (which contain commas, newlines and nested structure), for rationals, or at the reference scale.

**Workaround.** Segments, sidecars, indexes and snapshots on the file system (chapter 3).

**Proposed change.** Not proposed for the DLA's sake.

### GAP-20. Rule stores in memory only

**Need.** Fast start-up and snapshots of every projection, including rule stores (ADD chapter 6, section 6.8.2).

**What PatLang has.** Named stores live in memory until `store_delete`; there is no call to serialise a store or load one (spec section 1.13).

**Impact.** A store is rebuilt by replay from the last snapshot, and a snapshot must list a store's facts by querying each predicate the service maintains.

**Workaround.** Each service serialises the facts it put into its stores (it knows its predicates) as canonical JSON in its snapshot part, and adds rules from code at start-up (chapter 3, section 3.10; chapter 5, section 5.9.1).

**Proposed change.** `store_facts(store)` returning every ground fact, and `store_load(store, facts)`, which together would make snapshot code generic.

### GAP-21. A failed contract halts the program

**Need.** Recording expected-but-checked outcomes (self-predictions, contract checks of prompt outputs and plan steps) without stopping.

**What PatLang has.** A failed `require`, `ensure` or `assert` stops the program with exit code 3; there is no exception handling (`TUTORIAL.md`, section 4, "Design by contract"; spec section 2.4). A stop inside `world_call` ends only that call, which returns `["stopped", code]` (spec section 1.15).

**Impact.** Contracts cannot express outcomes that may legitimately fail.

**Workaround.** Self-predictions and similar checks compute their result as data and record it (`SelfPredictionChecked`, `ContractChecked`); contracts guard only invariants of correct code; pluggable check code runs in a world so that a defect in it is recorded rather than fatal (chapter 7).

**Proposed change.** None required. A `check` form that records `contract_failed` facts instead of stopping would make the pattern idiomatic.

### GAP-22. Logic syntax in the TUTORIAL differs from the interpreter

**Need.** Rule and query code that runs as documented.

**What PatLang has.** In every call (`solve`, `solve_in`, `rule_add`, `rule_add_to`, `action_add`, `plan`) every string is a constant; variables are made with `logic_var(name)` (spec section 1.13). The TUTORIAL's logic examples pass capitalised strings as variables and so find nothing. `rule head(args) in NAME :- body.` parses; the form with `in NAME` after the body does not. `plan` returns steps `[name, values, names]`, not labels (chapter 1, section 1.3 runs all of these).

**Impact.** Code written from the TUTORIAL fails silently (empty answers), which in a rule-based service looks like "no contradiction", "no gap" or "no permission".

**Workaround.** Use `logic_var` everywhere; add rules with `rule_add_to`; read plan steps with `step_name`, `step_values`, `step_label`. Every rule in this volume follows these patterns and was run.

**Proposed change.** Update `TUTORIAL.md` to the current semantics.

### GAP-23. No cycle-safe recursion in rule stores

**Need.** Reachability over graphs that may contain cycles (recommender graphs, concept graphs).

**What PatLang has.** Depth-first backward chaining without tabling; a search deeper than 2,000 rules stops the program, exit code 89 (spec section 1.13; chapter 4, section 4.5.2 shows a recommender graph with a cycle stopping it).

**Impact.** A recursive rule over cyclic data can stop a service on a query whose answer is "no".

**Workaround.** Graph walks are written in PatLang code with a visited list and a hop limit, using the store only for one-step lookups (chapter 5, section 5.5); recursive rules are admitted only over relations validated as acyclic (chapter 5, section 5.6).

**Proposed change.** Tabled evaluation for predicates declared tabled, or a built-in bounded reachability goal.

### GAP-24. Actions and goals belong to the world; no store-scoped numeric planning

**Need.** Independent planning problems in one long-running service (several investigations).

**What PatLang has.** `action_add` adds to the world's single action table; `action_clear` removes all actions; `plan_in(stores, goals)` takes stores but `plan_numeric` plans from the default and contracts stores only (spec section 1.13).

**Impact.** Two planning problems in one world would see each other's actions and facts.

**Workaround.** One world per planning problem (chapter 6, section 6.3.3), freed afterwards.

**Proposed change.** `plan_numeric_in(stores, goals, numeric_goals)` and action sets that can be named and scoped.

### GAP-25. No call to flush a file to stable storage

**Need.** A committed log record must be on stable storage before `head` is advanced and the outbox message acknowledged (ADD chapter 6, section 6.4, step 5); journals and counters must be durable before the effect they guard (Volume 5, EVT-ENV-16, EVT-SUB-17).

**Status.** Closed. `file_sync(path)` asks the operating system to put a file's contents, or a directory's entries, on the disk, and returns whether it did (`FlushFileBuffers` on Windows, `fsync` on Linux). It returns `false` for a path that does not exist. Under the WebAssembly host with `--real-files` it syncs files but returns `false` for directories; in a browser it returns `false` (`docs/spec/values-and-memory.md`, section 1.13). A probe for this volume returned `true` for a written file and its directory and `false` for a missing path.

**How the DLA uses it.** Every writer that guards an effect calls `file_sync` before the effect (ADR-020):

- The sequencer syncs the current segment after the append in ADD chapter 6, section 6.4, step 5, and before step 6 advances `head`. It syncs the segment directory when it opens a new segment, and syncs the `head` and index files before acknowledging the outbox message.
- Producers sync their counter files and journals before the event they guard is published (Volume 5, EVT-ENV-16, EVT-SUB-17).
- Snapshot and backup writers sync each file and then its directory before recording the snapshot or backup as complete.

A writer that gets `false` from `file_sync` halts and alerts, like a poison event, rather than acknowledging. The DLA's deployment profiles are native Windows and Linux builds, which give full durability. A WebAssembly deployment would lack directory sync and is not a supported profile for the event-service.

**Cost.** Measured on `v2_interp.exe` on the reference workstation's SSD, appending a 130-byte record:

| Records | Sync after each | Sync per 100 | No sync |
|---|---|---|---|
| 250 | 309 ms | 51 ms | 45 ms |
| 500 | 589 ms | 81 ms | 67 ms |
| 1,000 | 1,338 ms | 244 ms | 239 ms |
| 2,000 | 2,267 ms | 290 ms | 272 ms |

The cost is linear: about 1.1 ms for each sync. A commit makes three syncs (the segment, `head` and the producer-key index), so a commit of one event costs about 3.3 ms more, about 20% of the interpreted sequencer's 16 ms per event (ADD chapter 6, section 6.4.1). Measured on the whole sequencer, the difference was smaller than the variation between runs (chapter 3, section 3.9). The event-service syncs once per commit batch (up to 100 events or 20 ms, ADD chapter 6, section 6.4.1) and acknowledges none of the batch's outbox messages until every sync has returned `true`, so under load the cost is shared across the batch. Compiled deployments, where a sync is a larger share of the time per event, depend on batching.

**Former workaround.** Before the capability existed, durability after acknowledgement rested on the operating system's write-back. The restart procedure's tolerance of a segment shorter than `head`, and the producers' new epoch when a counter file is older than their last journal entry, are kept as defences against storage that does not honour a flush.

### GAP-26. Hashing, serialisation and queue primitives too slow for the sequencer's throughput target

**Need.** DLA-PER-016 asks the compiled sequencer to sustain 1,000 events a second on SSD storage.

**What PatLang has.** SHA-256 in the `sha256` package and canonical JSON in the DLA's own `cj.patlang`, both written in PatLang, and the file-based queue library. Compiled, per 600-byte event (Volume 6, chapter 3, section 3.9):
- SHA-256: about 0.4 to 0.6 ms, about 1 MB/s;
- queue consume and acknowledgement: about 0.6 ms;
- serialising the record to bytes: about 0.2 to 0.4 ms, done twice (to validate and to commit);
- parsing: about 0.2 ms.

**Impact.** With commit batching the compiled sequencer reaches about 280 events a second, a quarter of the target. That covers the reference average and the lower end of the bursts, with little headroom.

**Workaround.** Commit batching (section 3.5.4), which removes the sync and write costs entirely, and keeping the target as a SHOULD.

**Proposed change.** In PatLang:
- a native or runtime-level SHA-256 over `bytes`;
- a cheaper queue consume and acknowledge path that returns the message identifier (with GAP-12).

In the DLA: one serialisation per event, splicing the sequencer's four fields into the validated canonical text.

### GAP-27. Authenticated encryption slow beside hashing

**Need.** Personal payload fields are sealed by their producers and opened by every service that reads them, live and on replay (ADR-022). Replay of two weeks must finish within 30 minutes (DLA-PER-005), and a cold start, a snapshot plus one day, within 5 minutes (DLA-PER-006). Federation bodies of up to 256 KiB are sealed and opened end to end (Volume 7, chapter 4, section 4.8.4).

**What PatLang has.** The `aead` package (GAP-08), written in PatLang on modints so that it passes the constant-time check. Its README gives about 26 KB a second compiled for ChaCha20-Poly1305. Measured on the reference workstation, sealing and opening one field under a fresh nonce, against SHA-256 of the same bytes (`examples/vol06/seal_bench.patlang`, compiled, 100 fields a size, two runs):

| Field | Seal | Open | SHA-256 |
|---|---|---|---|
| 64 bytes | 8.7 to 11.5 ms | 8.9 to 9.7 ms | 0.2 ms |
| 128 bytes | 15.8 to 16.4 ms | 15.5 to 20.3 ms | 0.2 ms |
| 256 bytes | 23.9 to 27.0 ms | 25.0 to 28.3 ms | 0.3 to 0.4 ms |
| 512 bytes | 34.7 to 47.2 ms | 41.4 to 53.7 ms | 0.4 to 0.6 ms |

The cost is linear in the field's length: about 5 ms a call and 60 to 80 µs a byte, 40 to 80 times SHA-256's. The interpreter is barely slower (18 to 48 ms a field over the same sizes), because the time is in modint arithmetic either way.

**Impact.**

- **Producers.** Sealing adds 10 to 50 ms to each event with a personal field. It is invisible beside a model's reply (DLA-PER-003), and does not touch the sequencer, which hashes the ciphertext as it would the plaintext.
- **Replay.** Opening one 150-byte field in every event of two weeks at reference scale (about 58,000 events) takes about 16 minutes per service that reads personal fields: half of DLA-PER-005's budget if every event were personal. Most events carry no personal field (ADD chapter 4, section 4.3), so the expected cost is a fraction of this, but the margin now depends on that fraction. A cold start's day of events (about 4,100) needs at most about 70 seconds of opening.
- **Federation.** A body at the 256 KiB limit takes 15 to 20 seconds to seal or open; a typical Claim body of 1 to 2 KB about 0.1 seconds.

**Workaround.**

- Projections and snapshots hold opened values, so only events after the latest snapshot are opened on a restart.
- A field whose key was destroyed is applied as an erasure marker without being opened.
- Replay benchmarks for DLA-PER-005 and DLA-PER-006 are run with the deployment's measured share of personal events before the cut-over is recorded (ADR-022).
- Sealing all of one subject's personal fields in an event as one object, instead of each field separately, would save the fixed 5 ms per extra field. It changes the `Sealed` format (Volume 5, chapter 2, section 2.15) and is left as an option for adoption.

**Proposed change.** In PatLang, a runtime-level ChaCha20-Poly1305 that keeps the constant-time property, as GAP-26 proposes for SHA-256.

### GAP-28. TLS server handshakes cost about 3 seconds each

**Need.** Learners and reviewers on other machines, and peer DLAs, reach the interaction-service and the federation-gateway over TLS. A listener on a public address must withstand floods of connections.

**What PatLang has.** The TLS 1.3 server of GAP-02. Its README gives about 2 seconds for a handshake between its own client and server, compiled, "mostly its signature". Measured for this volume, compiled, serving Python's `ssl` client one connection after another on loopback with a P-256 key (`examples/vol06/tls_serve_bench.patlang` with `tls_client.py`):

| Connections | Server's handshake, each | Client's whole connection, each |
|---|---|---|
| 2 | 2.8 s | 2.8 s |
| 4 | 2.8 s | 2.8 s |
| 8 | 3.2 s | 3.3 s |
| 16 | 3.1 s | 3.2 s |

The cost is per connection and does not grow with the number served. After the handshake, a short exchange takes 17 to 36 ms.

**Impact.**

- **Interactive use.** Each new connection waits about 3 seconds before its first byte. A browser opens several connections for a page and, with no resumption, pays again on every connection opened after an idle timeout.
- **Capacity.** A single-threaded service makes about one handshake every 3 seconds.
- **Denial of service.** Opening a connection costs a client almost nothing and costs the server about 3 seconds of computation. A public listener that terminated TLS in PatLang would need per-source rate limits before the handshake begins.
- **Federation.** Messages are few enough that a handshake per connection would be acceptable, but the denial-of-service exposure is the same.

**Workaround.** The transport bridge terminates TLS with a native implementation, session resumption and its own rate limits (ADR-019). The direct federation inbox carries sealed bodies over plain HTTP (Volume 7, chapter 4, section 4.8.5) and needs no handshake.

**Proposed change.** In PatLang:
- session resumption (tickets or pre-shared keys) in the server;
- faster P-256 signing, with the runtime-level arithmetic proposed for GAP-26 and GAP-27.

### GAP-29. No property-based testing library

**Need.** Some facts about the DLA's modules hold for every input, not only for the worked examples: every opinion built from stored weights has b + d + u = 1 and u > 0, decay never moves an opinion away from uncertainty, canonical serialisation round-trips, an event at or below a service's watermark changes nothing (Volume 10, chapter 2, section 2.2). Checking them needs many generated inputs and, when one fails, a small failing case to read.

**What PatLang has.** Seeded generation, written per use: `self_hosting/lib/engine_fuzz.patlang` builds test programs from a seed with a linear congruential generator and checks that the interpreter and the compiler agree on them. `self_hosting/lib/stochastic_bdd.patlang` checks an observed frequency against a declared probability over many trials. Neither offers reusable generators for values (integers, rationals, lists, records) or shrinking of a failing input to a smaller one, as QuickCheck does.

**Impact.** Property tests can be written, but each writes its own generator, and a failure is reported as a seed and a possibly large input that has to be reduced by hand.

**Workaround.** Seeded generators in the DLA's test library, a fixed number of cases per build, and the failing seed in the failure message so that the case can be replayed (Volume 10, chapter 2, section 2.2).

**Proposed change.** A property-testing library: generators for PatLang's value classes, combinators for records and lists, a `for_all(generator, property, cases, seed)` runner, and shrinking of a failing case.

## 9.3 Practices that avoid traps

Some PatLang properties are not gaps but cost time when forgotten. They are listed so that code review can check for them.

- **Text scanning.** `str_len` gives bytes; character indexing on non-ASCII text may walk from the start of the string. Scan `bytes` values (`bytes_from_str`, `bytes_get`) for any text that can be long (chapter 1, section 1.12).
- **String building.** Never `s = s + x` in a loop; use `sb_new`/`sb_push`/`sb_str` or a byte buffer (PatLang `CLAUDE.md`, section 4.5).
- **No block scope.** A `let` inside a loop rebinds the function's variable of that name; give every loop index its own name (`CLAUDE.md`, section 4.6).
- **No `else if`.** Use `elif` (`CLAUDE.md`, section 4).
- **Probes.** Run interpreted programs with `< /dev/null`; an interpreter with an open standard input can wait on it (`CLAUDE.md`, section 2.5).
- **Goal arguments.** In a `goal` declaration, arguments are expressions: quote names containing hyphens (chapter 1, section 1.4).
- **Queue identifiers.** Acknowledge with `q_first_pending`, never `queue_pending(topic)[0]` on a large backlog (GAP-12).
- **Benchmarks.** Every scan, replay or solve on a hot path is measured at four doubling sizes before it is relied on (ADD chapter 4, section 4.3); chapter 3, section 3.9 and chapter 5, section 5.9.3 show why.

## 9.4 Not gaps

**Randomness.** `random_bytes(n)` gives bytes from the operating system's random source and is fit for secrets (spec section 1.8; PatLang's `README.md`; verified in chapter 1, section 1.11). The DLA uses `random_bytes` for secrets only: signing keys, nonces, and per-person keys once GAP-08 is closed. Identifiers remain deterministic (ADR-015), because they must be reproduced by replay; any random choice that affects state is recorded in the event it influences.

**Listeners reachable from other machines.** Closed GAP-01; see its entry for the declaration and how the DLA restricts it.

**Flushing to stable storage.** Closed GAP-25; see its entry.

**Outbound HTTPS with a body.** `self_hosting/lib/http_client.patlang` sends any method with headers and a body over TLS 1.3, with certificates checked against the system's roots (chapter 8, section 8.7.3).

**Hashing and signatures.** SHA-256, HMAC-SHA-256 and Ed25519 are in packages and reproduce Volume 5's published values (chapter 3, section 3.4).

**Exact arithmetic.** Rationals and bigints are native (chapter 4).

**Concurrency for responsiveness.** Threads, fibres and budgeted blocks are sufficient for a service to answer signals during long work (chapter 1, section 1.6).

**Logic and planning.** Named stores, negation, comparisons, numeric fluents and plan steps with typed values cover every rule and plan in this volume.

## 9.5 Mapping from the ADD's summary

ADD chapter 14, section 14.2 lists thirteen gaps. Their entries here:

| ADD chapter 14 entry | Register |
|---|---|
| Authenticated encryption slow beside hashing (the interface now exists) | GAP-27; GAP-08 closed (and GAP-14 for derived random streams) |
| TLS server handshakes slow (the server and incoming listeners now exist) | GAP-28 (and GAP-04); GAP-01 and GAP-02 closed |
| No networked queue driver | GAP-03 |
| No sandbox | GAP-16 |
| No embeddings call in the Ollama client | GAP-17 |
| No relational database with the features an event store would want | GAP-19 |
| Fixed-order multi-topic consume | GAP-12 |
| Contract failures halt the program | GAP-21 |
| Tutorial-level logic syntax differs from current behaviour | GAP-22 |
| Ollama and HTTP client libraries clash; no token counts | GAP-17, GAP-18 |
| `json.patlang` can hang and is not canonical | GAP-05 |
| Hashing, serialisation and queue primitives slow for the sequencer | GAP-26 |
| No differential privacy primitives | GAP-09 |

The ADD's summary also notes that GAP-01 and GAP-25 are closed, and does not list a random source as a gap (section 9.4).
