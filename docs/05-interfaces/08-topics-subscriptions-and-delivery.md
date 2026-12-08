# Chapter 8: Topics, Subscriptions and Delivery

Chapters 3 to 7 say what each event means. This chapter says how events move: the topics of the message fabric, the default subscription table that decides which inbox receives which event, the ordering and delivery guarantees, freeze holding and release, the ownership check that rejects state changes from services that do not own the element, the rejection topic, the effect journal that keeps external effects idempotent, the treatment of events a consumer cannot apply, replay mode, and the reason codes of `ProposalRejected`. The architecture behind these rules is ADD chapter 6, sections 6.4 to 6.9. Clauses are numbered `EVT-SUB-nn`.

## 8.1 Topics

The fabric is a set of durable PatLang queue topics, one directory of message files per topic under `data/queues/` (ADD chapter 12, section 12.2). Each topic has exactly one writer, because the queue library allocates message identifiers safely only for a single writer (ADR-005; ADD chapter 6, section 6.5.1).

**Table 8.1: Topics.**

| Topic | Writer | Reader | Content |
|-------|--------|--------|---------|
| `dla.<service>.outbox` | the service | event-service | Envelopes the service publishes, without sequencer fields (EVT-ENV-07). |
| `dla.<service>.<instance>.outbox` | one instance | event-service | As above, when a service runs more than one instance (section 8.1.1). |
| `dla.<service>.inbox` | event-service | the service's active instance | Committed records routed to the service, in delivery order (section 8.4). |
| `dla.<service>.held` | event-service | audit-service | Proposals for which the service is owner, held by a freeze (section 8.5). |
| `dla.<service>.rejected` | event-service | the service and the audit-service | Rejection reports for envelopes the sequencer refused (section 8.7). |

**EVT-SUB-01.** Topic names MUST be formed exactly as in Table 8.1 from the canonical service names and the instance identifiers of chapter 1, section 1.4.2: lower case, dot-separated, no other components. No service may write to any topic except its own outbox (or its instance's outbox); only the event-service writes inbox, held and rejected topics.

### 8.1.1 Instances

On a single node each service runs one instance and publishes to `dla.<service>.outbox`. A stateless service (the perception-gateway, the model-broker-service) may run a second instance during an upgrade; each instance then publishes to its own `dla.<service>.<instance>.outbox`, because two writers on one topic would race. Inboxes stay per service.

**EVT-SUB-02.** At any time exactly one instance of a service MUST consume its inbox. Hand-over between instances follows the `ServiceStopped` of the old instance and the `ServiceStarted` of the new one; the new instance starts from the old one's `last_applied_seq`. The event-service MUST include every configured outbox, of every instance, in the list it passes to `queue_consume_multi`, and MUST rotate the list by one position after each consume so that service across outboxes is round-robin (ADD chapter 6, section 6.4, step 1).

## 8.2 Subscriptions

### 8.2.1 The default subscription table

Table 8.2 is the default subscription table: for each event type, its category, its permitted producers and the services whose inboxes receive it. It agrees entry for entry with the attribute tables of chapters 3 to 7. Abbreviations: ES event-service, AG agenda-service, PS policy-service, AU audit-service, PG perception-gateway, IS interaction-service, MB model-broker-service, MS model-service, TS trust-service, GS goal-service, DS discovery-service, RS reflection-service, IDS identity-service, CS community-service, FG federation-gateway. The audit-service subscribes to every type and is not repeated in the table.

**Table 8.2: Default subscriptions.**

| Type | Category | Producers | Subscribers |
|------|----------|-----------|-------------|
| `EventLogInitialised` | state | ES | every service |
| `SchemaVersionRegistered` | state | ES, MS, MB, FG | ES, PG, MB, MS, RS, FG |
| `SubscriptionChanged` | state | ES | ES |
| `ServiceStarted` | observation | any service | ES, AG, IDS |
| `ServiceStopped` | observation | any service | ES, AG, IDS |
| `SnapshotRequested` | state | ES | every service |
| `SnapshotPartWritten` | observation | any service | ES |
| `SnapshotTaken` | state | ES | ES, AG |
| `RollbackPerformed` | state | ES | every service |
| `CompactionPerformed` | state | ES | ES, PS |
| `AgendaItemRequested` | observation | any service | AG |
| `AgendaItemScheduled` | state | AG | AG |
| `AgendaItemDispatched` | state | AG | AG; routed: owner_service |
| `AgendaItemCompleted` | observation | any service | AG |
| `AgendaItemCancelled` | state | AG | AG; routed: owner_service |
| `BudgetExceeded` | state | AG | AG, MB, IDS |
| `UtteranceReceived` | observation | IS, PG | PG, IS |
| `ResponseDelivered` | observation | IS | AG, IS, MS, RS |
| `ResourceIngested` | observation | PG | PG, MS |
| `InteractionOutcomeObserved` | observation | IS, PG | AG, DS, RS, IDS |
| `ActivityStarted` | observation | IS, PG, DS, RS, FG | MS, RS, IDS, CS |
| `ActivityEnded` | observation | IS, PG, DS, RS, FG | MS, RS, IDS, CS |
| `ParticipationObserved` | observation | PG, IS, FG | CS |
| `ContractChecked` | observation | any service | MB, RS |
| `ExternalSignalReceived` | observation | PG, IS | PG |
| `ClaimProposed` | proposal | PG, IS, DS, RS, IDS, CS, PS, FG, MS | MS, RS |
| `EvidenceProposed` | proposal | PG, IS, DS, RS, IDS, CS, FG, MS | MS, RS |
| `StanceProposed` | proposal | PG, IS, DS, RS, CS, FG | RS; routed: holder: IDS for a person, RS for the self element, CS for a Community |
| `RelationshipProposed` | proposal | PG, IS, DS, RS, CS, FG, MS | RS; routed: rel_kind: MS or IDS |
| `ConceptProposed` | proposal | PG, DS, CS, FG, MS | MS, RS |
| `ClaimClassificationProposed` | proposal | RS, IDS, GS, AU | MS |
| `ContradictionProposed` | proposal | RS, PG, IS, DS, FG | RS |
| `ProposalRejected` | state | MS, TS, GS, DS, RS, IDS, CS, PS | RS; routed: proposer; MB when the proposal cites model calls |
| `ClaimRecorded` | state | MS | PS, MS, GS, DS, RS, IDS; routed: proposer |
| `ClaimRevised` | state | MS | PS, MS, GS, DS, RS, IDS |
| `ClaimClassified` | state | MS | MS, DS, RS, IDS |
| `ClaimRetired` | state | MS | AG, PS, MS, GS, DS, RS, IDS |
| `ConfidenceUpdated` | state | MS | MS, GS, DS, RS, IDS |
| `EvidenceAttached` | state | MS | MS, DS, RS, IDS; routed: proposer |
| `EvidenceRejected` | state | MS | MS, TS, DS, RS, IDS; routed: proposer |
| `BeliefCreated` | state | RS | DS, RS, IDS |
| `BeliefRevised` | state | RS | DS, RS, IDS |
| `StanceRecorded` | state | IDS, CS | DS, RS, IDS, CS; routed: proposer |
| `StanceRevised` | state | IDS, CS | DS, RS, IDS, CS |
| `ContradictionDetected` | state | RS | MS, DS, RS, IDS; routed: proposer |
| `ContradictionResolved` | state | RS | MS, TS, DS, RS, IDS |
| `ConceptRecorded` | state | MS | PG, MS, TS, DS, RS, CS; routed: proposer |
| `RelationshipChanged` | state | MS, IDS | MS, TS, DS, IDS, CS; routed: proposer |
| `EntityRevised` | state | MS, IDS, FG | PG, IS, MS, TS, IDS, CS |
| `TrustAssignmentProposed` | proposal | AU, IS, PS | TS, RS |
| `TrustObserved` | observation | IS, MS, DS, RS, CS, FG | TS |
| `TrustRevised` | state | TS | PS, MS, TS, DS, RS, IDS, CS, FG |
| `TrustPropagated` | state | TS | MS, TS, DS, RS, FG |
| `TrustReviewed` | state | TS | MS, TS, DS, RS |
| `TrustAssigned` | state | TS | MS, TS, DS, RS, IDS, FG; routed: proposer |
| `GoalProposed` | proposal | PG, IS, DS, RS, IDS | GS |
| `GoalAdopted` | state | GS | AG, GS, DS, RS, IDS; routed: proposer |
| `GoalRevised` | state | GS | AG, GS, DS, RS, IDS |
| `GoalSuspended` | state | GS | AG, GS, DS, RS, IDS |
| `GoalSatisfied` | state | GS | AG, GS, DS, RS, IDS |
| `GoalAbandoned` | state | GS | AG, GS, DS, RS, IDS |
| `QuestionProposed` | proposal | PG, IS, RS, FG | DS |
| `QuestionRaised` | state | DS | IS, GS, DS, IDS; routed: proposer |
| `QuestionAnswered` | state | DS | IS, DS, IDS |
| `QuestionWithdrawn` | state | DS | IS, DS, IDS |
| `QuestionReopened` | state | DS | IS, DS, IDS |
| `GapIdentified` | state | DS | AG, GS, DS, IDS |
| `GapRevised` | state | DS | AG, GS, DS, IDS |
| `GapResolved` | state | DS | AG, GS, DS, RS, IDS |
| `GapAccepted` | state | DS | AG, GS, DS, IDS |
| `InvestigationPlanned` | state | DS | AG, DS, RS |
| `InvestigationStarted` | state | DS | AG, DS |
| `InvestigationPaused` | state | DS | AG, DS |
| `InvestigationStepCompleted` | state | DS | AG, DS, RS |
| `InvestigationCompleted` | state | DS | AG, GS, DS, RS, IDS |
| `InvestigationAbandoned` | state | DS | AG, DS, RS |
| `MethodRegistered` | state | DS | MS, TS, DS |
| `MethodRevised` | state | DS | MS, TS, DS |
| `ReviewCompleted` | state | MS, TS, GS, DS, RS, IDS, CS, PS | AG, RS; routed: producer |
| `SelfPredictionMade` | state | RS | AG, RS, IDS |
| `SelfPredictionChecked` | state | RS | RS, IDS |
| `IdentityRevisionProposed` | proposal | RS, IS, PG, CS | IDS |
| `IdentityRevised` | state | IDS | IS, RS, IDS |
| `LearnerModelRevised` | state | IDS | IS, DS, IDS |
| `LearnerModelContested` | observation | IS | RS, IDS |
| `PersonProposed` | proposal | PG, IS, CS, FG, MS | IDS |
| `PersonRecorded` | state | IDS | PS, PG, IS, MS, TS, IDS, CS; routed: proposer |
| `OrganisationRecorded` | state | IDS | PG, MS, TS, IDS, CS; routed: proposer |
| `RoleInferred` | state | IDS | IS, TS, IDS, CS |
| `CommunityProposed` | proposal | CS, FG | CS |
| `CommunityDetected` | state | CS | PS, IS, TS, DS, IDS, CS |
| `CommunityRevised` | state | CS | PS, IS, TS, DS, IDS, CS |
| `CommunityDissolved` | state | CS | PS, IS, TS, DS, IDS, CS |
| `ParticipationRevised` | state | CS | IS, TS, IDS, CS |
| `ModelCallRequested` | observation | PG, IS, MS, DS, RS | MB |
| `ModelCallCompleted` | observation | MB | MB; routed: requester |
| `EscalationRequested` | observation | MB | AG, MB |
| `EscalationApproved` | state | MB, AU | AG, MB |
| `EscalationDenied` | state | MB, AU | MB |
| `EscalationCompleted` | observation | MB | AG, MB |
| `PrivacyRequestReceived` | observation | IS, FG | PS |
| `ConsentRecorded` | state | PS | PS, PG, IS, MB, IDS, CS |
| `ConsentWithdrawn` | state | PS | PS, PG, IS, MB, IDS, CS |
| `DisclosureGranted` | state | PS | PS, IS, IDS, FG |
| `DisclosureRevoked` | state | PS | PS, IS, IDS, FG |
| `ErasureRequested` | state | PS | every service |
| `ErasureCompleted` | state | PS | every service |
| `RetentionApplied` | state | PS | ES, PS, MB, MS, TS, DS, IDS, CS |
| `FreezeRequested` | observation | RS, PS | AU |
| `LearningFrozen` | state | AU | ES, RS, IDS |
| `LearningUnfrozen` | state | AU | ES, RS, IDS |
| `HeldProposalsReleased` | state | AU | ES, RS; routed: owners of the listed proposals |
| `HeldProposalsDiscarded` | state | AU | ES, RS; routed: owners and producers of the listed proposals |
| `RollbackRequested` | state | AU | every service |
| `ReviewerDecisionRecorded` | state | AU | routed: applies_to |
| `PeerDiscovered` | state | FG | PS, IS, TS, IDS, FG |
| `PeerTrustNegotiated` | state | FG | PS, TS, FG |
| `FederatedMessageSent` | observation | FG | PS, IDS, FG |
| `FederatedMessageReceived` | observation | FG | RS, FG |
| `AttestationIssued` | state | FG | TS, FG |
| `AttestationRevoked` | state | FG | TS, FG |
| `IdentityTransitionRecorded` | state | FG | TS, IDS, FG |
| `DisclosureClassRaised` | state | PS | PS, IS, MS, IDS, FG; routed: owner of the element |

**EVT-SUB-03.** The event-service MUST deliver each committed event to the inbox of every service the table lists for its type (as amended by `SubscriptionChanged` events in force at the event's sequence number), to every service selected by its routing rule (section 8.2.2), and to the audit-service, subject only to the disclosure exclusion of section 8.3 and the freeze diversion of section 8.5. A service MUST NOT receive an event by any other path.

**EVT-SUB-04.** Every producer of a `state` event receives it in its own inbox, whether or not Table 8.2 lists the producer: a service applies its own state changes from its inbox, in sequence order, like any other event, and MUST NOT update its projection when it publishes. Until it has applied its own event, the service treats the change as pending: it does not publish a second event that presupposes it, and it answers queries as of its last applied sequence number.

EVT-SUB-04 is what keeps a service's projection identical in live and replay mode. If the model-service updated its projection when it published `ClaimRecorded` and then again (or not) when the record came back, its live state would depend on publication timing; applying its own events only from the inbox makes the live projection a function of the log alone. The cost is latency of one fabric round trip (a few milliseconds) between a decision and its effect on the deciding service's own state, which the pending rule makes safe: a service that has published `GoalSatisfied` and not yet applied it will not, in the meantime, publish `GoalRevised` for the same goal on the basis of its stale state.

### 8.2.2 Routing rules

Some events go to a service determined by their content rather than their type. Routing rules are functions of the payload only, so the event-service can evaluate them at fan-out and again, identically, when serving replay.

| Rule | Event types | Recipient |
|------|-------------|-----------|
| `owner_service` | `AgendaItemDispatched`, `AgendaItemCancelled` | The service named in the payload field `owner_service`. |
| `requester` | `ModelCallCompleted` | The service named in `requester`. |
| `proposer` | `ProposalRejected`, the accepting state events marked "routed: proposer" | The producer of the proposal named in `proposal` (or, for `ClaimRecorded`, `EvidenceAttached` and the like, the producer of the event named in `causation_id` when that event is a proposal). `ProposalRejected` also goes to the model-broker-service when its `model_calls` is present. |
| `holder` | `StanceProposed` | identity-service when `holder` is a person; reflection-service when it is the self element; community-service when it is a Community; identity-service for any other `dla` holder. |
| `rel_kind` | `RelationshipProposed` | identity-service for `enacts_role` and for `same_as` whose ends are both Persons; model-service for every other kind. |
| `owners` | `HeldProposalsReleased`, `HeldProposalsDiscarded` | The services in `owners` (and, for discards, in `producers`). |
| `applies_to` | `ReviewerDecisionRecorded` | The services in `applies_to`. |
| `element-owner` | `DisclosureClassRaised` | The service in `owner`. |
| `producer` | `ReviewCompleted` | The producer itself (EVT-SUB-04). |

**EVT-SUB-05.** A routing rule MUST select recipients only from the fifteen canonical services, and an event whose routing field names a service that does not exist or is not enabled (the federation-gateway before P7) MUST be committed and delivered to the remaining recipients; the event-service reports the unroutable field to the audit-service. The owner of a proposal kind is defined by its routing: the service a proposal is routed to as owner is the only service that may decide its fate (EVT-EPI-07).

## 8.3 Fan-out and disclosure

Fan-out is step 7 of the sequencer loop (ADD chapter 6, section 6.4): after the record is durable and `head` is updated, the event-service publishes it to each recipient's inbox in sequence order, then acknowledges the outbox message.

**EVT-SUB-06.** The event-service MUST NOT deliver an event whose envelope `disclosure` is `sensitive` to the model-broker-service, the federation-gateway or the perception-gateway, whatever Table 8.2 or a routing rule says (EVT-TYP-12). Such an event is still committed and still delivered to every other recipient. A producer that needs a sensitive matter handled by one of the three MUST NOT route around the exclusion; the matter is handled without them (template rendering for responses, no extraction, no federation).

**EVT-SUB-07.** The event-service MUST complete fan-out of event `n` to every recipient before fanning out event `n + 1`, and MUST re-run fan-out for any committed event whose fan-out may not have completed before a crash (ADD chapter 6, section 6.4, restart procedure and step 3). Because re-running fan-out may deliver an event twice, delivery is at least once.

The exclusion makes the disclosure class an enforced property of the fabric rather than a convention each consumer must remember. Its consequence for the design of producers is that a service whose function depends on one of the three excluded services must decide what to do when the content is sensitive before it publishes, which is the right place for the decision: the interaction-service, for example, renders responses about a sensitive conversation from templates rather than asking the model broker to phrase them (ADD chapter 11, section 11.5.5).

## 8.4 Ordering, delivery and idempotency

**EVT-SUB-08.** Every inbox MUST receive its events in strictly increasing sequence order, except that released held proposals are delivered as part of their release event (section 8.5). A consumer MUST record, durably and atomically with the projection change, the highest sequence number it has applied (its watermark). On receiving an event with `seq` at or below its watermark, it MUST acknowledge it without applying it.

**EVT-SUB-09.** A consumer MUST NOT acknowledge an inbox message before the event's application, and any effect journal entries it implies, are durable. A crash between application and acknowledgement leads to redelivery, which the watermark makes harmless.

Idempotency by watermark is stronger than idempotency by event identifier and cheaper: one integer per service rather than a set of identifiers, and it also detects a delivery gap (an event arriving with `seq` more than one above the watermark is legitimate, since the service does not subscribe to every type, but the event-service's delivery log lets the consumer confirm, through the `read_range` query, that nothing routed to it was skipped). Total order per DLA means that every consumer applies the events it shares with any other consumer in the same relative order, so two services' projections never disagree about which of two events came first.

There are no cross-service transactions (ADD chapter 6, section 6.5.2). If the model-service accepts a Claim while the goal-service is stopped, the goal-service applies `ClaimRecorded` when it restarts and replays; nothing waits for it. The consequence for design is that every reaction to an event must be correct whenever it happens, which is why reactions are expressed as functions of the projection at the event's sequence number, not of the time at which they run.

## 8.5 Held topics, release and discard

While a `LearningFrozen` is in force (from the sequence number after its own until the matching `LearningUnfrozen`), the event-service evaluates each committed proposal against the freeze scope at fan-out.

**EVT-SUB-10.** A proposal is in scope when its routed owner's element kind or the proposal's domain, source or person matches the freeze scope (`global` matches every proposal; `domain` matches proposals whose payload `domain`, `claim_subjects` or `about` lies in or under a listed Concept; `source` matches proposals whose `claimant`, `source`, `holder` or `asserted_by` is listed; `kind` matches by the element kind the proposal would create or change; `person` matches proposals with a listed person in `subjects`). An in-scope proposal MUST be delivered to `dla.<owner>.held` instead of the owner's inbox. It MUST still be delivered to every non-owner subscriber (the reflection-service's coordination statistics and the audit-service), because the freeze limits what the DLA learns, not what it observes about attempts to teach it.

**EVT-SUB-11.** Release (`HeldProposalsReleased`) and discard (`HeldProposalsDiscarded`) MUST be applied in log order. On release, the event-service delivers the release event to each owner listed; the owner reads the listed proposals from the log by sequence number (`event` query) and applies them in ascending order as part of applying the release event, advancing its watermark to the release event's number (EVT-LPF-08). On discard, the listed proposals are removed from the held topic and receive the fate `held_discarded` (EVT-LPF-09).

**EVT-SUB-12.** The hold decision MUST be a deterministic function of the log up to the proposal's sequence number (the freezes in force and the proposal's payload), and the event-service MUST apply the same function when serving replay, so that a replaying owner receives exactly what the live owner received: held proposals at the position of their release, discarded ones never.

Releasing proposals into an inbox at their original sequence numbers would break both ordering and idempotency: the owner's watermark is already past them, so it would discard them as duplicates. Delivering them inside the release event keeps the inbox monotonic and gives replay a single, recorded point at which the held proposals entered the owner's decisions. The consequence is that a released proposal is decided against the owner's state at release time, not at proposal time; this is intended, since the reviewer's release is itself a judgement made with knowledge the DLA lacked when the proposal arrived. Because EVT-EPI-03 lets proposals carry `expected_revision`, an owner can still detect and reject a released proposal that no longer applies (`stale_revision`).

## 8.6 Ownership and rejection of non-owner state changes

Category and producer checks (EVT-ENV-08) establish that a service may publish a type. The ownership check establishes that it may publish it for these elements.

**EVT-SUB-13.** For each `state` event, the sequencer MUST check that the producer owns every element the event modifies (named in its payload's element fields) and every kind it creates, using the ownership table: Table 5.2 of ADD chapter 5, extended as follows. The self `dla` element is owned by the identity-service from sequence 2 onward; peer `dla` elements by the federation-gateway from P7 (before P7, by the identity-service); `enacts_role` and Person–Person `same_as` Relationships by the identity-service; Community Stances by the community-service; Organisations by the identity-service; freeze state and reviewer decisions by the audit-service; self-prediction records and review cycles by the reflection-service; consent records, grants, data subject requests and retention decisions by the policy-service; agenda items by the agenda-service; attestation and identity-transition records by the federation-gateway. A violation MUST be rejected with reason `not_owner`.

**EVT-SUB-14.** A `not_owner` rejection indicates a defect in the producer, not a disagreement. The sequencer MUST, in addition to the rejection report, raise an alert to the audit-service through its signals channel, and the producer MUST report the rejection to its operator (it appears in the producer's status as a recent error) and MUST NOT retry the same envelope.

The sequencer can check ownership mechanically because element identifiers carry their kind (`<dla-id>/<kind>/<seq10>`) and the ownership table is a function of kind (refined for Relationships by `rel_kind` and for Stances by holder kind). What it cannot check is ownership of elements named only inside free-form payload values; for that reason payload schemas name every modified element in a typed ElementRef field, never inside a string.

## 8.7 The rejection topic

**EVT-SUB-15.** For every envelope it refuses (any check of chapter 1, section 1.13 except check 8, redelivery), the event-service MUST publish a rejection report to `dla.<producer service>.rejected` and acknowledge the outbox message. The report is a JSON object with fields `producer_event_key`, `message_sha256` (of the received bytes), `reason` (the code of chapter 1, section 1.13), `check` (its number), `detail` (at most 1,024 characters) and `rejected_at` (milliseconds). It MUST NOT contain the rejected payload. A `key_reuse_conflict` (EVT-ENV-17) is reported the same way, although the redelivery itself is not rejected.

Rejection reports are not events: a rejected envelope never had a sequence number, and putting a report of it into the log would let malformed or malicious input create log entries. The audit-service reads every rejection topic; the producer reads its own to learn of its defects. Rejections at the sequencer (an envelope is malformed) and rejections by an owner (`ProposalRejected`, a well-formed proposal the owner declines) are different things with different consumers, and the volume keeps them apart.

## 8.8 Effect journal and idempotency keys

In live mode some services perform effects outside the DLA: delivering a message to a person, calling a language model, fetching a web page, sending a federation message, writing a snapshot part. If a service crashes between the effect and the event recording it, a restart may repeat the effect (ADD chapter 6, section 6.5.4).

**EVT-SUB-16.** Every external effect MUST carry an idempotency key `<causing event id>#<effect index>`, where the causing event is the committed event whose application triggered the effect and the effect index numbers the effects that application performs, from 0. Before performing an effect, the service MUST look the key up in its effect journal (`data/journals/<service>/`): if an entry with state `done` exists, it MUST use the recorded result instead of performing the effect again; if an entry with state `intended` exists, it MUST apply the effect's own idempotency mechanism (a delivery channel's message identifier, the federation message's `msg_id`) or, where none exists, treat the effect as possibly performed and record that fact in the event it publishes.

**EVT-SUB-17.** A service MUST write the journal entry `intended` durably before performing the effect and `done`, with the result or a blob reference to it, durably after; and MUST publish the event recording the effect only after `done` is durable. The event carries the key (for example `ResponseDelivered.effect_key`).

The model broker's journal holds each call's raw output under `<request id>#0`, so a broker that crashes after Ollama returns but before `ModelCallCompleted` is committed publishes the journalled output on restart rather than calling again (EVT-LPF-04): the log never records two different outputs for one request. The interaction-service's journal prevents duplicate messages to learners in the common case; when its channel has no idempotent delivery and the entry is `intended`, it delivers again and records the possible duplicate, because a duplicated message is a nuisance while a lost one may be a harm. Journals are purged by erasure like any other store (EVT-LPF-05) and pruned once the recording event is older than the latest snapshot.

## 8.9 Poison events

A committed event is valid by construction: the sequencer validated it. An event a consumer cannot apply therefore indicates a defect in the consumer (an apply function that is not total), in an upcaster, or in the sequencer's validation.

**EVT-SUB-18.** A consumer whose apply function fails on a committed event MUST stop applying events, MUST NOT acknowledge the failing event or any later one, MUST NOT skip it, MUST publish `ServiceStopped` with reason `poison-event` and `failed_seq` (EVT-OBS-08), MUST report mode `halted` with the failing sequence number on its status interface, and MUST raise an alert to the audit-service. It MUST continue to answer read-only queries, reporting `as_of` its watermark.

**EVT-SUB-19.** A halted service resumes only by a corrected build that applies the event, started by service replay (ADD chapter 6, section 6.9.1), or by a reviewer-authorised rollback that excludes the event (`RollbackRequested` with an `event` exclusion), which records in the log that the event is treated as never accepted. No configuration, command or automatic policy may make a service skip an event silently.

Skipping is forbidden because it breaks the replay invariant in a way nobody can see: the halted service's projection would silently differ from what the log says, and every later decision it made would rest on that difference. Halting is visible at once, confines the damage to one service (others continue; events for the halted service wait in its inbox), and leaves the remedy to a person who can see why the event failed. The cost is availability of one service, which the supervisor's alerting and the reviewer console make prominent (ADD chapter 12, section 12.4).

## 8.10 Replay mode

**EVT-SUB-20.** A service in replay mode MUST read events through the event-service's `read_range` query, which applies the same routing, hold, disclosure-exclusion and upcasting rules as live fan-out, at the subscription table in force at each event's sequence number. In replay mode a service MUST NOT publish events, perform external effects, call language models, deliver messages or answer queries as live (it answers with `as_of` its replay position and status `replaying`). It MUST apply each event exactly as in live mode, using recorded values (model outputs in `ModelCallCompleted`, query results in `provenance.reads`, noise draws in `FederatedMessageSent`) rather than recomputing them.

**EVT-SUB-21.** Applying the same events in replay mode and in live mode MUST yield identical projections. The nightly verification replay (ADD chapter 7, section 7.8) checks this and reports the first diverging event; a divergence is treated as a defect of the same severity as a poison event.

The rule that decisions made with a read-only query are not re-derived in replay (EVT-TYP-08) is what makes this possible for decisions that consulted another service: the event records the decision; replay applies the decision.

## 8.11 `ProposalRejected` reason codes

An owner rejects a proposal with one of the following codes, in the `reason` field of `ProposalRejected` (chapter 4, section 4.2.8). The `check` field gives the validation step (ADD chapter 6, section 6.7.1).

**Table 8.3: ProposalRejected reasons.**

| Code | Step | Meaning |
|------|------|---------|
| `schema_invalid` | 1 | Well formed for the registry but semantically malformed for the kind (an empty proposition after normalisation, a condition list with contradictory thresholds). |
| `reference_unresolved` | 2 | A referenced element does not exist, or a foreign reference appears where none is allowed. |
| `invalid_state` | 2 | The target exists but its lifecycle state does not permit the change (Ontology chapter 7, rule 2). |
| `stale_revision` | 2 | `expected_revision` is behind and the suggestion no longer applies (EVT-EPI-03). |
| `attribution_missing` | 3 | No claimant, holder, source or assigner identifiable. |
| `consent_absent` | 4 | The person concerned has not consented to this processing purpose. |
| `disclosure_refused` | 4 | Recording the element would breach a disclosure rule (for example, personal data in a public-class context). |
| `kind_rule_failed` | 5 | A kind-specific rule failed: predicate arity or types, excerpt hash mismatch, a dogmatic assigned opinion, prohibited self-description. |
| `gating_refused` | 6 | Gating forbids the proposal's effect entirely (a Concept whose gated label count falls short). Claims are never refused for gating (EVT-EPI-08). |
| `duplicate` | 5 | The same content is already recorded with the same attribution; `existing` names it. |
| `dependency_rejected` | 0 | A PendingRef dependency was rejected, discarded or excluded (EVT-ENV-15). |
| `not_authorised` | 4 | The proposer or assigner lacks authority for the purpose (policy parameters, trust assignment after bootstrap). |
| `reviewer_declined` | 4 | A required `ReviewerDecisionRecorded` declined it. |
| `subject_erased` | 2 | The proposal concerns a person whose data has been erased or is under erasure restriction. |
| `misrouted` | 0 | The proposal reached a service that does not own its kind; indicates a routing defect, reported to the audit-service. |
| `superseded` | 0 | A later proposal from the same producer for the same target replaced it before it was decided. |

The code `held_discarded` is not published in `ProposalRejected`; it is the fate implied by `HeldProposalsDiscarded` (EVT-LPF-09), listed here because consumers resolving pending references and the model broker's reliability statistics treat it as a rejection reason.

**EVT-SUB-22.** Reason codes are an enumeration closed within a major version of `ProposalRejected` (EVT-TYP-18). An owner MUST use the most specific applicable code and MUST put the human-readable explanation in `detail`, never a new code.

Rejections are data (ADD chapter 6, section 6.7.1). The model broker divides rejections by contract and by reason to find extraction contracts whose outputs are malformed (`kind_rule_failed`), ungrounded (`reference_unresolved`) or redundant (`duplicate`); the reflection-service watches for sudden rises in `gating_refused` or in rejections from new sources, which are among the coordination signatures of ADD chapter 7, section 7.7.
