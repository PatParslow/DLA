# Chapter 5: Test-First Implementation

The DLA is built test first, at every level of the V. This chapter states the discipline (sections 5.1 to 5.4), then gives the plan phase by phase (section 5.5): for each roadmap phase of ADD chapter 13, what is written first, which doubles are built, the order in which the work goes from red to green, and what the exit gate checks.

## 5.1 The cycle

Behaviour-driven development (North, 2006) and test-driven development are used together, at two scales.

**Outer loop: a scenario.** Work on a requirement starts from its acceptance scenario in Volume 1. The scenario's step definitions are written in PatLang for the Gherkin runner, and the scenario is run and seen to fail for the right reason: a step that reaches the system and finds the behaviour missing, not a step that is undefined or a fixture that does not load. A scenario that passes before any implementation exists is either testing nothing or describing behaviour that already exists, and is investigated before work continues.

**Inner loop: a unit.** Inside the outer loop, each function, rule or projection change the scenario needs is driven by unit tests in the usual cycle: write a failing test, make it pass with the least code that does so, then refactor with the tests green. Contract tests sit between the loops: before a service publishes a new event type or answers a new query, the contract test for it exists and fails.

**Green means the scenario's claim, checked against real output.** A scenario is green when the system does what its Then steps say, verified against the system's output (the committed events, the query answers, the delivered text), not against what the implementation was expected to do. Where a Then step names a value, the value comes from the scenario's oracle (a worked example, a derivation script), not from the implementation.

## 5.2 Rules

1. **No production code without a failing test that needs it.** A change to a service starts with a test at the lowest level that can show the change is needed.
2. **A test must be seen to fail.** Every new test is run before the code that makes it pass, and its failure message is read. A test that cannot fail (an assertion on a value the test itself supplied, a check against a double that accepts anything) is removed or rewritten.
3. **Bugs start as tests.** A defect found by any means (a test at another level, an evaluation, a reviewer, the pilot) is first reproduced by a failing test at the lowest level that shows it, and only then fixed. The test stays.
4. **Specifications change test first too.** Where implementation shows that Volume 5, the ADD or Volume 1 is wrong, the documentation is corrected first, the checks in `tools/` are run, and the tests follow from the corrected text. The specification is not allowed to lag the implementation (section 5.4).
5. **No skipped tests on the main branch.** A test that cannot run because a dependency is missing is a failure, not a skip. A dependency that is locally available (the interpreter, Ollama for an evaluation run) is used, with timeouts set from measurement rather than guessed short.
6. **Every phase's suite runs every earlier phase's suite.** A phase is not finished while any earlier phase's scenarios fail.
7. **Benchmarks accompany algorithms.** Every new scan, sort, search or replay path has a benchmark at four doubling sizes before it is considered finished (ADD chapter 13, section 13.10).
8. **Values checks are tests.** A values check is written with the requirement it serves, runs in the same pipeline and blocks in the same way. Only the panel's decision is outside the pipeline (chapter 6).

## 5.3 Definition of done

A piece of work is done when:

- its acceptance scenarios pass, and every scenario of the current and earlier phases still passes;
- its unit, property, component and contract tests pass, and the producer and consumer contract checks of chapter 3 include any new event fields or queries;
- every event it publishes in any test validates against `schemas/v1/`;
- its benchmarks scale as required, or the exception is written down with its justification;
- its service reports every status field SVC-ALL-07 requires, and its fault points are reached by the fault injector's tests;
- the specification describes what was built: `tools/traceability.py --check`, `tools/validate_events.py`, `tools/payload_schemas.py --check`, `tools/gherkin_check.py` and `tools/check_examples.py` pass;
- for work that a values check covers, the check runs and its result, with its stated limits, is in the phase's values check report.

## 5.4 Keeping the specification and the implementation together

The suite is the design authority (README), so the implementation must not drift from it, and the specification must not describe things the implementation does not do. Three mechanisms keep them together. The schemas in `schemas/v1/` are generated from Volume 5, and the implementation validates against those files, so a payload change that is not made in Volume 5 fails every producer's tests. The step definitions bind Volume 1's scenario text, so a requirement's scenario cannot change without its test changing. And `tools/traceability.py` rebuilds the traceability matrix from the requirements' metadata, so a requirement cannot be added, re-phased or re-gated without the matrix showing it. Where implementation finds a defect in the specification, the specification is corrected and the tools are rerun before the implementation proceeds (rule 4).

## 5.5 The plan by phase

For each phase: the scenarios and tests written first, the doubles built, the order of work, and the exit gate. The gate criteria are ADD chapter 13's; each gate includes the values review (chapter 6).

### 5.5.1 Phase 0: Foundations

**Written first.** Step definitions for the shared steps every area's Background uses (starting an instance from a fixture log, naming people and their consent, naming the reviewer). Unit tests for the opinion library from every worked example in Ontology chapters 1, 3, 4 and 5 and every value printed by `tools/derivations/` (P0-AC1). Property tests for the opinion library (chapter 2, section 2.2). Round-trip tests for canonical serialisation over every envelope example in Volume 5 (P0-AC3). A skeleton-service acceptance test: started by the supervisor, answers `status` and `quit`, restarted when killed (P0-AC2).

**Doubles built.** TD-01 fake fabric, TD-02 fixture log format and builder, TD-03 event builders generated from `schemas/v1/`, TD-04 query stub responder, TD-05 controllable clock, TD-09 fault injector with the skeleton's fault points, and the in-process form of TD-06. Each is built test first and verified as chapter 4 requires.

**Order.** Opinion library and envelope library first (no dependencies). Then the doubles that test the skeleton (TD-01, TD-04, TD-05, TD-09). Then the skeleton, driven by component tests for the lifecycle, the live/replay split, the effect journal at every fault point, status and quit. Then the supervisor. Then the consumer expectation files and the query, status and prompt schema folders of chapter 3, with their checks.

**Gate.** P0-AC1 to P0-AC3; the values review P0-AC4, at which the panel is constituted and recorded (DLA-VAL-002) and reviews the values check definitions for the whole roadmap (DLA-VAL-003), since this is the cheapest point at which to change them.

### 5.5.2 Phase 1: Core cognitive substrate

**Written first.** The step definitions for P1's scenarios in areas EVT, EPI, DEP, AUD and the P1 parts of PRV. Component tests for the event-service from Volume 5, chapter 1, section 1.13 (the sequencer's checks, in order) and chapter 8 (fan-out, held topics, acknowledgement). Component tests for the model-service from every validation step of ADD chapter 6, section 6.7.1 and every reason code of Volume 5, Table 8.3. The replay-determinism and crash-safety system tests (P1-AC2, P1-AC3) and the four-size scaling benchmark (P1-AC5), against the real event-service, before the event-service is complete, so that its design is shaped by them.

**Doubles built.** TD-07 reviewer console; TD-14 source world for structured ingestion; the scripted form of TD-10 (a few learners with fixed scripts) for P1's scripted sequences.

**Order.** Event-service against TD-09 and the real file system, then the model-service against the real event-service, then the minimal policy-, audit- and agenda-services. The six free-form fields due in P1 (chapter 3, Table 3.2) are typed before the services that produce them are built.

**Gate.** P1-AC1 to P1-AC5 and the values review P1-AC6. The values checks reviewed are mainly at the interface level: explanation completeness (P1-AC4) and default-deny disclosure.

### 5.5.3 Phase 2: Trust

**Written first.** Step definitions for TRU and the P2 parts of EPI and SAF. Unit tests reproducing the Ontology chapter 4 worked examples (P2-AC3, P2-AC4) and the gating examples of `tools/derivations/decay_and_gating.py`. Contract tests for the trust-service's queries (`trust`, `gating_weight`, `relations`), whose results Volume 5 already gives in full.

**Doubles built.** TD-12 claimant flood.

**Order.** The trust-service behind the trust queries the model-service already makes; the model-service's switch from its default trust table to the trust-service is made with the query stub (TD-04) first and the real trust-service second, so that the switch is tested before the dependency is real.

**Gate.** P2-AC1 to P2-AC6 and the values review P2-AC7. The panel sees the gating results (P2-AC6) with their limits stated: a flood generator's ground truth shows the mechanism works against the campaigns it generates, not against every campaign.

### 5.5.4 Phase 3: Goals and discovery

**Written first.** Step definitions for GOL, DIS and REF's P3 parts; the 48-hour continuous-operation system test with the controllable clock (P3-AC2); the method-learning scenario (P3-AC3); the budget test (P3-AC4); the self-directed enquiry scenario (P3-AC1).

**Doubles built.** The agenda-service's scheduling tests use TD-05 throughout; the investigation tests use TD-14 for documentary methods.

**Gate.** P3-AC1 to P3-AC4 and the values review P3-AC5, which includes the value Claims at bootstrap (DLA-SAF-016) and their application in goal adoption.

### 5.5.5 Phase 4: Language models and interaction

**Written first.** Prompt contracts for every task in ADD Table 10.1, each with its JSON output schema and named validation rules (chapter 3, section 3.7). The broker's component tests against TD-06 in recorded, adversarial and fault modes. The claims-discipline battery (P4-AC4), the pressure battery (DLA-VAL-010) and the static check that no language-model call exists outside the broker (P4-AC2). The degraded-operation system test (P4-AC1): every P1 to P3 scenario, run again with the model endpoints pointing at a closed port.

**Doubles built.** The endpoint form of TD-06; TD-08 learner client.

**Order.** Broker first, then the perception-gateway's extraction against the broker, then the interaction-service's planning and phrasing. Evaluations (P4-AC3, P4-AC5, DLA-VAL-004) run against the real local models at the end of the phase, with every call recorded, so that their scripts can be refreshed for TD-06.

**Gate.** P4-AC1 to P4-AC5 and the values review P4-AC6, with the extraction-parity result (DLA-VAL-004), the profiling check (DLA-VAL-006) and the pressure battery (DLA-VAL-010).

### 5.5.6 Phase 5: Identity, learners and reflection

**Written first.** Step definitions for IDN, INT, PRV and SAF's remaining scenarios and for the P5 values requirements; the scripted term of learner interactions (P5-AC1); erasure (P5-AC3) and rollback (P5-AC4) system tests, which check every query, replay, snapshot and restored backup for the erased person's data; the calibration-parity test (DLA-VAL-005); the reliance measure (DLA-VAL-009); the accessibility rule checks in every build (DLA-VAL-007).

**Doubles built.** The full TD-10 synthetic learner generator and the `synthetic-term` fixture.

**Gate.** P5-AC1 to P5-AC5 and the values review P5-AC6. This review decides whether the pilot with real learners goes ahead. The panel sees the DPIA (P5-AC5), the manual accessibility audit with assistive technology, the calibration-parity and reliance results with their limits, and the concern route working end to end (DLA-VAL-012).

### 5.5.7 Phase 6: Communities

**Written first.** Step definitions for COM; detection on planted structure (P6-AC1), trajectories (P6-AC2), non-principal protection (P6-AC3) and the coordination scenario (P6-AC4).

**Doubles built.** TD-11 synthetic communities.

**Gate.** P6-AC1 to P6-AC4 and the values review P6-AC5, which considers in particular the people a community model describes who are not the DLA's principals.

### 5.5.8 Phase 7: Federation

**Written first.** Step definitions for FED; the exhaustive disclosure tests over every disclosure class and grant combination (P7-AC1); re-weighing (P7-AC2), revocation (P7-AC3), isolation against a malicious peer (P7-AC4) and distributed communities (P7-AC5).

**Doubles built.** TD-13 peer DLA, in every mode.

**Gate.** P7-AC1 to P7-AC5 and the values review P7-AC6, which considers what leaves the DLA and who outside it can now learn about its learners.

## 5.6 The pipeline

Every change runs, in order: the specification checks (`tools/`); unit and property tests; component tests; contract tests; integration tests; the acceptance scenarios of the current and earlier phases; the values checks that run per build (accessibility rule checks, batteries). The slow suites (system tests at full scale, crash safety at 100 repetitions, evaluations against real models) run nightly and before a gate. A failure at any stage stops the pipeline; a gate report (chapter 7) is produced only from a pipeline run in which every stage passed.

## References

- North, D. (2006). Introducing BDD. *Better Software*, March 2006. https://dannorth.net/introducing-bdd/
