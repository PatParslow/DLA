# Volume 6: PatLang Mapping and Implementation Architecture

This volume maps every DLA concept onto PatLang as it exists today, with programs that run, and names precisely what PatLang does not yet provide. It is written for the people who will build the DLA's services: it turns the ADD's architecture (Volume 2), the Ontology's definitions (Volume 4) and the interface contract (Volume 5) into PatLang structures, libraries and patterns, and it records the measurements that justify the choices.

The DLA is committed to PatLang by ADR-011. The volume does not argue that choice; it shows what the choice means in code. Where PatLang lacks something the DLA needs, the text says so and cites a capability gap from the register in chapter 9, which is the authoritative list for the whole suite.

## Toolchain assumptions

PatLang's repository is [github.com/PatParslow/PatLang](https://github.com/PatParslow/PatLang). Paths such as `self_hosting/lib/queue.patlang` are relative to its root; the commands and `include` lines below use a checkout at `D:/PatLang`.

Everything in this volume concerns the **v2 toolchain** of PatLang: the self-hosted compiler `self_hosting/build/v2.exe` and the interpreter `self_hosting/build/v2_interp.exe` built from the same sources and sharing one runtime (`self_hosting/v2/runtime/`). The earlier Rust runtime and the `patc1` compiler are not used and nothing here depends on them. Services are compiled to native Windows x64 executables with `v2.exe`; Linux native builds and WebAssembly builds exist and are subject to the same tests before use (ADD chapter 12, section 12.1).

Libraries come from `self_hosting/lib/` (queue, JSON, Ollama client, HTTP client, signal discovery, task registry, isolate, event loop) and from the signed packages in `packages/` (sha256, sha512, curve25519, tls, signals, trust, port_marshal, file_marshal). Programs include them by path; an include path is resolved relative to the including file.

## How the examples were checked

Every program presented as runnable is in the repository's `examples/` folder, listed with the output blocks it must reproduce, and `tools/check_examples.py` runs them all. Each was run with

```
D:/PatLang/self_hosting/build/v2_interp.exe FILE.patlang < /dev/null
```

from Git Bash, and the output printed in the chapter is what the interpreter printed. Programs include libraries by absolute path (`include "D:/PatLang/..."`). Where a program takes an argument, the argument is given in the text. Where output depends on the machine or on a language model (timings, slice counts, the model's reply), the chapter says so; the values shown are those of the recorded run. Fragments that depend on infrastructure not shown (the policy projection, the trust-service's query interface) are marked `pseudocode` and say why. No program sent data to any external service; the one local language-model call went to an Ollama server on the same machine.

Several results reproduce published values exactly, which checks the code against an independent reference: the canonical encoding and SHA-256 of Volume 5's committed record 20512 (956 bytes, `79124977...43edb7`), the 669-byte signing input of Volume 5's signed freeze and its Ed25519 signature, every worked opinion in Ontology chapters 1, 3, 4 and 5, and the widely published HMAC-SHA-256 test value for the key `key` and the message "The quick brown fox jumps over the lazy dog".

## Chapters

**[Chapter 1: PatLang for the DLA](01-patlang-overview-for-dla.md).** A tour of the PatLang features the DLA relies on, each with the DLA's use for it and a small program run on the interpreter: objects and events, named rule stores and `logic_var`, the planner with `goal`, `pursue` and `activate`, contracts and `contract_holds`, threads, fibres, budgeted blocks and worlds, files and TCP, signals, the message queue, exact rationals and bigints, packages, hashing and `random_bytes`. It shows where current behaviour differs from older documentation (capitalised strings are constants in calls; plans are lists of typed steps) and ends with a table of features against chapters.

**[Chapter 2: The Service Skeleton and Lifecycle](02-service-skeleton-and-lifecycle.md).** The shape every service shares: configuration, the signals lifecycle, snapshot and replay, live mode, and stopping. Apply functions change projections only; reactions run only in live mode and publish through the outbox with producer keys made durable before use and an effect journal that makes every reaction happen once in effect. A complete skeleton with a cut-down model-service is run through a restart after a crash, with a simulated inbox and a stand-in sequencer: a journalled reaction is republished, a missing one is made, a stale redelivery is ignored, a producer's duplicate is dropped, and an operator thread queries status and stops the service.

**[Chapter 3: The Event Log and the Sequencer](03-event-log-and-sequencer.md).** The event-service's core in PatLang. A canonical JSON writer and a total parser working on bytes, which reproduce Volume 5's published hash and signing input byte for byte; Ed25519 verification and signing of the signed reviewer command; the sequencer loop with round-robin fan-in, validation checks in Volume 5's order, producer-key de-duplication, segments, `head`, fan-out to inboxes and held topics, and rejection reports; the restart procedure (truncating a torn record, completing a committed one); chain verification with tampering detected; snapshots. Benchmarks at four sizes found and removed a quadratic cost in acknowledging queue messages; the corrected sequencer and the verifier are linear.

**[Chapter 4: Opinions and Trust in PatLang](04-opinions-and-trust-in-patlang.md).** The subjective-logic library on exact rationals: construction, evidence mapping, discounting, cumulative and averaging fusion, decay, quantisation with round-half-to-even, and contracts as invariants. It reproduces every numeric example of the Ontology's chapters on foundations, epistemic elements, trust and investigations, measures the cost of exactness (a year of unquantised daily decay gives a 985-digit numerator), and shows why trust propagation is not written as a recursive rule.

**[Chapter 5: Logic Stores and Reasoning](05-logic-stores-and-reasoning.md).** The PatLang form of the claims, contradiction, trust, goals, discovery, community and policy rule stores: apply functions that add, replace and retract facts; contradiction rules with a relevance threshold; stance-against-Claim detection of misconceptions; gap rules; goal satisfaction by negation as failure; the belief and stance-inference policies; the disclosure rules of Volume 7 with default deny; participation modes. All stores are deleted and rebuilt from the log with identical answers. Trust paths are enumerated in code with cycle safety. A benchmark at four sizes shows that indexing Claims by subject makes an incremental contradiction check constant-time instead of linear.

**[Chapter 6: Goals, Planning and Investigations](06-goals-planning-and-investigations.md).** Goal elements as persistent facts, never as PatLang goals; desired states as conditions; progress and priority in code. Methods become planner actions with numeric evidence effects, and their costs are divided by the projected probability of method trust. Each planning problem runs in a world of its own. The investigation of Ontology chapter 5, section 5.5.4 is reproduced in miniature: the planned literature review fails, the investigation is re-planned through the expert, completes, and feeds method trust.

**[Chapter 7: Contracts, Self-Predictions and Instrumentation](07-contracts-self-predictions-and-instrumentation.md).** Where contracts belong (invariants of correct code, halting on failure) and where they do not (validation, predictions, external checks). Self-predictions are checked by code whose own invariants are contracts and whose result is data; a run updates self-trust from one held and one failed prediction and contains a defective check in a world. Instrumentation through signals is always complete and never reaches reasoning; reasoning access, transparent or opaque, decides what the DLA can refer to about itself, and a run shows the two views diverging.

**[Chapter 8: Language Model Integration](08-language-model-integration.md).** The model broker in PatLang: prompt contracts as data, a real call to a local Qwen model through `ollama_chat_once`, validation with the total parser (a plausible but wrong extraction passes validation and becomes only a proposal; four faulty outputs are rejected without hanging), recording so that replay never calls the model, the effect journal for calls, degraded operation, and escalation to Claude over the TLS client, shown refused by the runtime in a world without `tcp_allow_remote()`.

**[Chapter 9: PatLang Capability Gaps](09-capability-gaps.md).** The authoritative register, GAP-01 to GAP-28: for each, the need, what PatLang has with file references, the impact, the workaround and the proposed change. It also lists practices that avoid known traps, capabilities older documentation describes as missing (notably randomness), and the mapping from the ADD's gap summary.

## Gap register summary

| Gap | Title |
|---|---|
| GAP-01 | No listener reachable from another machine (closed) |
| GAP-02 | No TLS server (closed) |
| GAP-03 | No networked queue driver |
| GAP-04 | No HTTP server-side request handling |
| GAP-05 | JSON library: no canonical writer; parser not total |
| GAP-06 | Trust package record kinds and transition-making |
| GAP-07 | No protected key store |
| GAP-08 | No public authenticated-encryption interface (closed) |
| GAP-09 | No differential privacy primitives |
| GAP-10 | No coordinator for multi-party computation rounds |
| GAP-11 | One writer per queue topic |
| GAP-12 | Queue consume interface: fixed order, no message id |
| GAP-13 | No homomorphic encryption |
| GAP-14 | No vetted deterministic random bit generator |
| GAP-15 | No deterministic graph clustering library |
| GAP-16 | No sandbox |
| GAP-17 | Ollama client: no embeddings, no options, no token counts |
| GAP-18 | `ollama.patlang` and `http_client.patlang` cannot be used together |
| GAP-19 | RDBMS library unsuited to an event store |
| GAP-20 | Rule stores in memory only |
| GAP-21 | A failed contract halts the program |
| GAP-22 | Logic syntax in the TUTORIAL differs from the interpreter |
| GAP-23 | No cycle-safe recursion in rule stores |
| GAP-24 | Actions and goals belong to the world; no store-scoped numeric planning |
| GAP-25 | No call to flush a file to stable storage (closed) |
| GAP-26 | Hashing, serialisation and queue primitives too slow for the sequencer's throughput target |
| GAP-27 | Authenticated encryption slow beside hashing |
| GAP-28 | TLS server handshakes cost about 3 seconds each |

The gaps with the largest effect after their workarounds are GAP-03 (all services share one host's file system) and GAP-27 (sealing and opening a field cost 10 to 50 ms, which bounds how much personal data replay can afford to open). GAP-01, GAP-02, GAP-08 and GAP-25 are closed: PatLang now provides listeners reachable from other machines, behind an explicit declaration, a TLS 1.3 server, `file_sync`, and authenticated encryption in its `aead` package. The DLA still terminates TLS at the transport bridge, because a PatLang handshake costs about 3 seconds (GAP-28; ADR-019). PatLang provides a random source, `random_bytes`.

## Additions

The following are proposed for integration into the core volumes.

1. **Policy parameters for stance inference.** Volume 5, chapter 1, section 1.12.2 refers to "the identity-service's inference policy" for the opinion of an inferred stance. Chapter 5, section 5.8.1 gives it as policy facts: an inferred stance from one clear statement counts as evidence `r = 3, s = 0`, and from a hedged statement `r = 1, s = 0`, with prior weight `W = 2`, giving `(3/5, 0, 2/5)` and `(1/3, 0, 2/3)`. Proposed as foundational policy Claims held by the policy-service, alongside the belief thresholds. Justification: Volume 5's example opinion needs a stated source, and the weights are decisions about learners that must be recorded and reviewable.
2. **Secondary subject index in the claims store.** Chapter 5, section 5.9.3 measured a linear incremental contradiction check when Claims are indexed by identifier only, and a constant one when they are also indexed by subject. Proposed as a requirement on the model-service's projection (ADD chapter 7, section 7.3.1, dependency index), with the four-size benchmark as its acceptance test.
3. **Acknowledgement lookup in the fabric.** Chapter 3, section 3.9 found that acknowledging with `queue_pending(topic)[0]` makes the sequencer quadratic. Proposed as a note to Volume 5, chapter 8 (section 8.4): consumers obtain the identifier of the consumed message in constant time (`q_first_pending`), and the sequencer benchmark at four sizes is part of the P1 acceptance criteria.
4. **Planning in a world per problem.** Chapter 6, section 6.3.3. Proposed as a note to ADD chapter 8, section 8.3.2, step 4: each planning problem is solved with fresh actions and facts, because PatLang's action table is per world.

No new event types or envelope fields are proposed. A check that fails because the checking code is defective is recorded with the existing `ContractChecked` result `uncheckable` and the stop message in `detail` (chapter 7, section 7.2.4).
