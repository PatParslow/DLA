# Chapter 5: Event Log, Deployment and Audit Requirements

This chapter specifies the substrate on which everything else stands. Area EVT covers the event log: its single sequencer, the envelope and its validation, the three categories of event, ownership enforcement, the hash chain, delivery, idempotency, replay, snapshots, rollback, schema evolution and compaction. Area DEP covers how a DLA instance is built, started, supervised, deployed, backed up, restored and upgraded. Area AUD covers instrumentation, the reviewer console, explanation, and the rule that audit is kept apart from cognition.

These requirements come first in the roadmap (phases P0 and P1) because every other requirement is verified through them. A test that Ama's confidence rose after a probe reads the `ConfidenceUpdated` event and its explanation record; a test that a reviewer's freeze took effect reads the `LearningFrozen` event and the held topic; a test that a language model's output did not become state reads provenance in the log. If the log were unreliable, none of those tests would mean anything. Retrofitting the substrate after cognition is built is very costly, which is the first ordering principle of ADD chapter 13.

Volume 5 is the contract that realises most of these requirements at wire level, and the requirements cite its clauses. Where a Volume 5 clause already states a MUST precisely, the requirement here states the system-level property the clause serves and how it is accepted; the clause remains the authority on encoding.

The sequencer's write discipline covers two kinds of failure. DLA-EVT-007 covers a crashed or killed process. DLA-DEP-018 covers an operating-system crash or power loss: every committed record is put on stable storage with PatLang's `file_sync` before it is acknowledged (Volume 6, GAP-25, closed).

## 5.1 Area EVT: Event log, delivery, replay, versioning and retention

### 5.1.1 Scope and approach

Each DLA has one append-only, totally ordered event log, which is its system of record (ADR-004). One sequencer in the event-service is the only writer; each service publishes to its own outbox topic, and the sequencer consumes all outboxes, validates, assigns sequence numbers, appends with a hash chain, and fans events out to subscriber inboxes (ADR-005). Delivery is at least once, consumers are idempotent, and every projection can be rebuilt by replay, which must be deterministic.

The phase P1 exit gate is largely in this area: replay determinism on a 100,000-event log (P1-AC2, DLA-EVT-012), crash safety under 100 random kills during a 10,000-event ingestion (P1-AC3, DLA-EVT-007), explanation completeness (P1-AC4, DLA-AUD-006) and linear scaling (P1-AC5, DLA-PER-009 and DLA-PER-022). The phase P0 gate's round-trip criterion (P0-AC3) is DLA-EVT-006.

**Feature header for area EVT.**

```gherkin
Feature: DLA-EVT Event log, delivery, replay, versioning and retention

  Background:
    Given a DLA instance "dla.pat-01" started from the fixture log "genesis"
    And every service is running in live mode under the supervisor
```

### DLA-EVT-001: One append-only log is the system of record

**Statement.** Each DLA instance SHALL have exactly one event log, numbered from 1, to which events are only ever appended, and every model the DLA maintains SHALL be a projection computed from it. No service SHALL hold durable state that is not derived from the log, apart from its snapshot parts, effect journal and producer counter.

**Rationale.** The log gives memory, explanation, audit, time travel, loose coupling and recoverability as direct properties of storage (ADD chapter 6, section 6.1; AP6).

**Priority:** Must. **Phase:** P1. **Verification:** Inspection and test. **Gate:** P1-AC2.
**Sources:** ADD 6.1, 3 (AP1, AP6); Ontology 1.2, 6.1; ADR-004. **Interfaces:** SVC-ALL-01, SVC-EVS-01. **Scenarios:** SCN-05.

```gherkin
  @DLA-EVT-001 @P1
  Scenario: Discarding every projection loses nothing
    Given the DLA has processed the fixture log "reference-term"
    When every snapshot and in-memory projection is discarded and every service replays from event "1"
    Then every projection equals its value before the discard
```

### DLA-EVT-002: A single sequencer writes the log from per-service outboxes

**Statement.** The event-service SHALL be the only writer of the log; every other service SHALL publish only to its own outbox topic `dla.<service>.outbox` and read only its own inbox `dla.<service>.inbox`; the sequencer SHALL consume all outboxes, rotating the topic list by one position after every consume so that service is round-robin.

**Rationale.** One writer gives total order and avoids the queue's multi-writer race (constraint C5); rotation prevents a busy early topic starving later ones (Volume 6, GAP-11, GAP-12).

**Priority:** Must. **Phase:** P1. **Verification:** Test and inspection. **Gate:** P1-AC3.
**Sources:** ADD 6.4, 6.5.1, 5.1; ADR-005. **Interfaces:** EVT-SUB-01, EVT-SUB-02, SVC-EVS-01. **Scenarios:** —.

```gherkin
  @DLA-EVT-002 @P1 @negative
  Scenario: A busy producer does not starve the others
    Given the perception-gateway's outbox holds "5000" pending messages and the goal-service's outbox holds "1"
    When the sequencer consumes "20" messages
    Then the goal-service's message has been sequenced
```

### DLA-EVT-003: Envelopes are validated in a fixed order and rejects never enter the log

**Statement.** The sequencer SHALL apply the envelope checks of Volume 5, chapter 1, section 1.13 in their fixed order, SHALL reject any failing envelope without assigning a sequence number, and SHALL move it to the producer's rejection topic `dla.<service>.rejected` with the first failing check's reason code, the producer event key and the message's SHA-256.

**Rationale.** Invalid events must never reach the log, because consumers must be able to apply every committed event (EVT-ENV-03).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** ADD 6.4, 6.7.1; Volume 5, 1.13. **Interfaces:** EVT-ENV-02, EVT-ENV-31, EVT-SUB-15. **Scenarios:** —.

```gherkin
  @DLA-EVT-003 @P1 @negative
  Scenario: An outbox message carrying a sequence number is rejected
    Given the model-service publishes a "ClaimRecorded" whose envelope includes a "seq" field
    When the sequencer consumes it
    Then it is moved to "dla.model-service.rejected" with reason "sequencer_field_present"
    And the log head is unchanged
```

### DLA-EVT-004: Only the owner may change an element

**Statement.** The sequencer SHALL reject any state-change event whose producer does not own every element it creates or modifies (reason `not_owner` or `producer_not_permitted`), and SHALL alert the audit-service, because such an event indicates a defect.

**Rationale.** Single ownership keeps authority clear at the domain level (ADD chapter 5, section 5.1, rule 2).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** ADD 5.1, 5.8, 6.3; ANTI-07. **Interfaces:** EVT-ENV-08, EVT-ENV-20, EVT-SUB-13, EVT-SUB-14. **Scenarios:** —.

```gherkin
  @DLA-EVT-004 @P1 @negative
  Scenario: The perception-gateway cannot record a Claim
    Given the perception-gateway publishes a "ClaimRecorded"
    When the sequencer validates it
    Then it is rejected with reason "producer_not_permitted" and the audit-service raises a defect alert
```

### DLA-EVT-005: Observations, proposals and state changes are distinct

**Statement.** Every event SHALL have the category registered for its type. Observations SHALL record what happened and SHALL NOT modify elements except the element-creating `ActivityStarted` and `ResourceIngested`; proposals SHALL NOT create or modify any element; every proposal SHALL receive exactly one fate in the log (accepted by a state change naming it as causation, or `ProposalRejected`).

**Rationale.** Recording proposals as events gives a complete record of what was suggested, uniform freeze control and decoupling (ADD chapter 6, section 6.3.1).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P4-AC2.
**Sources:** ADD 6.3, 6.3.1; AP6, AP8. **Interfaces:** EVT-ENV-18, EVT-ENV-19, EVT-EPI-01, EVT-OBS-12. **Scenarios:** SCN-06.

```gherkin
  @DLA-EVT-005 @P1
  Scenario: Every proposal in a term has exactly one fate
    Given the DLA has processed the fixture log "reference-term"
    When every proposal event is matched with the events naming it as causation
    Then each proposal has exactly one accepting state change or one "ProposalRejected", or is held under an active freeze
```

### DLA-EVT-006: Records are canonical and hash-chained

**Statement.** Every record SHALL be stored as one line of canonical JSON, with `prev_hash` the SHA-256 of the previous record's exact bytes (sixty-four zeros for record 1). Serialising, parsing and re-serialising any envelope fixture SHALL give identical bytes. A verification pass SHALL report a chain break at any record not accounted for by an `ErasureCompleted` repair record.

**Rationale.** Canonical bytes make hashes and signatures reproducible; the chain makes tampering detectable (ADD chapter 6, section 6.1.1).

**Priority:** Must. **Phase:** P0. **Verification:** Test. **Gate:** P0-AC3.
**Sources:** ADD 6.1.1, 6.9.3, 11.2; Volume 6, 3 (canonical writer), GAP-05. **Interfaces:** EVT-ENV-04, EVT-ENV-06, EVT-ENV-21, EVT-ENV-22, EVT-ENV-23. **Scenarios:** SCN-06.

```gherkin
  @DLA-EVT-006 @P0
  Scenario: Canonical serialisation round-trips
    Given every envelope fixture of Volume 5
    When each is serialised, parsed and serialised again
    Then the two serialisations are byte-identical

  @DLA-EVT-006 @P1 @negative
  Scenario: Editing a committed record is detected
    Given a closed segment containing record "1834"
    When one byte of record "1834"'s payload is changed on disk
    Then the verification pass reports a chain break at record "1835"
```

### DLA-EVT-007: No acknowledged event is lost or duplicated when a process crashes

**Statement.** The sequencer SHALL append and commit before acknowledging an outbox message, SHALL de-duplicate redeliveries by producer event key, and on restart SHALL commit a complete valid trailing record beyond `head` and truncate an incomplete one, so that every acknowledged message corresponds to exactly one committed event. Killing the event-service at random points during a 10,000-event ingestion, repeated 100 times, SHALL lose no acknowledged event and duplicate none.

**Rationale.** This is the P1 exit criterion "crash safety". Its scope is process failure; durability across power loss is DLA-DEP-018.

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC3.
**Sources:** ADD 6.4, 4.2.7, 13.3; Volume 6, 3, GAP-25. **Interfaces:** EVT-ENV-16, EVT-ENV-17, SVC-EVS-03. **Scenarios:** —.

```gherkin
  @DLA-EVT-007 @P1
  Scenario: One hundred random kills during ingestion
    Given a generator that publishes "10000" structured Claim proposals
    When the event-service is killed at "100" random points and restarted each time
    Then every acknowledged outbox message corresponds to exactly one committed event
    And no producer event key occurs twice in the log
```

### DLA-EVT-008: Producers persist counters before use

**Statement.** Every producer SHALL persist its next counter value durably before publishing the event that uses the current value, and SHALL start a new epoch if it cannot establish that its counter state is current; a re-published event SHALL have byte-identical producer-set fields under the same key.

**Rationale.** Producer keys are what make de-duplication sound (Volume 5, chapter 1, section 1.6).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC3.
**Sources:** ADD 6.4; Volume 5, 1.6. **Interfaces:** EVT-ENV-16, EVT-ENV-17. **Scenarios:** —.

```gherkin
  @DLA-EVT-008 @P1 @negative
  Scenario: A reused key with different content is reported
    Given the model-service re-publishes a key already committed with a different payload
    When the sequencer processes it
    Then it is not appended and a "key_reuse_conflict" is reported on the rejection topic
```

### DLA-EVT-009: Delivery is ordered, at least once, and consumption is idempotent

**Statement.** The event-service SHALL deliver each committed event to every subscriber's inbox in sequence order, completing fan-out of event `n` before event `n + 1`; consumers SHALL record the highest sequence number applied, skip and acknowledge any event at or below it, and SHALL NOT acknowledge an inbox message before applying it.

**Rationale.** At-least-once delivery plus idempotent consumers gives effectively-once application without cross-service transactions (ADD chapter 6, section 6.5.2).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC3.
**Sources:** ADD 6.5.2, 6.5.3. **Interfaces:** EVT-SUB-03, EVT-SUB-07, EVT-SUB-08, EVT-SUB-09. **Scenarios:** —.

```gherkin
  @DLA-EVT-009 @P1
  Scenario: A redelivered event is applied once
    Given the goal-service has applied event "5120"
    When event "5120" is delivered to its inbox again after a sequencer restart
    Then the goal-service acknowledges it without changing its projection
```

### DLA-EVT-010: Identifiers are deterministic

**Statement.** Every element identifier SHALL be `<dla-id>/<kind>/<seq>` with `seq` the ten-digit sequence number of the creating event; producers SHALL refer to elements an event creates by `@self` or `@self:<kind>` placeholders, which the sequencer SHALL NOT rewrite; an event SHALL create at most one element of each kind; and no identifier or state-affecting choice SHALL depend on a random value.

**Rationale.** Replaying the same log must produce the same identifiers (ADR-015).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC2.
**Sources:** Ontology 1.3, 1.3.1, 1.3.2; ADD 6.2; ADR-015. **Interfaces:** EVT-ENV-13, EVT-ENV-14, EVT-ENV-15. **Scenarios:** —.

```gherkin
  @DLA-EVT-010 @P1
  Scenario: A Claim's identifier is the sequence number of its recording event
    When the model-service's "ClaimRecorded" is committed as event "1834"
    Then the Claim's identifier is "dla.pat-01/claim/0000001834"
    And replaying the log gives the same identifier
```

### DLA-EVT-011: Replay has no side effects and reuses recorded outputs

**Statement.** In replay mode a service SHALL update its projections only: it SHALL send no message, call no language model, perform no fetch and emit no event. Language-model outputs SHALL be taken from the recorded `ModelCallCompleted`, never regenerated.

**Rationale.** This is what makes replay deterministic although language models are not (ADD chapter 6, section 6.5.3).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC2, P4-AC1.
**Sources:** ADD 6.5.3, 10.4.2; ADR-004, ADR-009. **Interfaces:** EVT-SUB-20, EVT-VER-10, SVC-MBR-03. **Scenarios:** SCN-06.

```gherkin
  @DLA-EVT-011 @P4 @negative
  Scenario: Replay never calls Ollama or resends replies
    Given a log with "200" "ModelCallCompleted" and "150" "ResponseDelivered" events
    When the model broker and interaction-service are rebuilt by service replay with Ollama's request counter at "0"
    Then Ollama's request counter is still "0"
    And no message is delivered to any person during the replay
```

### DLA-EVT-012: Replay is deterministic across machines

**Statement.** A full replay of a log SHALL produce projections byte-identical to the live projections (excluding fields defined as host-local), on the same machine and on a different machine. This SHALL be demonstrated on a 100,000-event generated log.

**Rationale.** Correctness, rollback and audit all assume replay determinism (risk R11). This is the P1 exit criterion "replay determinism".

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC2.
**Sources:** ADD 4.2.3, 6.9.1, 13.3; Ontology 1.11; ADR-018, ADR-015. **Interfaces:** EVT-SUB-21. **Scenarios:** SCN-05.

```gherkin
  @DLA-EVT-012 @P1
  Scenario: A 100,000-event log replays byte-identically on another machine
    Given a generated log of "100000" events processed live on machine "A"
    When the log is copied to machine "B" and fully replayed
    Then every serialised projection on "B" is byte-identical to the live projection on "A"
```

### DLA-EVT-013: Past states can be recovered and services rebuilt individually

**Statement.** The event-service SHALL support full replay, service replay (one service's projections) and point-in-time replay into a separate read-only workspace, without affecting live processing.

**Rationale.** History views, investigation of past decisions and bug fixes in one service's apply functions all depend on these (ADD chapter 6, section 6.9.1).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** ADD 6.9.1, 9.3.1, 12.8. **Interfaces:** SVC-ALL-02. **Scenarios:** SCN-01.

```gherkin
  @DLA-EVT-013 @P1
  Scenario: What did the DLA believe about Ama on 1 November?
    Given the DLA has processed events up to "2027-03-01"
    When a point-in-time replay to the last event of "2026-11-01" is run in a workspace
    Then the workspace's confidence for "understands(person/ama, concept/recursion)" is the value live on "2026-11-01"
    And the live projections are unchanged
```

### DLA-EVT-014: Snapshots are coordinated, verified and retained

**Statement.** Snapshots SHALL be taken by the protocol `SnapshotRequested` at `s`, one `SnapshotPartWritten` per service with its file hash, then `SnapshotTaken` listing all parts and hashes; daily by default, before compaction and erasure, and on reviewer request. The last 14 daily and 12 weekly snapshots, and any referenced by a rollback or compaction, SHALL be retained. A snapshot SHALL never be the system of record.

**Rationale.** Snapshots keep start-up fast and give rollback points (ADD chapter 6, section 6.8.2).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** ADD 6.8.2, 4.2.7. **Interfaces:** `SnapshotRequested`, `SnapshotPartWritten`, `SnapshotTaken`. **Scenarios:** SCN-06.

```gherkin
  @DLA-EVT-014 @P1
  Scenario: A daily snapshot has a part from every service
    When the agenda dispatches the daily "snapshot" item
    Then the log contains "SnapshotRequested", one "SnapshotPartWritten" per running service and a "SnapshotTaken" listing every part's hash
```

### DLA-EVT-015: Rollback with exclusion re-derives consequences and deletes nothing

**Statement.** On a signed reviewer command, the DLA SHALL roll back to a chosen snapshot `s` with optional exclusion rules (by source, producer, correlation identifier or sequence range): record `RollbackPerformed` at the head `h`, restore every service from `s`, replay `s + 1 .. h − 1` treating excluded events as never accepted, and resume. No event SHALL be deleted; the resulting projections SHALL equal a from-scratch replay with the same exclusions.

**Rationale.** Rollback undoes a poisoning episode while keeping the history of what happened and that it was undone (ADD chapter 6, section 6.9.2). This is the P5 exit criterion "rollback".

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC4.
**Sources:** ADD 6.9.2, 11.5.3, 4.2.2; ADR-014. **Interfaces:** `RollbackRequested`, `RollbackPerformed`; EVT-OBS-09, EVT-ENV-24. **Scenarios:** SCN-06.

```gherkin
  @DLA-EVT-015 @P5
  Scenario: A poisoning episode is rolled back with exclusion
    Given the fixture log "poisoning-episode" in which accounts "forum-user-40" to "forum-user-49" contributed between events "41000" and "43500"
    When the reviewer rolls back to the snapshot at "40800" excluding producer contributions from those accounts
    Then the resulting projections equal a from-scratch replay excluding those accounts' events
    And the excluded events remain in the log, marked by the "RollbackPerformed" record
```

### DLA-EVT-016: Schemas evolve by registration and upcasting, never by rewriting

**Statement.** Adding an optional field SHALL be a minor version; any other change SHALL be a major version registered by `SchemaVersionRegistered` with a pure upcaster; stored events SHALL never be rewritten for versioning. A fixture log containing every registered version of every event type SHALL replay through every service's current build.

**Rationale.** A log that lives for years outlives its first schemas (ADD chapter 6, section 6.10.1; quality scenario 4.2.8).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** ADD 6.10.1, 4.2.8, 12.8. **Interfaces:** `SchemaVersionRegistered`; EVT-VER-01 to EVT-VER-15. **Scenarios:** SCN-05.

```gherkin
  @DLA-EVT-016 @P1
  Scenario: Every historical version replays
    Given the fixture log "all-versions" containing every registered version of every event type
    When it is replayed through the current build of every service
    Then replay completes without a poison-event halt and the projections match the fixture's expected projections
```

### DLA-EVT-017: Compaction keeps every live value explainable

**Statement.** Compaction SHOULD replace the payloads of eligible events (expired ephemeral content, routine decay reviews) with digests after a snapshot at the compaction point, and SHALL NOT compact any event that a non-retired element's provenance or explanation record references.

**Rationale.** Bounded growth without loss of explainability (Ontology chapter 7, section 7.11; ANTI-11).

**Priority:** Should. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 7.11, 7.10; ADD 6.10.2. **Interfaces:** `RetentionApplied`; EVT-OBS-10. **Scenarios:** —.

### DLA-EVT-018: Fan-out follows the subscription table, holds, and never leaks sensitive events

**Statement.** The event-service SHALL route events by the subscription table and routing rules of Volume 5, chapter 8; SHALL divert in-scope proposals to `dla.<service>.held` while a freeze is active, deterministically from the log; and SHALL NOT deliver any event of disclosure `sensitive` to the model-broker-service, the federation-gateway or the perception-gateway, whatever the table says.

**Rationale.** Routing is where freeze and the most important disclosure boundary are enforced uniformly (ADD chapter 6, section 6.7.2).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** ADD 6.5.1, 6.7.2; Ontology 1.8. **Interfaces:** EVT-SUB-03 to EVT-SUB-06, EVT-SUB-10 to EVT-SUB-12, EVT-TYP-12, EVT-LPF-07. **Scenarios:** SCN-06.

```gherkin
  @DLA-EVT-018 @P1 @negative
  Scenario: A sensitive event never reaches the model broker
    Given the subscription table lists the model-broker-service for an event type
    When an event of that type with disclosure "sensitive" is committed
    Then it is not delivered to "dla.model-broker-service.inbox"
```

### DLA-EVT-019: External effects are journalled with idempotency keys

**Statement.** Every external effect (delivering a message, calling a language model, fetching a page) SHALL carry an idempotency key `<causing event id>#<effect index>`, and the service SHALL write the journal entry `intended` durably before the effect and `done` after it, checking the journal before acting.

**Rationale.** A crash between an effect and its recording event must not repeat the effect in the common case (ADD chapter 6, section 6.5.4).

**Priority:** Must. **Phase:** P4. **Verification:** Test. **Gate:** —.
**Sources:** ADD 6.5.4. **Interfaces:** EVT-SUB-16, EVT-SUB-17. **Scenarios:** —.

```gherkin
  @DLA-EVT-019 @P4 @negative
  Scenario: A reply is not sent twice after a crash
    Given the interaction-service delivered a reply to "Ben" and crashed before publishing "ResponseDelivered"
    When it restarts and re-processes the causing event
    Then the effect journal shows the delivery "done" and the reply is not sent again
```

### DLA-EVT-020: Request and response are event pairs; reads are recorded

**Statement.** Interactions that need another service to act SHALL be pairs of events (for example `ModelCallRequested` and `ModelCallCompleted`), never direct calls. Read-only queries of another service's projection SHALL change nothing, and a decision based on one SHALL record it in `provenance.reads` with its `as_of` sequence number.

**Rationale.** Every call, its inputs and outputs are in the log; synchronous reads stay replayable (ADD chapter 6, section 6.6).

**Priority:** Must. **Phase:** P1. **Verification:** Test and inspection. **Gate:** —.
**Sources:** ADD 6.6, 5.1; AP6; ANTI-07. **Interfaces:** EVT-TYP-08, SVC-ALL-03 to SVC-ALL-06. **Scenarios:** —.

```gherkin
  @DLA-EVT-020 @P1 @negative
  Scenario: No service changes another's state by a call
    Given the build's static checks
    When every inter-service call site is inspected
    Then each is a read-only query naming a query of Volume 5, chapter 9, and no call site publishes to another service's topics
```

### DLA-EVT-021: Divergence is caught nightly

**Statement.** The event-service SHALL run a nightly verification replay of the previous day's events from the prior snapshot into a workspace and compare the result with the live projections, reporting any difference to the audit-service with the first diverging event.

**Rationale.** The backstop for every failure that breaks determinism (ADD chapter 7, section 7.8).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC2.
**Sources:** ADD 7.8, 14.1 (R11), 8.1.1. **Interfaces:** EVT-SUB-21. **Scenarios:** SCN-05.

```gherkin
  @DLA-EVT-021 @P1
  Scenario: A wall-clock dependency is caught
    Given a test build of the trust-service that decays with the wall clock instead of occurred_at
    When the nightly verification replay runs
    Then the audit-service raises a divergence alert naming the first diverging event
```

### DLA-EVT-022: A poison event halts the consumer; it is never skipped

**Statement.** A consumer whose apply function fails on a committed event SHALL stop applying events, SHALL NOT acknowledge the event, SHALL publish `ServiceStopped` with reason `poison-event` and the failing sequence number, and SHALL resume only by a corrected build started by service replay.

**Rationale.** Skipping an event would make the projection silently wrong for ever.

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** ADD 6.8.1; Volume 5, 8. **Interfaces:** `ServiceStopped`; EVT-OBS-08, EVT-SUB-18, EVT-SUB-19, SVC-ALL-08. **Scenarios:** —.

```gherkin
  @DLA-EVT-022 @P1 @negative
  Scenario: The goal-service halts on an event it cannot apply
    Given a test build of the goal-service whose apply function fails on "GoalRevised"
    When a "GoalRevised" is delivered
    Then the goal-service publishes "ServiceStopped" with reason "poison-event" and stops applying events
    And its watermark is below the failing event's sequence number
```

### DLA-EVT-023: Order is by sequence; time is for decay, expiry and scheduling

**Statement.** Ordering SHALL always be by sequence number. `occurred_at` SHALL be set by the producer and SHALL NOT exceed `recorded_at` by more than 60,000 ms; `recorded_at` SHALL be non-decreasing along the log; time-dependent computations (decay, expiry) SHALL use event timestamps, never the wall clock at processing time.

**Rationale.** Timestamps from host clocks are for humans and for decay; order from the sequencer is for correctness (Ontology chapter 1, section 1.10).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC2.
**Sources:** Ontology 1.10; ADD 7.4.1. **Interfaces:** EVT-ENV-29, EVT-ENV-30, SVC-TRU-01. **Scenarios:** —.

```gherkin
  @DLA-EVT-023 @P1
  Scenario: A clock stepping backwards does not reorder the log
    Given the host clock is stepped back "5" minutes during ingestion
    When the next events are sequenced
    Then their recorded_at values are not lower than the previous record's
```

### DLA-EVT-024: Records are bounded in size; large content goes to blobs

**Statement.** A record's canonical encoding SHALL NOT exceed 65,536 bytes (262,144 for model-call, escalation and federated-message events); larger content, or content with different retention, SHALL be stored as a content-addressed blob written and verified before the referring event is published.

**Rationale.** Bounded records keep segments and replay predictable and let personal text be retained differently from metadata (Volume 5, chapter 1, section 1.10).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** ADD 6.1.1, 11.4.2. **Interfaces:** EVT-ENV-27, EVT-ENV-28. **Scenarios:** —.

```gherkin
  @DLA-EVT-024 @P1 @negative
  Scenario: An oversized observation is rejected
    When the perception-gateway publishes an "UtteranceReceived" of "70000" bytes with the text inline
    Then it is rejected with reason "too_large"
```

### DLA-EVT-025: Reviewer commands and other signed events are verified before sequencing

**Statement.** The events Volume 5 lists as signed (freeze and unfreeze, held-proposal release and discard, rollback requests, reviewer decisions, audit-service escalation decisions, the DLA's own attestations and federated messages) SHALL carry an Ed25519 signature over the specified signing input, and the sequencer SHALL verify it and the signer's authority before sequencing, rejecting otherwise.

**Rationale.** Commands that change what the DLA learns must be attributable to an authorised person (ADD chapter 11, section 11.3.2).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC4.
**Sources:** ADD 11.3.2, 6.2. **Interfaces:** EVT-ENV-24, EVT-ENV-25, EVT-ENV-26, SVC-AUD-01. **Scenarios:** SCN-06.

```gherkin
  @DLA-EVT-025 @P5 @negative
  Scenario: An unsigned freeze command is rejected
    When a "LearningFrozen" without a signature is published to the audit-service's outbox
    Then the sequencer rejects it with reason "signature_invalid"
```

## 5.2 Area DEP: Deployment, operation, backup and recovery

### 5.2.1 Scope and approach

A DLA instance is fourteen service processes (fifteen with the federation-gateway), a supervisor, Ollama, optionally an isolated runner and a transport bridge, and one data directory (ADD chapter 12). The requirements in this area fix how it is built and started, how failures are handled, how it is reached, how it is backed up and restored, and how it is upgraded. Deployment profiles (laptop, workstation, multi-machine, federation) differ in which optional units are present, not in the services' behaviour.

**Feature header for area DEP.**

```gherkin
Feature: DLA-DEP Deployment, operation, backup and recovery

  Background:
    Given a DLA instance "dla.pat-01" installed in the workstation profile
    And the supervisor is running
```

### DLA-DEP-001: Each service is its own PatLang executable under a supervisor

**Statement.** Each service SHALL be a separate PatLang program compiled with the v2 toolchain, with no shared mutable memory with other services, started and watched by a PatLang supervisor.

**Rationale.** Independent restart, replay and, later, placement (ADD chapter 5, section 5.1, rule 4; ADR-011).

**Priority:** Must. **Phase:** P0. **Verification:** Inspection. **Gate:** P0-AC2.
**Sources:** ADD 12.1, 5.1; ADR-011. **Interfaces:** SVC-ALL-01. **Scenarios:** —.

```gherkin
  @DLA-DEP-001 @P0
  Scenario: The build produces one executable per service
    When the build scripts run
    Then they produce one executable for each of the fourteen services and one for the supervisor
```

### DLA-DEP-002: Services listen on localhost; remote access is through an authenticating bridge

**Statement.** Every DLA service SHALL listen on 127.0.0.1. Only the interaction-service and the federation-gateway MAY declare `tcp_allow_incoming()`, and only when the deployment configuration names an external port for them. No listener on another address SHALL carry personal data unencrypted. Remote access by learners, the owner and the reviewer SHALL pass through the transport bridge, which terminates TLS and authenticates each request before forwarding it with an authenticated principal identifier.

**Rationale.** PatLang binds another address only for a program that declares it, so the declaration can be checked in the source; PatLang's TLS server is too slow to face browsers directly (Volume 6, GAP-28); and unauthenticated access to learner data must be impossible (constraint C3; ADD chapter 11, section 11.3).

**Priority:** Must. **Phase:** P4. **Verification:** Test and inspection. **Gate:** —.
**Sources:** ADD 11.3.1, 11.3.2, 12.3, 12.5.2; Volume 6, GAP-01, GAP-02, GAP-04, GAP-28; ADR-019. **Interfaces:** — . **Scenarios:** SCN-01.

```gherkin
  @DLA-DEP-002 @P4 @negative
  Scenario: An unauthenticated remote request is refused
    Given the bridge is running on the workstation
    When a request from another machine without credentials asks for Ama's learner model view
    Then the bridge refuses it and nothing is forwarded to the interaction-service

  @DLA-DEP-002 @P4 @negative
  Scenario: Only two services may declare incoming connections
    Given the sources of every DLA service
    When the build check scans them for "tcp_allow_incoming"
    Then it finds the call only in the interaction-service and the federation-gateway
    And each call is guarded by a configured external port
```

### DLA-DEP-003: Start-up is ordered and nothing is served half-rebuilt

**Statement.** The supervisor SHALL start services in the dependency order of ADD chapter 12, section 12.4, waiting for each stage to report `live` before starting the next; each service SHALL load its snapshot, replay to the head in replay mode, and only then go live.

**Rationale.** The interaction-service must never serve a learner model view from a half-rebuilt projection (ADD chapter 12, section 12.4).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P0-AC2.
**Sources:** ADD 12.4, 6.5.3. **Interfaces:** `ServiceStarted`; SVC-ALL-02. **Scenarios:** —.

```gherkin
  @DLA-DEP-003 @P5 @negative
  Scenario: No view is served during replay
    Given the identity-service is replaying after a restart
    When "Ama" requests their summary view
    Then the request is answered with "starting" and no learner-model content
```

### DLA-DEP-004: Dead services are restarted; busy ones are not killed

**Statement.** The supervisor SHALL restart a service whose process has died, with exponential backoff and an alert after three restarts in ten minutes, and SHALL report a live process that does not answer status to the audit-service as unresponsive rather than kill it.

**Rationale.** A long replay may be legitimately busy; killing it would turn slowness into failure (ADD chapter 12, section 12.4).

**Priority:** Must. **Phase:** P0. **Verification:** Test. **Gate:** P0-AC2.
**Sources:** ADD 12.4, 13.2. **Interfaces:** `ServiceStarted`, `ServiceStopped`. **Scenarios:** —.

```gherkin
  @DLA-DEP-004 @P0
  Scenario: A killed skeleton service is restarted
    Given a skeleton service started by the supervisor answers "status"
    When its process is killed
    Then the supervisor restarts it and it answers "status" again

  @DLA-DEP-004 @P0
  Scenario: Repeated crashes raise an alert
    When the same service dies "3" times within "10" minutes
    Then the audit-service shows a restart alert for it
```

### DLA-DEP-005: Each service answers status and quit

**Statement.** Every service SHALL implement the PatLang signals lifecycle: claim a port, announce in the task registry, answer `status` with its state, answer `quit` with a clean shutdown. A service without a working status interface SHALL NOT be deployed.

**Rationale.** Instrumentation is release-blocking (modelling-the-self safety requirement 3; ADD chapter 11, section 11.7.1). See also DLA-AUD-001.

**Priority:** Must. **Phase:** P0. **Verification:** Test. **Gate:** P0-AC2.
**Sources:** ADD 11.7.1, 12.3, 13.2. **Interfaces:** SVC-ALL-07. **Scenarios:** —.

```gherkin
  @DLA-DEP-005 @P0
  Scenario: Quit shuts a service down cleanly
    Given the goal-service is live
    When it is sent "quit"
    Then it acknowledges every applied inbox message, publishes "ServiceStopped" with reason "quit" and exits
```

### DLA-DEP-006: Storage is laid out and protected as specified

**Statement.** The data directory SHOULD follow the layout of ADD chapter 12, section 12.2; only the DLA's service account SHALL be able to write `data/`, and `data/keys/` SHALL be readable only by the event-service and the federation-gateway.

**Rationale.** File-system permissions are part of service authentication and log integrity (ADD chapter 11, section 11.3.2).

**Priority:** Should. **Phase:** P1. **Verification:** Inspection. **Gate:** —.
**Sources:** ADD 12.2, 11.3.2. **Interfaces:** — . **Scenarios:** —.

### DLA-DEP-007: The laptop profile works fully offline

**Statement.** In the laptop profile with escalation disabled, the DLA SHALL perform every function in this specification except escalation, remote access and federation, with no network access beyond localhost.

**Rationale.** Local-first operation (constraint C6; AP9; ADR-010).

**Priority:** Must. **Phase:** P4. **Verification:** Demonstration and test. **Gate:** —.
**Sources:** ADD 12.5.1, 1.6 (C6); AP9; ADR-010. **Interfaces:** — . **Scenarios:** SCN-01.

```gherkin
  @DLA-DEP-007 @P4
  Scenario: A term's conversations run with the network disconnected
    Given the laptop profile with escalation disabled and the network adapter disconnected
    When the fixture conversations "reference-week" are replayed through the conversational interface in live mode
    Then every acceptance scenario tagged "@P1", "@P2", "@P3" and "@P4" except escalation scenarios passes
```

### DLA-DEP-008: Backups are incremental, nightly and verified

**Statement.** The DLA SHALL back up closed log segments as they close, and nightly the current segment, `head`, the latest snapshots and configuration, with keys backed up separately and encrypted; each backup run SHALL verify the hash chain of what it copied.

**Rationale.** Recovery point of at most one day, typically much less (ADD chapter 12, section 12.7).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** ADD 12.7. **Interfaces:** — . **Scenarios:** —.

```gherkin
  @DLA-DEP-008 @P5
  Scenario: A closed segment is backed up when it closes
    When segment "segment-0000040001.evl" closes
    Then a verified copy exists in the backup location before the next nightly run
```

### DLA-DEP-009: Restores re-apply erasures before the DLA resumes

**Statement.** A restore SHALL restore the data directory, verify the chain, apply the erasure register so that every erasure performed after the backup is re-applied, and only then start services.

**Rationale.** A backup must never bring an erased person's data back (ADD chapter 11, section 11.4.4, step 7).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC3.
**Sources:** ADD 12.7, 11.4.4. **Interfaces:** `ErasureCompleted`. **Scenarios:** —.

```gherkin
  @DLA-DEP-009 @P5 @negative
  Scenario: Restoring last week's backup does not restore Eli
    Given a backup taken before Eli's erasure was completed
    When the backup is restored
    Then the erasure register is applied before any service starts
    And no query or replay yields Eli's personal data
```

### DLA-DEP-010: Disaster recovery is rehearsed termly

**Statement.** A restore into a separate directory followed by a full verification replay SHOULD be performed at least termly and its result recorded.

**Rationale.** An unrehearsed restore is a hope, not a procedure (ADD chapter 12, section 12.7).

**Priority:** Should. **Phase:** P5. **Verification:** Demonstration. **Gate:** —.
**Sources:** ADD 12.7. **Interfaces:** — . **Scenarios:** —.

### DLA-DEP-011: Upgrades are recorded and projection changes are re-derived

**Statement.** Every upgrade SHALL be recorded as an operational Claim about the DLA's configuration. A change to a service's apply functions SHALL discard that service's incompatible snapshots and replay, with differences from the old projections reviewed; event schema changes SHALL register the new version and upcaster before producers or consumers are deployed.

**Rationale.** Which code and policy produced which events must be knowable (ADD chapter 12, section 12.8).

**Priority:** Should. **Phase:** P1. **Verification:** Inspection. **Gate:** —.
**Sources:** ADD 12.8, 6.10.1. **Interfaces:** `SchemaVersionRegistered`; EVT-VER-05, EVT-VER-07. **Scenarios:** SCN-05.

### DLA-DEP-012: Changing the local model does not change the past

**Statement.** Changing a contract's routed local model SHOULD be a configuration event; past calls SHALL keep their recorded outputs, and reliability statistics SHALL be kept per model.

**Rationale.** The effect of a model change must be visible and must not disturb replay (ADD chapter 10, section 10.7).

**Priority:** Should. **Phase:** P4. **Verification:** Test. **Gate:** —.
**Sources:** ADD 10.7, 12.8. **Interfaces:** `ModelCallCompleted`. **Scenarios:** —.

### DLA-DEP-013: Off-host language models on untrusted networks use a TLS bridge pair

**Statement.** When Ollama runs on another host across a network not under the operator's control, the model broker SHOULD reach it only through a local forwarder tunnelled over TLS, never by plain HTTP.

**Rationale.** Ollama's API is unencrypted HTTP (ADD chapter 12, section 12.5.3).

**Priority:** Should. **Phase:** P4. **Verification:** Inspection. **Gate:** —.
**Sources:** ADD 12.5.3. **Interfaces:** — . **Scenarios:** —.

### DLA-DEP-014: The isolated runner is a separate account with operating-system limits

**Statement.** Where Methods run code, the deployment SHALL include an isolated runner under a separate operating-system account with no access to the DLA's data directories, a temporary working directory, no network, and CPU, memory and time limits enforced by the operating system.

**Rationale.** PatLang has no sandbox (constraint C4; Volume 6, GAP-16).

**Priority:** Must. **Phase:** P3. **Verification:** Inspection and test. **Gate:** —.
**Sources:** ADD 11.5.4, 12.1, 12.2. **Interfaces:** — . **Scenarios:** SCN-02.

```gherkin
  @DLA-DEP-014 @P3 @negative
  Scenario: A runner program cannot read the log
    When a program run by the isolated runner tries to open "data/log/head"
    Then the operating system denies access and the runner reports the program's error output only
```

### DLA-DEP-015: The fabric polls quickly when active and backs off when idle

**Statement.** Services MAY poll their inbox topics at about 20 ms when active, backing off to about 500 ms when idle.

**Rationale.** The file-based fabric's latency stays within the responsiveness target at negligible CPU (ADD chapter 12, section 12.3).

**Priority:** Could. **Phase:** P1. **Verification:** Analysis. **Gate:** —.
**Sources:** ADD 12.3, 4.2.5. **Interfaces:** — . **Scenarios:** —.

### DLA-DEP-016: Builds are tested on every platform they are used on

**Statement.** Native Windows x64 builds SHALL be the reference; WebAssembly and Linux builds SHOULD be used only after passing the same acceptance scenarios.

**Rationale.** Determinism across machines is a requirement; it must be checked, not assumed, across platforms (ADD chapter 12, section 12.1).

**Priority:** Should. **Phase:** P0. **Verification:** Test. **Gate:** —.
**Sources:** ADD 12.1. **Interfaces:** — . **Scenarios:** —.

### DLA-DEP-017: Services that share the fabric share a file system

**Statement.** All DLA services SHALL run on one host sharing the data directory until a networked fabric exists; multi-machine deployment SHALL be limited to off-host Ollama, isolated runner and bridge.

**Rationale.** The fabric is file-based and there is no networked queue driver (Volume 6, GAP-03).

**Priority:** Must. **Phase:** P1. **Verification:** Inspection. **Gate:** —.
**Sources:** ADD 12.5.3, 14.2. **Interfaces:** — . **Scenarios:** —.

```gherkin
  @DLA-DEP-017 @P1
  Scenario: The configuration refuses a split fabric
    When an instance configuration places the goal-service on a second host
    Then the supervisor refuses to start with an error naming the unsupported placement
```

### DLA-DEP-018: Committed events are on stable storage before they are acknowledged

**Statement.** The sequencer SHALL call `file_sync` on the current segment after appending a commit batch, and on the segment directory when it opens a new segment, and SHALL sync `head` and the producer-key index, all before acknowledging any outbox message in the batch. If any `file_sync` returns `false`, the event-service SHALL halt with an alert and acknowledge nothing. On restart the event-service SHALL verify the chain and truncate any incomplete trailing record. Producers SHALL sync counter files and journals in the same way before the effect they guard (DLA-EVT-008).

**Rationale.** An acknowledged event must survive an operating-system crash or power loss, not only a process crash (ADD chapter 4, section 4.2.7). PatLang's `file_sync` provides this on Windows and Linux (Volume 6, chapter 9, GAP-25). The restart check remains as a defence against storage that does not honour a sync.

**Priority:** Must. **Phase:** P1. **Verification:** Test and inspection. **Gate:** —.
**Sources:** ADD 6.4, 12.7; Volume 6, GAP-25; ADR-020. **Interfaces:** SVC-EVS-03. **Scenarios:** —.

```gherkin
  @DLA-DEP-018 @P1
  Scenario: An abrupt stop leaves a verifiable log
    Given ingestion is running
    When the host process tree is terminated abruptly and restarted
    Then the event-service's start-up verification passes, with any incomplete trailing record truncated

  @DLA-DEP-018 @P1 @negative
  Scenario: A failed sync acknowledges nothing
    Given the storage layer is set to make "file_sync" return false for the current segment
    When a producer publishes a Claim proposal
    Then the event-service halts with an alert naming the segment
    And the proposal's outbox message is not acknowledged
```

## 5.3 Area AUD: Instrumentation, audit and explanation

### 5.3.1 Scope and approach

Auditability is what makes a persistent, self-revising system governable (AP9). Every service is instrumented through PatLang signals; the audit-service collects status out of band and serves the reviewer console; every computed value has an explanation record; every external call and every policy decision is logged. Audit is kept apart from cognition: what audit learns through instrumentation never becomes input to the DLA's reasoning (ANTI-12), and auditability is configured separately from each component's reasoning access.

**Feature header for area AUD.**

```gherkin
Feature: DLA-AUD Instrumentation, audit and explanation

  Background:
    Given a DLA instance "dla.pat-01" started from the fixture log "reference-term"
    And a reviewer "reviewer-1" with a registered Ed25519 key and second factor
```

### DLA-AUD-001: Instrumentation is release-blocking

**Statement.** No service SHALL be included in a deployment beyond isolated local testing unless its signals status interface works and the audit-service collects it; instrumentation coverage SHALL be treated as equal in priority to functional correctness.

**Rationale.** Modelling-the-self safety requirements 3.1 and 3.3; ADD chapter 11, section 11.7.1.

**Priority:** Must. **Phase:** P0. **Verification:** Test and inspection. **Gate:** P0-AC2.
**Sources:** ADD 11.7.1, 13.10; AP9. **Interfaces:** SVC-ALL-07. **Scenarios:** —.

```gherkin
  @DLA-AUD-001 @P0 @negative
  Scenario: A service without status fails the release check
    Given a build of the community-service whose status handler is missing
    When the release check runs
    Then the release is blocked with the community-service named
```

### DLA-AUD-002: Status reports what each service is doing

**Statement.** Every service's `status` answer SHALL include its mode (replay or live), last applied sequence number, current work item, queue depths, health and recent error counts, and, for model-owning services, summary statistics of their models; the agenda-service's SHALL include the agenda and the model broker's recent calls and budgets.

**Rationale.** A live status that changes is the evidence that distinguishes slow from stuck (ADD chapter 11, section 11.7.1).

**Priority:** Must. **Phase:** P0. **Verification:** Test. **Gate:** P0-AC2.
**Sources:** ADD 11.7.1, 8.1.2. **Interfaces:** SVC-ALL-07. **Scenarios:** —.

```gherkin
  @DLA-AUD-002 @P1
  Scenario: The model-service reports progress during replay
    Given the model-service is replaying "100000" events
    When its status is queried twice "2" seconds apart
    Then both answers report mode "replay" and the second's last applied sequence number is higher
```

### DLA-AUD-003: Audit is never an input to cognition

**Statement.** Information obtained through instrumentation SHALL NOT be published on the event fabric or made available to any cognitive service; reviewer commands SHALL be events, observations of internal state SHALL NOT.

**Rationale.** Inspection must not become a channel through which reasoning is altered (ANTI-12; ADD chapter 11, section 11.7.2).

**Priority:** Must. **Phase:** P1. **Verification:** Inspection and test. **Gate:** —.
**Sources:** ADD 11.7.2, 5.3.4; AP9; ANTI-12. **Interfaces:** SVC-AUD-02. **Scenarios:** SCN-05.

```gherkin
  @DLA-AUD-003 @P1 @negative
  Scenario: Status data never appears in the log
    Given the audit-service has collected "10000" status answers
    When the log is searched for any payload containing status-answer fields
    Then none is found, and no cognitive service subscribes to any audit-produced event other than reviewer commands
```

### DLA-AUD-004: The reviewer console gives full inspection and control

**Statement.** The audit-service SHALL serve a console (localhost, and through the bridge for remote reviewers) with live status, alerts, search and inspection of any element with its history and explanation tree, held proposals with release and discard, trust inspection with propagation paths, the self model including reasoning-access settings and self-prediction results, compilation history, rollback planning and execution, and the access log of reviewer actions.

**Rationale.** Modelling-the-self safety requirement 4.1; ADD chapter 11, section 11.7.3.

**Priority:** Must. **Phase:** P5. **Verification:** Demonstration. **Gate:** P5-AC4.
**Sources:** ADD 11.7.3, 5.3.4; ADR-014. **Interfaces:** — . **Scenarios:** SCN-06.

```gherkin
  @DLA-AUD-004 @P5
  Scenario: The reviewer inspects trust in a suspicious account
    When "reviewer-1" opens the trust view for "forum-user-41" in "java"
    Then the console shows every relation for that trustee with its explanation and the propagation paths that use it
```

### DLA-AUD-005: Explanations can be walked to observed events

**Statement.** The audit-service SHALL answer an explanation query for any computed value by returning its explanation record and, on request, recursively the records of its inputs, down to observation events, with a bounded depth.

**Rationale.** Explanation is what makes trust and confidence accountable (AP3; Ontology chapter 1, section 1.9).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC4.
**Sources:** ADD 7.3.4, 5.3.4; Ontology 1.9. **Interfaces:** EVT-TYP-16. **Scenarios:** SCN-01, SCN-02.

```gherkin
  @DLA-AUD-005 @P1
  Scenario: Walking the spaced-practice explanation
    When the reviewer requests the full explanation tree of the spaced-practice Claim's confidence
    Then every leaf of the tree is an observation event or a "TrustAssigned" event
```

### DLA-AUD-006: Every computed value has an explanation

**Statement.** Every state-change event that records a computed value (confidence, trust opinion, participation mode, community detection, gating weight, salience, effective priority) SHALL carry its explanation record in its payload, the element's provenance SHALL reference it, and every explanation input SHALL reference an event or element that exists at that sequence number.

**Rationale.** This is the P1 exit criterion "explanation completeness" and the measure of quality scenario 4.2.1.

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** P1-AC4.
**Sources:** Ontology 1.9, 1.11; ADD 4.2.1, 7.3.4, 13.3. **Interfaces:** EVT-TYP-15, EVT-TYP-16. **Scenarios:** SCN-02.

```gherkin
  @DLA-AUD-006 @P1
  Scenario: No computed value lacks an explanation
    Given the DLA has processed the fixture log "reference-term"
    When every state-change event recording a computed value is checked
    Then each carries an explanation record whose inputs all resolve, and every chain terminates in observation events
```

### DLA-AUD-007: Every disclosure decision is journalled

**Statement.** The policy-service SHALL log every `may_disclose` decision with its explanation in its decision journal, retained one year with personal details compacted after 90 days.

**Rationale.** Disclosure is where privacy failures happen; each decision must be reviewable (ADD chapter 11, section 11.7.4; risk R4).

**Priority:** Must. **Phase:** P1. **Verification:** Test. **Gate:** —.
**Sources:** ADD 11.7.4, 11.3.3. **Interfaces:** SVC-POL-01. **Scenarios:** SCN-04.

```gherkin
  @DLA-AUD-007 @P1
  Scenario: A denied view is journalled with its reason
    When "Ben" asks to see Ama's progress summary without a grant
    Then the decision journal contains a "deny" decision for that element, recipient and purpose with its explanation
```

### DLA-AUD-008: Every external call is recorded and nothing leaves the host as telemetry

**Statement.** Every language-model call, web fetch and bridge connection SHALL be recorded; no telemetry or log data SHALL be sent off the host.

**Rationale.** Local-first and auditable (AP9).

**Priority:** Must. **Phase:** P4. **Verification:** Test and inspection. **Gate:** —.
**Sources:** ADD 11.7.4, 3 (AP9). **Interfaces:** `ModelCallCompleted`, `EscalationCompleted`. **Scenarios:** —.

```gherkin
  @DLA-AUD-008 @P4 @negative
  Scenario: No unrecorded outbound connection
    Given outbound connections are captured at the host firewall for "24" hours
    When the capture is compared with recorded escalation and fetch events
    Then every outbound connection matches a recorded event
```

### DLA-AUD-009: Reviewer actions are events

**Statement.** Every reviewer action (freeze, unfreeze, release, discard, rollback, approval, sign-off, inspection of personal data) SHALL be recorded as an event or in the access log, attributable to the reviewer.

**Rationale.** Oversight is itself overseen (ADD chapter 11, section 11.7.3).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC5.
**Sources:** ADD 11.7.3, 11.2 (insider misuse). **Interfaces:** `ReviewerDecisionRecorded`, `LearningFrozen`. **Scenarios:** SCN-06.

```gherkin
  @DLA-AUD-009 @P5
  Scenario: Inspecting a learner's record is logged
    When "reviewer-1" opens Ama's learner model in the console
    Then the access log records the reviewer, the element and the time
```

### DLA-AUD-010: Alerts carry their evidence

**Statement.** The audit-service SHALL raise alerts for coordination signatures, contract violations, budget exhaustion, verification-replay divergence and failed or unresponsive services, each carrying the statistics or events that triggered it.

**Rationale.** Reviewers can act only on alerts they can assess quickly (risk R10).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P6-AC4.
**Sources:** ADD 5.3.4, 11.7.3, 7.7. **Interfaces:** `FreezeRequested`, `BudgetExceeded`. **Scenarios:** SCN-06.

```gherkin
  @DLA-AUD-010 @P5
  Scenario: A coordination alert shows its statistics
    When a coordination signature is detected on one content hash
    Then the alert shows the distinct claimant count, the share with gating weight "0" and the time window
```

### DLA-AUD-011: Everything a language model touched can be found

**Statement.** The DLA SHALL answer the query "every element whose provenance lists a model call", optionally filtered by contract, model or time, from provenance indexes.

**Rationale.** AP8 is checkable only if language-model influence is findable (Ontology chapter 1, section 1.6).

**Priority:** Must. **Phase:** P4. **Verification:** Test. **Gate:** P4-AC2.
**Sources:** Ontology 1.6; ADD 10.2. **Interfaces:** EVT-ENV-19, EVT-TYP-09. **Scenarios:** SCN-06.

```gherkin
  @DLA-AUD-011 @P4
  Scenario: Finding every Claim extracted by contract extract-claims version 3
    When the reviewer queries elements whose provenance cites contract "extract-claims@3"
    Then the result includes every Claim accepted from those calls and no Claim without such a call
```

### DLA-AUD-012: Contributions can be traced by source

**Statement.** The DLA SHALL answer the query "every Claim, Evidence item and trust change whose provenance includes these sources", for use in investigating manipulation and planning rollback exclusions.

**Rationale.** Quality scenario 4.2.2 starts with exactly this query.

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC4.
**Sources:** ADD 4.2.2, 6.1.1 (by-subject index). **Interfaces:** — . **Scenarios:** SCN-06.

```gherkin
  @DLA-AUD-012 @P5
  Scenario: Listing what ten suspicious accounts influenced
    When the reviewer queries contributions from "forum-user-40" to "forum-user-49"
    Then the console lists every Claim, Evidence item and trust event whose provenance names any of them
```

### DLA-AUD-013: Auditability and reasoning access are configured separately

**Statement.** Every component SHALL be auditable regardless of its reasoning-access setting, and changing a reasoning-access setting SHALL NOT change what the audit-service can inspect.

**Rationale.** The DLA can be fully inspectable without inspection becoming input to its reasoning (ADD chapter 11, section 11.7.2).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** ADD 11.7.2; Ontology 6.2.3. **Interfaces:** `IdentityRevised`. **Scenarios:** SCN-05.

```gherkin
  @DLA-AUD-013 @P5
  Scenario: A transparent component remains inspectable
    Given the component "extraction-reliability-statistics" has reasoning_access "transparent"
    When "reviewer-1" inspects it
    Then its current values are shown in the console
```

### DLA-AUD-014: Owner and reviewer can ask what the DLA is doing and why

**Statement.** The owner and the reviewer SHALL be able to see the agenda status (running, queued, overdue, each with origin) from their views and the console.

**Rationale.** Observability of continuous operation (ADD chapter 8, section 8.5).

**Priority:** Must. **Phase:** P3. **Verification:** Demonstration. **Gate:** P3-AC2.
**Sources:** ADD 8.5, 11.7.3. **Interfaces:** — . **Scenarios:** SCN-05.

```gherkin
  @DLA-AUD-014 @P3
  Scenario: The reviewer sees last night's sweep in the agenda history
    When "reviewer-1" opens the agenda view the morning after a sweep
    Then the completed "reflection-sweep" item is shown with its origin, cost and findings summary
```

### DLA-AUD-015: Compilation history is inspectable

**Statement.** The console SHALL show recent promotions, consolidations, demotions and gated decisions with their gating weights and explanations.

**Rationale.** Modelling-the-self safety requirement 4.1: the reviewer must see what the system has been learning.

**Priority:** Must. **Phase:** P5. **Verification:** Demonstration. **Gate:** —.
**Sources:** ADD 11.7.3, 7.6. **Interfaces:** `ClaimClassified`. **Scenarios:** SCN-06.

```gherkin
  @DLA-AUD-015 @P5
  Scenario: The reviewer sees why a Claim stayed ephemeral
    When "reviewer-1" opens the gated decisions for the last day
    Then each entry shows the claimant, domain, gating weight, threshold and resulting classification
```
