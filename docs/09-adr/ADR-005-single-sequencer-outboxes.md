# ADR-005: One sequencer per DLA with per-service outbox topics

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

ADR-004 makes an append-only, totally ordered event log the DLA's system of record. Fifteen services produce events into it, at different rates and on their own schedules. The perception-gateway emits observations and proposals whenever a learner speaks or a document is ingested; the trust-service emits `TrustObserved` and `TrustRevised` as outcomes arrive; the agenda-service dispatches review work every few minutes; the reflection-service emits `ContradictionDetected` whenever a new Claim conflicts with an accepted one. Something has to turn these concurrent streams into one sequence and deliver that sequence to every subscriber.

The order matters for correctness, not only for tidiness. Suppose the model-service records Claim C (event 1834), the trust-service revises trust in C's claimant (event 1835), and the model-service recomputes C's confidence (event 1836). Replaying 1836 before 1835 would compute confidence from the old trust value and produce a different opinion from the live one. Because element identifiers are derived from sequence numbers (ADR-015), a different order would also produce different identifiers, breaking every reference. A total order per DLA is therefore a requirement: every replay on every machine must apply events in the same order.

The mechanism also has to fit PatLang as it is. PatLang's durable message queue (`self_hosting/lib/queue.patlang`) stores one file per message under a per-topic directory, with publish, consume and acknowledge. Its header documents a limitation directly: two concurrent writers to the same topic can race on the single read-then-write id counter, and the established mitigation is to give each writer its own topic (`queue_writer_topic`). The library provides `queue_consume_multi(topics)`, which returns the oldest pending message from the first topic in the list that has one, together with the topic name, and `queue_pending(topic)`, which lists unacknowledged message ids. It makes no attempt to merge topics into a global order. PatLang has no distributed consensus library, and its TCP listeners bind only to `127.0.0.1` ([ADD chapter 1, section 1.6](../02-architecture/01-introduction.md), constraints C2, C3 and C5).

## Problem

How are events from many concurrently running services gathered into a single, totally ordered per-DLA log and delivered to subscribers, given PatLang's single-writer-per-topic queue?

## Options considered

**Option A: every service appends directly to a shared log topic.** Each service publishes its events to one log topic; the topic's message ids are the sequence numbers. This is the simplest topology: no intermediary, minimal latency, and consumers read one topic.

**Option B: per-service logs merged by timestamp.** Each service keeps its own log; the DLA's history is the merge of all service logs ordered by `occurred_at`. There is no central component, and services never wait on each other.

**Option C: a single sequencer consuming per-service outboxes and fanning out to per-service inboxes.** Each service publishes only to its own outbox topic `dla.<service>.outbox`, so each topic has exactly one writer. The event-service's sequencer consumes all outboxes, validates each event's envelope, assigns the next sequence number, appends to the log, and then publishes the event to the inbox topic `dla.<service>.inbox` of every subscriber according to the subscription table. The sequencer is the only writer of the log and of every inbox.

**Option D: a distributed consensus log.** Services run a consensus protocol (Raft or a Byzantine-tolerant protocol such as PBFT; Castro and Liskov, 1999) to agree on each append. There is no single point of failure, and the design extends naturally across machines.

## Decision

The DLA adopts **option C** ([ADD chapter 6](../02-architecture/06-event-architecture.md)).

1. **One sequencer per DLA**, inside event-service. It is the only component that assigns sequence numbers and the only writer of the log.
2. **One outbox per producing service**: `dla.<service>.outbox`, written only by that service. This removes the queue's concurrent-writer race by construction.
3. **The sequencer drains outboxes** with `queue_consume_multi`, rotating the order of the topic list after each event so that a busy outbox cannot starve the others (the library function always prefers the first topic with pending work). For each message it validates the envelope (known type and version, producer matches topic, producer owns the element kinds of any state change, required fields present), assigns `seq`, sets `recorded_at`, appends the event to the log, fans it out (item 4), and only then acknowledges the outbox message ([ADD chapter 6, section 6.4](../02-architecture/06-event-architecture.md) gives the full eight-step loop and restart procedure).
4. **Fan-out to inboxes**: after appending, the sequencer publishes the event to `dla.<service>.inbox` for each subscriber listed in the subscription table (changed by `SubscriptionChanged`). Each inbox has one writer, the sequencer.
5. **Delivery is at least once.** A crash between append and acknowledgement causes the outbox message to be consumed again; the sequencer detects this through the envelope's `producer_event_key` and its producer-key index, acknowledging the redelivered message (and re-running fan-out for it) without appending it again ([ADD chapter 6, section 6.4](../02-architecture/06-event-architecture.md)). A crash during fan-out causes duplicate inbox deliveries; consumers are idempotent by event identifier.
6. **Events that fail validation** (unknown type or version, producer not matching its topic, a state change for a kind the producer does not own) are not appended. The sequencer acknowledges them so they cannot block the outbox, and reports each refusal with its reason through its instrumentation to the audit-service. This is distinct from `ProposalRejected`, which is an owning service's decision about a well-formed proposal and is appended like any other event.

The following PatLang program shows the core loop in miniature, using the queue library's in-memory driver. Two services' outboxes hold three events; the sequencer drains them in rotation and assigns sequence numbers. The include path names the location of the PatLang repository on the machine where it was run.

```patlang
include "D:/PatLang/self_hosting/lib/queue.patlang"

queue_use_driver("vfs")
queue_publish("dla.model-service.outbox", "ClaimProposed:spaced-practice")
queue_publish("dla.trust-service.outbox", "TrustObserved:sam/java/ability/positive")
queue_publish("dla.model-service.outbox", "EvidenceProposed:e1")

make a function called rotate takes xs returns ys
  let ys = []
  let i = 1
  while i < list_len(xs) do
    let ys = list_push(ys, xs[i])
    let i = i + 1
  end
  return list_push(ys, xs[0])
end

let outboxes = ["dla.model-service.outbox", "dla.trust-service.outbox"]
let seq = 0
let log = []
let got = queue_consume_multi(outboxes)
while got[0] != "" do
  let topic = got[0]
  let msg_id = queue_pending(topic)[0]
  let seq = seq + 1
  let log = list_push(log, to_s(seq) + " " + got[1])
  queue_ack(topic, msg_id)
  let outboxes = rotate(outboxes)
  let got = queue_consume_multi(outboxes)
end
let i = 0
while i < list_len(log) do
  print(log[i])
  let i = i + 1
end
```

Output, from `v2_interp.exe`:

```
1 ClaimProposed:spaced-practice
2 TrustObserved:sam/java/ability/positive
3 EvidenceProposed:e1
```

Without the rotation, both model-service events would be sequenced before the trust-service event, because `queue_consume_multi` always prefers the first topic with pending work. The real sequencer adds envelope validation, durable append with a hash chain, de-duplication by `producer_event_key`, and fan-out, in the order given in [ADD chapter 6, section 6.4](../02-architecture/06-event-architecture.md).

## Consequences

**Positive.** Every replay applies events in the same order, so projections, identifiers and decisions are reproducible (ADR-015, ADR-018). The single-writer rule of PatLang's queue is respected everywhere: each outbox has one writer (its service), the log and every inbox have one writer (the sequencer). Validation happens at one choke point, so ownership of element kinds is enforced structurally: a buggy service that emits `TrustRevised` without being trust-service is stopped before its event reaches the log. Causation identifiers can always point backwards, because a cause always has a lower sequence number than its effect.

**Storage.** Each event exists transiently in an outbox and in every subscriber's inbox, in addition to its permanent place in the log. Acknowledged queue messages must be removed or compacted; otherwise queue directories grow with the log. The queue library's head pointer keeps consume and acknowledge cost bounded per message.

**Events.** Every event incurs at least two queue hops (outbox to log, log to inbox). The envelope carries a `producer_event_key` so that redeliveries can be recognised, and the sequencer maintains an index of committed keys.

**Trust and privacy.** The sequencer sees every event, including personal payloads. It must not log payload content in its instrumentation, Erasure rewrites log segments the sequencer wrote ([ADD chapter 11, section 11.4.4](../02-architecture/11-security-privacy-safety-audit.md)), so verification of the hash chain must accept breaks exactly where an `ErasureCompleted` record accounts for them.

**Interaction.** End-to-end latency from a learner's utterance to a response includes several sequencing rounds (observation, proposals, acceptances). On a single workstation with file-backed queues this is milliseconds per hop, acceptable for conversation; the interaction-service replies from current projections without waiting for every proposal to settle (ADR-001).

**Federation.** A total order per DLA does not extend across DLAs, and it should not: each DLA has its own log and sequencer. Federated messages are events in the receiving DLA's log, ordered by its sequencer (ADR-016).

**Reasoning.** Services can rely on in-order delivery within their inbox. A service that receives event 1836 knows it has already received every earlier event it subscribes to.

**Performance.** The sequencer is a throughput bottleneck and a single point of failure. Throughput is bounded by one process doing validation, a durable append and fan-out per event. For a DLA serving one owner and a module's learners this is far above need, but it must be measured at increasing event rates before release, and the event-service must restart quickly from its own durable state. If it stops, every service keeps working on its current projection but no state changes are recorded until it returns.

**Implementation effort.** Moderate: a subscription table, envelope validation, rotation, a producer-key index, a restart procedure, and fan-out. All of it uses existing PatLang queue functions.

**Negative.** One process sits on the path of every state change. Its throughput caps the DLA's event rate, its restart time is the DLA's write outage, and a defect in its validation (rejecting a valid event type, or accepting a state change from the wrong owner) affects every service at once. Every event takes at least two queue hops, so the fastest possible cross-service reaction costs two file-backed writes and reads plus validation. A consumer that cannot apply an event must not skip it, because skipping would make its projection diverge from replay; one malformed event can therefore stop a consumer until a person intervenes. These costs are accepted because they buy a single total order and a single validation point, which nothing cheaper provides.

**Neutral.** Services do not depend on the sequencer in their own code: they publish to their own outbox and consume their own inbox through the queue library, and would do the same if the log were later moved to a dedicated store. The decision fixes the ordering contract (one total order per DLA, sequence numbers assigned in one place), not the storage mechanism behind it.

## Rejected alternatives

**Option A** was rejected because it violates the queue's single-writer constraint: concurrent publishers to one topic race on id allocation and can lose or duplicate messages. Even with a lock, it would give every service write access to the log, so ownership could not be validated before append.

**Option B** was rejected because timestamps do not give a reliable total order. Host clocks drift, two events can share a millisecond, and the merge order would depend on the clock rather than on causation. Identifiers derived from a merged order would change if any service's log were replayed with corrected timestamps. Ordering by timestamp is explicitly ruled out ([Ontology chapter 1, section 1.10](../04-ontology/01-foundations.md)).

**Option D** was rejected because the DLA runs as one owner's instance on one machine first (ADR-016). Consensus solves a problem the single-node DLA does not have, at a cost in complexity, latency and implementation effort that PatLang has no library for. Where agreement between nodes is genuinely needed (revocations shared across federated DLAs), it is handled at the federation level, not inside one DLA's log.

## Compliance

1. **One writer per topic.** A static check over service configuration confirms each service publishes only to its own outbox; a runtime check in the sequencer rejects any message whose envelope producer does not match its outbox topic.
2. **Only the sequencer writes the log and inboxes.** Grep for `queue_publish` targeting log or `.inbox` topics outside event-service.
3. **Gap-free, strictly increasing sequence.** A log scan checks that `seq` values are consecutive from 1 with no duplicates.
4. **Crash recovery.** A test kills the sequencer between append and acknowledgement, restarts it, and checks that the event appears exactly once in the log.
5. **Fairness.** A load test floods one outbox and confirms that events from a second outbox are still sequenced within a bounded number of steps.
6. **Ownership validation.** A test publishes a state-change event for a kind the producer does not own and confirms it never reaches the log.

## Related

- **Principles:** AP6, AP9.
- **Requirements areas:** EVT, PER, DEP, AUD.
- **ADRs:** ADR-004 (the log this sequences), ADR-011 (PatLang's queue), ADR-015 (identifiers from sequence numbers), ADR-016 (single node first).
- **Anti-patterns:** ANTI-07 service coupling.
