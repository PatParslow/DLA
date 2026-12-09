# ADR-011: PatLang as the implementation language

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

The DLA's architecture asks for an unusual mix of programming paradigms. Its knowledge model needs rule-based inference and contradiction detection over structured propositions (ADR-006). Its discovery-service needs a planner that finds the cheapest sequence of Methods to a goal state (ADR-007). Its opinions need exact arithmetic so that replays agree on every machine (ADR-018). Its self-predictions need to be stated precisely and checked against what happens, and its service boundaries need checked invariants. Its services are long-running processes that communicate through a durable queue (ADR-005), report their state to an external auditor through a status interface, and react to events. Its federation needs signatures. Most mainstream languages provide some of these natively and the rest through libraries of varying quality, each with its own model of data and failure.

PatLang is a language written in itself: its compiler (v2) and interpreter are PatLang programs sharing one runtime, and the compiler produces Windows x64 executables or WebAssembly modules (PatLang README). It is an experiment in covering the major paradigms in one language. The facilities relevant to the DLA, as documented in the README and TUTORIAL, are:

- **Exact numbers**: ints overflow to bigints, and dividing ints gives a rational when the result is not whole (`6 / 4` prints `3/2`, `type_of(6 / 4)` is `rational`).
- **Logic programming**: rules solved by backward chaining, in stores a program can make and name (`logic_store_new`, `logic_store_named`, `rule_add_to`, `solve_in`).
- **Planning**: `action_add(name, preconditions, effects, removed, cost)`, `plan`, actions with variables bound from facts, and `goal`, `pursue`, `activate` with `action_bind` closures.
- **Design by contract**: `require`, `ensure`, `assert`; a failed check stops the program with exit code 3; a check that holds is recorded as a `contract_holds` fact that rules and plans can use. Because a failing check halts the program, contracts suit invariants that must never fail, not predictions that are expected sometimes to be wrong.
- **Events**: `when`/`emit` handlers and methods that declare the events they raise.
- **Processes and communication**: files, processes, TCP (listeners bind only to `127.0.0.1`; outbound connections to other hosts are permitted after `tcp_allow_remote()`), a signals library (`signal_claim`, `signal_poll`, `signal_query`, `signal_reply`) for status queries, and a durable file-backed message queue with publish, consume and acknowledge.
- **Packages**: SHA-256, and Ed25519 signing (packages `curve25519` and `trust`).
- **Language-model access**: `ollama_chat_once(ctx, model, system_prompt, user_content)` in `self_hosting/lib/ollama.patlang`.

The README is equally direct about what PatLang does not do: there is no sandbox (a program can run processes, read and write any file and open TCP connections), native builds are Windows x64 only, and there is no random source yet; that last item is out of date, since the runtime specification and interpreter provide `random_bytes(n)` from the system's random source, which the DLA uses for secrets only ([ADD chapter 1](../02-architecture/01-introduction.md), constraint C2). The TUTORIAL adds that TCP binds only to `127.0.0.1`; a program can connect out to another host after `tcp_allow_remote()`, but nothing in PatLang can accept a connection from another machine ([ADD chapter 1, section 1.6](../02-architecture/01-introduction.md), constraint C3). There is a TLS client but no TLS server, and no embeddings call in the Ollama library. The language specification is executable Gherkin, run on both engines by the project's gates.

## Problem

In which language, or combination of languages, are the DLA's services implemented?

## Options considered

**Option A: Python with libraries.** Python has mature libraries for every piece: a Prolog-like engine, a planner, fractions, message queues, HTTP, language-model clients, cryptography. It has a large developer pool and is the default language of AI tooling, so coding agents produce it fluently.

**Option B: a polyglot stack.** Each concern uses its strongest tool: a Prolog system for rules, a dedicated planner, a JVM or Rust service framework for the event backbone, Python for language-model work. Each component is best of breed.

**Option C: PatLang, with gaps named and bridged.** All services are PatLang programs built with the v2 toolchain, using PatLang's native rule stores, planner, rationals, contracts, events, queue and signals. Where PatLang lacks something, the design names a capability gap (Volume 6) and, where unavoidable, bridges it with a small external component rather than assuming the feature exists.

## Decision

The DLA adopts **option C** (constraint C1 in [ADD chapter 1, section 1.6](../02-architecture/01-introduction.md); mapping in Volume 6).

- Services are long-running PatLang programs. Each projection domain uses a named rule store (`logic_store_named`: claims, trust, goals, community, policy), rebuilt from the log on start.
- Investigations use the planner; Methods are actions; execution uses `activate` with bound closures.
- Opinions are rationals (ADR-018). Service boundary invariants are contracts. Self-predictions are not wrapped in `require` or `ensure`, because a failing contract halts the program and a wrong self-prediction is an expected outcome to learn from: the check compares outcome with prediction and records the result as data (`SelfPredictionChecked`), and contracts guard only the checking code's own invariants ([ADD chapter 8](../02-architecture/08-goals-discovery-reflection.md)).
- Outboxes and inboxes use `queue.patlang`; every service uses the signals lifecycle (claim a port, announce in the task registry, answer `status` and `quit`) for instrumentation ([ADD chapter 11](../02-architecture/11-security-privacy-safety-audit.md)).
- Federation signatures use Ed25519 from the PatLang packages.
- Known gaps (no public authenticated-encryption interface, no TLS server, loopback-only listeners, no embeddings call, no sandbox) are recorded in Volume 6 and handled by design decisions elsewhere: deterministic identifiers (ADR-015), single-node operation first with a transport bridge for federation (ADR-016), no execution of untrusted code inside services (constraint C4).

## Consequences

**Positive.** The paradigms the DLA needs share one data model and one runtime. A rule in the claims store, a planner action, a contract check and a rational opinion are all ordinary PatLang values, and a `contract_holds` fact from a boundary check can be used by a rule or a plan directly. Exact arithmetic is native, not a library type that a careless line can turn into a float. The queue and signals libraries already embody the single-writer and instrumentation disciplines the DLA requires. Because the interpreter and compiled programs print the same output, logic can be tested interpreted and deployed compiled.

**Storage and events.** The event log, outboxes and inboxes use PatLang's file-backed queue with one file per message, which limits crash damage to the message being written. Its throughput on large logs must be measured; a dedicated log store may be needed later, written in PatLang over its file functions.

**Trust and federation.** Ed25519 signatures in PatLang support signed attestations and federated messages. Key material is derived from an installation seed drawn with `random_bytes`, with recovery seeds held off the host (Volume 7, chapter 2).

**Privacy and security.** No sandbox means any PatLang service can read any file the user can. The DLA must therefore never run learner-, peer- or model-supplied code inside its services; measurement methods that run a learner's program go through a separately isolated runner. Operating-system account separation is the main containment.

**Interaction and deployment.** Native builds are Windows x64 only; other platforms run WebAssembly builds. Loopback-only listeners confine the base deployment to one host: a service can call out (to Ollama on a GPU server, or to an HTTPS endpoint through the TLS client) but cannot be called from another machine without the transport bridge (ADR-016; [ADD chapter 12](../02-architecture/12-deployment.md)).

**Performance.** PatLang's performance characteristics differ from mainstream languages, and some operations may cost more than expected on large inputs. Every scan, sort or parse over growing data (log replay, propagation, community detection) must be benchmarked at several doubling input sizes before it is trusted at scale.

**Implementation effort.** The developer pool is small, coding agents know the language less well than Python, and some libraries must be written rather than imported. Each capability gap is a work item with its own risk ([ADD chapter 14](../02-architecture/14-risks-gaps-open-questions.md)). Every PatLang example in this suite is run on the v2 toolchain or marked as pseudocode.

**Negative.** The DLA depends on a young language with one main implementation, a small user base and known gaps (no public authenticated-encryption interface, no TLS server, listeners bound to `127.0.0.1` only, no embeddings call, no sandbox). Each gap either constrains the design (deterministic identifiers, single node first) or requires an external bridge with its own maintenance cost. Performance characteristics specific to the language have to be discovered and guarded by benchmarks. Onboarding developers is harder than for Python or Rust, and coding agents write less reliable PatLang than mainstream code, so review and execution of every example carry more weight. If the language stalled, the DLA would inherit its stagnation; this is risk R9 in [ADD chapter 14, section 14.1](../02-architecture/14-risks-gaps-open-questions.md).

**Neutral.** The DLA becomes a demanding application of PatLang, which will find defects and missing features in the language; these are reported upstream rather than worked around silently.

## Rejected alternatives

**Option A** was rejected because the DLA's correctness depends on properties Python makes easy to lose. Floats are the default number type, so exact opinions depend on every developer using `Fraction` everywhere. Rule engines and planners are separate libraries with their own data models, so a contract result cannot feed a rule without glue. Python's ease for language-model work also pulls designs towards ANTI-10.

**Option B** was rejected because the boundaries between components would become the system's main complexity: data conversion between a Prolog system, a planner and a service framework, multiple runtimes to deploy and instrument, and multiple failure models. A single owner's local DLA cannot carry that operational weight, and the instrumentation discipline would have to be reimplemented in each language.

## Compliance

1. **Language check.** Every service in the deployment manifest is built by `v2.exe` from PatLang source. Any non-PatLang component must be listed as a bridge for a named capability gap.
2. **Native constructs used.** Code review confirms rule stores are named per projection domain, investigations call the planner, and opinions are not floats (see ADR-018).
3. **Instrumentation.** Each service answers `status` and `quit` through signals and appears in the task registry; a test queries every service's status.
4. **Examples run.** Every PatLang fence in the suite not marked `pseudocode` runs on `v2_interp.exe` with the output shown.
5. **No untrusted execution.** Grep services for process-spawning calls; each must target a configured, isolated runner.

## Related

- **Principles:** AP9, AP6.
- **Requirements areas:** DEP, EVT, AUD, PER.
- **ADRs:** ADR-005 (queue), ADR-007 (planner), ADR-015 (deterministic identifiers), ADR-016 (loopback-only listeners), ADR-018 (rationals).
- **Anti-patterns:** ANTI-07 service coupling, ANTI-10 LM as decision-maker.

## Notes since acceptance

*2026-12-08.* Facts in the Context that have since changed; the decision is unaffected.
- Native builds also exist for Linux (`--linux`), not only Windows x64.
- PatLang's README now documents `random_bytes(n)`.
- A program that declares `tcp_allow_incoming()` can take connections from other machines (Volume 6, GAP-01, closed). See ADR-019.
- `file_sync(path)` puts files on stable storage (GAP-25, closed). See ADR-020.
- The authenticated-encryption primitives are moving to a package of their own (GAP-08; PatLang#291). See ADR-022.
- *Later on 2026-12-08:* the move is done: ChaCha20-Poly1305 and AES-128-GCM are in the `aead` package (GAP-08, closed). Being written in PatLang on modints, it seals about 13 to 26 KB a second (GAP-27). The decision is unaffected.
- *2026-12-09:* the `tls` package has a TLS 1.3 server (0.2.6; GAP-02, closed). Its handshakes cost about 3 seconds (GAP-28), and ADR-019 keeps TLS at the bridge. The decision is unaffected.
