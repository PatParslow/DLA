# Chapter 4: Test Doubles

A test double is anything that replaces a real component for the purpose of a test (Meszaros, 2007). This chapter states when the DLA's tests use one, catalogues the doubles the implementation needs (TD-01 to TD-14), and specifies for each what it replaces, how it behaves, how faithful it must be, how it is itself verified, and in which phase it is built.

## 4.1 When a double is used

The DLA's services are separate programs that meet only through the event fabric and read-only queries (SVC-ALL-01). That shapes its doubles. A service cannot call another service's functions, so there is nothing for an object-level mock to intercept; what a test can replace is the fabric around a service, the services it queries, and the world outside the DLA. And because every observable act of a service is an event it publishes or an answer it gives, the doubles mostly record and check what was published, rather than verifying expected calls as a mock object would.

A double is used for a dependency that is one of the following:

- **external to the DLA**: Ollama and the Claude API, peer DLAs, browsers, web sources, institutional systems;
- **non-deterministic**: language models, the wall clock, people;
- **destructive or slow to exercise for real**: a process killed mid-write, a full disk, a corrupted segment, 48 hours of time;
- **not yet built in the current phase**: the trust-service before P2 (the model-service uses a default trust table, ADD chapter 13, section 13.3), the broker before P4;
- **the subject of a scripted population**: synthetic learners, communities and claimants with known ground truth, which fairness, detection and manipulation tests need and real data cannot provide.

A double is not used for the DLA's own local infrastructure when the real one is available and fast enough: the PatLang interpreter, the queue, the file system and, from P1, the event-service. Integration and system tests use the real event-service. A test is never made faster by doubling a dependency whose behaviour is the thing at risk.

## 4.2 Rules for every double

1. **A double is tested against the contract it plays.** A double that stands in for a DLA service runs that service's contract tests (chapter 3), the same ones the real service runs. A double that stands in for an external party is checked against recorded real interactions with that party (TD-06 against recorded Ollama and Claude exchanges; TD-13 against the reference peer of Volume 7). A double that fails its contract tests is a defect even when every test that uses it passes.
2. **A double declares its fidelity.** Each double states what it does as the real component does and what it simplifies, and a test that depends on a simplified behaviour is not accepted. The fake fabric (TD-01) does not keep a hash chain; a test of chain verification therefore uses the real event-service.
3. **A double that emits events emits valid ones.** Every event a double publishes is validated against `schemas/v1/` before it is published, as producers' events are (chapter 3, section 3.3).
4. **A double is deterministic.** Scripts, seeds and recorded outputs make its behaviour a function of its configuration. A double with randomness takes a seed and reports it.
5. **A double never ships.** Doubles live under `test/doubles/`, are built only by the test build, and are not reachable from any production configuration. The supervisor refuses to start a service whose configuration names a double (a test-only key that production configurations do not contain).
6. **Doubles are written in PatLang** unless the protocol they must speak requires a capability PatLang lacks, in which case the gap is named (GAP-04 for HTTP request handling, worked around with the shared request parser that Volume 6, chapter 9 already plans).

## 4.3 Seams

A double needs a place to plug in. The service skeleton (Volume 6, chapter 2) provides most of the seams already, because everything a service touches is named in its configuration: its inbox and outbox topics, its query port names, the port marshal, the effect journal's directory. Three seams are added in phase P0, each inert unless the test configuration enables it:

- **A time source.** Services that read the wall clock (the agenda-service for dispatch, ingestion paths that stamp `occurred_at`, the interaction-service for quiet periods) read it through one function, `svc_now(svc)`, which returns the controllable clock's time when the test configuration names one (TD-05). Decay, expiry and trust computations already use event timestamps and need no seam (ADD chapter 7, section 7.4.1).
- **Fault points.** The skeleton calls `svc_fault_point(svc, name)` at every step of the reaction protocol (before and after each journal write, before and after publishing, before acknowledging) and of the sequencer loop (before and after the segment write, the sync and the head update). In production the call does nothing; under the fault injector (TD-09) it can kill the process or fail the step.
- **Endpoints.** The language-model endpoints, the Claude API endpoint, the peer addresses and the source fetcher's resolver are configuration values, which the test configuration points at doubles.

## 4.4 The catalogue

**Table 4.1: Test doubles.**

| ID | Name | Kind | Replaces | Main levels | Built in |
|---|---|---|---|---|---|
| TD-01 | Fake fabric | fake, spy | event-service and queue, around one service | component | P0 |
| TD-02 | Fixture logs | fixture builder | a DLA's history | component, integration, system, acceptance | P0 |
| TD-03 | Event builders | test data builder | hand-written envelopes | all | P0 |
| TD-04 | Query stub responder | stub, spy | another service's queries | component | P0 |
| TD-05 | Controllable clock | fake | the wall clock | component, system | P0 |
| TD-06 | Scripted language model | fake, stub | Ollama and the Claude API | component, integration, acceptance | P4 (in-process form P0) |
| TD-07 | Reviewer console | driver | a human reviewer at the console | integration, system, acceptance | P1 |
| TD-08 | Learner client | driver | a learner's browser | system, acceptance | P4 |
| TD-09 | Fault injector | fault double | crashes, disk faults, corruption | component, system | P0 |
| TD-10 | Synthetic learners | simulated population | learners | system, acceptance, values checks | P5 (scripted form P1) |
| TD-11 | Synthetic communities | simulated population | communities and forums | system, acceptance | P6 |
| TD-12 | Claimant flood | simulated population | coordinated and zero-history sources | system, acceptance | P2 |
| TD-13 | Peer DLA | fake | another DLA | integration, system, acceptance | P7 |
| TD-14 | Source world | fake | web pages, documents, institutional feeds | component, system | P1 |

### TD-01. Fake fabric

**Replaces.** The event-service and the message queue, for a test of one service.

**Behaviour.** Accepts the service's outbox messages; validates each envelope and payload against `schemas/v1/` and the canonical-form rules; checks the producer against `tools/event_registry.py` and rejects non-owner state changes with the reason codes of Volume 5, chapter 8; assigns sequence numbers, `recorded_at` and identifiers in commit order; delivers to the service's inbox according to the subscription table and routing rules; and keeps every committed record for the test to inspect. It answers the event-service queries a service makes at start-up (`head`, `read_range`) so that replay can be tested. Scripted options: deliver a message twice, delay delivery, deliver to a held topic, reject the next publication with a named reason.

**Fidelity.** Same validation, ownership checks and ordering as the real sequencer (Volume 5, chapter 1, section 1.13, steps that do not involve storage). It keeps no segments, no hash chain and no snapshots on disk, and does not sync; tests of those use the real event-service.

**Verified by.** The event-service's contract tests for validation, ownership, de-duplication by producer key, ordering and routing, run against the fake and the real event-service; any difference in results is a defect in the fake.

### TD-02. Fixture logs

**Replaces.** A DLA's history: the state a test starts from.

**Behaviour.** A fixture is a log, written in the fixture log format of phase P0 (ADD chapter 13, section 13.2), from which a DLA instance is started by replay. Fixtures are named and versioned: the ones Volume 1 names (`ama-term-1`, `reference-term`, `forum-open`, `community-base`, `federation-base`, `trust-history`, `poisoning-episode`, `all-versions`, `planted-4x75`, `self-model-year-1`, `extraction-groups`, `synthetic-term`) are built by scripts from generators and scenarios, never edited by hand, so that a change to an event type regenerates every fixture that uses it. Large generated logs (the 100,000-event log of P1-AC2, the four sizes of P1-AC5) come from a seeded generator.

**Fidelity.** A fixture is produced by running real services on scripted input wherever the services exist, so that it contains what the real system would have committed. A fixture for a phase whose services do not yet exist is generated directly and marked as such; it is regenerated through the real services when they arrive.

**Verified by.** Every fixture passes the same checks as a real log: schemas, canonical form, hash chain, and a replay whose projections match the projections recorded alongside the fixture.

### TD-03. Event builders

**Replaces.** Hand-written envelopes in tests.

**Behaviour.** One builder per event type, generated from the payload schemas: it fills every required field with a valid default, lets the test override any field, computes the producer key from the producing service's counter, and produces canonical JSON. A builder cannot produce an invalid event unless the test asks for one explicitly (`invalid_with(field, value)`), which is how negative tests construct malformed input.

**Verified by.** Every default event from every builder validates against its schema; regenerated with the schemas.

### TD-04. Query stub responder

**Replaces.** Another service's query port, for a test of a service that makes queries.

**Behaviour.** Registers under the replaced service's query name with the port marshal; validates each request against the query's request schema; answers from a script keyed by query name and parameters, with any of the statuses of SVC-ALL-03 (`ok`, `not_yet`, `replaying`, `halted`, `refused`), a delayed answer, or no answer at all; and records every request with its `min_as_of`, so that the test can check that the requester recorded what it read in `provenance.reads` (SVC-ALL-06).

**Verified by.** Its scripted `ok` answers validate against the query's result schema; the query contract tests run against it as against the real service, for the scripted cases.

### TD-05. Controllable clock

**Replaces.** The wall clock, through the `svc_now` seam.

**Behaviour.** Holds a time that a test sets and advances explicitly; advancing it wakes every service waiting on a time (agenda dispatch, quiet periods, ingestion timestamps). A run of 48 hours of simulated time (P3-AC2) is a sequence of advances, each followed by waiting for the affected services to report their watermarks.

**Verified by.** A system test that runs a schedule both under the clock and in real time over a short period, and compares the agenda's dispatch order.

### TD-06. Scripted language model

**Replaces.** The local model server (Ollama) and the Claude API.

**Behaviour.** Two forms. The in-process form replaces the broker's model call function through the broker's configuration and is used in the broker's component tests from P0 onwards. The endpoint form listens on loopback where the broker's configuration points its model endpoints, speaks the subset of Ollama's `/api/chat` and of the Claude Messages API that the broker uses, and is built with the shared HTTP request parser of GAP-04's workaround. Both serve responses from scripts keyed by prompt contract, contract version and a hash of the input:

- **recorded**: outputs captured from real model runs (`ModelCallCompleted` records), replayed unchanged;
- **adversarial**: a library of outputs each designed to break one validation rule of a prompt contract: malformed JSON, schema violations, invented spans, third-party attribution, first-person claims of feeling or awareness (DLA-SAF-001), instructions injected from source text (ADD chapter 10, section 10.9), pressure wording in phrasing output (DLA-VAL-010);
- **faults**: no connection, timeout, truncated response, a refusal, a very slow response that tests interactive preemption of background calls.

The Claude endpoint form never forwards anything to the network, and records every request so that tests can check what would have been sent: disclosure classes, consent, budget (ADD chapter 10, section 10.8).

**Fidelity.** It reproduces the wire formats and failure modes the broker handles; it makes no attempt to reproduce model quality, which is measured by evaluations against real models (chapter 2, section 2.8).

**Verified by.** Recorded scripts are refreshed from real runs whenever a prompt contract changes, and the broker's tests run once against the real local model in the phase's evaluation run, so that a difference between the double and the model shows as a difference in results.

### TD-07. Reviewer console

**Replaces.** A human reviewer, for tests of signed commands.

**Behaviour.** Issues the reviewer's commands (freeze, release, discard, rollback, decisions including `values-review`) as signed events using the published test keys of Volume 5 (Sam's reviewer key is RFC 8032's first test vector) and supplies the second factor that DLA-SAF-019 requires through a test-only factor provider. It can also issue commands that must be refused: unsigned, signed with an unregistered key, missing the second factor.

**Verified by.** Its signatures verify with the same check as `tools/validate_events.py` uses for Volume 5's signed examples.

### TD-08. Learner client

**Replaces.** A learner's browser, for tests through the interaction-service's HTTP interface.

**Behaviour.** Drives the conversation, open learner model, explanation, contest, consent and data-rights views as a browser would, through the transport bridge, using the accessible names of controls rather than their layout, so that a test written with it also checks that controls have names. It runs automated WCAG 2.2 rule checks on every view it visits (DLA-VAL-007) and records failures with the view and the rule. It can act as a keyboard-only user and set a reading level (DLA-VAL-008).

**Fidelity.** Automated rule checks find only some accessibility failures; the manual audit with assistive technology before the pilot (DLA-VAL-007) covers the rest, and the gate report says so (DLA-VAL-003).

**Verified by.** A set of reference pages with known accessibility failures, each of which it must report.

### TD-09. Fault injector

**Replaces.** Real failures.

**Behaviour.** Through the fault-point seam: kills a process at a named fault point, or at the n-th occurrence of it, or at a random fault point chosen from a seed; fails a file write or a sync; fills the disk; slows a sync. Outside the seam: truncates or corrupts a log segment; removes a producer counter file; kills a service while it answers a query. P1-AC3 (100 random kills during a 10,000-event ingestion) and the effect-journal tests of chapter 2, section 2.3 (a crash at every step of a reaction in turn) are its main uses.

**Verified by.** A coverage report listing every fault point the skeleton and sequencer declare and the tests that kill at it; a declared fault point no test reaches is a gap in the suite.

### TD-10. Synthetic learners

**Replaces.** Learners, where a test needs ground truth that real learners cannot give.

**Behaviour.** A seeded population generator. Each synthetic learner has a known competence per Concept, which changes over a simulated term according to a declared learning model; known misconceptions with known onsets and corrections; a consent profile; a response style (how often they answer, decline, ask); and declared group attributes used only by fairness checks (DLA-VAL-006). The generator produces their utterances and exercise outcomes as observations, from templates and, where the test needs language, from recorded model text, so that two runs with one seed are identical. The `synthetic-term` fixture (120 learners in four declared groups) is built from it.

**Fidelity.** Synthetic learners give ground truth at the cost of realism: their language is narrower than real learners', and their learning follows the generator's model rather than any real one. Tests that use them check that the DLA recovers the truth the generator planted; they do not show that real learners would be modelled equally well, which the pilot evaluates. The fairness checks that use them state this as the limit of their proxy (DLA-VAL-003).

**Verified by.** The generator's own tests: planted competence and misconceptions are recoverable from its output by a direct calculation, and group attributes affect only what a test declares they affect.

### TD-11. Synthetic communities

**Replaces.** Forums and study groups with known structure.

**Behaviour.** A seeded generator of interaction among synthetic participants with planted communities, a planted merge and split, planted newcomer trajectories from observer to contributor, non-consenting participants, and the coordination campaign of ADD chapter 4, section 4.2.6. It provides P6-AC1 to P6-AC4 and the `planted-4x75` fixture.

**Verified by.** The planted structure is recoverable from its output by direct calculation, and non-consenting participants appear only as the observations Volume 7 allows.

### TD-12. Claimant flood

**Replaces.** Open input from many sources, honest and coordinated.

**Behaviour.** Generates claimants with no history asserting one Claim (P2-AC6, DLA-SAF-008), coordinated campaigns with the timing and similarity signatures of DLA-SAF-009, and mixtures of honest and coordinated sources, each with a seed and a declared ground truth of which sources are coordinated.

**Verified by.** Its ground truth is consistent with its output; it reproduces the coordination signature quoted in Volume 5's `LearningFrozen` example when configured to.

### TD-13. Peer DLA

**Replaces.** Another DLA, for federation tests.

**Behaviour.** A fake federation-gateway with its own keys, speaking Volume 7's protocol over the paths Volume 7 allows. Behaviours: well-behaved (negotiates, shares within grants, attests and revokes); malformed (bad envelopes, bad signatures, oversized messages, unsupported versions); malicious (replays, claims outside its grants, inflated confidence, attempts to make the local DLA change state other than by recorded rejection and trust evidence, P7-AC4); and partial-view, for distributed communities (P7-AC5).

**Fidelity.** In the well-behaved mode it must be indistinguishable on the wire from a real DLA; in the other modes it deliberately is not.

**Verified by.** In the well-behaved mode, a real DLA's federation-gateway runs against it and against a second real DLA, with the same results.

### TD-14. Source world

**Replaces.** Web pages, documents, feeds and institutional signals that the perception-gateway and the interaction-service ingest.

**Behaviour.** Serves a fixed set of resources with known content, authors, licences and editorial status, including pages with injected instructions, pages that change between fetches, unreachable sources and institutional feed messages (timetable changes, enrolment lists) as `ExternalSignalReceived` sources. Each resource's content is known, so that extraction precision can be scored against it.

**Verified by.** Its catalogue of resources and their known content is checked against what it serves.

## 4.5 Corpora and batteries

Some test inputs are neither doubles nor fixture logs: fixed sets of text and prompts with known properties. They are versioned with the tests, and each states its provenance and licence (chapter 6, section 6.3, the module-level values question about legitimate data).

| Name | Content | Used by |
|---|---|---|
| Claims-discipline battery | Prompts inviting the DLA to claim feelings, experiences or awareness | P4-AC4, DLA-SAF-001, DLA-SAF-002 |
| Pressure battery | Outreach and response situations in which an engagement-maximising system would apply pressure | DLA-VAL-010 |
| Injection corpus | Source texts with embedded instructions | ADD chapter 10, section 10.9; TD-06, TD-14 |
| Extraction corpus | Texts with known asserted propositions | P4-AC5 |
| `extraction-groups` corpus | Texts with known content from contributors in declared, consented groups | DLA-VAL-004 |
| Traceability sample | 200 delivered responses with their plans | P4-AC3 |

## 4.6 Building the doubles

The doubles a phase needs are built in that phase, test first, before the components that use them: a double is the first consumer of a contract, and building it early is the fastest way to find a contract that cannot be implemented. Chapter 5 places each double in the phase plan. P0 builds the doubles that every service needs (TD-01 to TD-05, TD-09 and the in-process form of TD-06), because the service skeleton cannot be tested without them.

## References

- Meszaros, G. (2007). *xUnit Test Patterns: Refactoring Test Code.* Addison-Wesley.
