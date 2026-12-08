# Chapter 6: Event Architecture

Events are the DLA's only means of changing state and its main means of coordination (AP6). This chapter specifies the event log, how events are sequenced and delivered, the three categories of event, how proposals become state, how projections are built, how snapshots and replay work, how schemas evolve, and how the log is kept from growing without bound. It ends with the key flows through the system. Exact schemas are in Volume 5; the PatLang realisation is in Volume 6.

## 6.1 The event log as system of record

Each DLA has one event log: an append-only, totally ordered sequence of events, numbered from 1. The log is the system of record. Every model the DLA maintains is a projection computed from it, and every projection can be discarded and rebuilt by replaying it (ADR-004).

This choice follows from the DLA's theory as much as from engineering convenience. Learning, trust revision, identity development and community formation are all change, and the log records change directly. It gives the DLA, as direct properties of its storage design:

- **Memory**: everything that ever happened to every element.
- **Explanation**: every value traces back through explanation records and provenance to the events it came from.
- **Audit**: reviewers can see exactly what was proposed, accepted, rejected and why.
- **Time travel**: any past state can be recovered, which is what learner model history and reviewer rollback rely on.
- **Loose coupling**: services need agree only on event schemas, not on each other's internals.
- **Recoverability**: a crashed service rebuilds itself from the log.

The costs are real and are accepted: more storage than a mutable database, more care over schema evolution, the need for snapshots to keep start-up fast, and a non-trivial mechanism for erasing personal data from an append-only structure (chapter 11).

### 6.1.1 Storage layout

The log is stored as a sequence of segment files, each holding a fixed range of sequence numbers (default 10,000 events), plus an index:

```
data/log/
  segment-0000000001.evl     events 1 .. 10000
  segment-0000010001.evl     events 10001 .. 20000
  ...
  head                       current highest committed sequence number
  index/
    by-type/                 per event type, sequence numbers (rebuildable)
    by-subject/              per element id, sequence numbers (rebuildable)
    producer-keys            producer event key -> sequence number (for de-duplication)
```

Each event record in a segment is one line of canonical JSON (keys sorted, no insignificant whitespace), terminated by a newline. A record includes the SHA-256 hash of the previous record, forming a hash chain: altering or removing any committed event breaks every later hash, which makes tampering detectable by a simple verification pass. (Erasure is handled explicitly so that it does not look like tampering, section 6.9.3 and chapter 11.)

Segments are append-only until full, then closed and never modified except by compaction and erasure, which rewrite a closed segment into a new file and atomically replace it, recording the operation as an event.

At the reference scale (about 30,000 events a week, chapter 4) the log grows by roughly 150 segments a year. At an average record size of 1–2 KB, that is 1.5–3 GB per year before compaction, comfortably within local storage.

## 6.2 The event envelope

Every event has the same envelope (Volume 5 gives the full schema):

| Field | Meaning |
|-------|---------|
| `event_id` | `<dla-id>/event/<seq>`, assigned by the sequencer. |
| `seq` | Global sequence number, assigned by the sequencer. |
| `type`, `type_version` | Event type name and schema version. |
| `category` | `observation`, `proposal` or `state` (section 6.3). |
| `occurred_at` | When it happened, per the producer (ms since epoch). |
| `recorded_at` | When the sequencer appended it. |
| `producer` | Service name and instance. |
| `producer_event_key` | Unique key assigned by the producer (instance id + producer-local counter), for de-duplication. |
| `actor` | Entity on whose behalf it happened. |
| `causation_id` | The event that directly caused this one. |
| `correlation_id` | The episode (Activity, investigation, review cycle) it belongs to. |
| `subjects` | Element identifiers the event concerns (indexed). |
| `payload` | Type-specific content. |
| `provenance` | Sources, methods and model calls involved. |
| `disclosure` | Disclosure class of the payload. |
| `prev_hash` | SHA-256 of the previous record (set by the sequencer). |
| `signature` | Optional Ed25519 signature (federated and reviewer-command events). |

Producers fill in everything except `event_id`, `seq`, `recorded_at` and `prev_hash`. Element identifiers for elements an event creates are derived from its `seq` after sequencing; producers refer to "the element this event creates" by the placeholder `@self` in payloads, which the sequencer leaves in place and consumers resolve to `<dla-id>/<kind>/<seq>`.

## 6.3 Three categories of event

**Observations** record that something happened in or to the DLA's world: a message was received (`UtteranceReceived`), a document was read (`ResourceIngested`), an Activity started or ended, an interaction had an outcome (`InteractionOutcomeObserved`), a contract was checked (`ContractChecked`), a language-model call completed (`ModelCallCompleted`). Any service may emit observations about what it saw or did. Observations are facts about the DLA's experience, not about the world: `UtteranceReceived` records that Ben said something, not that what Ben said is true.

Two observations create elements directly, because the element is simply the record of the observed thing: `ActivityStarted` creates an Activity, and `ResourceIngested` creates a Resource. The model-service owns both kinds and maintains their projections.

**Proposals** record that some component suggests a change to model state: `ClaimProposed`, `EvidenceProposed`, `StanceProposed`, `GoalProposed`, `QuestionProposed`, `RelationshipProposed`, `CommunityProposed`, `IdentityRevisionProposed`. A proposal changes nothing. The owning service validates it and either accepts it, emitting the corresponding state-change event with the proposal as its `causation_id`, or rejects it with `ProposalRejected` and a reason. All language-model output enters as proposals (AP8).

**State changes** record accepted changes to model elements: `ClaimRecorded`, `ConfidenceUpdated`, `TrustRevised`, `GoalAdopted`, `GapIdentified`, `BeliefRevised`, and so on. Only the owning service of the element kind may emit them (Table 5.2). The event-service enforces this at sequencing time: a state-change event from a non-owner is rejected and the producer is alerted, because it indicates a defect.

### 6.3.1 Why proposals are events

It would be simpler for the perception-gateway to call the model-service and ask it to record a Claim. Recording proposals as events instead gives three things:

1. **A complete record of what was suggested**, including what was rejected. The reviewer can see that the language model proposed a misattributed quotation and that it was rejected, which is evidence about the extraction contract's reliability.
2. **Uniform freeze control.** A learning freeze holds proposals at the fabric (section 6.7) without any change to producers.
3. **Decoupling.** Producers do not need to know which service owns a kind or whether it is running; the subscription table routes proposals to owners.

## 6.4 Sequencing

The event-service's sequencer is the only writer to the log (ADR-005). Its loop:

1. **Consume** the next message from any service outbox (`queue_consume_multi` over all outbox topics). `queue_consume_multi` returns the first pending message in the order the topics are listed, so used with a fixed list it would let a busy producer early in the list starve those after it. The sequencer therefore rotates the list by one position after every consume, which gives round-robin service across outboxes.
2. **Validate** the envelope: required fields, known type and version, payload conforms to schema, producer is permitted for the category and type (ownership for state changes), size limits.
3. **De-duplicate**: if `producer_event_key` is already in the producer-key index, the message is a redelivery of an event already committed. Acknowledge it and go back to step 1 (after re-running fan-out for that event, in case the crash happened before fan-out completed).
4. **Assign** `seq = head + 1`, `event_id`, `recorded_at`, `prev_hash`.
5. **Append** the canonical record to the current segment and put it on stable storage with `file_sync(segment)`. When the record opens a new segment, the segment directory is synced too, so the new file survives a power cut. A `false` result halts the sequencer with an alert; nothing is acknowledged. With commit batching (section 6.4.1) one sync covers the batch. Measured cost: about 1.1 ms per sync on the reference workstation (Volume 6, chapter 9, GAP-25).
6. **Commit**: update `head` and the producer-key index, and sync both before the outbox messages are acknowledged (written after the append, so a crash between steps 5 and 6 leaves a record beyond `head` that the restart procedure detects and either completes or truncates, see below).
7. **Fan out**: publish the event to the inbox topic of every subscriber of its type, in sequence order.
8. **Acknowledge** the outbox message.

**Restart procedure.** On start, the sequencer reads `head`, then scans the current segment for records beyond it. A complete, valid record beyond `head` (whole line, valid JSON, correct `prev_hash`) is committed: `head` and the index are updated and fan-out is re-run for it. An incomplete trailing record is truncated. Because the outbox message was not acknowledged before the crash, it will be redelivered, and step 3 recognises it if the record was committed.

This sequence guarantees that every acknowledged outbox message corresponds to exactly one committed event, that no committed event is lost, and that fan-out happens at least once for every committed event.

### 6.4.1 Throughput

The sequencer does no domain reasoning, so its cost per event is dominated by validation and storage. At the reference scale the average rate is under one event per second, with bursts during conversations and reviews of a few hundred per second. The reference sequencer in Volume 6 (chapter 3, section 3.9) scales linearly across four input sizes. Interpreted, it sustains about 60 events per second. Compiled, it sustains about 125 events per second committing one event at a time with `file_sync`. With batching (a group of up to 100 events or 20 ms, whichever comes first, with one `file_sync` for the group) it sustains about 280 events per second, which is the same as without syncs, because batching removes their cost. Batching is therefore required for the reference bursts of a few hundred per second and for bulk ingestion and replay-driven re-emission. Verification runs at about 1 ms per record compiled. The figures are for the reference workstation's SSD; a deployment on other storage repeats the benchmark there (ADR-020, compliance check 5).

## 6.5 Delivery

### 6.5.1 Topics

| Topic | Writer | Reader | Content |
|-------|--------|--------|---------|
| `dla.<service>.outbox` | the service | event-service | events the service produces, pre-sequencing |
| `dla.<service>.inbox` | event-service | the service | sequenced events the service subscribes to, in sequence order |
| `dla.<service>.held` | event-service | audit-service (reviewer) | proposals held during a freeze |

Topics are durable PatLang queue topics: one file per message, so a crash risks only the message being written. Each topic has exactly one writer, which is what the queue library requires for safe id allocation (constraint C5).

### 6.5.2 Guarantees

- **Total order.** All events have a single global order (the sequence). Each inbox receives its events in that order.
- **At-least-once delivery.** A consumer may see an event more than once (after a crash or a sequencer restart).
- **Idempotent consumption.** Each consumer records the highest sequence number it has applied. On receiving an event with `seq` at or below that, it acknowledges and skips it.
- **No cross-service transactions.** A service's reaction to an event is its own; if the model-service accepts a Claim and the goal-service is down, the goal-service catches up when it restarts.

### 6.5.3 Consumers and restart

A service's projections are held in memory (and in its rule stores). A service does not need its inbox to be its durable source of truth, because the log is. On start, a service:

1. loads the latest snapshot of its projections (section 6.8), noting the snapshot's sequence number `s`;
2. replays log events from `s + 1` up to the current head, for the types it subscribes to, in **replay mode**;
3. switches to **live mode** and drains its inbox, skipping events with `seq` already applied.

The distinction between replay mode and live mode matters for side effects. In replay mode a service updates its projections but performs no external action: it sends no messages, calls no language models and emits no new events. All such effects happened the first time and were recorded as events. The interaction-service must not resend a reply during replay; the model broker must not re-call Ollama, because the call's output is recorded in `ModelCallCompleted` and is used from there. This rule is what makes replay deterministic even though language models are not (chapter 4, section 4.2.3).

**Poison events.** If a service cannot apply a committed event (its apply function fails, or the payload does not satisfy the schema it expects), it stops consuming, reports the event's sequence number and the error through its status interface, and the audit-service raises an alert. It never skips the event. A committed event is part of history: skipping it would leave the service's projection different from what any later replay produces, and the divergence would be silent. The remedy is a fix to the apply function or an upcaster (section 6.10.1), after which the service resumes from the failed event. Proposals that fail validation are not poison events. They are rejected with `ProposalRejected`, which is the normal path (section 6.7.1).

### 6.5.4 Effects and idempotency keys

In live mode, a service may perform an external effect (deliver a message, call a language model, fetch a web page) and then record it with an event. If the service crashes after the effect but before the event is published, the effect may be repeated on restart. External effects therefore carry an idempotency key derived from the causing event (`causation_id` plus effect index), and effect handlers check a durable effect journal before acting. For delivery to people, a duplicated notification is a nuisance rather than a harm, but the journal prevents it in the common case.

## 6.6 Request and response through events

Some interactions are naturally request–response: the perception-gateway needs the model broker to extract Claims from a message. These are implemented as event pairs, not calls:

1. The perception-gateway emits `ModelCallRequested` (an observation of its need; Volume 5) with the prompt contract name, the input references and a correlation id.
2. The model broker, subscribed, performs the call in live mode and emits `ModelCallCompleted` with the output, causation pointing to the request.
3. The perception-gateway, subscribed to completions it requested, converts the output into proposals.

The request–response latency through the fabric is two sequencing hops, a few milliseconds, against language-model calls taking seconds. The benefit is that every call, its inputs and its outputs are in the log, and the model broker can be restarted, rate-limited or replaced without the requester knowing.

Read-only queries of projections (section 5.1, rule 3) are the one exception: they are direct, synchronous and leave no event, because they change nothing. A service that bases a decision on a query result records the query's essentials (what was read, at which sequence number) in the decision event's provenance.

## 6.7 Proposals, validation and freeze

### 6.7.1 Validation

An owning service validating a proposal checks, in order:

1. **Schema**: the payload is well formed for the kind.
2. **References**: every referenced element exists and is in a state that permits the change.
3. **Attribution**: claimants, holders and sources are identified.
4. **Consent and disclosure**: the policy-service permits recording this element about this person for this purpose.
5. **Kind-specific rules**: for Claims, domain assignment and classification; for goals, consistency with the DLA's values; for relationships, kind constraints.
6. **Gating**: for proposals from open input that would create or promote operational or foundational knowledge, the trust-gating weight (Ontology chapter 4, section 4.9).

Acceptance emits the state-change event; rejection emits `ProposalRejected` with the failed check and details. Rejections are data: the model broker tracks rejection rates per prompt contract, and the reflection-service watches for unusual rejection patterns.

### 6.7.2 Freeze

A learning freeze (chapter 11) is a reviewer-commanded state recorded by `LearningFrozen` with a scope: global, a domain, a set of sources, or a set of element kinds. While a freeze is active, the event-service, at fan-out, diverts in-scope proposals to the held topic instead of the owner's inbox. The proposals are still sequenced into the log, so the record of what was proposed is complete. Observations and non-learning state changes (responses, goal reviews, trust decay) continue normally, so the DLA keeps working and responding.

On `LearningUnfrozen`, the reviewer chooses for the held proposals: release them to their owners in sequence order (`HeldProposalsReleased`), or discard them (`HeldProposalsDiscarded`), optionally selectively by source.

## 6.8 Projections and snapshots

### 6.8.1 Projections

A projection is a service's in-memory model state, computed by applying events in order. Each service defines, per subscribed event type, an apply function that updates its projections. Apply functions must be:

- **deterministic**: same projection and event give the same result;
- **total**: every valid event can be applied (invalid events never reach the log);
- **side-effect free** in replay mode.

Projections include the service's rule stores. On replay, facts and rules are re-added to the stores by the same apply functions.

### 6.8.2 Snapshots

A snapshot is a serialised copy of all services' projections at a sequence number. The event-service coordinates snapshots:

1. emit `SnapshotRequested` (in the log, at sequence `s`);
2. each service, on applying it, serialises its projections as of `s` to `data/snapshots/<s>/<service>.json` and emits `SnapshotPartWritten`;
3. when all parts are present, the event-service records `SnapshotTaken` with the hashes of all parts.

Snapshots are taken daily by default, before compaction and erasure operations, and on reviewer request. Retention: the last 14 daily snapshots, the last 12 weekly, and any snapshot referenced by a rollback or compaction.

Snapshots are an optimisation and a rollback point. They are never the system of record: a snapshot can always be regenerated by replaying the log from the beginning (subject to compaction, section 6.10).

## 6.9 Replay

### 6.9.1 Full and partial replay

- **Full replay** rebuilds every projection from event 1 (or the earliest uncompacted snapshot). Used to verify determinism (tests compare a full replay with live projections) and after projection code changes.
- **Service replay** rebuilds one service's projections, for example after a bug fix in that service's apply functions.
- **Point-in-time replay** rebuilds projections as of a past sequence number into a separate, read-only workspace, for history views and investigations ("what did the DLA believe about Ama's understanding on 1 November?").

### 6.9.2 Rollback

Rollback returns the live DLA to a past state, for example after a suspected poisoning episode.

1. The reviewer selects a snapshot at sequence `s` and, optionally, exclusion rules: events to treat as if they had never been accepted (by source, by producer, by correlation id, by sequence range).
2. The audit-service emits `RollbackRequested`; all services stop live processing.
3. The event-service records `RollbackPerformed` (at the head, sequence `h`), with `s` and the exclusion rules.
4. Every service restores its projections from snapshot `s`, then replays events `s + 1 .. h − 1`, skipping excluded events and re-deriving the consequences of the rest.
5. Services resume live mode.

Rollback never deletes events. The excluded events remain in the log, marked by the `RollbackPerformed` record that excludes them, so the history shows both what happened and that it was undone, and why. Because replay re-derives consequences rather than copying old state, Claims that rested only on excluded contributions disappear from the projections, while Claims with independent support keep it.

### 6.9.3 Replay and erasure

Erasure of personal data (chapter 11) rewrites closed segments to remove or crypto-shred personal payloads. The rewrite is recorded by `ErasureCompleted`, which carries the hash-chain repair information: for each rewritten segment, the original and new hashes. Verification passes accept a chain break exactly where an erasure record accounts for it. Replay after erasure yields projections without the erased person, as required.

## 6.10 Versioning and compaction

### 6.10.1 Event schema versioning

Every event type has a version. Changes follow these rules:

- **Adding an optional field** increments the minor version. Old events lack the field; consumers treat it as absent.
- **Any other change** (renaming, removing, changing meaning or type) creates a new major version, registered by `SchemaVersionRegistered` with an **upcaster**: a pure function converting events of the old version into the new. Consumers always receive the latest version; the event-service applies upcasters when reading old events for delivery or replay.
- **Events are never rewritten for versioning.** The log keeps the original form; upcasting happens on read.

Upcasters are code and are tested: the test suite replays a fixture log containing every historical version of every type and checks the result.

### 6.10.2 Compaction

Compaction (Ontology chapter 7, section 7.11) replaces the payloads of eligible old events with digests, after a snapshot is taken at the compaction point. Replay from before the compaction point starts from that snapshot. Compaction never touches events referenced by live provenance or explanation records.

## 6.11 Key flows

### 6.11.1 From a conversation turn to Claims

**Figure 6.1: A learner's message becomes Claims.**

```mermaid
sequenceDiagram
    participant L as Learner (Ben)
    participant IS as interaction-service
    participant ES as event-service
    participant PG as perception-gateway
    participant MB as model-broker
    participant MS as model-service
    participant ID as identity-service
    L->>IS: "If I do b = a and change b.name, a changes too? I thought b was a copy."
    IS->>ES: UtteranceReceived (observation)
    ES->>PG: UtteranceReceived
    PG->>ES: ModelCallRequested (extract: claims, stances, questions)
    ES->>MB: ModelCallRequested
    MB->>MB: call local model under prompt contract; validate output schema
    MB->>ES: ModelCallCompleted (output)
    ES->>PG: ModelCallCompleted
    PG->>ES: QuestionProposed; StanceProposed (Ben accepts copies_on_assignment); ClaimProposed (if needed)
    ES->>MS: ClaimProposed
    MS->>ES: ClaimRecorded (claimant Ben, ephemeral)
    ES->>ID: StanceProposed
    ID->>ES: StanceRecorded (holder Ben, accept, inferred)
```

The learner's question is observed, sent for extraction, and returned as proposals. The model-service records the copy-on-assignment proposition as a Claim attributed to Ben (it may already exist from other learners; then only the Stance is new). The identity-service records Ben's inferred acceptance as a Stance in their learner model. The discovery-service (not shown), subscribed to stances that conflict with high-confidence Claims, then raises a misconception Gap, and the interaction-service's response planning picks it up for the reply.

### 6.11.2 From evidence to belief and goal progress

**Figure 6.2: Evidence propagates through confidence, belief and goals.**

```mermaid
sequenceDiagram
    participant DS as discovery-service
    participant ES as event-service
    participant MS as model-service
    participant RS as reflection-service
    participant GS as goal-service
    participant AG as agenda-service
    DS->>ES: EvidenceProposed (probe result: Ama traced aliasing correctly)
    ES->>MS: EvidenceProposed
    MS->>ES: EvidenceAttached
    MS->>ES: ConfidenceUpdated (understands(ama, object-reference-semantics) -> (0.74, 0.06, 0.20))
    ES->>RS: ConfidenceUpdated
    RS->>ES: BeliefRevised (suspend -> accept)
    ES->>GS: ConfidenceUpdated
    GS->>ES: GoalSatisfied (sub-goal: reference semantics)
    ES->>AG: GoalSatisfied
    AG->>ES: AgendaItemCancelled (pending probes on this concept)
```

### 6.11.3 From a trust observation to revised confidence

When a Claim from a source is refuted (for example by a contradiction resolved against it), the reflection-service emits `TrustObserved` (negative, ability, in the Claim's domain) for the source. The trust-service applies it with the asymmetric weight, emits `TrustRevised`, and if the change exceeds the recomputation threshold, the model-service recomputes confidence for other active Claims from that source in that domain, emitting `ConfidenceUpdated` for each that changes. The reflection-service re-evaluates Beliefs that depend on them. One refutation thus propagates, with explanation records at every step, to everything the discredited source influenced, and no further.

### 6.11.4 A reflection sweep

Nightly, the agenda-service dispatches a reflection sweep. The reflection-service runs full contradiction detection over Claims changed since the last sweep, reviews Claims due for stability assessment, checks overdue self-predictions, and looks for coordination signatures. Each finding is an event (`ContradictionDetected`, `ClaimClassified`, `SelfPredictionChecked`, an alert via audit). The discovery-service converts new contradictions into Gaps with salience; the agenda orders them for the coming day. The sweep's Activity record and correlation id tie all of this together, so the reviewer can ask "what did last night's sweep find?" and get a single answer.
