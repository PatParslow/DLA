# Chapter 2: Test Levels

This chapter defines the levels at which the DLA is tested, what each level proves, what it uses as its oracle, and which parts of the system it covers. The levels follow the right-hand stroke of chapter 1's V; the event-sourced architecture adds two checks that most systems do not need, replay equality and crash safety, and the language-model boundary adds a third, evaluation against corpora.

## 2.1 Rules that apply at every level

**Determinism.** A DLA test gives the same result every time it runs. The architecture makes this possible: identifiers are deterministic (ADR-015), decay and expiry use event timestamps rather than the wall clock (ADD chapter 7, section 7.4.1), random choices that affect state are recorded in events, and language-model outputs are recorded in `ModelCallCompleted` and reused in replay (ADD chapter 10, section 10.4.2). Tests keep the same discipline. A test that needs time uses the controllable clock (test double TD-05, chapter 4). A test that needs varied input uses a seeded generator and prints its seed on failure. A test that needs a language model uses recorded or scripted outputs (TD-06), except in the evaluation runs of section 2.8, which are reported as measurements rather than pass or fail.

**Real dependencies first.** The DLA's own infrastructure is local and fast: the PatLang interpreter, the queue, the file system, the event-service. A test uses the real component whenever it is available and its cost is acceptable, and does not replace it with a double merely because a real run takes seconds. Doubles are for dependencies that are external (Ollama, Claude, a peer DLA, a browser), non-deterministic, destructive to exercise (a crashed process, a full disk), or not yet built in the current phase (chapter 4, section 4.1).

**One oracle per check.** Every check names where its expected result comes from: a scenario's Then step, a schema, a worked example in the Ontology, a script in `tools/derivations/`, a requirement's statement. A test whose expected value was copied from the implementation's own output, with no independent source, verifies nothing and is not accepted.

**Scaling is part of correctness.** Every new scan, sort, search or replay path is benchmarked at four or more input sizes, doubling each time, and must scale roughly linearly or carry a written justification (ADD chapter 13, section 13.10; DLA-PER requirements). A correct algorithm that degrades quadratically on a real log is a defect found late.

## 2.2 Unit tests

Unit tests check single functions against the module-level decisions of Volume 6 and the operator definitions of the Ontology. They run in-process, without the fabric, and take milliseconds.

The DLA has an unusually large share of code that is pure and therefore easy to unit-test:

- **The opinion library**: opinions from evidence counts with W = 2, discounting, cumulative and averaging fusion, decay with per-whole-day retention, quantisation to 1/10⁶ (Ontology chapter 1). The oracle is every worked example in Ontology chapters 1, 3, 4 and 5, and the scripts in `tools/derivations/`, which compute the same values with Python's exact `fractions.Fraction` (P0-AC1).
- **Canonical JSON and the envelope library**: serialisation, parsing, the canonical-form rules of Volume 5, chapter 1, section 1.2, hashing for the chain, signature input. The oracle is the examples of Volume 5 and the property that serialise, parse, serialise gives identical bytes (P0-AC3).
- **Every service's `apply_event`**: the function that changes projections, which Volume 6, chapter 2, section 2.3 requires to be deterministic, total and free of side effects. Given a projection and an event, it returns a projection. A unit test builds a projection, applies an event and compares the result with the expected projection; the oracle is the event's Effects paragraph in Volume 5 and the Ontology's lifecycle rules (chapter 7).
- **Rules in the logic stores**: contradiction rules, disclosure policy, domain transfer. A rule store is loaded with facts and queried; the oracle is the rule's definition in the ADD and the Ontology.
- **Planner actions**: each Method as a GOAP action with preconditions, effects and cost (Volume 6, chapter 6). The oracle is the Method's registration.

**Property tests.** Some module-level facts hold for every input, not only for worked examples, and are checked over many generated inputs: every opinion produced from stored weights has b + d + u = 1 and u > 0; quantised weights satisfy r + s ≤ 10⁶; decay never moves an opinion away from uncertainty; cumulative fusion of independent opinions does not depend on the order of its operands; applying an event at or below a service's watermark leaves the projection unchanged; canonical serialisation round-trips. PatLang has seeded generators (its engine fuzzer, `self_hosting/lib/engine_fuzz.patlang`, builds programs from a seed with a linear congruential generator) but no library that generates inputs and shrinks a failing case to a small one, as QuickCheck does (Claessen and Hughes, 2000). Until it has one (GAP-29, Volume 6, chapter 9), property tests use seeded generators, run a fixed number of cases per build and report the seed of a failing case, so that it can be replayed and reduced by hand.

## 2.3 Component tests

A component test runs one service, as the separate PatLang program it is (SVC-ALL-01), with the fabric around it replaced by doubles: a fake fabric that feeds its inbox and collects its outbox (TD-01, TD-02, TD-03), stub responders for the queries it makes of other services (TD-04), the controllable clock (TD-05) and, for the services that need them, the scripted language model (TD-06) and the fault injector (TD-09). The test publishes events into the service's inbox in order, waits for the service's watermark (read through its `status` answer) to reach the last one, and examines what the service published and what its queries now answer.

Component tests are where the obligations of Volume 5, chapter 9 are checked service by service:

- **Ownership and validation**: a proposal the service owns is accepted or rejected with the right reason code (Volume 5, chapter 8, Table 8.3); a state change it does not own is never published.
- **The live/replay split**: running the same input once live and once as a replay from a snapshot gives identical projections, and replay publishes nothing (Volume 6, chapter 2, section 2.3).
- **Recovery**: the effect-journal protocol of Volume 6, chapter 2, section 2.4.2 is exercised with a crash injected at each step of a reaction in turn, and the log must end with exactly one decision per proposal. Volume 6's run in section 2.6 exercises each recovery path once; the component test exercises every crash point.
- **Queries**: every query in the service's table answers with the result shape Volume 5 states and an `as_of` no lower than the `min_as_of` it was given (SVC-ALL-04); `not_yet`, `replaying` and `halted` are returned when they should be.
- **Failure behaviour**: each paragraph headed "Failure behaviour" in Volume 5, chapter 9 is a test: with a query stub that never answers, the service defers the decision and reports `partial` (SVC-ALL-08); with the model broker unavailable, the interaction-service falls back to templates.
- **Status**: the `status` answer contains every field SVC-ALL-07 and the service's section list, with the values the test's input implies.
- **Poison events**: an event the service cannot apply halts it as EVT-SUB-18 requires, with the failing sequence number in its status.

## 2.4 Contract tests

Contract tests check the agreements between services rather than any one service's behaviour: that every event a producer publishes conforms to its type's payload schema, that every query result conforms to its stated shape, and that what a consumer relies on is something its producers promise. They are generated from Volume 5 and `schemas/v1/` wherever possible, and run against real services and against every test double that plays a service's part. Chapter 3 specifies them.

## 2.5 Integration tests

An integration test runs the real event-service with two or more real services and checks what neither contract tests nor component tests can see: routing and fan-out, ordering, held topics, acknowledgement, and the interplay of synchronous queries with asynchronous events.

The integration suite is organised by the paths of chapter 8 of Volume 5:

- **Subscription and routing**: every row of the default subscription table (Volume 5, Table 8.2) and every routing rule (section 8.2.2) delivers to the services it names and to no others. The registry in `tools/event_registry.py` is the oracle, and `tools/service_contracts.py` already checks that chapter 9's lists agree with it.
- **Total order and idempotent delivery**: duplicated outbox messages are committed once (EVT-ENV-17); redelivered inbox messages are applied once.
- **Held proposals**: under a freeze, proposals in scope are diverted to the held topic and observations and state changes are not (EVT-LPF-07); release applies them in ascending order; discard gives them the fate `held_discarded`.
- **Query timing**: a service that queries another with `min_as_of` receives an answer tied to that point in the log, and the decision event it publishes records the read in `provenance.reads` (SVC-ALL-06); replaying the log reconstructs the same decision without asking again.
- **Replay across services**: a log produced by several services, replayed from scratch, gives byte-identical projections in every service (P1-AC2).

Integration tests grow phase by phase: P1's suite has the event-service, model-service, policy-service, audit-service and agenda-service; each later phase adds its services and the paths between them.

## 2.6 System tests

A system test runs the whole DLA built so far, started by its supervisor from a fixture log, and drives it through a scenario. The reference scenarios of Volume 8 (SCN-01 to SCN-07) are the system tests' backbone: each narrates an event sequence with computed opinions, and the scripts in `tools/derivations/` give the exact values the system must reproduce.

System tests also carry the checks that only make sense for the whole system:

- **Replay determinism** at scale: a 100,000-event generated log replayed from scratch gives projections byte-identical to the live ones (P1-AC2).
- **Crash safety**: the event-service is killed at random points during a 10,000-event ingestion, 100 times; no acknowledged event is lost and none is duplicated (P1-AC3).
- **Continuous operation**: 48 hours of simulated time with no input, driven by the controllable clock, during which reviews, decay, sweeps and snapshots run (P3-AC2).
- **Degraded operation**: with Ollama stopped, every P1 to P3 criterion still passes and the interaction-service serves templates (P4-AC1).
- **Scaling**: sequencing and replay across logs of 12,500, 25,000, 50,000 and 100,000 events (P1-AC5).
- **System-level values checks**: learner-model calibration across groups on a synthetic term (DLA-VAL-005), the profiling check (DLA-VAL-006), reliance measurement (DLA-VAL-009).

## 2.7 Acceptance tests

The acceptance tests are Volume 1's Gherkin scenarios, run by PatLang's Gherkin runner (`self_hosting/lib/gherkin.patlang`) with step definitions written in PatLang. Today the 298 scenarios and their 1,827 steps parse and every step is undefined (`tools/gherkin_check.py`); writing the step definitions is the first task of each phase for that phase's scenarios (chapter 5).

Scenarios are selected by tag. `@P<n>` selects a phase's scenarios; `@DLA-XXX-NNN` links a scenario to its requirement; `@negative` marks scenarios that check a refusal or a rejection. A phase's acceptance run executes every scenario tagged with that phase or an earlier one, so that later phases cannot break earlier behaviour unnoticed.

Two PatLang libraries extend plain Given/When/Then where the DLA needs it. `stochastic_bdd.patlang` checks a probabilistic property by running many trials and comparing the observed frequency with the declared probability, with a tolerance taken from the standard error of a proportion; it serves the checks whose truth is statistical, such as the precision thresholds of P4-AC5 and DLA-VAL-004 when they are run over sampled corpora. `schema_bdd.patlang` attaches a schema (state, invariant, operations with preconditions and postconditions) to a feature and checks each scenario as a witness of it, rejecting a scenario whose own Given violates an operation's precondition before its Then steps run; it suits the lifecycle features (Claim states, Gap states, Investigation states) where a scenario must describe a legal sequence before it can test one.

## 2.8 Evaluations

Some exit-gate criteria are measurements of quality over a corpus rather than checks of a rule: extraction precision of at least 0.9 on accepted Claims (P4-AC5), traceable speech over a sample of 200 responses (P4-AC3), community recovery on a planted dataset (P6-AC1), extraction parity across learner groups (DLA-VAL-004). These run against real language models and real algorithms on fixed corpora, record every model call, and report a figure with its sample size and confidence interval. The gate criterion states the threshold. Because the model calls are recorded, an evaluation can be re-scored after a change to validation without calling the models again, and a regression can be traced to the calls that changed.

## 2.9 Coverage by component

Table 2.1 shows, for each part of the system, the levels at which it is mainly tested. A mark means the level carries a significant share of the part's checks, not that other levels never touch it.

**Table 2.1: Main test levels for each part of the DLA.**

| Part | Unit | Property | Component | Contract | Integration | System | Acceptance | Evaluation |
|---|---|---|---|---|---|---|---|---|
| Opinion library | ● | ● | | | | | ● | |
| Envelope and canonical JSON | ● | ● | | ● | | | ● | |
| event-service (sequencer, chain, fan-out) | ● | | ● | ● | ● | ● | ● | |
| model-service, trust-service | ● | ● | ● | ● | ● | ● | ● | |
| goal-, discovery-, reflection-service | ● | | ● | ● | ● | ● | ● | |
| agenda-service | ● | | ● | ● | ● | ● | ● | |
| policy-service, audit-service | ● | | ● | ● | ● | ● | ● | |
| perception-gateway, model-broker-service | ● | | ● | ● | ● | | ● | ● |
| interaction-service | ● | | ● | ● | ● | ● | ● | ● |
| identity-service, community-service | ● | | ● | ● | ● | ● | ● | ● |
| federation-gateway | ● | | ● | ● | ● | ● | ● | |
| Supervisor and deployment | | | | | ● | ● | ● | |

## References

- Claessen, K., & Hughes, J. (2000). QuickCheck: A lightweight tool for random testing of Haskell programs. *Proceedings of the Fifth ACM SIGPLAN International Conference on Functional Programming (ICFP '00)*, 268–279. https://doi.org/10.1145/351240.351266
