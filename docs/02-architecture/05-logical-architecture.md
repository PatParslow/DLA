# Chapter 5: Logical Architecture

This chapter defines the DLA's logical structure: its services, what each owns, what each consumes and produces, and how they are connected. Volume 5 gives the exact event schemas and service contracts; this chapter gives the responsibilities and the reasoning behind the division.

## 5.1 Design rules for services

Five rules govern how responsibilities are divided.

1. **Services are named for the models they maintain.** The trust-service maintains the trust model. It is not a "trust calculator" that other services call; it is the authority on trust, and others learn about trust by consuming its events or reading its projection.
2. **Each element kind has exactly one owning service.** Only the owner may emit state-change events for that kind. Others may propose changes (proposal events) or emit observations. Ownership makes authority clear and keeps the single-writer discipline of the event log meaningful at the domain level.
3. **Services coordinate through events.** No service calls another to change state (AP6). Read-only queries against another service's projection are allowed, for example the interaction-service reading the learner model to render a view.
4. **Each service is a separate PatLang program** with its own inbox and outbox topics, its own projections, its own instrumentation, and no shared mutable memory with other services. Services can be stopped, restarted, replayed and (later) moved to other machines independently.
5. **Language models are reached only through the model broker** (AP8).

## 5.2 Service catalogue

**Table 5.1: Services by layer.**

| Layer | Service | Owns |
|-------|---------|------|
| Substrate | event-service | the event log, sequencing, subscriptions, snapshots, replay |
| Substrate | agenda-service | the agenda of cognitive work; scheduling and dispatch |
| Substrate | policy-service | consent records, disclosure grants, retention rules, policy parameters, data subject requests |
| Substrate | audit-service | instrumentation aggregation, reviewer console, freeze and rollback commands, explanation queries |
| Operational | perception-gateway | ingestion of conversations, documents and channel feeds; observation events; extraction proposals |
| Operational | interaction-service | conversations, responses, notifications, open learner model views |
| Operational | model-broker-service | all language-model calls, prompt contracts, call logs, escalation |
| Epistemic | model-service | Claim, Evidence, Concept, Resource, Activity, generic Relationship; the knowledge model |
| Epistemic | trust-service | Trust relations; the trust model |
| Epistemic | goal-service | Goal; the goal model |
| Reflective | discovery-service | Question, Gap, Method, Investigation |
| Reflective | reflection-service | Contradiction; the DLA's own Stances (Beliefs); review cycles; self-prediction checks; consolidation |
| Reflective/social | identity-service | Person, Role, identity strands; learner Stances; the self model and learner models |
| Social | community-service | Community, Participation; community models |
| Social (phase 7) | federation-gateway | peers, federation sessions, signed exchange, attestations |

**Figure 5.1: Service topology.**

```mermaid
flowchart TB
    subgraph Fabric[Message fabric]
      ES[event-service<br/>log + sequencer]
    end
    PG[perception-gateway] -->|outbox| ES
    IS[interaction-service] -->|outbox| ES
    MB[model-broker-service] -->|outbox| ES
    MS[model-service] -->|outbox| ES
    TS[trust-service] -->|outbox| ES
    GS[goal-service] -->|outbox| ES
    DS[discovery-service] -->|outbox| ES
    RS[reflection-service] -->|outbox| ES
    IDS[identity-service] -->|outbox| ES
    CS[community-service] -->|outbox| ES
    AG[agenda-service] -->|outbox| ES
    PS[policy-service] -->|outbox| ES
    AU[audit-service] -->|outbox| ES
    FG[federation-gateway] -->|outbox| ES
    ES -->|inboxes| PG & IS & MB & MS & TS & GS & DS & RS & IDS & CS & AG & PS & AU & FG
    PG -.request/response via events.-> MB
    IS -.reads projections.-> IDS
    IS -.reads projections.-> MS
    AU -.instrumentation signals.-> PG & IS & MB & MS & TS & GS & DS & RS & IDS & CS & AG & PS & FG
```

Every service writes only to its own outbox topic and reads only its own inbox topic. The event-service consumes all outboxes, sequences what it accepts into the log, and copies each accepted event into the inboxes of the services subscribed to its type. Dotted lines show the permitted exceptions to pure event flow: read-only projection queries, and the audit-service's out-of-band instrumentation channel, which uses PatLang signals rather than the event fabric so that audit never becomes an input to cognition (chapter 11).

## 5.3 Substrate services

### 5.3.1 event-service

**Purpose.** Maintain the DLA's single, totally ordered, append-only event log; route events; take snapshots; support replay.

**Responsibilities.**

- Consume all service outboxes; validate each event's envelope and schema version; enforce ownership (a state-change event for a kind may come only from that kind's owner); assign the next sequence number and identifier; append to the log durably; acknowledge the outbox message.
- Maintain the subscription table (which services receive which event types) and fan accepted events out to subscriber inboxes.
- Take snapshots on request and on schedule; manage snapshot retention.
- Serve replay: deliver ranges of the log to a service rebuilding its projections, at a controlled rate.
- Apply compaction to eligible events (Ontology chapter 7, section 7.11).
- Enforce learning freeze at the fabric level: while a freeze is active for a scope, proposals in that scope from non-exempt producers are accepted into the log (they are observations of what was proposed) but not fanned out to the owning services, and are queued for reviewer release or discard.

**Owns.** The log, the sequence counter, the subscription table, snapshots.

**Consumes.** All outboxes. **Produces.** `EventLogInitialised`, `SnapshotTaken`, `SubscriptionChanged`, `SchemaVersionRegistered`, `RollbackPerformed` (on reviewer command via audit-service).

**Why one service.** Exactly one writer to the log gives total order and avoids the queue's multi-writer race (constraint C5; ADR-005). The event-service does no domain reasoning, which keeps it small, fast and easy to verify.

### 5.3.2 agenda-service

**Purpose.** Own the DLA's agenda of cognitive work and dispatch it, so that the DLA operates continuously (AP10). It is the central "tick manager": it hands out each unit of work and can always say what is being done.

**Responsibilities.**

- Maintain agenda items: scheduled reviews (Claim, trust, goal, identity, community), salient Gaps awaiting investigation, investigation steps due, self-prediction checks due, retention and compaction jobs, snapshot schedule.
- Order items by effective priority (from goals and gap salience) and due time.
- Dispatch items to the owning service by emitting `AgendaItemDispatched`-class events (the dispatch events are specified in Volume 5) into the owner's inbox via the fabric; track completion.
- Enforce budgets: compute time, language-model time, escalation spend, and human attention, so background work never starves interaction.
- Answer status queries: what is running, what is queued, what is overdue.

**Owns.** Agenda items. **Consumes.** Goal, gap, investigation, review-due and budget events. **Produces.** `AgendaItemScheduled`, `AgendaItemDispatched`, `AgendaItemCancelled`, `BudgetExceeded`. `AgendaItemCompleted` and `ReviewCompleted` are emitted by the service that did the work (each owner reviews its own elements); the agenda-service consumes them.

**Why a separate service.** If each service scheduled its own background work, there would be no single place to see what the DLA is doing, no way to prioritise across services, and silent gaps where nothing is scheduled. A central dispatcher gives automatic coverage of every phase of work, which is also what makes the DLA's activity observable from outside.

### 5.3.3 policy-service

**Purpose.** Hold and evaluate the rules that constrain the DLA: consent, disclosure, retention, and policy parameters.

**Responsibilities.**

- Record consent (`ConsentRecorded`, `ConsentWithdrawn`) and lawful basis for each principal.
- Record disclosure grants and revocations; evaluate disclosure decisions as logic rules over element disclosure class, grants, recipient, purpose and trust.
- Hold policy parameters (trust asymmetry, decay factors, thresholds) as foundational Claims with the owner and designers as claimants, versioned.
- Handle data subject requests (access, rectification, erasure, portability) by orchestrating the services involved (chapter 11).
- Schedule retention via the agenda.

**Owns.** Consent records, grants, policy parameter Claims, data subject requests. **Produces.** privacy events (`ConsentRecorded`, `DisclosureGranted`, `ErasureRequested`, `ErasureCompleted`, `RetentionApplied` ...).

**Query interface.** `may_disclose(element, recipient, purpose) → decision + explanation`, read-only, used by the interaction-service, model broker (before escalation) and federation-gateway.

### 5.3.4 audit-service

**Purpose.** Give human reviewers and operators out-of-band visibility and control.

**Responsibilities.**

- Collect status from every service's signals interface; present a reviewer console (current activity, health, budgets, anomalies, freeze state).
- Accept reviewer commands: freeze/unfreeze learning (by domain, source or globally), roll back to a snapshot, release or discard queued proposals, approve escalations and consolidations. Commands are authenticated and recorded as events (`LearningFrozen`, `RollbackPerformed` ...).
- Answer explanation queries by walking explanation records and provenance.
- Raise alerts: coordination signatures, budget exhaustion, service failures, contract violations.

**Separation rule.** Data collected by audit through signals is never published back onto the fabric as input to cognitive services. Reviewer commands are events; observations of internal state are not (chapter 11; ANTI-12).

## 5.4 Operational services

### 5.4.1 perception-gateway

**Purpose.** Bring the world into the DLA as observations and proposals.

**Responsibilities.**

- Receive conversation turns from the interaction-service and channel adapters, and documents from ingestion folders or fetches; emit observations (`UtteranceReceived`, `ResourceIngested`, `ActivityStarted/Ended`, `ParticipationObserved`).
- Request extraction from the model broker (candidate entities, Claims, stances, questions, labels, sentiment of feedback), and convert the broker's validated structured output into proposals (`ClaimProposed`, `EvidenceProposed`, `StanceProposed`, `QuestionProposed`, `RelationshipProposed`).
- Resolve mentions against known entities conservatively (Ontology chapter 2, section 2.4), proposing `same_as` rather than merging.
- Check consent before observing: no observation of a person in a channel unless policy permits.

**Owns.** Nothing in the ontology (it produces observations and proposals only). Holds ingestion state (what has been read) as its projection.

### 5.4.2 interaction-service

**Purpose.** Conduct the DLA's side of interaction with people.

**Responsibilities.**

- Serve the conversational interface; turn incoming messages into events for the perception-gateway; assemble response plans from the models (what to explain, what to ask, what to suggest); request phrasing from the model broker under the claims discipline; deliver responses (`ResponseDelivered`).
- Serve open learner model views: render Claims, Stances, goals and explanations for the learner; accept contests (`LearnerModelContested`) and disclosure changes.
- Send notifications and requests that investigations need (questions to experts, exercises offered to learners), respecting preferences and attention budgets; record outcomes.
- Serve the owner's views (with learners' grants applied) and the reviewer's links into the audit console.

**Owns.** Conversation state (as Activities via the model-service; delivery records). **Reads** projections of the identity-, model-, goal- and discovery-services.

**Response planning is model-driven.** The content of a response is decided from the models: the learner's current Stances and competence, open Gaps, adopted goals, the DLA's Beliefs and their confidence. The language model phrases a plan; it does not decide what to say. This is the operational meaning of AP8 in interaction (chapter 10, section 10.5).

### 5.4.3 model-broker-service

**Purpose.** Be the only gateway to language models.

**Responsibilities.**

- Maintain prompt contracts: versioned templates with input schemas, output schemas and validation rules (chapter 10).
- Route calls: local Ollama models by task, with escalation to Claude only when policy, budget, consent and disclosure checks pass.
- Validate outputs against schemas; reject malformed output; record `ModelCallCompleted` with model, contract version, inputs (by reference where personal), outputs, timing and cost.
- Track contract reliability (outputs later accepted vs rejected), feeding self-trust for extraction tasks.

**Owns.** Prompt contracts, call logs. **Produces.** `ModelCallCompleted`, `EscalationRequested/Approved/Denied/Completed`.

## 5.5 Epistemic services

### 5.5.1 model-service

**Purpose.** Maintain the knowledge model.

**Responsibilities.**

- Validate Claim, Evidence, Relationship, Concept and Resource proposals; accept (`ClaimRecorded`, `EvidenceAttached`, `RelationshipChanged`, `ConceptRecorded`) or reject (`ProposalRejected`) them.
- Compute confidence (Ontology chapter 3, section 3.5) on evidence changes, relevant trust changes and review; emit `ConfidenceUpdated` with explanation records.
- Manage classification and migration (`ClaimClassified`), expiry of ephemeral Claims and retirement (`ClaimRetired`).
- Maintain the claims rule store (structured Claims as facts, the predicate catalogue, inference rules) and run inference on request from the reflection- and discovery-services, recording inferred Claims with `inference` evidence.
- Maintain the concept graph and propose Concepts from label usage (gated by trust).

**Owns.** Claim, Evidence, Concept, Resource, Activity, generic Relationship.

### 5.5.2 trust-service

**Purpose.** Maintain the trust model.

**Responsibilities.**

- Apply `TrustObserved` evidence with asymmetric weights and decay; emit `TrustRevised`.
- Compute propagated trust (Ontology chapter 4, section 4.6) for keys needed by decisions, cache best paths, and invalidate on change; emit `TrustPropagated`.
- Record assigned trust (`TrustAssigned`) and attested trust from federation.
- Run trust reviews scheduled by the agenda; emit `TrustReviewed`.
- Answer trust queries (`trust(trustor, trustee, domain, facet) → opinion + explanation`), including domain transfer, for the model-, policy-, discovery- and federation-services.
- Compute gating weights for trust-gated learning; flag large drops to the reflection-service.

**Owns.** Trust relations. Maintains the trust rule store (recommender graph, domain transfer rules).

### 5.5.3 goal-service

**Purpose.** Maintain the goal model.

**Responsibilities.** Validate goal proposals; record adoption decisions (consulting the DLA's values and conflicting goals); compute progress from desired-state conditions as Claim confidence changes; compute effective priority; detect stalled goals; emit `GoalAdopted`, `GoalRevised`, `GoalSuspended`, `GoalSatisfied`, `GoalAbandoned`; hand ordered goals to the agenda.

**Owns.** Goal.

## 5.6 Reflective services

### 5.6.1 discovery-service

**Purpose.** Turn uncertainty into investigation.

**Responsibilities.**

- Run gap detection rules (Ontology chapter 5, section 5.3.1) on relevant events and in sweeps; compute salience; emit `GapIdentified`, `GapResolved`, `GapAccepted`.
- Record Questions (`QuestionRaised`, `QuestionAnswered`, `QuestionWithdrawn`) and link them to Gaps.
- Maintain the method catalogue (`MethodRegistered`, `MethodRevised`) and register Methods as planner actions.
- Plan investigations with PatLang's planner; seek approvals where needed; execute steps (dispatching method bindings, including requests to people via the interaction-service); record step outcomes; complete, fail or abandon investigations; feed outcomes back as method trust evidence.

**Owns.** Question, Gap, Method, Investigation.

### 5.6.2 reflection-service

**Purpose.** Apply model maintenance to the DLA's models.

**Responsibilities.**

- Detect contradictions incrementally and in sweeps; compute severity; emit `ContradictionDetected`; drive resolution (`ContradictionResolved`) from evidence or reviewer decisions.
- Own the DLA's Beliefs: apply belief policy to confidence and contradiction state; emit `BeliefCreated`, `BeliefRevised`.
- Run scheduled reviews of Claims (stability, staleness), trust anomalies, goal consistency; propose consolidation and demotion of knowledge.
- Own self-predictions: make and check them (`SelfPredictionMade`, `SelfPredictionChecked`); the identity-service requests predictions about learner-facing acts through `AgendaItemRequested` and consumes the results, and issue `TrustObserved` for self-trust from the checks.
- Watch for coordination signatures and emit `FreezeRequested`; the audit-service turns a request into `LearningFrozen` at once when policy permits automatic domain-scoped freezes, and otherwise puts it before the reviewer.

**Owns.** Contradiction; the DLA's own Stances.

### 5.6.3 identity-service

**Purpose.** Maintain the self model, learner models and identity.

**Responsibilities.**

- Record Persons and Roles (`PersonRecorded`, `RoleInferred`); maintain identity strands; record learners' Stances (`StanceRecorded`, `StanceRevised`), stated or inferred.
- Assemble and revise learner models (`LearnerModelRevised`); handle contests (`LearnerModelContested`); maintain the self model (`IdentityRevised`).
- Run identity reviews; flag static self-model components as self-knowledge gaps.
- Provide read-only learner-model and self-model projections to the interaction-service, with disclosure applied.

**Owns.** Person, Role, identity strands, learners' Stances, self and learner model assemblies.

## 5.7 Social services

### 5.7.1 community-service

**Purpose.** Detect and model communities.

**Responsibilities.** Compute detection signals over windows; propose and record communities (`CommunityDetected`, `CommunityRevised`, `CommunityDissolved`); infer participation modes (`ParticipationRevised`) and role enactment evidence for the identity-service; assess CoP character; detect community vocabulary and norms (trust-gated); maintain community models.

**Owns.** Community, Participation.

### 5.7.2 federation-gateway (phase 7)

**Purpose.** Conduct the DLA's relations with peer DLAs.

**Responsibilities.** Peer discovery and identity verification; trust negotiation; signed message exchange (outbound over the TLS client; inbound through the transport bridge, or on the gateway's own incoming listener once messages are sealed end to end); selective disclosure enforced through the policy-service; conversion of received content into local proposals and observations (never direct state); attestation issuance and verification. Specified in Volume 7.

**Owns.** Peer session state; federation records.

## 5.8 Ownership summary

**Table 5.2: Element kinds and owners.**

| Kind | Owner | Others may |
|------|-------|-----------|
| Claim, Evidence, Concept, Resource, Activity, Relationship (generic) | model-service | propose |
| Trust relation | trust-service | emit `TrustObserved`, query |
| Goal | goal-service | propose |
| Question, Gap, Method, Investigation | discovery-service | propose questions; query |
| Contradiction, Belief (self Stance) | reflection-service | propose contradictions (model broker hypotheses) |
| Person, Role, identity strand, learner Stance, self/learner model assemblies | identity-service | propose stances and persons |
| Community, Participation | community-service | emit `ParticipationObserved` |
| Consent, grant, policy parameter, data subject request | policy-service | request via interaction-service |
| Agenda item | agenda-service | request scheduling |
| Prompt contract, model call record | model-broker-service | request calls |
| Event log, snapshot, subscription | event-service | none |

## 5.9 Rule stores

Several services maintain PatLang logic rule stores as part of their projections (Volume 6 gives details):

| Store | Owner | Contents |
|-------|-------|----------|
| `claims` | model-service | structured Claims above a relevance threshold as facts with confidence; predicate catalogue; inference rules |
| `contradiction` | reflection-service | contradiction specifications; detection rules |
| `trust` | trust-service | recommender graph per domain/facet; domain transfer rules |
| `goals` | goal-service | desired-state conditions; dependency rules |
| `discovery` | discovery-service | gap detection rules; method preconditions and effects as planner actions |
| `community` | community-service | role signatures; participation mode rules; detection thresholds |
| `policy` | policy-service | disclosure rules; consent conditions; retention rules |

Rule stores are rebuilt from the log on start, like every other projection. They are never edited directly: a rule change is an event (for policy, a revised policy Claim; for catalogues, `SchemaVersionRegistered`).

## 5.10 Why this division

The division follows the models, which gives three properties a task-based division would not. First, **authority is clear**: for any element there is one service that decides its state, so conflicting writes cannot happen at the domain level. Second, **the layers stay separate**: operational services cannot change epistemic state, because they own no epistemic kinds; they can only propose. Third, **services can evolve independently**: replacing the community detection algorithm changes one service, whose events other services consume regardless of how they were computed.

The cost is more services and more events than a monolith would need. The design accepts that cost because the event fabric is cheap at the reference scale (chapter 6) and because the alternative, a monolith with shared mutable state, would make replay, audit, partial freeze and eventual distribution very much harder.
