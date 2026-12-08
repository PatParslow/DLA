# DLA documentation suite: internal plan and decision sheet

INTERNAL WORKING FILE. Not part of the deliverable. Deliverables under `docs/` must never mention this file, the Copilot chat, word targets, briefs, or drafting status.

## Sources (all under working/sources/)

- `copilot-chat-log.md`: the originating discussion. Contains ADD v1 outline, rationale v2 outline, the master generation spec v2. Treat as raw material: its ideas are in scope; its brevity is the defect to fix. Do not copy its tone.
- `calculus-of-trust.txt`: Pat Parslow's trust calculus (trust vector, propagation, aggregation, update ODE, embeddings, distributed architecture, privacy techniques, open problems).
- `folksonomological-reification.txt`: Parslow et al. paper (ontology–folksonomy divide, roles taxonomy, identity strands, Amanda/Bob attribution example, consensual reality, activity theory).
- `modelling-the-self-*.md`: Pat's self-model requirements + safety/ethics + parallel-drafts architecture. Its safety requirements carry into the DLA (claims discipline, trust-gated learning, bootstrapping, instrumentation, freeze/rollback, LM at boundary only, self-predictions as contracts).
- PatLang repo at `D:\PatLang` (README.md, TUTORIAL.md, self_hosting/lib/*.patlang, packages/*). Toolchain: `D:\PatLang\self_hosting\build\v2_interp.exe SRC.patlang` to run. Compiler: `v2.exe`.

## Fixed design decisions (all volumes must agree)

1. **Event-sourced.** The per-DLA event log is the system of record. Every model is a projection rebuilt by replay. Snapshots (checkpoints) for fast start and for human rollback.
2. **Single sequencer per DLA** inside event-service. Each service publishes to its own outbox topic `dla.<service>.outbox` (PatLang queue.patlang, one writer per topic because concurrent writers to one topic race). Event-service consumes all outboxes (`queue_consume_multi`), validates envelope, assigns `seq`, appends to the log, then fans out to each subscriber's inbox topic `dla.<service>.inbox` per subscription table. Delivery at-least-once; consumers idempotent by event id; total order per DLA.
3. **Three event categories:** observations (something happened in the world: `UtteranceReceived`, `ResourceIngested`, `InteractionOutcomeObserved`), proposals (`<X>Proposed`: suggested change, no state change; all language-model output enters as proposals), and state changes (accepted changes owned by exactly one service). Only the owning service may emit state-change events for its element kinds.
4. **Claims are attributed; Stances are positions.** Claim = reified proposition + claimant + evidence + confidence. Stance(holder, claim, position accept|reject|suspend, opinion, rationale). Belief = Stance with holder = self. Learner misconceptions = learner Stances. `BeliefCreated`/`BeliefRevised` are stance events with holder self.
5. **Opinions everywhere.** Subjective logic `(b,d,u;a)`, b+d+u=1, exact rationals (PatLang divides ints to rationals). Evidence counts r (positive), s (negative), W=2 prior weight: b=r/(r+s+W), d=s/(r+s+W), u=W/(r+s+W). Trust vector [pos,neg,unc] of the calculus = (b,d,u).
6. **Trust relation key:** (trustor, trustee, domain, facet). Facets: ability, integrity, benevolence (Mayer et al. 1995). Domain = Concept or Role node; domain graph supports transfer with discount. Derivation: direct | propagated | attested | assigned (bootstrap). Each has an explanation record.
7. **Trust update:** evidence counts with asymmetric weights α (positive) < β (negative) (slow to build, quick to damage), and time decay of counts toward uncertainty with rate γ (half-life per classification/domain). Discrete form of the calculus's dT/dt.
8. **Trust propagation:** trust discounting along each hop (subjective-logic discount: b_AC = b_AB·b_BC, d_AC = b_AB·d_BC, u_AC = d_AB + u_AB + b_AB·u_BC), extra path-length discount, max path length 3 by default, domain must match (or related domain with discount), independent paths combined by cumulative fusion; paths sharing intermediaries not double counted (take best). Explainable: explanation record lists paths.
9. **Confidence:** each evidence item yields an opinion on the claim (supports→belief mass, refutes→disbelief), discounted by trust in the evidence source (in the claim's domain) and by method trust, then fused (cumulative fusion for independent evidence). Confidence ≠ trust.
10. **Classification:** foundational / operational / ephemeral. Ephemeral expires (default 24h) unless promoted; operational reviewed on activity change; foundational reviewed rarely but never exempt.
11. **Goals:** persistent elements (events). PatLang GOAP (`action_add`, `plan`, `goal`/`pursue`/`activate`) used to construct investigation plans: each Method is a planner action with preconditions, effects, cost.
12. **Logic:** PatLang rule stores (`logic_store_named`), one per projection domain (claims, trust, goals, community, policy). Rebuilt from the log on start. Contradiction detection and disclosure policy are rules.
13. **Language models at the boundary only** (perception: extraction/classification/summarisation; expression: phrasing output; hypothesis generation as proposals). Only `model-broker-service` calls LMs. Local Ollama (Qwen, Llama) first; Claude escalation logged, budgeted, and subject to disclosure policy (no learner personal data to external APIs without consent). PatLang has `ollama_chat_once(ctx, model, system_prompt, user_content)`; no embeddings call yet (GAP).
14. **Agenda-service** = central tick manager / scheduler: owns the agenda of cognitive work, dispatches it, answers status. Gives continuous operation without conversation.
15. **Instrumentation:** every service uses the PatLang signals package lifecycle (claim port, announce in task_registry, answer `status`, `quit`). Audit separate from transparency. Human reviewer can freeze learning (stop accepting proposals that change knowledge/trust from open input) without stopping responses, and roll back to a checkpoint.
16. **Weak-AI claims discipline** (from modelling-the-self safety reqs). Consciousness is a research hypothesis only.
17. **Deterministic IDs** `<dla-id>/<kind>/<seq10>`; PatLang has `random_bytes` (system random, fit for secrets) but it is used only for secrets; random choices affecting state are recorded in events.
18. **Local-first, single node first.** Federation is phase 7 (P7). PatLang listeners bind 127.0.0.1 unless `tcp_allow_incoming()` is declared (since 2026-12-08); outbound after `tcp_allow_remote()`; TLS client but no TLS server → inbound TLS needs the bridge; direct federation inbox only for sealed messages (ADR-019). Ed25519 signing available (packages/curve25519, packages/trust) for signed federation messages and attestations.
19. **Open learner model:** learners can view and contest their model; contest = testimony evidence.
20. **Privacy:** learners' data is personal data (UK GDPR). Purpose limitation, consent records, data subject access/erasure (erasure in an event-sourced log = crypto-shredding or tombstone + projection rebuild; design in ADD ch 11), retention by classification.

## Services (canonical list)

| Service | Layer | Owns (element kinds / models) |
|---|---|---|
| event-service | substrate | event log, sequencer, subscriptions, replay, snapshots |
| model-service | epistemic | Claim, Evidence, Concept, Resource, Relationship (generic), Activity; Knowledge model |
| trust-service | epistemic | Trust relations; Trust model |
| goal-service | epistemic/motivational | Goal; Goal model |
| discovery-service | reflective | Question, Gap, Method, Investigation |
| reflection-service | reflective | Contradiction; Stance (DLA's own beliefs) revision proposals; review cycles; self-prediction checks |
| identity-service | reflective/social | Self model, Learner models, Identity strands, Person, Role, Stance of learners |
| community-service | social | Community, Participation; Community models |
| perception-gateway | operational | ingest conversation/text/documents; emits observations + proposals (via model-broker) |
| interaction-service | operational | conversations, responses, notifications, open-learner-model views |
| model-broker-service | operational | language model calls (Ollama, Claude escalation), prompt contracts, logs |
| agenda-service | substrate | agenda, scheduling, dispatch, status |
| policy-service | substrate | consent, disclosure grants, retention, data subject requests, policy rules |
| audit-service | substrate | instrumentation aggregation, reviewer console, freeze/rollback, explanation queries |
| federation-gateway | social (P7) | peers, trust negotiation, selective disclosure, signed exchange |

Note: Stances: the DLA's own (beliefs) owned by reflection-service; learners' stances owned by identity-service (part of learner model). Claims owned by model-service.

## Canonical event catalogue (names; schemas in Volume 5)

Substrate: `EventLogInitialised`, `SnapshotTaken`, `SubscriptionChanged`, `ServiceStarted`, `ServiceStopped`, `LearningFrozen`, `LearningUnfrozen`, `RollbackPerformed`, `SchemaVersionRegistered`.
Observations: `UtteranceReceived`, `ResponseDelivered`, `ResourceIngested`, `InteractionOutcomeObserved`, `ActivityStarted`, `ActivityEnded`, `ParticipationObserved`, `ContractChecked`, `ModelCallCompleted`, `ExternalSignalReceived`.
Proposals: `ClaimProposed`, `EvidenceProposed`, `StanceProposed`, `GoalProposed`, `QuestionProposed`, `RelationshipProposed`, `CommunityProposed`, `IdentityRevisionProposed`, `ProposalRejected`.
Epistemic: `ClaimRecorded`, `ClaimRevised`, `ClaimClassified`, `ClaimRetired`, `ConfidenceUpdated`, `EvidenceAttached`, `EvidenceRejected`, `BeliefCreated`, `BeliefRevised`, `StanceRecorded`, `StanceRevised`, `ContradictionDetected`, `ContradictionResolved`, `ConceptRecorded`, `RelationshipChanged`.
Trust: `TrustObserved` (interaction outcome as trust evidence), `TrustRevised`, `TrustPropagated`, `TrustReviewed`, `TrustAssigned` (bootstrap).
Goals: `GoalAdopted`, `GoalRevised`, `GoalSuspended`, `GoalSatisfied`, `GoalAbandoned`.
Discovery: `QuestionRaised`, `QuestionAnswered`, `QuestionWithdrawn`, `GapIdentified`, `GapResolved`, `GapAccepted`, `InvestigationPlanned`, `InvestigationStarted`, `InvestigationStepCompleted`, `InvestigationCompleted`, `InvestigationAbandoned`, `MethodRegistered`, `MethodRevised`.
Reflection/identity: `ReviewCompleted`, `SelfPredictionMade`, `SelfPredictionChecked`, `IdentityRevised`, `LearnerModelRevised`, `LearnerModelContested`, `PersonRecorded`, `RoleInferred`.
Community: `CommunityDetected`, `CommunityRevised`, `CommunityDissolved`, `ParticipationRevised`.
LM: `EscalationRequested`, `EscalationApproved`, `EscalationDenied`, `EscalationCompleted`.
Privacy: `ConsentRecorded`, `ConsentWithdrawn`, `DisclosureGranted`, `DisclosureRevoked`, `ErasureRequested`, `ErasureCompleted`, `RetentionApplied`.
Federation: `PeerDiscovered`, `PeerTrustNegotiated`, `FederatedMessageSent`, `FederatedMessageReceived`, `AttestationIssued`, `AttestationRevoked`.

Mapping from the old outline names: BeliefUpdated→BeliefRevised; TrustChanged→TrustRevised; QuestionCreated→QuestionRaised; GapCreated→GapIdentified; GoalCreated→GoalAdopted; GoalUpdated→GoalRevised; CommunityDetected kept; RelationshipChanged kept; ContradictionDetected kept; InvestigationStarted/Completed kept; IdentityRevised kept; EvidenceAdded→EvidenceAttached.

## Architectural principles (ADD ch 3)

AP1 Models are fundamental. AP2 Claims, not facts. AP3 Trust is first-class (contextual, explainable). AP4 Unknowns matter. AP5 Discovery matters. AP6 Event-driven cognition. AP7 Federation-ready, privacy-preserving (trust never implies access). AP8 Language models at the boundary. AP9 Local-first and auditable. AP10 Continuous operation (existence not driven by conversation). AP11 Human participation is central, not a UI concern.

## Four layers of cognition

Operational (LM boundary tasks) → Epistemic (claims, evidence, trust, confidence) → Reflective (model maintenance: contradiction, review, identity) → Social (community cognition, CoPs, federation). Substrate underneath: events, agenda, policy, audit.

## ADR list (Volume 9)

ADR-001 Model maintenance as the primary activity
ADR-002 Claims, not facts: attributed claims with separate stances
ADR-003 Trust as a first-class, contextual, faceted opinion (no global scalar)
ADR-004 Events, not calls: event-sourced log as the system of record
ADR-005 One sequencer per DLA with per-service outbox topics
ADR-006 Explicit gaps, questions and contradictions
ADR-007 Discovery as a core activity; methods as planner actions
ADR-008 Communities as inferred, dynamic patterns
ADR-009 Language models at the boundary; their output enters as proposals
ADR-010 Local-first operation with logged, consented Claude escalation
ADR-011 PatLang as the implementation language
ADR-012 Subjective-logic opinions in version 1; experiential embeddings later
ADR-013 Weak-AI claims discipline; consciousness as a research hypothesis
ADR-014 Trust-gated learning, bootstrapping, and human freeze/rollback
ADR-015 Deterministic identifiers
ADR-016 Single node before federation
ADR-017 Open learner models
ADR-018 Exact rational arithmetic for opinions

## Anti-patterns (Volume 9)

ANTI-01 Chatbot drift. ANTI-02 Vector-store centrism. ANTI-03 Hidden state (beliefs only in prompts). ANTI-04 Trust collapse (single global score). ANTI-05 Static communities (user lists). ANTI-06 Goal amnesia (goals as transient prompts). ANTI-07 Service coupling (direct calls replacing events). ANTI-08 Unattributed knowledge. ANTI-09 Facts without revision (foundational exemption). ANTI-10 LM as decision-maker (LM output written straight to state). ANTI-11 Unbounded growth (no retirement/retention). ANTI-12 Transparency/audit conflation (feeding instrumentation into reasoning). ANTI-13 Anthropomorphic claims. ANTI-14 Ungated learning (Tay).

## Scenarios (Volume 8)

SCN-01 Student learning OOP over an academic year (Ama). SCN-02 Researcher investigating a trust-related claim (Rowan). SCN-03 Community of Practice emergence (first-year programming peer group → CoP). SCN-04 DLA federation (dla.pat-01 + dla.reading-cop-01 + dla.ben-01). SCN-05 Multi-year self-model development (dla.pat-01). SCN-06 Trust failure and recovery (a trusted source turns out wrong; coordinated low-trust flood). SCN-07 Knowledge gap from uncertainty to resolution.

## Roadmap phases (ADD ch 13)

DECIDED in ADD ch 13 (binding): P0 Foundations (libraries, envelope, opinion library, service skeleton, supervisor, test harness). P1 Core cognitive substrate (event-service, model-service, minimal policy/audit/agenda, structured input). P2 Trust (trust-service, trust evidence rules, partial reflection: contradictions, Beliefs). P3 Goals and discovery (goal-service, discovery-service, full agenda, nightly sweeps). P4 Language models and interaction (model-broker, perception-gateway, interaction-service, escalation off by default; exit gate: everything still works with Ollama stopped). P5 Identity, learners and reflection (identity-service, open learner model, self-predictions, privacy and safety completion: erasure, freeze/rollback, reviewer console; then supervised pilot). P6 Communities. P7 Federation.

## Volume ownership

- Me (lead): conventions, glossary, bibliography, Ontology (Vol 4 dir 04-ontology), ADD (Vol 2 dir 02-architecture).
- Agents: SRS+traceability (01), Rationale (03), Interface spec (05), PatLang mapping (06), Federation & community (07), Scenarios (08), ADRs + anti-patterns (09).

## ADD chapter files (docs/02-architecture/)

01-introduction.md (purpose, audience, scope, what the DLA is and is not, constraints, document map)
02-vision-and-thesis.md (vision, architectural thesis, substrates, four layers, human role, model ecology)
03-architectural-principles.md (AP1–AP11 each: definition, rationale, consequences, example, violations)
04-system-context-and-quality.md (context diagram, actors, external systems, quality attribute scenarios)
05-logical-architecture.md (layers, service catalogue, responsibilities, ownership, topology)
06-event-architecture.md (log, sequencer, outboxes, delivery, ordering, idempotency, proposals, projections, snapshots, replay, versioning, retention, key flows)
07-epistemic-and-trust-runtime.md (confidence computation, trust update, discounting, propagation, review, explanation records)
08-goals-discovery-reflection.md (agenda, goal engine, gap detection, method selection via planner, investigations, reflection cycles, self-predictions)
09-identity-learner-community.md (self model, learner models, open learner model, identity strands, community detection runtime)
10-language-model-integration.md (model broker, prompt contracts, proposals, validation, local models, Claude escalation, logging, budgets)
11-security-privacy-safety-audit.md (threat model, privacy & consent, erasure, disclosure, claims discipline, trust-gated learning, freeze/rollback, instrumentation, audit)
12-deployment.md (laptop, workstation, multi-machine, federation; processes, storage layout, ports, ops, backup/recovery)
13-roadmap.md (phases P0–P7, milestones, acceptance criteria, dependencies)
14-risks-gaps-open-questions.md (risks R1–Rn, PatLang capability gap summary, open questions OQ-nn)

## Ontology chapter files (docs/04-ontology/)

01-foundations.md (modelling conventions, ModelElement base, identifiers, opinions & operators, provenance, revision)
02-entities-and-relationships.md (Entity kinds: Person, DLA, Community, Concept, Resource, Method(ref), Organisation, Role; Relationship kinds; Activity)
03-epistemic-elements.md (Claim, Stance/Belief, Evidence, Confidence, Contradiction)
04-trust.md (Trust relation, domains, facets, derivations, explanation records)
05-goals-questions-gaps-methods.md (Goal, Question, Gap, Method, Investigation)
06-models-identity-community.md (Model as projection; Self model, Learner model, Identity & strands, Community, Participation, Community model, Knowledge/Trust/Goal models)
07-lifecycles-and-knowledge-types.md (state machines for every kind; foundational/operational/ephemeral, migration, retention)

## Additions decided while writing the ADD (binding)

- Agenda events: `AgendaItemScheduled`, `AgendaItemDispatched`, `AgendaItemCompleted`, `AgendaItemCancelled`, `BudgetExceeded` (owner: agenda-service).
- Observation-created elements: `ActivityStarted` creates an Activity element and `ResourceIngested` creates a Resource element directly (element id = that event's seq). The model-service owns both kinds and maintains their projections; later changes (`ActivityEnded`, re-retrieval) are further observations; corrections are model-service state changes.
- Freeze semantics: during a learning freeze the event-service still sequences in-scope proposals (as records of what was proposed) but holds them back from the owning service's inbox in a held queue for reviewer release/discard. Events: `LearningFrozen`, `LearningUnfrozen`, `HeldProposalsReleased`, `HeldProposalsDiscarded`.
- Language-model outputs are recorded in `ModelCallCompleted` and are never regenerated on replay; replay re-uses the recorded output.
- Reference scale (ADD ch4 §4.3): 1 owner, 40 learners, ~30k events/week, ~1.5M events/year, ~250k active Claims after a year.
- Read-only queries offered by services (ADD ch5): policy `may_disclose`, trust `trust(...)`, identity learner/self model views, model-service claim/explanation lookups, audit explanation walk.
- More events from ADD ch6: `ModelCallRequested` (observation, any service → model broker), `SnapshotRequested`, `SnapshotPartWritten`, `RollbackRequested` (substrate). Envelope fields per ADD ch6 §6.2 incl. `category`, `producer_event_key`, `prev_hash` (hash chain), `@self` placeholder for created element ids.
- Topics: `dla.<service>.outbox`, `dla.<service>.inbox`, `dla.<service>.held`. Log storage: segment files of 10,000 canonical-JSON lines with SHA-256 hash chain; replay mode vs live mode (no side effects in replay); effect journal with idempotency keys.

## Additions accepted after the Interface agent's report (binding)

- New proposal/observation events ACCEPTED: `ContradictionProposed` (LM or other candidate; reflection-service confirms as `ContradictionDetected`), `ConceptProposed` (→ model-service), `PersonProposed` (→ identity-service), `OrganisationRecorded` (identity-service owns Organisations), `ClaimClassificationProposed` (→ model-service), `TrustAssignmentProposed` (→ trust-service; emits `TrustAssigned`), `PrivacyRequestReceived` (observation; policy-service handles), `AgendaItemRequested` (any service asks the agenda for work), `FreezeRequested` (reflection-service or console; audit-service applies as `LearningFrozen`, automatically when policy permits), `ReviewerDecisionRecorded` (audit-service).
- `AgendaItemCompleted` and `ReviewCompleted`: emitted by the service that did the work (each owner reviews its own elements); agenda-service consumes them.
- Self-predictions: owned by reflection-service only (makes and checks). identity-service requests learner-facing predictions via `AgendaItemRequested`.
- Peer DLA elements: owned by federation-gateway (P7); before P7, peer DLAs are identity-service entities of kind `dla`.
- Claim expiry: `ClaimRetired` with reason `expired`. Trust archiving: `TrustReviewed` with `archived: true`.
- Claim `subjects` are a field; `about` links are a derived index, not Relationship elements.
- Envelope `provenance.reads`, PendingRef with `@self:<kind>` (one element per kind per event), topic `dla.<service>.rejected`, freeze scope `person` (restriction): ACCEPTED as proposed in Vol 5 ch 1–2.
- Subscriptions: audit-service gets all types; services apply their own events from their inbox; `AgendaItemDispatched` routed to target service; `ProposalRejected`/`ModelCallCompleted` also to requester; `StanceProposed` → identity-service (person holder) or reflection-service (DLA holder); `RelationshipProposed` routed by relationship kind. Poison event: consumer halts and alerts, never skips.
- Federation is P7.

## Additions accepted from Volume 7 (binding)

- Community Stances are owned by the community-service; `StanceProposed` with a Community holder routes to it.
- The first `ParticipationRevised` for a person in a Community creates their Participation element.
- Merges and splits: one `CommunityRevised` per affected Community (one element per kind per event); a Community absorbed by a merge moves to phase `dissolved` with `successor` set; new Communities from a split are created by `CommunityDetected` with `predecessor` set.
- Community detection defaults (edge-weight formula, internal share ≥ 1/2, match overlap ≥ 1/2, dissolution after 6 quiet windows, declared breaks, `is_cop` evidence rule) live in the community rule store as policy; Volume 7 ch 5 is the reference.
- `IdentityTransitionRecorded` (federation-gateway), `DisclosureClassRaised` (policy-service), `ConsentRecorded` outcome `declined`, community agreement recorded as consent with settings as norm Claims, grant purpose `identity-linking`, ExternalRef schemes `dla-pin`, `dla-epoch`, `dla-pseudonym`, `same_as` relationships to other DLAs' elements, `federated-query` Method, concentration-finding fields in `ReviewCompleted`, DP noise draws and budget recorded.
