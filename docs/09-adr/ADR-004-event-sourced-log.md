# ADR-004: Events, not calls: event-sourced log as the system of record

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

The DLA is a set of services, each maintaining its own models (ADR-001). Those models depend on one another constantly. When the trust-service revises its trust in a textbook downwards, the model-service must recompute the confidence of every Claim that rested on the textbook's evidence. When the model-service records a Claim, the reflection-service must check it for contradictions. When a learner contests an element of their learner model, the identity-service must record testimony evidence, the discovery-service may plan a probe, and the audit-service must be able to show what happened. Some mechanism has to carry these dependencies between services and some store has to hold the authoritative state.

The DLA's requirements on that mechanism are unusual in their emphasis on history:

- **Explanation years later.** A learner in their second year asks why the DLA thought in October of their first year that they did not understand recursion. The answer must be exact: which evidence, which trust values, which policy parameters, at that moment.
- **Recovery of past states.** The open learner model offers "what the DLA thought you understood in October" ([Ontology chapter 1, section 1.2](../04-ontology/01-foundations.md)). A human reviewer who suspects that a coordinated flood corrupted the knowledge model must be able to return to a checkpoint before it (ADR-014).
- **No silent change.** A model element that changes without a recorded reason is a defect, and it must be detectable.
- **Continuous operation without a conversation.** Services react to changes in each other's models, on their own schedules, whether or not anyone is talking to the DLA (AP10).
- **Determinism.** Replaying the same history on another machine must produce the same models, identifiers and decisions (ADR-015, ADR-018).
- **Federation later.** Exchanges between DLAs are messages about changes, with signatures, and they must fit the same machinery (ADR-016).

Two families of design meet these needs to different degrees. In the first, services call each other (request–response over HTTP, RPC or in-process calls) and each keeps its current state in its own database. In the second, services announce what has happened as immutable events, other services react, and the record of events, not the current state, is authoritative. Fowler's account of event sourcing describes the second: every change to application state is captured as an event object, stored in sequence, and current state is derived by applying the events (Fowler, 2005).

PatLang supplies parts of both: TCP (listeners bound to `127.0.0.1`; outbound connections to other hosts only after `tcp_allow_remote()`), an in-process `when`/`emit` event mechanism, and a durable, file-backed message queue with publish, consume and acknowledge (`self_hosting/lib/queue.patlang`).

## Problem

How do the DLA's services communicate changes to one another, and what is the authoritative record of the DLA's state?

## Options considered

**Option A: synchronous service calls with per-service databases.** Each service exposes operations (`recordClaim`, `getTrust`, `checkContradictions`) and keeps current state in its own store. The model-service calls the trust-service for trust values and the reflection-service to check contradictions. This is the most familiar architecture, easy to trace in a debugger, and each call returns a definite result immediately. Reads are cheap because current state is stored directly.

**Option B: a shared database with change triggers.** All services read and write one database; triggers or polling notify interested services of changes. This gives a single consistent view, transactional updates across element kinds, and simple queries across models. History can be kept by audit tables.

**Option C: publish–subscribe events with services owning current state.** Services announce changes as events on a message bus; subscribers react. Each service keeps its own current-state store, and events are transient notifications. This decouples services in time and gives the reactive behaviour the DLA needs, without the cost of keeping all history.

**Option D: an event-sourced log as the system of record.** Every change is an immutable event appended to a per-DLA, totally ordered log. Every model is a projection, computed by applying events in order, which can be discarded and rebuilt by replay. Services coordinate only through events. Snapshots of projections provide fast start and rollback points.

## Decision

The DLA adopts **option D** ([ADD chapter 6](../02-architecture/06-event-architecture.md)).

1. **The per-DLA event log is the system of record.** It is append-only and totally ordered by a sequence number assigned by the single sequencer in event-service (ADR-005). Nothing else is authoritative.
2. **Every model is a projection.** Each owning service subscribes to the events that affect its elements, applies them in log order, and holds the result in memory and in its rule store ([Ontology chapter 6, section 6.1](../04-ontology/06-models-identity-community.md)). Projections are caches: any of them can be discarded and rebuilt.
3. **Every change is an event.** An element is created by exactly one event and modified only by events owned by its owning service ([Ontology chapter 1, section 1.11](../04-ontology/01-foundations.md), invariants 1 and 2). Events carry the envelope defined in Volume 5: identifier, sequence number, type and type version, `occurred_at` and `recorded_at`, producer, actor, causation and correlation identifiers, subjects, payload, provenance and optional signature.
4. **Three event categories.** Observations record that something happened in the world (`UtteranceReceived`, `ResourceIngested`, `InteractionOutcomeObserved`); proposals record suggested changes without making them (`ClaimProposed`, `GoalProposed`); state changes record accepted changes and are emitted only by the owning service (`ClaimRecorded`, `TrustRevised`).
5. **Services coordinate only through events.** No service calls another to change its state or to fetch its state for a decision. A service that needs another's model subscribes to that model's events and maintains the projection it needs.
6. **Snapshots** (`SnapshotTaken`) capture projections at a sequence number, for fast start, for compaction ([Ontology chapter 7, section 7.11](../04-ontology/07-lifecycles-and-knowledge-types.md)) and as rollback checkpoints (`RollbackPerformed`).
7. **Delivery is at least once and consumers are idempotent** by event identifier.

AP6 ("event-driven cognition") states this normatively ([ADD chapter 3](../02-architecture/03-architectural-principles.md)).

## Consequences

**Positive.** The history requirements are met by construction. Any element's history is the log filtered by its identifier; any past state is a replay to a chosen sequence number; a silent change is detectable by replaying and comparing with the live projection. Explanation records point at events, and events point at their causes through causation identifiers, so "why does the DLA believe this?" always bottoms out in observations. Services run on their own schedules and react to each other without anyone waiting on a call, which is what continuous operation needs. Federation messages are events with signatures (`FederatedMessageSent`, `FederatedMessageReceived`), handled by the same machinery.

**Storage.** The log grows without bound unless managed. Every proposal, acceptance, rejection, review and decay is kept. Retention, compaction of payloads with digests, and exclusion of long-retired elements from projections bound memory and disk ([Ontology chapter 7, sections 7.10 and 7.11](../04-ontology/07-lifecycles-and-knowledge-types.md)); without them the design fails over a multi-year life (ANTI-11). Each service also needs memory for its projections, so total memory is roughly the sum of the models' working sets.

**Events.** The event catalogue becomes the DLA's most important interface. Schemas need versions (`SchemaVersionRegistered`) and every projection must handle every version of every event it consumes, forever, or upcast old versions on read. Event names are permanent: renaming one is a migration.

**Privacy.** An append-only log conflicts with the right to erasure under UK GDPR. The DLA resolves the conflict explicitly ([ADD chapter 11, section 11.4.4](../02-architecture/11-security-privacy-safety-audit.md)): closed log segments are rewritten with the person's personal payload fields replaced by erasure markers while envelopes, types and sequence numbers remain, snapshots after the earliest affected event are regenerated by replay, and `ErasureCompleted` records the hash-chain repair. Crypto-shredding (per-person keys, erased by destroying the key) would avoid rewrites but needs a public authenticated-encryption interface that PatLang does not yet expose (its ChaCha20-Poly1305 is internal to the `tls` package). Either way erasure is expensive: it touches every event whose subjects include the person and every snapshot that contains derived state, and it is the one sanctioned exception to immutability.

**Trust.** Trust values are reproducible from their evidence events, so a disputed trust judgement can be recomputed by anyone with the log. Attestations and revocations, which the calculus singles out as needing a verifiable record, are signed events.

**Interaction.** Reads are eventually consistent across services. After a learner contests a Claim, the interaction-service may for a moment show the old value until the identity-service's `LearnerModelContested` and the model-service's `ConfidenceUpdated` have been applied. Views must indicate pending changes rather than pretend to instant consistency.

**Reasoning.** Rule stores are rebuilt from the log on start (one named store per projection domain: claims, trust, goals, community, policy). Any reasoning step that is not recorded as an event or derivable from events is invisible and therefore not allowed to affect state (ANTI-03).

**Performance.** Start-up requires loading the latest snapshot and replaying the tail; without snapshots it would mean replaying years of events. Write latency includes sequencing and fan-out. Debugging moves from following a call stack to following causation chains, which needs tooling in the audit-service.

**Implementation effort.** Higher than option A: a sequencer, outboxes and inboxes, a subscription table, idempotent consumers, projection rebuild, snapshots, schema versioning, and a replay test harness from phase P0. Developers unused to event sourcing tend to reintroduce calls "just for this one query"; the compliance checks below exist for that.

**Negative.** The log is permanent in a way most data stores are not. Mistakes in event design last for the life of the DLA: a badly named event, a payload field with the wrong meaning or a missing causation identifier cannot be corrected in place, only superseded by a new schema version that every projection must then handle. Erasure is the one sanctioned rewrite and is correspondingly costly. Eventual consistency between services adds a class of defect (a view that briefly shows stale state, a decision taken on a projection one event behind) that a single shared database does not have. Diagnosing a fault means reading causation chains across services rather than a stack trace, which is a different skill and needs its own tooling.

**Neutral.** The interaction-service still answers people synchronously. Event-driven internals do not mean asynchronous conversations.

## Rejected alternatives

**Option A** was rejected because it keeps no history, couples services in time (a slow trust-service stalls Claim recording), and hides the reasons for state changes inside call sequences that leave no record. Recovering October's view of a learner would require a separate audit mechanism that would inevitably diverge from the real state. Call graphs between fifteen services also tend to become cyclic: model-service calls trust-service, which calls model-service for Claims to check. ANTI-07 describes the drift.

**Option B** was rejected because a shared database makes ownership unenforceable: any service can write any table, so "only the owning service emits state changes for its kinds" becomes a convention instead of a structural fact. Audit tables record what changed but not why, and triggers create invisible coupling. A single database also conflicts with the later need to partition and federate.

**Option C** was rejected because transient events with separately stored current state lose the property that matters most: if events are notifications and state lives elsewhere, the two can disagree, and nothing says which is right. Replay, past-state recovery and silent-change detection are impossible without a durable, ordered record that is authoritative. Option C gives the decoupling of events without their history.

## Compliance

1. **Replay equality.** The central test: discard every projection, replay the log from the beginning (and separately from each snapshot), and compare the rebuilt projections with the live ones by content hash. Any difference fails the build. This is invariant 8 of [Ontology chapter 1, section 1.11](../04-ontology/01-foundations.md).
2. **No direct calls between services.** Grep service source for `tcp_connect` and for any HTTP or RPC client addressed to another service's port; the only permitted network clients are a service's own signals port for instrumentation, the model-broker-service's language-model calls, and the federation-gateway's bridge.
3. **Owner-only state changes.** A log scan checks that every state-change event's producer is the owning service for its element kind, per the ownership table in Volume 5.
4. **Idempotency.** A test delivers every event twice to each consumer and checks that projections are unchanged by the duplicates.
5. **No state outside projections.** Code review confirms that each service's persistent state is its projection, snapshot and rule store, all rebuildable; a test deletes a service's working files, restarts it, and compares its projection with the pre-deletion state.
6. **Causation completeness.** Every state-change event has a causation identifier resolving to an earlier event in the log.

## Related

- **Principles:** AP6 (event-driven cognition), AP9 (local-first and auditable), AP10.
- **Requirements areas:** EVT, AUD, PRV, DEP.
- **ADRs:** ADR-005 (how the log is sequenced), ADR-015 (identifiers from sequence numbers), ADR-018 (deterministic replay of opinions), ADR-014 (rollback to checkpoints).
- **Anti-patterns:** ANTI-07 service coupling, ANTI-03 hidden state, ANTI-11 unbounded growth.
