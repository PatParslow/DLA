# Chapter 9: Service Contracts

This chapter gives the contract of each of the fifteen services: the event types it consumes and produces, the element kinds and records it owns, the read-only queries it answers (with parameters, result schema and consistency), the invariants it maintains, how it behaves when things fail, and the fields of its signals status. Together with chapters 1 to 8, a service conforming to its section here can be written without reference to any other service's internals. Responsibilities and rationale are in ADD chapter 5; this chapter states what an implementation must do. Clauses are numbered `SVC-<CODE>-nn`, with codes ALL (every service), EVS, AGD, POL, AUD, PER, INT, MBR, MOD, TRU, GOL, REF, DIS, IDN, COM and FED.

## 9.1 Obligations of every service

### 9.1.1 Events

Besides the types listed in its own section, every service produces `ServiceStarted`, `ServiceStopped` and `SnapshotPartWritten` about itself, may produce `AgendaItemRequested` and `ContractChecked`, and produces `AgendaItemCompleted` for every dispatched item it receives. Every service consumes `EventLogInitialised`, `SnapshotRequested`, `RollbackRequested`, `RollbackPerformed`, `ErasureRequested` and `ErasureCompleted`, and its own state events (EVT-SUB-04). The consumed lists below are the default subscriptions of Table 8.2, including these.

**SVC-ALL-01.** A service MUST be a separate PatLang program with its own outbox and inbox topics, its own projections and no shared mutable memory with any other service (ADD chapter 5, section 5.1, rule 4). It MUST change another service's state only by publishing events that service consumes (AP6, ANTI-07).

**SVC-ALL-02.** A service MUST start by loading its latest readable snapshot part, replaying from the snapshot's sequence number through the event-service's `read_range` in replay mode, then switching to live mode and publishing `ServiceStarted` (ADD chapter 6, section 6.5.3; ADD chapter 12, section 12.4).

### 9.1.2 Queries

Read-only queries are the one permitted synchronous interaction between services (ADD chapter 5, section 5.1, rule 3). Each service answers them on a localhost port registered with the port marshal under the name `<service>.query`; requests and results are canonical JSON.

**SVC-ALL-03.** Every query request MUST be an object `{"query": <name>, "params": {...}, "min_as_of": <integer> (optional), "requester": <service>}`, and every result an object `{"status": "ok" | "not_yet" | "replaying" | "halted" | "refused", "as_of": <integer>, "result": {...}}`. `as_of` is the answering service's watermark: the result is exactly the answer its projection gives after applying every event it receives up to and including `as_of`, and no later event.

**SVC-ALL-04.** When `min_as_of` is given and the answering service's watermark is below it, the service MUST either wait until it has applied events through `min_as_of` and answer, or answer immediately with status `not_yet` and its current watermark. It MUST NOT answer `ok` with an `as_of` below `min_as_of`. Whether to wait is the requester's choice expressed by `min_as_of`; the answering service never guesses.

**SVC-ALL-05.** A query MUST NOT change the answering service's state and MUST NOT publish an event as part of answering. Where computing an answer produces a value worth recording (a propagated trust value), the service publishes the recording event afterwards, as its own decision, and the answer is valid as of the `as_of` it reported.

**SVC-ALL-06.** A requester that bases a decision on a query result MUST record it in `provenance.reads` (EVT-TYP-08); disclosure rules apply to results exactly as to any other read path, through `may_disclose` where the result leaves the service holding it.

The `as_of` discipline is what makes synchronous reads compatible with an event-sourced system. The identity-service deciding a Stance at event 20523 asks the policy-service `may_record` with `min_as_of` 20522 (the last event it has itself applied); the answer is tied to a definite point in the log, and the decision event records that point. A reviewer can later reconstruct the policy state at 20522 by point-in-time replay and see why the answer was what it was.

### 9.1.3 Status

**SVC-ALL-07.** Every service MUST implement the PatLang signals lifecycle (claim a port, announce in the task registry, answer `status`, answer `quit`; ADD chapter 11, section 11.7.1) and its `status` answer MUST contain at least: `service`, `instance`, `build`, `mode` (`starting` \| `replaying` \| `live` \| `halted` \| `stopping`), `watermark`, `head_seen` (highest sequence number it knows committed), `inbox_depth`, `outbox_unacknowledged`, `pending` (size of its pending set of proposals awaiting dependencies or decisions), `current_work` (`{"item": event id, "since": ms}` or `null`), `errors_recent` (count and the last five reason codes), `halted_at` (for `halted`), and the service-specific fields listed in its section. Status data is read out of band by the audit-service and MUST NOT be published on the fabric (ANTI-12).

**SVC-ALL-08.** A service MUST handle a poison event as EVT-SUB-18 requires, MUST NOT retry a rejected envelope unchanged (EVT-SUB-14), and MUST treat a missing response from another service's query as unavailability of that query, never as a negative answer: a decision that requires a query it cannot obtain is deferred (the proposal stays pending, the work item reports `partial`), not taken on a default.

## 9.2 event-service (EVS)

**Owns.** The log and its segments, `head`, the indexes (by type, by subject, producer keys), the subscription table, snapshots and their manifests, the schema registry, the chain repair records.

**Produces.** `EventLogInitialised`, `SchemaVersionRegistered`, `SubscriptionChanged`, `SnapshotRequested`, `SnapshotTaken`, `RollbackPerformed`, `CompactionPerformed`.

**Consumes.** `EventLogInitialised`, `SchemaVersionRegistered`, `SubscriptionChanged`, `ServiceStarted`, `ServiceStopped`, `SnapshotRequested`, `SnapshotPartWritten`, `SnapshotTaken`, `RollbackPerformed`, `CompactionPerformed`, `ErasureRequested`, `ErasureCompleted`, `RetentionApplied`, `LearningFrozen`, `LearningUnfrozen`, `HeldProposalsReleased`, `HeldProposalsDiscarded`, `RollbackRequested`, and every outbox.

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `head` | none | `{"seq": integer, "recorded_at": integer}` |
| `event` | `seq` (integer) or `event_id`; `stored` (boolean, O) | The committed record, upcast (or, with `stored`, exactly as stored) to the current version for the requester, subject to the disclosure exclusion for the requester. |
| `read_range` | `subscriber` (service), `from_seq`, `to_seq` (≤ `from_seq + 9,999`), `types` (O) | `{"events": [record], "next_seq": integer}`: exactly what fan-out delivers to the subscriber in that range, including routing, holds, released proposals at their release, and upcasting (EVT-SUB-20). |
| `by_subject` | `element`, `from_seq` (O), `to_seq` (O) | `{"seqs": [integer]}`: the element's history. |
| `producer_key` | `key` | `{"seq": integer}` or `{"seq": null}`: resolves PendingRefs (EVT-ENV-15). |
| `registry` | `registry`, `name`, `version` (O) | The registered schema entries. |
| `snapshots` | none | `[{"seq", "retention_class", "pinned", "manifest_sha256"}]` |

`as_of` for every event-service query is `head` at the time of answering.

**SVC-EVS-01.** The event-service MUST be the only writer of the log, MUST perform the checks of chapter 1, section 1.13 in order, and MUST follow the sequencer loop and restart procedure of ADD chapter 6, section 6.4 exactly: a record is durable before `head` advances, fan-out completes before acknowledgement.

**SVC-EVS-02.** The event-service MUST NOT interpret payloads beyond validation, routing (section 8.2.2), freeze scope evaluation (EVT-SUB-10) and the ownership check (EVT-SUB-13). It does no domain reasoning.

**SVC-EVS-03.** On start, the event-service MUST verify the hash chain from the last verified checkpoint, honouring chain repair records (EVT-ENV-23), before opening any outbox; a verification failure MUST stop it and raise an alert, because no other service can start safely on an unverified log.

**Failure behaviour.** A crash at any point is recovered by the restart procedure; redelivered outbox messages are recognised by producer key. A full disk stops sequencing (producers' outboxes grow; nothing is lost). A segment that fails verification halts the DLA for reviewer attention.

**Status fields.** `head`, `segments_open`, `last_verified_seq`, `outbox_depths` (per topic), `fanout_lag` (head minus the lowest inbox delivery position), `rejections_last_hour` (by reason), `freezes_in_force`, `held_counts` (per owner), `snapshot_in_progress`.

## 9.3 agenda-service (AGD)

**Owns.** Agenda items and their states; budget ledgers; recurring schedules.

**Produces.** `AgendaItemScheduled`, `AgendaItemDispatched`, `AgendaItemCancelled`, `BudgetExceeded`.

**Consumes.** `EventLogInitialised`, `ServiceStarted`, `ServiceStopped`, `SnapshotRequested`, `SnapshotTaken`, `RollbackPerformed`, `AgendaItemRequested`, `AgendaItemScheduled`, `AgendaItemDispatched`, `AgendaItemCompleted`, `AgendaItemCancelled`, `BudgetExceeded`, `ResponseDelivered`, `InteractionOutcomeObserved`, `ClaimRetired`, `GoalAdopted`, `GoalRevised`, `GoalSuspended`, `GoalSatisfied`, `GoalAbandoned`, `GapIdentified`, `GapRevised`, `GapResolved`, `GapAccepted`, `InvestigationPlanned`, `InvestigationStarted`, `InvestigationPaused`, `InvestigationStepCompleted`, `InvestigationCompleted`, `InvestigationAbandoned`, `ReviewCompleted`, `SelfPredictionMade`, `EscalationRequested`, `EscalationApproved`, `EscalationCompleted`, `ErasureRequested`, `ErasureCompleted`, `RollbackRequested`.

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `agenda_status` | `limit` (O, default 20) | `{"running": [item], "next": [item], "overdue": [item], "deferred": [item]}`, each item `{"item", "item_type", "owner_service", "target", "priority", "due_at", "deadline"}`. |
| `item` | `item` (event id) | The item with its full history (scheduled, dispatches, completions). |
| `budget_status` | `budget`, `person` (O) | `{"limit": Cost, "used": Cost, "reserved": Cost, "period_end": integer}` |
| `why` | `item` | The explanation records of its scheduling and latest dispatch. |

**SVC-AGD-01.** The agenda-service MUST dispatch only items whose performer is live and below its declared concurrency, MUST check budgets before dispatching, and MUST record every deferral (`BudgetExceeded`) rather than drop work.

**SVC-AGD-02.** The agenda-service MUST NOT infer an item's failure from elapsed time (EVT-OBS-11): when a completion is overdue it consults the performer's status and reports an unresponsive performer to the audit-service; a live answer with progress extends the wait.

**SVC-AGD-03.** Every unit of background work in the DLA MUST pass through the agenda: a service that performs background work not dispatched by the agenda-service (other than the incremental reactions to events its contract states) violates the tick-manager design of ADD chapter 8, section 8.1.2.

**Failure behaviour.** On restart, dispatched items without completion are re-dispatched with `attempt + 1` after confirming, through the performer's status, that the performer is not still working on them.

**Status fields.** `queued`, `running` (with items), `overdue_count`, `deferred_count`, `budgets` (used and limit per budget), `performers` (live or not, concurrency in use).

## 9.4 policy-service (POL)

**Owns.** Consent records, grants, data subject requests, retention decisions, disclosure-class raises, reviewer keys and their authorities, the policy rule store; policy parameters are Claims it proposes (EVT-EPI-04).

**Produces.** `ClaimProposed`, `ProposalRejected`, `TrustAssignmentProposed`, `ReviewCompleted`, `ConsentRecorded`, `ConsentWithdrawn`, `DisclosureGranted`, `DisclosureRevoked`, `ErasureRequested`, `ErasureCompleted`, `RetentionApplied`, `FreezeRequested`, `DisclosureClassRaised`.

**Consumes.** `EventLogInitialised`, `SnapshotRequested`, `RollbackPerformed`, `CompactionPerformed`, `ClaimRecorded`, `ClaimRevised`, `ClaimRetired`, `TrustRevised`, `PersonRecorded`, `CommunityDetected`, `CommunityRevised`, `CommunityDissolved`, `PrivacyRequestReceived`, `ConsentRecorded`, `ConsentWithdrawn`, `DisclosureGranted`, `DisclosureRevoked`, `ErasureRequested`, `ErasureCompleted`, `RetentionApplied`, `RollbackRequested`, `PeerDiscovered`, `PeerTrustNegotiated`, `FederatedMessageSent`, `DisclosureClassRaised`.

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `may_disclose` | `element`, `recipient` (`{"kind", "ref" \| "pin"}`), `purpose` | `{"decision": "permit" \| "deny", "granularity": string (O), "rule": string, "grant": event id (O), "explanation": ExplanationRecord}`; default deny. |
| `may_record` | `subject` (person), `kind`, `purpose` | `{"decision", "consent": event id (O), "rule"}` |
| `may_observe` | `person` or `pseudonymous: true`, `channel`, `purpose` | `{"decision", "consent": event id (O), "rule"}` |
| `may_escalate` | `inputs` ([{`disclosure`, `subject`}]), `contract` | `{"decision", "failed_condition": string (O)}` |
| `consent` | `person`, `purpose` (O) | The consent records in force. |
| `policy_parameter` | `name` | `{"value", "claim": ElementRef, "policy_version"}` |
| `signer_authority` | `public_key`, `type` | `{"signer": ElementRef, "authorised": boolean}`, used by the event-service for EVT-ENV-26. |

**SVC-POL-01.** Every `may_disclose` decision MUST be logged in the policy-service's decision journal with its explanation (ADD chapter 11, section 11.7.4), and MUST apply default deny. Trust opinions are inputs to disclosure rules, never a substitute for a grant (AP7).

**SVC-POL-02.** The policy-service MUST refuse a configuration that sets a gating threshold of zero while any open channel is configured (ADD chapter 11, section 11.5.2), and MUST NOT lower any element's disclosure class (only `DisclosureGranted` permits disclosure beyond a class, to a named recipient).

**SVC-POL-03.** The policy-service MUST orchestrate erasure as specified in EVT-LPF-05 and EVT-LPF-06: request, person restriction (`FreezeRequested` with scope `person`), per-service `erasure-step` items, segment rewriting by the event-service, snapshot regeneration, `ErasureCompleted`, erasure register entry.

**Failure behaviour.** If the policy-service is unavailable, services needing a policy decision defer (SVC-ALL-08): no recording, disclosure or escalation proceeds on an assumed answer.

**Status fields.** `consents_in_force`, `grants_in_force`, `open_requests` (by kind, with deadlines), `decisions_last_hour` (permit and deny counts), `erasures_in_progress`.

## 9.5 audit-service (AUD)

**Owns.** Freeze state, reviewer decisions, the reviewer console, the alert register, the explanation walker.

**Produces.** `ClaimClassificationProposed`, `TrustAssignmentProposed`, `EscalationApproved`, `EscalationDenied`, `LearningFrozen`, `LearningUnfrozen`, `HeldProposalsReleased`, `HeldProposalsDiscarded`, `RollbackRequested`, `ReviewerDecisionRecorded`.

**Consumes.** Every event type (it is subscribed to all), every rejection topic, every held topic, and every service's status out of band.

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `explain` | `value_of` (ElementRef with fragment), `depth` (O, default 3, maximum 8) | The explanation tree: the record and, recursively, the records of its inputs, down to observation events or the depth limit. |
| `freeze_state` | none | Freezes in force with scopes, and held counts per owner. |
| `held` | `owner`, `from_seq` (O) | Held proposals (sequence numbers, types, producers, sources). |
| `alerts` | `since` (O) | Open and recent alerts. |

**SVC-AUD-01.** Reviewer commands MUST be authenticated with a second factor and signed with the reviewer's Ed25519 key before publication (ADD chapter 11, section 11.3.2; EVT-ENV-24). The audit-service MUST apply a `FreezeRequested` automatically only when it is marked `automatic_eligible` and policy permits automatic freezes for that scope, signing with the instance key; otherwise it MUST put the request before the reviewer.

**SVC-AUD-02.** The audit-service MUST NOT publish onto the fabric any information obtained through instrumentation (status answers, internal metrics), and no cognitive service may consume instrumentation (ANTI-12). Its published events are reviewer commands and decisions only.

**Failure behaviour.** If the audit-service is down, the DLA continues, but no freeze, release, rollback or reviewer decision can be issued; the supervisor treats audit-service failure as a priority alert, and services start only after it is live (ADD chapter 12, section 12.4).

**Status fields.** `alerts_open`, `freezes_in_force`, `held_total`, `services_unresponsive`, `reviewer_sessions`.

## 9.6 perception-gateway (PER)

**Owns.** No ontology kinds. Its projection is ingestion state (what has been read, pending extractions, pseudonym keys per channel).

**Produces.** `UtteranceReceived`, `ResourceIngested`, `InteractionOutcomeObserved`, `ActivityStarted`, `ActivityEnded`, `ParticipationObserved`, `ExternalSignalReceived`, `ClaimProposed`, `EvidenceProposed`, `StanceProposed`, `RelationshipProposed`, `ConceptProposed`, `ContradictionProposed`, `GoalProposed`, `QuestionProposed`, `IdentityRevisionProposed`, `PersonProposed`, `ModelCallRequested`.

**Consumes.** `EventLogInitialised`, `SchemaVersionRegistered`, `SnapshotRequested`, `RollbackPerformed`, `UtteranceReceived`, `ResourceIngested`, `ExternalSignalReceived`, `ConceptRecorded`, `EntityRevised`, `PersonRecorded`, `OrganisationRecorded`, `ConsentRecorded`, `ConsentWithdrawn`, `ErasureRequested`, `ErasureCompleted`, `RollbackRequested`; and `ModelCallCompleted` routed to it as requester.

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `ingestion_state` | `locator` | `{"resource": ElementRef (O), "content_hash", "last_retrieved": integer, "extraction": "pending" \| "done" \| "failed"}` |

**SVC-PER-01.** The perception-gateway MUST check `may_observe` before publishing any observation of a person in an observed channel (EVT-OBS-13), MUST resolve entity mentions conservatively (exact external references only; everything else becomes `PersonProposed` or `same_as` proposals), and MUST convert language-model output into proposals only, citing the model call (EVT-ENV-19).

**SVC-PER-02.** The perception-gateway MUST attribute extracted Claims to the speaker or document, never to the DLA, and MUST NOT propose a Claim attributed to a third party unless the source span is reported speech (ADD chapter 10, section 10.4.1).

**Failure behaviour.** If the broker is unavailable, observations continue and extraction requests wait in the broker's inbox (ADD chapter 10, section 10.10).

**Status fields.** `channels` (observed, with last item time), `ingest_queue`, `extractions_pending`, `proposals_last_hour`.

## 9.7 interaction-service (INT)

**Owns.** Conversation state and delivery records (Activities themselves belong to the model-service); the open learner model views; notification queues.

**Produces.** `UtteranceReceived`, `ResponseDelivered`, `InteractionOutcomeObserved`, `ActivityStarted`, `ActivityEnded`, `ParticipationObserved`, `ExternalSignalReceived`, `ClaimProposed`, `EvidenceProposed`, `StanceProposed`, `RelationshipProposed`, `ContradictionProposed`, `TrustAssignmentProposed`, `TrustObserved`, `GoalProposed`, `QuestionProposed`, `IdentityRevisionProposed`, `LearnerModelContested`, `PersonProposed`, `ModelCallRequested`, `PrivacyRequestReceived`.

**Consumes.** `EventLogInitialised`, `SnapshotRequested`, `RollbackPerformed`, `UtteranceReceived`, `ResponseDelivered`, `EntityRevised`, `QuestionRaised`, `QuestionAnswered`, `QuestionWithdrawn`, `QuestionReopened`, `IdentityRevised`, `LearnerModelRevised`, `PersonRecorded`, `RoleInferred`, `CommunityDetected`, `CommunityRevised`, `CommunityDissolved`, `ParticipationRevised`, `ConsentRecorded`, `ConsentWithdrawn`, `DisclosureGranted`, `DisclosureRevoked`, `ErasureRequested`, `ErasureCompleted`, `RollbackRequested`, `PeerDiscovered`, `DisclosureClassRaised`; and `ModelCallCompleted` routed to it, and `AgendaItemDispatched` routed to it (`outreach` items).

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `conversation` | `activity` | Turns and responses of an Activity, with disclosure applied for the requester. |
| `delivery` | `effect_key` | `{"state": "intended" \| "done", "event": event id (O)}` |

**SVC-INT-01.** The interaction-service MUST decide the content of every response from the models (a response plan) and use a language model only to phrase it (ADD chapter 10, section 10.5); it MUST record every response with its plan (`ResponseDelivered`).

**SVC-INT-02.** Every read of a model element shown to a person MUST pass `may_disclose` for that person and purpose; learner model views read the identity-service's projection with disclosure applied.

**SVC-INT-03.** The interaction-service MUST respect outreach and attention budgets (it receives outreach as dispatched agenda items), declared quiet periods and the claims discipline of ADD chapter 11, section 11.6.

**Failure behaviour.** Without the broker, responses fall back to template rendering and the person is told the DLA is in a reduced mode; without the identity-service's queries, learner model views are unavailable rather than served stale.

**Status fields.** `sessions_active`, `responses_last_hour` (phrased and template), `outreach_pending`, `contests_open`, `delivery_journal_intended`.

## 9.8 model-broker-service (MBR)

**Owns.** Prompt contracts (via `SchemaVersionRegistered`), call records, contract reliability statistics, routing configuration, escalation decisions under policy.

**Produces.** `SchemaVersionRegistered`, `ModelCallCompleted`, `EscalationRequested`, `EscalationApproved`, `EscalationDenied`, `EscalationCompleted`.

**Consumes.** `EventLogInitialised`, `SchemaVersionRegistered`, `SnapshotRequested`, `RollbackPerformed`, `BudgetExceeded`, `ContractChecked`, `ModelCallRequested`, `ModelCallCompleted`, `EscalationRequested`, `EscalationApproved`, `EscalationDenied`, `EscalationCompleted`, `ConsentRecorded`, `ConsentWithdrawn`, `ErasureRequested`, `ErasureCompleted`, `RetentionApplied`, `RollbackRequested`; and `ProposalRejected` routed to it when the rejected proposal cites model calls, and the accepting state events through the proposals' fates for reliability statistics.

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `contract` | `name`, `version` (O) | The registered contract. |
| `contract_reliability` | `name`, `model` (O) | `{"accepted": integer, "rejected": integer, "by_reason": object, "corrected": integer}` |
| `call` | `request` (event id) | The call's status and, if complete, its `ModelCallCompleted`. |

**SVC-MBR-01.** The model-broker-service MUST be the only component that calls language models and the only one that declares `tcp_allow_remote()` for model endpoints (ADD chapter 10, section 10.2). It MUST validate every output through the pipeline of ADD chapter 10, section 10.6 before publishing it.

**SVC-MBR-02.** The broker MUST NOT escalate unless disclosure, consent and budget conditions hold and, for classes marked approve-each-time, a reviewer has approved (EVT-LPF-01; ADD chapter 10, section 10.8). It MUST NOT send `sensitive` input to any model.

**SVC-MBR-03.** The broker MUST journal each output before publishing it and MUST NOT call a model in replay mode (EVT-LPF-04).

**Failure behaviour.** Ollama unavailable: requests queue; the broker records the degraded mode in `ServiceStarted.degraded`. Claude unreachable: escalation-eligible tasks run locally with a note in provenance, or wait, per the contract's routing.

**Status fields.** `queue` (interactive and background), `models_available`, `calls_last_hour`, `escalation_spend` (period), `contracts_flagged` (rising rejection rates).

## 9.9 model-service (MOD)

**Owns.** Claim, Evidence, Concept, Resource, Activity, generic Relationship; the claims rule store; the dependency index (ADD chapter 7, section 7.3.1); latest explanation records for confidence.

**Produces.** `SchemaVersionRegistered`, `ClaimProposed`, `EvidenceProposed`, `RelationshipProposed`, `ConceptProposed`, `ProposalRejected`, `ClaimRecorded`, `ClaimRevised`, `ClaimClassified`, `ClaimRetired`, `ConfidenceUpdated`, `EvidenceAttached`, `EvidenceRejected`, `ConceptRecorded`, `RelationshipChanged`, `EntityRevised`, `TrustObserved`, `ReviewCompleted`, `PersonProposed`, `ModelCallRequested`.

**Consumes.** `EventLogInitialised`, `SchemaVersionRegistered`, `SnapshotRequested`, `RollbackPerformed`, `ResponseDelivered`, `ResourceIngested`, `ActivityStarted`, `ActivityEnded`, `ClaimProposed`, `EvidenceProposed`, `ConceptProposed`, `ClaimClassificationProposed`, `ClaimRecorded`, `ClaimRevised`, `ClaimClassified`, `ClaimRetired`, `ConfidenceUpdated`, `EvidenceAttached`, `EvidenceRejected`, `ContradictionDetected`, `ContradictionResolved`, `ConceptRecorded`, `RelationshipChanged`, `EntityRevised`, `TrustRevised`, `TrustPropagated`, `TrustReviewed`, `TrustAssigned`, `MethodRegistered`, `MethodRevised`, `PersonRecorded`, `OrganisationRecorded`, `ErasureRequested`, `ErasureCompleted`, `RetentionApplied`, `RollbackRequested`, `DisclosureClassRaised`; and `AgendaItemDispatched` routed to it (`claim-review`, `expiry`).

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `claim` | `claim` | The Claim with confidence, classification, state, evidence list, provenance. |
| `claims_about` | `subject`, `predicate` (O), `state` (O), `limit` (O) | Matching Claims. |
| `find_claim` | `content_hash`, `claimant` (O) | Claims with that content hash. |
| `explanation` | `value_of` | The latest explanation record for the value. |
| `concept` | `concept` or `label` | The Concept, its Relationships and definition Claims. |
| `infer` | `rule_set`, `bindings` | Derived propositions with their premises, for the reflection- and discovery-services; inference results become Claims only through the model-service's own recording. |

**SVC-MOD-01.** The model-service MUST validate proposals in the order of ADD chapter 6, section 6.7.1, MUST record Claims from open input below the gating threshold as ephemeral rather than reject them (EVT-EPI-08), and MUST compute confidence exactly by the algorithm of Ontology chapter 3, section 3.5.1 with quantised weights.

**SVC-MOD-02.** The model-service MUST recompute confidence on evidence changes, on trust changes above the recomputation threshold, and on review; MUST place echoes of the DLA's own suggestions in the DLA's independence group (ADD chapter 7, section 7.6.1); and MUST publish Claim state transitions caused by other services' events itself (`ClaimRevised`, EVT-OBS-04).

**SVC-MOD-03.** The model-service MUST NOT retire a foundational Claim directly (EVT-EPI-09) and MUST NOT exempt any Claim from revision (ANTI-09).

**Failure behaviour.** Trust-service unavailable: the model-service uses its trust read model and marks computations needing unseen keys as pending (ADD chapter 7, section 7.8). Evidence storms: batched recomputation, one `ConfidenceUpdated` per Claim per batch.

**Status fields.** `claims_active` (by classification), `rule_store_facts`, `recompute_queue`, `stale_marked`, `proposals_pending`.

## 9.10 trust-service (TRU)

**Owns.** Trust relations; the trust rule store (recommender graph, domain transfer rules); the propagation cache; attested-trust contributions.

**Produces.** `ProposalRejected`, `TrustRevised`, `TrustPropagated`, `TrustReviewed`, `TrustAssigned`, `ReviewCompleted`.

**Consumes.** `EventLogInitialised`, `SnapshotRequested`, `RollbackPerformed`, `EvidenceRejected`, `ContradictionResolved`, `ConceptRecorded`, `RelationshipChanged`, `EntityRevised`, `TrustAssignmentProposed`, `TrustObserved`, `TrustRevised`, `TrustPropagated`, `TrustReviewed`, `TrustAssigned`, `MethodRegistered`, `MethodRevised`, `PersonRecorded`, `OrganisationRecorded`, `RoleInferred`, `CommunityDetected`, `CommunityRevised`, `CommunityDissolved`, `ParticipationRevised`, `ErasureRequested`, `ErasureCompleted`, `RetentionApplied`, `RollbackRequested`, `PeerDiscovered`, `PeerTrustNegotiated`, `AttestationIssued`, `AttestationRevoked`, `IdentityTransitionRecorded`; and `AgendaItemDispatched` routed to it (`trust-review`).

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `trust` | `trustor`, `trustee`, `domain`, `facet`, `purpose` | `{"opinion": Opinion, "derivation": "direct" \| "propagated" \| "transferred" \| "fused" \| "effective" \| "default", "explanation": ExplanationRecord}` (ADD chapter 7, section 7.4.5). For `facet: integrity` the opinion is the effective integrity (ADR-021); with no integrity evidence, `purpose: weigh-evidence` gives the presumption `(1/2, 0, 1/2)` and `purpose: gate` gives `(0, 0, 1)`. |
| `gating_weight` | `source`, `domain` | `{"g": Rational, "gate_opinion": Opinion, "explanation"}` (Ontology chapter 4, section 4.9). |
| `relations` | `trustee` or `trustor`, `domain` (O) | The relations stored. |

**SVC-TRU-01.** The trust-service MUST apply decay using each event's `occurred_at`, never the wall clock (ADD chapter 7, section 7.4.1), MUST use asymmetric weights from policy, MUST never feed propagated values back as evidence (EVT-TGD-07), and MUST NOT accept an assigned opinion with `u < 1/10` (EVT-TGD-04).

**SVC-TRU-02.** The trust-service MUST NOT hold or compute a global trust score for any entity (ANTI-04): every relation is keyed by domain and facet.

**Failure behaviour.** Propagation exceeding the node budget is pruned to top-k with a note in the explanation. On restart, cached propagations are rebuilt lazily.

**Status fields.** `relations` (by derivation), `propagation_cache_entries`, `reviews_due`, `significant_drops_last_day`.

## 9.11 goal-service (GOL)

**Owns.** Goal; the goals rule store; the condition index; effective priorities.

**Produces.** `ClaimClassificationProposed`, `ProposalRejected`, `GoalAdopted`, `GoalRevised`, `GoalSuspended`, `GoalSatisfied`, `GoalAbandoned`, `ReviewCompleted`.

**Consumes.** `EventLogInitialised`, `SnapshotRequested`, `RollbackPerformed`, `ClaimRecorded`, `ClaimRevised`, `ClaimRetired`, `ConfidenceUpdated`, `GoalProposed`, `GoalAdopted`, `GoalRevised`, `GoalSuspended`, `GoalSatisfied`, `GoalAbandoned`, `QuestionRaised`, `GapIdentified`, `GapRevised`, `GapResolved`, `GapAccepted`, `InvestigationCompleted`, `ErasureRequested`, `ErasureCompleted`, `RollbackRequested`; and `AgendaItemDispatched` routed to it (`goal-review`).

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `goal` | `goal` | The Goal with progress, effective priority and its explanation. |
| `goals` | `owner`, `state` (O) | Goals of an owner. |
| `ordered_goals` | `limit` (O) | Adopted goals by effective priority. |

**SVC-GOL-01.** The goal-service MUST record goals that conflict with value Claims as modelled, not adopted (EVT-TGD-08), MUST compute progress from desired-state conditions against Claim confidence, and MUST publish effective priority changes (`GoalRevised`) so that the agenda can reorder work.

**Failure behaviour.** Missing confidence for a condition (a Claim not yet recorded) counts as unmet; it never counts as met.

**Status fields.** `goals_adopted`, `goals_stalled`, `conditions_indexed`.

## 9.12 reflection-service (REF)

**Owns.** Contradiction; the DLA's Beliefs (Stances with holder the self); self-prediction records; review cycles; coordination statistics; the contradiction rule store.

**Produces.** `ActivityStarted`, `ActivityEnded`, `ClaimProposed`, `EvidenceProposed`, `StanceProposed`, `RelationshipProposed`, `ClaimClassificationProposed`, `ContradictionProposed`, `ProposalRejected`, `BeliefCreated`, `BeliefRevised`, `ContradictionDetected`, `ContradictionResolved`, `TrustObserved`, `GoalProposed`, `QuestionProposed`, `ReviewCompleted`, `SelfPredictionMade`, `SelfPredictionChecked`, `IdentityRevisionProposed`, `ModelCallRequested`, `FreezeRequested`.

**Consumes.** `EventLogInitialised`, `SchemaVersionRegistered`, `SnapshotRequested`, `RollbackPerformed`, `ResponseDelivered`, `InteractionOutcomeObserved`, `ActivityStarted`, `ActivityEnded`, `ContractChecked`, `ClaimProposed`, `EvidenceProposed`, `StanceProposed`, `RelationshipProposed`, `ConceptProposed`, `ContradictionProposed`, `ProposalRejected`, `ClaimRecorded`, `ClaimRevised`, `ClaimClassified`, `ClaimRetired`, `ConfidenceUpdated`, `EvidenceAttached`, `EvidenceRejected`, `BeliefCreated`, `BeliefRevised`, `StanceRecorded`, `StanceRevised`, `ContradictionDetected`, `ContradictionResolved`, `ConceptRecorded`, `TrustAssignmentProposed`, `TrustRevised`, `TrustPropagated`, `TrustReviewed`, `TrustAssigned`, `GoalAdopted`, `GoalRevised`, `GoalSuspended`, `GoalSatisfied`, `GoalAbandoned`, `GapResolved`, `InvestigationPlanned`, `InvestigationStepCompleted`, `InvestigationCompleted`, `InvestigationAbandoned`, `ReviewCompleted`, `SelfPredictionMade`, `SelfPredictionChecked`, `IdentityRevised`, `LearnerModelContested`, `ErasureRequested`, `ErasureCompleted`, `LearningFrozen`, `LearningUnfrozen`, `HeldProposalsReleased`, `HeldProposalsDiscarded`, `RollbackRequested`, `FederatedMessageReceived`; and `StanceProposed` with holder the self, `ContradictionProposed`, and `AgendaItemDispatched` routed to it (`reflection-sweep`, `self-prediction-check`, `self-prediction`).

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `belief` | `claim` | The Belief, its position, opinion, thresholds and rationale. |
| `contradictions` | `element` or `state` (`open` \| `resolved`) | Contradictions with current severity, recomputed deterministically from member confidence and centrality, with an explanation record. |
| `self_predictions` | `status` (`open` \| `checked`), `domain` (O) | Prediction records and results. |
| `coordination` | `domain` (O) | Current coordination statistics. |

**SVC-REF-01.** The reflection-service MUST apply the belief policy with hysteresis (ADD chapter 7, section 7.5), MUST run incremental contradiction detection on every `ClaimRecorded`, `ClaimRevised`, `StanceRecorded` and `BeliefCreated` it applies, and MUST confirm model-judged contradictions only against structured evidence (section 4.2.7).

**SVC-REF-02.** Self-prediction checks MUST be recorded as data (`ContractChecked`, `SelfPredictionChecked`); a wrong prediction MUST NOT be expressed as a PatLang contract failure, which would halt the program (ADD chapter 8, section 8.4.4).

**SVC-REF-03.** The reflection-service MUST publish `FreezeRequested` when a coordination signature crosses policy thresholds, with the statistics that triggered it, and MUST NOT itself suppress or discard proposals.

**Status fields.** `contradictions_open`, `beliefs` (by position), `predictions_open`, `last_sweep` (item and findings count), `coordination_alerts_open`.

## 9.13 discovery-service (DIS)

**Owns.** Question, Gap, Method, Investigation; the discovery rule store; planner action registrations.

**Produces.** `ActivityStarted`, `ActivityEnded`, `ClaimProposed`, `EvidenceProposed`, `StanceProposed`, `RelationshipProposed`, `ConceptProposed`, `ContradictionProposed`, `ProposalRejected`, `TrustObserved`, `GoalProposed`, `QuestionRaised`, `QuestionAnswered`, `QuestionWithdrawn`, `QuestionReopened`, `GapIdentified`, `GapRevised`, `GapResolved`, `GapAccepted`, `InvestigationPlanned`, `InvestigationStarted`, `InvestigationPaused`, `InvestigationStepCompleted`, `InvestigationCompleted`, `InvestigationAbandoned`, `MethodRegistered`, `MethodRevised`, `ReviewCompleted`, `ModelCallRequested`.

**Consumes.** `EventLogInitialised`, `SnapshotRequested`, `RollbackPerformed`, `InteractionOutcomeObserved`, `ClaimRecorded`, `ClaimRevised`, `ClaimClassified`, `ClaimRetired`, `ConfidenceUpdated`, `EvidenceAttached`, `EvidenceRejected`, `BeliefCreated`, `BeliefRevised`, `StanceRecorded`, `StanceRevised`, `ContradictionDetected`, `ContradictionResolved`, `ConceptRecorded`, `RelationshipChanged`, `TrustRevised`, `TrustPropagated`, `TrustReviewed`, `TrustAssigned`, `GoalAdopted`, `GoalRevised`, `GoalSuspended`, `GoalSatisfied`, `GoalAbandoned`, `QuestionProposed`, `QuestionRaised`, `QuestionAnswered`, `QuestionWithdrawn`, `QuestionReopened`, `GapIdentified`, `GapRevised`, `GapResolved`, `GapAccepted`, `InvestigationPlanned`, `InvestigationStarted`, `InvestigationPaused`, `InvestigationStepCompleted`, `InvestigationCompleted`, `InvestigationAbandoned`, `MethodRegistered`, `MethodRevised`, `LearnerModelRevised`, `CommunityDetected`, `CommunityRevised`, `CommunityDissolved`, `ErasureRequested`, `ErasureCompleted`, `RetentionApplied`, `RollbackRequested`; and `AgendaItemDispatched` routed to it (`gap-consideration`, `investigation-step`), and `ModelCallCompleted` routed to it.

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `open_gaps` | `scope` (O), `owner_model` (O), `limit` (O) | Gaps by salience. |
| `gap` | `gap` | The Gap with salience explanation and linked Questions and Investigations. |
| `investigation` | `investigation` | Plan, steps, spent and status. |
| `methods` | `domain` (O) | Methods with their trust in the domain. |
| `question` | `question` | The Question and its answers. |

**SVC-DIS-01.** The discovery-service MUST plan investigations with the planner using method costs adjusted by method trust (Ontology chapter 5, section 5.5.2), MUST record accepted gaps with reasons rather than silently ignoring unprofitable gaps, and MUST emit method trust evidence on completion.

**SVC-DIS-02.** Methods requiring people MUST NOT execute automatically: their steps go through the interaction-service as requests the person can decline, within consent and attention budgets (Ontology chapter 5, section 5.5.3). A declined or timed-out step (by its own deadline) fails and may be re-planned.

**Status fields.** `gaps_open` (by kind), `investigations` (by status), `steps_waiting_on_people`, `planner_runs_last_day`.

## 9.14 identity-service (IDN)

**Owns.** Person, Organisation, Role; `enacts_role` and Person–Person `same_as` Relationships; learners' Stances; the self `dla` element after genesis and peer `dla` elements before P7; self and learner model assemblies.

**Produces.** `ClaimProposed`, `EvidenceProposed`, `ClaimClassificationProposed`, `ProposalRejected`, `StanceRecorded`, `StanceRevised`, `RelationshipChanged`, `EntityRevised`, `GoalProposed`, `ReviewCompleted`, `IdentityRevised`, `LearnerModelRevised`, `PersonRecorded`, `OrganisationRecorded`, `RoleInferred`.

**Consumes.** `EventLogInitialised`, `ServiceStarted`, `ServiceStopped`, `SnapshotRequested`, `RollbackPerformed`, `BudgetExceeded`, `InteractionOutcomeObserved`, `ActivityStarted`, `ActivityEnded`, `ClaimRecorded`, `ClaimRevised`, `ClaimClassified`, `ClaimRetired`, `ConfidenceUpdated`, `EvidenceAttached`, `EvidenceRejected`, `BeliefCreated`, `BeliefRevised`, `StanceRecorded`, `StanceRevised`, `ContradictionDetected`, `ContradictionResolved`, `RelationshipChanged`, `EntityRevised`, `TrustRevised`, `TrustAssigned`, `GoalAdopted`, `GoalRevised`, `GoalSuspended`, `GoalSatisfied`, `GoalAbandoned`, `QuestionRaised`, `QuestionAnswered`, `QuestionWithdrawn`, `QuestionReopened`, `GapIdentified`, `GapRevised`, `GapResolved`, `GapAccepted`, `InvestigationCompleted`, `SelfPredictionMade`, `SelfPredictionChecked`, `IdentityRevisionProposed`, `IdentityRevised`, `LearnerModelRevised`, `LearnerModelContested`, `PersonProposed`, `PersonRecorded`, `OrganisationRecorded`, `RoleInferred`, `CommunityDetected`, `CommunityRevised`, `CommunityDissolved`, `ParticipationRevised`, `ConsentRecorded`, `ConsentWithdrawn`, `DisclosureGranted`, `DisclosureRevoked`, `ErasureRequested`, `ErasureCompleted`, `RetentionApplied`, `LearningFrozen`, `LearningUnfrozen`, `RollbackRequested`, `PeerDiscovered`, `FederatedMessageSent`, `IdentityTransitionRecorded`, `DisclosureClassRaised`; and `StanceProposed` with a person holder, `RelationshipProposed` routed to it, and `AgendaItemDispatched` routed to it (`identity-review`).

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `learner_model` | `person`, `view` (`summary` \| `concept` \| `beliefs` \| `history` \| `sharing` \| `data`), `viewer`, `concept` (O), `at_seq` (O) | The view of ADD chapter 9, section 9.3.1, with disclosure applied for `viewer`; `at_seq` serves history from a point-in-time workspace. |
| `self_model` | `component` (O) | Self-model components with their reasoning-access settings. |
| `person` | `person` | The Person with aliases, external references and principal status. |
| `resolve_entity` | `external_ref` | `{"element": ElementRef}` or `null`; exact matches only. |

**SVC-IDN-01.** The identity-service MUST NOT record a Stance for, or build a learner model of, a person who is not a consenting principal (EVT-EPI-05), MUST NOT infer Stances about sensitive matters, and MUST answer every contest with a recorded, visible consequence (EVT-RIC-07).

**SVC-IDN-02.** The identity-service MUST NOT merge Persons: `same_as` between Persons needs the person's confirmation or a reviewer decision (EVT-EPI-06), and both identifiers and histories remain.

**SVC-IDN-03.** Self-model content MUST describe functional capability and record only (EVT-RIC-02), and every reasoning-access change MUST be recorded (EVT-RIC-06).

**Status fields.** `principals`, `learner_models`, `contests_open`, `inferred_stances_unconfirmed`, `reviews_due`.

## 9.15 community-service (COM)

**Owns.** Community, Participation, Community Stances; the community rule store; window state.

**Produces.** `ClaimProposed`, `EvidenceProposed`, `StanceProposed`, `RelationshipProposed`, `ConceptProposed`, `ProposalRejected`, `StanceRecorded`, `StanceRevised`, `TrustObserved`, `ReviewCompleted`, `IdentityRevisionProposed`, `PersonProposed`, `CommunityProposed`, `CommunityDetected`, `CommunityRevised`, `CommunityDissolved`, `ParticipationRevised`.

**Consumes.** `EventLogInitialised`, `SnapshotRequested`, `RollbackPerformed`, `ActivityStarted`, `ActivityEnded`, `ParticipationObserved`, `StanceRecorded`, `StanceRevised`, `ConceptRecorded`, `RelationshipChanged`, `EntityRevised`, `TrustRevised`, `PersonRecorded`, `OrganisationRecorded`, `RoleInferred`, `CommunityProposed`, `CommunityDetected`, `CommunityRevised`, `CommunityDissolved`, `ParticipationRevised`, `ConsentRecorded`, `ConsentWithdrawn`, `ErasureRequested`, `ErasureCompleted`, `RetentionApplied`, `RollbackRequested`; and `StanceProposed` with a Community holder, and `AgendaItemDispatched` routed to it (`community-window`).

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `community` | `community` | The Community with phase, cohesion, `is_cop` and detection explanation. |
| `communities` | `domain` (O), `phase` (O) | Matching Communities. |
| `participation` | `participant` (principal), `community` (O) | Participations with modes and trajectories. |
| `statistics` | `community`, `measure` | Aggregate, pseudonymous statistics only. |

**SVC-COM-01.** Community detection MUST be deterministic given ordered input (so replay reproduces it), MUST be conservative (three windows, three participants by default), and MUST NOT identify non-principals (EVT-RIC-03). Merges and splits follow EVT-RIC-08.

**Status fields.** `communities` (by phase), `current_window`, `participations`, `pseudonymous_participants`.

## 9.16 federation-gateway (FED)

**Owns.** Peer `dla` elements (from P7), federation sessions and delivery state, attestation and identity-transition records, the federation key's use.

**Produces.** `SchemaVersionRegistered`, `ActivityStarted`, `ActivityEnded`, `ParticipationObserved`, `ClaimProposed`, `EvidenceProposed`, `StanceProposed`, `RelationshipProposed`, `ConceptProposed`, `ContradictionProposed`, `EntityRevised`, `TrustObserved`, `QuestionProposed`, `PersonProposed`, `CommunityProposed`, `PrivacyRequestReceived`, `PeerDiscovered`, `PeerTrustNegotiated`, `FederatedMessageSent`, `FederatedMessageReceived`, `AttestationIssued`, `AttestationRevoked`, `IdentityTransitionRecorded`.

**Consumes.** `EventLogInitialised`, `SchemaVersionRegistered`, `SnapshotRequested`, `RollbackPerformed`, `TrustRevised`, `TrustPropagated`, `TrustAssigned`, `DisclosureGranted`, `DisclosureRevoked`, `ErasureRequested`, `ErasureCompleted`, `RollbackRequested`, `PeerDiscovered`, `PeerTrustNegotiated`, `FederatedMessageSent`, `FederatedMessageReceived`, `AttestationIssued`, `AttestationRevoked`, `IdentityTransitionRecorded`, `DisclosureClassRaised`.

**Queries.**

| Query | Parameters | Result |
|-------|------------|--------|
| `peer` | `peer` or `pin` | Peer identity, agreement, protocol version and standing. |
| `delivery_state` | `msg_id` | `{"state": "queued" \| "sent" \| "acknowledged" \| "failed", "attempts": integer}` |

**SVC-FED-01.** The federation-gateway MUST convert received content into proposals and observations only, never state (ADD chapter 5, section 5.7.2), MUST check `may_disclose` for every element included in an outbound message, and MUST sign outbound messages after their `FederatedMessageSent` is committed (EVT-LPF-10).

**SVC-FED-02.** The gateway MUST record every message that passes signature verification as `FederatedMessageReceived`, accepted or not, and MUST NOT record the payload of messages that fail before verification.

**Failure behaviour.** Delivery retries use the journalled signed bytes; revocations and erasure notices are retried until acknowledged or the agreement ends (Volume 7, chapter 2, section 2.8.1).

**Status fields.** `peers` (by agreement status), `outbound_queue`, `undelivered_revocations`, `received_last_day` (accepted and rejected), `protocol_versions`.
