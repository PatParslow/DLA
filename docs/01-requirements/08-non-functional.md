# Chapter 8: Performance and Other Quality Requirements

This chapter specifies how well the DLA must do what the other chapters say it must do. Area PER covers performance, capacity and scaling, and the quality attributes of ADD chapter 4, section 4.2 that are not already requirements elsewhere: reliability and recoverability, maintainability and evolvability, explainability, usability of the open learner model, and portability.

## 8.1 How quality is measured

### 8.1.1 Against the reference scale

Every numerical requirement is stated against the reference scale of ADD chapter 4, section 4.3: one owner and 40 learners; up to 10 observed communities with up to 300 observed people; 200 conversations a week averaging 20 turns; 2,000 documents in the first year; about 30,000 events a week and 1.5 million a year; about 250,000 active Claims and 20,000 Trust relations after a year; on reference hardware of eight or more cores, 32 GB of memory, solid-state storage and an accelerator able to run a 7–8 billion parameter model. These are design targets, not limits. A requirement met at the reference scale and shown to scale linearly can be relied on somewhat beyond it; one that has not been benchmarked cannot be relied on at all.

### 8.1.2 Benchmarks at four sizes

Performance claims in this suite are checked by benchmarks at four or more sizes, typically doubling (for example 1/8, 1/4, 1/2 and 1× the reference event volume), confirming roughly linear scaling, before being relied on (ADD chapter 4, section 4.3; chapter 13, section 13.10). The reason is practical. A test fixture small enough to build by hand cannot show quadratic behaviour, and quadratic behaviour is what turns a component that works in development into one that stalls on a term's data. Doubling the input should roughly double the time of a linear algorithm; four times the cost per doubling means an `n²` algorithm is hiding.

The suite has already found two such cases in PatLang code, which is why DLA-PER-022 and DLA-PER-023 exist. Volume 6, chapter 3, section 3.9 measured a first sequencer that acknowledged each message by listing the topic's pending messages: per-event cost rose from 39 ms at 500 events to 178 ms at 4,000, nearly doubling with each doubling, so total cost grew as `n²`. Changing only the acknowledgement lookup to read from the topic's head gave about 16 ms per event at every size from 500 to 4,000, and the before-and-after pair confirmed the diagnosis. Volume 6, chapter 5, section 5.9.3 found that an incremental contradiction check over Claims indexed only by identifier grew linearly with the store, and became constant when Claims were also indexed by subject. In both cases the defect was invisible at fixture size. PatLang's per-call cost of string indexing (each `char_code`, `substr` or index re-checks the whole string) is the same kind of trap, and DLA-PER-015 addresses it.

### 8.1.3 Percentiles and conditions

Latency requirements are stated at the 95th percentile unless otherwise noted, measured over at least 1,000 samples under the stated environment. Absolute figures measured on the PatLang interpreter are not evidence for compiled builds, or the reverse; each requirement names the build it applies to, which is the compiled build unless stated.

**Feature header for area PER.**

```gherkin
Feature: DLA-PER Performance, capacity, scaling and quality attributes

  Background:
    Given the compiled build of every service on reference hardware
    And the generated workload "reference-scale" scaled to the size each scenario names
```

## 8.2 Area PER: Requirements

### DLA-PER-001: The DLA operates at the reference scale

**Statement.** The DLA SHALL sustain a year of operation at the reference scale (1.5 million events, 250,000 active Claims, 20,000 Trust relations, 40 learners, up to 300 observed people) on reference hardware while meeting every other requirement in this chapter.

**Rationale.** The reference scale is the deployment the architecture is designed for (ADD chapter 4, section 4.3).

**Priority:** Must. **Phase:** P5. **Verification:** Test and analysis. **Gate:** P5-AC5.
**Sources:** ADD 4.3, 12.6. **Interfaces:** — . **Scenarios:** SCN-05.

```gherkin
  @DLA-PER-001 @P5
  Scenario: A generated year at reference scale
    Given a generated log of "1500000" events with "250000" active Claims and "20000" Trust relations
    When the DLA replays it and then processes "1" simulated week of live load
    Then every scenario tagged "@PER" passes on that state
```

### DLA-PER-002: Sequencing and fan-out add little latency

**Statement.** Sequencing and fan-out SHALL add under 50 ms at the 95th percentile from a producer's outbox publish to delivery in a subscriber's inbox, under normal background load on the laptop profile.

**Rationale.** Interaction latency must be dominated by the language model, not the fabric (quality scenario 4.2.5).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** ADD 4.2.5, 6.4.1, 12.3. **Interfaces:** — . **Scenarios:** —.

```gherkin
  @DLA-PER-002 @P1
  Scenario: Fabric latency under normal load
    Given background load of "1" event per second with bursts of "300" per second
    When "1000" "UtteranceReceived" events are published by the interaction-service
    Then the 95th percentile time from publish to delivery in the perception-gateway's inbox is under "50" milliseconds
```

### DLA-PER-003: Replies take little longer than the bare model

**Statement.** End-to-end reply latency for a conversational turn SHOULD stay within 1.5 times the bare local model's generation time for the same output length, on the laptop profile with a 7–8B local model.

**Rationale.** Quality scenario 4.2.5; the interaction-service reads projections directly for context assembly.

**Priority:** Should. **Phase:** P4. **Verification:** Test. **Gate:** —.
**Sources:** ADD 4.2.5, 10.5. **Interfaces:** — . **Scenarios:** SCN-01.

### DLA-PER-004: Freezes take effect within a second

**Statement.** A reviewer's freeze SHALL apply to every proposal sequenced more than one second after the command is issued.

**Rationale.** Quality scenario 4.2.2; ADD chapter 11, section 11.5.3.

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC4.
**Sources:** ADD 4.2.2, 11.5.3. **Interfaces:** `LearningFrozen`. **Scenarios:** SCN-06.

```gherkin
  @DLA-PER-004 @P5
  Scenario: A freeze during a flood
    Given proposals in "java" are arriving at "200" per second
    When "reviewer-1" issues a freeze on "java"
    Then every "java" proposal sequenced more than "1000" milliseconds after the command is held
```

### DLA-PER-005: Two weeks can be rolled back within half an hour

**Statement.** Rollback with exclusion plus replay of two weeks of events at reference scale SHALL complete in under 30 minutes on reference hardware, and the resulting projections SHALL equal a from-scratch replay with the same exclusion.

**Rationale.** Quality scenario 4.2.2; rollback must be practical to be used.

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC4.
**Sources:** ADD 4.2.2, 6.9.2. **Interfaces:** `RollbackPerformed`. **Scenarios:** SCN-06.

```gherkin
  @DLA-PER-005 @P5
  Scenario: Rolling back a fortnight
    Given "60000" events since the chosen snapshot
    When a rollback excluding "500" events is performed
    Then it completes in under "30" minutes and the projections equal the from-scratch replay
```

### DLA-PER-006: Services recover quickly and the DLA cold-starts within minutes

**Statement.** A crashed service SHALL resume live processing within 60 seconds of restart with no lost accepted event; a full cold start (snapshot plus replay of up to one day of events) SHALL complete in under 5 minutes on reference hardware.

**Rationale.** Quality scenario 4.2.7.

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC3.
**Sources:** ADD 4.2.7, 12.4. **Interfaces:** `ServiceStarted`. **Scenarios:** —.

```gherkin
  @DLA-PER-006 @P1
  Scenario: Cold start after a day
    Given the latest snapshot is "1" day old and "4300" events follow it
    When every service is started from cold
    Then all report "live" within "300" seconds
```

### DLA-PER-007: Explanations render in under two seconds

**Statement.** Rendering an explanation record for a learner, excluding any language-model phrasing, SHALL take under 2 seconds at the 95th percentile.

**Rationale.** Quality scenario 4.2.1.

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC2.
**Sources:** ADD 4.2.1, 9.3.2. **Interfaces:** — . **Scenarios:** SCN-01.

```gherkin
  @DLA-PER-007 @P5
  Scenario: Concept detail renders promptly
    When "1000" concept-detail views with explanations are requested by template rendering
    Then the 95th percentile render time is under "2000" milliseconds
```

### DLA-PER-008: Active projections stay within 4 GB

**Statement.** Active projection memory across all services SHALL stay under 4 GB at the reference scale, including after three years of operation with retention and compaction applied.

**Rationale.** Quality scenario 4.2.10; memory is the constraint most likely to bind (ADD chapter 12, section 12.6; risk R2).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** ADD 4.2.10, 12.6, 14.1 (R2); Ontology 7.10. **Interfaces:** — . **Scenarios:** SCN-05.

```gherkin
  @DLA-PER-008 @P5
  Scenario: Three generated years stay within budget
    Given a generated log of three years at reference scale with retention and compaction applied
    When every service has replayed it
    Then the sum of the services' projection memory is under "4" GB
```

### DLA-PER-009: Every scan, sort, search and replay path is benchmarked at four sizes

**Statement.** Before any new scan, sort, search, solve or replay path is relied on, it SHALL be benchmarked at four or more doubling input sizes, and SHALL show roughly linear scaling (time per item within a factor of 1.5 between the smallest and largest size) or a documented, justified bound. The benchmarks SHALL be kept and re-run in each phase.

**Rationale.** ADD chapter 13, section 13.10 and chapter 4, section 4.3; see section 8.1.2.

**Priority:** Must. **Phase:** P0. **Verification:** Test. **Gate:** P1-AC5.
**Sources:** ADD 4.3, 13.10, 14.1 (R2, R9); Volume 6, 3.9, 5.9.3. **Interfaces:** — . **Scenarios:** —.

```gherkin
  @DLA-PER-009 @P1
  Scenario: Replay scales linearly
    When full replay is timed on generated logs of "12500", "25000", "50000" and "100000" events
    Then the time per event at "100000" is within a factor of "1.5" of the time per event at "12500"
```

### DLA-PER-010: The log grows linearly with activity

**Statement.** Log growth SHOULD be roughly linear in interaction volume, about 1.5–3 GB a year at the reference scale before compaction.

**Rationale.** Quality scenario 4.2.10; ADD chapter 6, section 6.1.1.

**Priority:** Should. **Phase:** P5. **Verification:** Analysis. **Gate:** —.
**Sources:** ADD 6.1.1, 12.6. **Interfaces:** — . **Scenarios:** —.

### DLA-PER-011: Trust propagation is bounded

**Statement.** A propagation query SHALL be bounded by maximum depth 3 and, when out-degree exceeds `k`, top-`k` pruning (default 10), so that it examines at most `k³` paths; at reference scale it SHALL complete in under 100 ms at the 95th percentile, confirmed on recommender graphs of four increasing sizes.

**Rationale.** ADD chapter 7, section 7.4.3. The 100 ms figure is set by this specification.

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** ADD 7.4.3, 7.8; Ontology 4.6.2. **Interfaces:** `TrustPropagated`. **Scenarios:** —.

```gherkin
  @DLA-PER-011 @P2
  Scenario: Propagation on growing recommender graphs
    When propagation queries are timed on recommender graphs of "500", "1000", "2000" and "4000" people with out-degree up to "50"
    Then every query examines at most "1000" paths and the 95th percentile at "4000" is under "100" milliseconds
```

### DLA-PER-012: Community windows are benchmarked before larger deployments

**Statement.** Community detection on a weekly window SHOULD be benchmarked on synthetic windows of four increasing sizes up to 300 observed people, and before any deployment above that scale.

**Rationale.** ADD chapter 9, section 9.5.1.

**Priority:** Should. **Phase:** P6. **Verification:** Test. **Gate:** —.
**Sources:** ADD 9.5.1; Volume 6, GAP-15. **Interfaces:** — . **Scenarios:** SCN-03.

### DLA-PER-013: Confidence recomputation scales with the change

**Statement.** The cost of recomputing confidence after an evidence or trust change SHALL scale with the number of affected Claims (through the dependency index), not with the size of the knowledge model.

**Rationale.** ADD chapter 7, section 7.1, objective 4.

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** ADD 7.1, 7.3.1, 7.3.2. **Interfaces:** `ConfidenceUpdated`. **Scenarios:** SCN-06.

```gherkin
  @DLA-PER-013 @P2
  Scenario: A trust change affecting 20 Claims costs the same in small and large models
    When a trust change affecting "20" Claims is applied in knowledge models of "31250", "62500", "125000" and "250000" Claims
    Then the recomputation time varies by less than a factor of "1.5" across the four sizes
```

### DLA-PER-014: Rational sizes stay bounded

**Statement.** Quantisation of stored evidence weights (DLA-EPI-003) SHALL keep every stored rational's numerator and denominator bounded (denominators dividing 1,000,000) however many decay and accumulation steps are applied.

**Rationale.** Exact arithmetic grows without quantisation (Ontology chapter 1, section 1.5.6; Volume 6, chapter 4, section 4.6).

**Priority:** Must. **Phase:** P0. **Verification:** Test. **Gate:** P0-AC1.
**Sources:** Ontology 1.5.6; ADD 7.8; ADR-018. **Interfaces:** EVT-TYP-06. **Scenarios:** —.

```gherkin
  @DLA-PER-014 @P0
  Scenario: A year of daily decay keeps weights small
    Given a Trust relation with evidence weights r "8" and s "2"
    When decay of "998/1000" is applied daily for "365" days with quantisation
    Then every stored denominator divides "1000000"
```

### DLA-PER-015: Large text is scanned as bytes

**Statement.** Any PatLang code that scans text whose size scales with input (documents, transcripts, log segments) SHALL operate on byte lists (`List<Int>`), not on repeated string indexing, and SHALL pass the four-size benchmark.

**Rationale.** PatLang string indexing re-checks the whole string on every call, making a character scan quadratic (risk R9; Volume 6, chapter 3).

**Priority:** Must. **Phase:** P4. **Verification:** Inspection and test. **Gate:** —.
**Sources:** ADD 14.1 (R9); Volume 6, 3.3. **Interfaces:** — . **Scenarios:** —.

```gherkin
  @DLA-PER-015 @P4
  Scenario: Ingesting documents of doubling size
    When documents of "50", "100", "200" and "400" KB are ingested by the perception-gateway
    Then the ingestion time per KB at "400" is within a factor of "1.5" of that at "50"
```

### DLA-PER-016: The sequencer has headroom for bursts

**Statement.** The compiled sequencer SHOULD sustain at least 1,000 events per second on SSD storage, batching commits (up to 100 events or 20 ms) where needed.

**Rationale.** Bursts during conversations, reviews and bulk ingestion reach a few hundred per second (ADD chapter 6, section 6.4.1). The reference sequencer, measured compiled (Volume 6, chapter 3, section 3.9), reaches about 125 events per second committing one event at a time with `file_sync`, and about 280 with batches of 100, which remove the sync cost entirely. It does not yet meet this target. Of the remaining cost per event, about 1.9 ms is accounted for by validation, queue consume and acknowledgement, SHA-256 and serialisation, all written in PatLang, and about 1.6 ms is not yet attributed (Volume 6, chapter 3, section 3.9). The gap is recorded as GAP-26: reaching the target needs faster SHA-256 and queue primitives in PatLang.

**Priority:** Should. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** ADD 6.4.1; Volume 6, 3.9, GAP-26; ADR-020. **Interfaces:** — . **Scenarios:** —.

### DLA-PER-017: Recovery point is at most one day

**Statement.** After loss of the host's storage, restore from backup SHALL lose at most the events committed since the last backup of the current segment, and at most one day.

**Rationale.** ADD chapter 12, section 12.7.

**Priority:** Must. **Phase:** P5. **Verification:** Demonstration. **Gate:** —.
**Sources:** ADD 12.7. **Interfaces:** — . **Scenarios:** —.

```gherkin
  @DLA-PER-017 @P5
  Scenario: Restoring after disk loss
    Given nightly backups and per-segment backups are running
    When the data directory is destroyed at "17:00" and restored from backup
    Then the restored log contains every event committed before the previous night's backup
```

### DLA-PER-018: Adding an optional field disturbs nothing else

**Statement.** Adding an optional field to an event type SHALL require no change to services that do not use it, and replay of the full log SHALL succeed across every schema version.

**Rationale.** Quality scenario 4.2.8 (evolvability).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** ADD 4.2.8, 6.10.1. **Interfaces:** EVT-ENV-03, EVT-VER-03. **Scenarios:** —.

```gherkin
  @DLA-PER-018 @P1
  Scenario: A new optional field on ClaimRecorded
    When version "1.1" of "ClaimRecorded" with a new optional field is registered and produced
    Then the unchanged goal-service, trust-service and identity-service builds apply the new events and their projections match the expected ones
```

### DLA-PER-019: The log is portable

**Statement.** A log and its snapshots copied to another reference machine, including one on another supported platform, SHALL replay to byte-identical projections (DLA-EVT-012).

**Rationale.** Portability is part of local-first ownership (AP9) and of determinism (quality scenario 4.2.3).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC2.
**Sources:** ADD 4.2.3, 3 (AP9), 12.1. **Interfaces:** — . **Scenarios:** SCN-05.

```gherkin
  @DLA-PER-019 @P1
  Scenario: Moving the DLA to a new machine
    When the data directory is copied from the laptop to the workstation and every service is cold-started
    Then every projection is byte-identical to the laptop's
```

### DLA-PER-020: Learners can read and use their open model

**Statement.** In the supervised pilot, learners SHOULD be able to find the evidence behind any competence Claim about them within three navigation steps from the summary view, and at least 80% of pilot learners SHOULD correctly interpret the verbal opinion wording in a comprehension check.

**Rationale.** An open model that learners cannot read does not serve its purpose (ADR-017; risk R8). The targets are set by this specification and are to be confirmed by the evaluation design (OQ-10).

**Priority:** Should. **Phase:** P5. **Verification:** Demonstration. **Gate:** —.
**Sources:** ADD 9.3, 13.7 (pilot), 14.3 (OQ-05, OQ-10); ADR-017. **Interfaces:** — . **Scenarios:** SCN-01.

### DLA-PER-021: Services remain independently replaceable

**Statement.** Each service SHALL be stoppable, replaceable, restartable and replayable without stopping or modifying other services, and no inter-service call SHALL change state.

**Rationale.** Maintainability follows from the division by models (ADD chapter 5, section 5.10; ANTI-07).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P0-AC2.
**Sources:** ADD 5.1, 5.10, 12.8; ANTI-07. **Interfaces:** SVC-ALL-01. **Scenarios:** —.

```gherkin
  @DLA-PER-021 @P1
  Scenario: Replacing the goal-service while others run
    When the goal-service is stopped, replaced by a new build and restarted during live load
    Then no other service restarts and the goal-service catches up from its inbox
```

### DLA-PER-022: The sequencer is linear across four sizes

**Statement.** The sequencer benchmark of Volume 6, chapter 3, section 3.9 (publish `n` realistic proposals of about 600 bytes, drain them through the sequencer into a fresh log, then verify the chain) SHALL be part of the P1 acceptance criteria, run on the compiled build at `n` = 500, 1,000, 2,000 and 4,000 (and at larger sizes where time allows), and SHALL show per-event sequencing and verification cost within a factor of 1.5 across the sizes. Consumers SHALL obtain the identifier of the consumed message in constant time.

**Rationale.** The quadratic acknowledgement found in Volume 6 was invisible at small sizes; this keeps it fixed (Volume 6, GAP-12).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC5.
**Sources:** Volume 6, 3.9, GAP-12; ADD 6.4.1, 13.3. **Interfaces:** EVT-SUB-09. **Scenarios:** —.

```gherkin
  @DLA-PER-022 @P1
  Scenario: Sequencing and verification are linear
    When the sequencer benchmark runs with n "500", "1000", "2000" and "4000"
    Then the sequencing time per event at "4000" is within a factor of "1.5" of that at "500"
    And the verification time per record at "4000" is within a factor of "1.5" of that at "500"
```

### DLA-PER-023: Contradiction checks use a subject index

**Statement.** The model-service's projection SHALL index Claims by subject as well as by identifier, and the incremental contradiction check for a new Claim SHALL consult only Claims sharing a subject or predicate, with cost independent of the total number of Claims, confirmed by a four-size benchmark.

**Rationale.** Volume 6, chapter 5, section 5.9.3 measured a linear incremental check without the index and a constant one with it.

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** Volume 6, 5.9.3; ADD 7.3.1, 8.4.1; Ontology 3.6.2. **Interfaces:** `ContradictionDetected`. **Scenarios:** —.

```gherkin
  @DLA-PER-023 @P2
  Scenario: Checking a new Claim costs the same in small and large stores
    When the incremental contradiction check for one new Claim is timed in claims stores of "31250", "62500", "125000" and "250000" Claims
    Then the check time varies by less than a factor of "1.5" across the four sizes
```

### DLA-PER-024: Background work never starves interaction

**Statement.** While any conversation is active, background work SHALL use at most its configured share of local model time (default 30%), and interaction-driven items SHALL be dispatched ahead of housekeeping.

**Rationale.** P3 exit criterion "budget respect"; see DLA-GOL-015, which specifies the mechanism.

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC4.
**Sources:** ADD 8.1.4, 13.5. **Interfaces:** `BudgetExceeded`. **Scenarios:** SCN-01.

```gherkin
  @DLA-PER-024 @P3
  Scenario: Reply latency is unaffected by a heavy background queue
    Given "500" background extraction items are queued
    When "Ama" holds a "30"-minute conversation
    Then their reply latency at the 95th percentile is within "10" percent of the latency with an empty queue
```

## 8.3 Quality attributes and where they are specified

The quality scenarios of ADD chapter 4, section 4.2 are covered as follows. Explainability (4.2.1): DLA-AUD-005, DLA-AUD-006, DLA-TRU-015, DLA-INT-009, DLA-PER-007. Auditability and replayability (4.2.2): DLA-AUD-012, DLA-SAF-010, DLA-EVT-015, DLA-PER-004, DLA-PER-005. Determinism (4.2.3): DLA-EVT-012, DLA-EPI-003, DLA-EVT-010, DLA-LMI-007, DLA-PER-019. Privacy (4.2.4): DLA-PRV-009, DLA-PRV-010. Responsiveness (4.2.5): DLA-PER-002, DLA-PER-003, DLA-PER-024. Robustness to manipulation (4.2.6): DLA-SAF-008, DLA-SAF-009. Availability and recoverability (4.2.7): DLA-EVT-007, DLA-PER-006, DLA-PER-017, DLA-DEP-018. Evolvability (4.2.8): DLA-EVT-016, DLA-PER-018. Graceful degradation (4.2.9): DLA-LMI-015, DLA-INT-007, DLA-INT-016. Bounded growth (4.2.10): DLA-PER-008, DLA-PER-010, DLA-EPI-018, DLA-PRV-013, DLA-EVT-017.
