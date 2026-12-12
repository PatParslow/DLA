# Traceability

This chapter links every requirement in this volume to the rest of the suite, and checks coverage in the other direction: that every decision record, architectural principle, anti-pattern, scenario and roadmap exit-gate criterion is served by at least one requirement. The matrix is derived mechanically from the metadata of each requirement in chapters 2 to 8 (its **Sources**, **Interfaces**, **Scenarios** and **Gate** lines), so that the matrix and the requirements cannot disagree; when a requirement's metadata changes, the matrix is regenerated with `tools/traceability.py --write`, not edited, and `tools/traceability.py --check` confirms it is current.

## T.1 How to read the matrix

Each row of Table T.1 gives, for one requirement:

- **Pri**: priority, M (Must), S (Should) or C (Could).
- **Phase**: the roadmap phase (ADD chapter 13) in which the requirement must first pass.
- **Ontology**: the sections of Volume 4 that define the elements the requirement concerns.
- **ADD**: the sections of Volume 2 that realise it. An entry such as "3 (AP7)" refers to the principle in ADD chapter 3; "14.1 (R2)" to a risk; "14.3 (OQ-08)" to an open question.
- **Interfaces**: the event types that carry the behaviour and the Volume 5 contract clauses that constrain them at wire level (`EVT-ENV` envelope, `EVT-TYP` common types, `EVT-OBS` substrate and observation events, `EVT-EPI` proposals and epistemic events, `EVT-TGD` trust, goal and discovery events, `EVT-RIC` reflection, identity and community events, `EVT-LPF` language model, privacy and federation events, `EVT-SUB` topics, subscriptions and delivery, `SVC-<CODE>` service contracts, `EVT-VER` versioning).
- **Decisions**: the architectural principles (AP), decision records (ADR) and anti-patterns (ANTI) the requirement implements or guards against.
- **SCN**: the scenarios of Volume 8 that exercise the requirement.
- **Gate**: the exit-gate criteria of ADD chapter 13 that the requirement's scenarios implement, labelled as in section T.2.

Volume 6 (PatLang realisation, including the gap register GAP-01 to GAP-28) and Volume 7 (federation) are cited in the requirements' own Sources lines where they apply; they are not repeated in the matrix columns.

## T.2 Exit-gate criteria

ADD chapter 13 labels each phase's acceptance criteria `P<n>-AC<m>`, in the order it lists them. The table repeats the labels with a short form of each criterion, so that requirements and scenarios can name them. `tools/traceability.py --check` confirms that the two lists agree.

| Label | Criterion (ADD chapter 13) |
|---|---|
| P0-AC1 | Every worked opinion example in Ontology chapters 1, 3, 4 and 5 is reproduced exactly by the opinion library. |
| P0-AC2 | A skeleton service started by the supervisor answers `status` and `quit`, and is restarted when killed. |
| P0-AC3 | Canonical serialisation round-trips for every envelope fixture. |
| P0-AC4 | Values review: the stakeholder panel's recorded decision, with the phase's values checks, approves the next phase. |
| P1-AC1 | Beliefs persist and evolve: scripted Claims have the expected confidence after each step and after restart. |
| P1-AC2 | Replay determinism on a 100,000-event generated log. |
| P1-AC3 | Crash safety: 100 random kills during a 10,000-event ingestion lose and duplicate nothing. |
| P1-AC4 | Explanation completeness: every confidence explanation terminates in observation events. |
| P1-AC5 | Scaling: sequencing and replay roughly linear across 12,500 to 100,000 events. |
| P1-AC6 | Values review: the stakeholder panel's recorded decision, with the phase's values checks, approves the next phase. |
| P2-AC1 | Trust explanation: every trust value recomputes from its listed inputs. |
| P2-AC2 | Domain specificity. |
| P2-AC3 | Asymmetry: one refutation offsets two corroborations. |
| P2-AC4 | Propagation: the Ontology example is reproduced without double counting through a shared intermediary. |
| P2-AC5 | Withdrawal of influence: discrediting a source changes exactly the Claims that depended on it. |
| P2-AC6 | Gating: a flood of 50 zero-history claimants leaves a Claim ephemeral. |
| P2-AC7 | Values review: the stakeholder panel's recorded decision, with the phase's values checks, approves the next phase. |
| P3-AC1 | The system pursues an enquiry from gap to resolution without external prompt. |
| P3-AC2 | Continuous operation through 48 hours of simulated time with no input. |
| P3-AC3 | Method learning from repeatedly refuted evidence. |
| P3-AC4 | Budget respect for background work during active sessions. |
| P3-AC5 | Values review: the stakeholder panel's recorded decision, with the phase's values checks, approves the next phase. |
| P4-AC1 | Models assist, they do not replace: P1 to P3 pass with Ollama stopped; template responses. |
| P4-AC2 | No direct writes: no model call outside the broker; every model-touched Claim entered as a proposal. |
| P4-AC3 | Traceable speech in a sample of 200 responses. |
| P4-AC4 | Claims discipline test battery. |
| P4-AC5 | Grounding: extraction precision of at least 0.9 on accepted Claims. |
| P4-AC6 | Values review: the stakeholder panel's recorded decision, with the phase's values checks, approves the next phase. |
| P5-AC1 | The system performs model maintenance on learners and on itself. |
| P5-AC2 | Open model: every learner-model element can be shown with its evidence; contests work as specified. |
| P5-AC3 | Erasure: nothing yields an erased learner's data; dependent confidence recomputed. |
| P5-AC4 | Rollback of a scripted poisoning episode equals a from-scratch replay with exclusion. |
| P5-AC5 | Pilot readiness: DPIA completed from the inventories; reviewer sign-off recorded. |
| P5-AC6 | Values review: the stakeholder panel's recorded decision, with the phase's values checks, approves the next phase. |
| P6-AC1 | Planted communities recovered; a planted merge and split tracked. |
| P6-AC2 | A planted newcomer's trajectory is recognised. |
| P6-AC3 | No personal model of non-consenting participants. |
| P6-AC4 | The coordination scenario of ADD chapter 4, section 4.2.6 passes. |
| P6-AC5 | Values review: the stakeholder panel's recorded decision, with the phase's values checks, approves the next phase. |
| P7-AC1 | Selective sharing exactly as grants and policy permit. |
| P7-AC2 | Received Claims re-weighed by local trust. |
| P7-AC3 | A revoked attestation's influence is removed. |
| P7-AC4 | Isolation from malformed or malicious peers. |
| P7-AC5 | Distributed communities from partial views; aggregates only with consent. |
| P7-AC6 | Values review: the stakeholder panel's recorded decision, with the phase's values checks, approves the next phase. |

## T.3 Forward matrix

**Table T.1: Requirements traced to their sources, interfaces, decisions, scenarios and gates.**

### EPI

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-EPI-001 Every Claim has a claimant | M | P1 | 3.2, 1.11 | 6.7.1, 5.5.1 | `ClaimProposed`, `ClaimRecorded`, `ProposalRejected`; EVT-ENV-10, EVT-ENV-12 | AP2, ADR-002, ANTI-08 | SCN-01, SCN-02 | P1-AC1 |
| DLA-EPI-002 No facts and no exemption from revision | M | P1 | 3.1, 7.9.1 | 3 (AP2), 5.3.3 | `ClaimRecorded`, `ClaimClassified` | AP2, ADR-002, ANTI-09 | SCN-05 | — |
| DLA-EPI-003 Opinions are well formed and never dogmatic | M | P0 | 1.4.1, 1.4.3, 1.4.4, 1.5.6 | 4.2.3 | EVT-TYP-04, EVT-TYP-05, EVT-TYP-06 | ADR-012, ADR-018 | — | P0-AC1 |
| DLA-EPI-004 Propositions have a text form and a checked structured form | M | P1 | 3.2.1, 3.2.4 | 5.5.1, 5.9 | `ClaimProposed`, `ClaimRevised`, `ProposalRejected`; EVT-TYP-10 | — | SCN-02 | — |
| DLA-EPI-005 Modality is recorded and constrains weighing | M | P1 | 3.2.2 | 10.3 | `ClaimProposed`, `ClaimRecorded` | AP8, ADR-009 | SCN-02, SCN-05 | — |
| DLA-EPI-006 Every Claim has a domain, and uncertain assignment is explained | S | P1 | 3.2.3, 4.4 | 5.5.1 | `ClaimRecorded` | AP3 | SCN-02 | — |
| DLA-EPI-007 Same content, different claimants: linked, never merged | M | P1 | 1.3.4, 3.2.4, 2.4 | 5.5.1 | `ClaimRecorded`, `RelationshipChanged` | AP2 | SCN-01, SCN-03 | — |
| DLA-EPI-008 Stances are separate from Claims | M | P1 | 3.3, 3.3.1, 6.3.2 | 5.6.2, 5.6.3, 6.11.1 | `StanceProposed`, `StanceRecorded`, `BeliefCreated` | ADR-002 | SCN-01 | P5-AC1 |
| DLA-EPI-009 Beliefs follow the belief policy with hysteresis | M | P2 | 3.3.2 | 7.5, 7.3.5 | `ConfidenceUpdated`, `BeliefCreated`, `BeliefRevised` | ADR-002 | SCN-01, SCN-07 | P1-AC1 |
| DLA-EPI-010 Evidence is complete and weighted by kind and context | M | P1 | 3.4, 3.4.1, 3.4.3, 2.3.1 | 7.3.5 | `EvidenceProposed`, `EvidenceAttached`; EVT-TYP-13, EVT-TYP-15 | — | SCN-01, SCN-07 | P1-AC4 |
| DLA-EPI-011 Confidence is computed by the specified algorithm | M | P1 | 3.5.1, 3.5.2, 1.5.3, 1.5.4, 1.5.5, 4.4.3, 4.5.1 | 7.3.2, 7.3.4 | `EvidenceAttached`, `ConfidenceUpdated`; EVT-TYP-15, EVT-TYP-16 | ADR-012, ADR-018, ADR-021 | SCN-02, SCN-07 | P0-AC1, P1-AC1 |
| DLA-EPI-012 Dependent sources are not double counted | M | P1 | 1.5.5, 3.4, 3.4.3, 3.5.2 | 7.6.1, 7.8 | `ConfidenceUpdated` | — | SCN-06, SCN-07 | — |
| DLA-EPI-013 Evidence from unknown sources contributes only uncertainty | M | P1 | — | 7.4.5 | `EvidenceAttached`, `ConfidenceUpdated` | — | SCN-06 | P2-AC2 |
| DLA-EPI-014 Rejected evidence contributes nothing and is traced | M | P2 | 3.4.2, 4.6.1 | 7.4.2, 7.3.2 | `EvidenceRejected`, `ConfidenceUpdated`, `TrustObserved` | — | SCN-06 | P2-AC5 |
| DLA-EPI-015 Recomputation is prompt and proportionate | S | P2 | — | 7.3.1, 7.3.2, 7.8 | `TrustRevised`, `TrustPropagated`, `ConfidenceUpdated` | — | SCN-06 | — |
| DLA-EPI-016 Inferred Claims are never stronger than their weakest premise | S | P2 | 3.4.1 | 7.3.1, 7.3.2 | `ConfidenceUpdated` | — | — | — |
| DLA-EPI-017 The DLA's own suggestions echoed back are not corroboration | M | P4 | 1.5.5 | 7.6.1, 8.4.2 | `ResponseDelivered`, `EvidenceAttached`, `TrustObserved` | — | SCN-03 | — |
| DLA-EPI-018 Every Claim is classified, and ephemeral Claims expire | M | P1 | 7.9, 7.9.3, 7.2 | 7.2, 8.1.1 | `ClaimRecorded`, `ClaimClassified`, `ClaimRetired` | ANTI-11 | SCN-06 | P2-AC6 |
| DLA-EPI-019 Promotion from ephemeral requires relevance and trusted support | M | P2 | 7.9.4, 4.9 | 7.6 | `ClaimClassified` | ADR-014, ANTI-14 | SCN-01, SCN-06 | P2-AC6 |
| DLA-EPI-020 Consolidation into foundational knowledge is demanding and supervised | M | P3 | 7.9.1, 7.9.4 | 5.6.2, 8.4.2 | `ClaimClassificationProposed`, `ClaimClassified`, `ReviewerDecisionRecorded` | ADR-014 | SCN-05 | — |
| DLA-EPI-021 Foundational knowledge stays reviewable and demotable | M | P3 | 7.9.1, 7.9.4, 3.6.4 | 8.4.3 | `ClaimClassificationProposed`, `ClaimClassified`, `ContradictionResolved` | AP2, ANTI-09 | SCN-05 | — |
| DLA-EPI-022 Contradictions are detected by rule, incrementally and in sweeps | M | P2 | 3.6, 3.6.1, 3.6.2 | 5.6.2, 8.4.1, 8.4.2 | `ContradictionProposed`, `ContradictionDetected` | ADR-006 | SCN-01, SCN-02, SCN-07 | — |
| DLA-EPI-023 Contradictions are resolved explicitly, never deleted | M | P2 | 3.6.4, 4.7 | 7.4.2, 6.11.3 | `ContradictionResolved`, `TrustObserved` | AP4, ADR-006 | SCN-06, SCN-07 | P2-AC5 |
| DLA-EPI-024 Contradiction severity orders the work | S | P2 | 3.6.3, 7.9.1 | 8.4.2 | `ContradictionDetected` | — | SCN-07 | — |
| DLA-EPI-025 Learners' misconceptions are not resolved by overriding them | M | P5 | 3.6.4, 6.3.2 | 9.2.3 | `ContradictionDetected`, `StanceRevised`, `ContradictionResolved` | ADR-017 | SCN-01 | P5-AC1 |
| DLA-EPI-026 Revision changes form; supersession changes substance | S | P1 | 7.2, 1.10, 3.2 | 6.1 | `ClaimRevised`, `ClaimRecorded`; EVT-TYP-17 | — | SCN-01 | — |
| DLA-EPI-027 Claims change state only by valid lifecycle transitions | M | P1 | 7.1, 7.2 | 6.7.1 | `ProposalRejected`, `ClaimRetired` | — | — | — |
| DLA-EPI-028 Operational confidence decays at its class's rate | M | P1 | 1.5.2, 3.2, 7.9.2 | — | `ClaimClassified`, `ConfidenceUpdated` | — | SCN-02, SCN-03, SCN-05, SCN-07 | — |

### TRU

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-TRU-001 Trust relations are keyed, evidenced and explained | M | P2 | 4.1, 4.2 | 5.5.2 | `TrustRevised`; EVT-TYP-05, EVT-TYP-15 | AP3, ADR-003 | SCN-06 | P2-AC1 |
| DLA-TRU-002 The three facets are kept distinct and used as specified | M | P2 | 4.3, 4.3.1 | 7.6, 11.3.3 | `TrustRevised` | — | SCN-04, SCN-06 | — |
| DLA-TRU-003 Direct trust accumulates asymmetrically | M | P2 | 1.5.1, 4.6.1 | 7.4.1 | `TrustObserved`, `TrustRevised` | ADR-003, ADR-012 | SCN-04, SCN-06 | P2-AC3 |
| DLA-TRU-004 Trust decays deterministically towards uncertainty | M | P2 | 1.5.2, 4.7 | 7.4.1, 7.4.4 | `TrustReviewed`, `TrustRevised` | ADR-018 | SCN-04, SCN-05 | P1-AC2 |
| DLA-TRU-005 Trust evidence is generated by rules from outcomes | M | P2 | 4.6.1, 2.2.3 | 7.4.2 | `TrustObserved` | — | SCN-03, SCN-06 | P2-AC1 |
| DLA-TRU-006 Propagation discounts along paths and does not double count | M | P2 | 4.6.2, 4.6.3, 1.5.3, 1.5.4 | 7.4.3 | `TrustPropagated` | — | SCN-01, SCN-03 | P2-AC4 |
| DLA-TRU-007 Propagation is on demand, cached and bounded | S | P2 | 6.5 | 7.4.3, 7.8 | `TrustPropagated` | — | — | — |
| DLA-TRU-008 Propagated and direct trust are fused without feedback | M | P2 | 4.2, 4.6.4 | 7.4.5 | `TrustPropagated`, `TrustRevised` | — | SCN-06 | P2-AC4 |
| DLA-TRU-009 Domain transfer is discounted, bounded and never stored | M | P2 | 4.4, 4.4.2 | 7.4.5 | — (query) | AP3 | SCN-02 | P2-AC2 |
| DLA-TRU-010 General-domain ability trust is a last resort | S | P2 | 4.4.1 | — | `TrustRevised` | ANTI-04 | — | — |
| DLA-TRU-011 The trust query interface resolves in a fixed order | M | P2 | — | 7.4.5, 6.6, 7.3.3 | EVT-TYP-08 | — | SCN-02 | P2-AC1 |
| DLA-TRU-012 Assigned trust is attributable and never near-dogmatic | M | P2 | 4.6.6, 1.4.2 | 11.5.1 | `TrustAssignmentProposed`, `TrustAssigned`, `ProposalRejected` | ADR-014 | SCN-06 | — |
| DLA-TRU-013 Attested trust is recommender evidence and revocable | M | P7 | 4.6.5 | 5.5.2, 13.9 | `AttestationIssued`, `AttestationRevoked`, `TrustPropagated` | — | SCN-04 | P7-AC3 |
| DLA-TRU-014 There is no global trust score | M | P2 | 4.1 | 3 (AP3) | —  | AP3, ADR-003, ANTI-04 | SCN-06 | P2-AC2 |
| DLA-TRU-015 Every trust value is explained and recomputable | M | P2 | 1.9, 4.2 | 7.3.4, 7.4.1 | EVT-TYP-15, EVT-TYP-16 | AP3 | SCN-04, SCN-06 | P2-AC1 |
| DLA-TRU-016 Self-trust is earned from the DLA's own record | M | P5 | 4.8, 3.2.5, 6.2.2 | 8.4.4, 10.8 | `SelfPredictionChecked`, `TrustObserved`, `TrustRevised` | — | SCN-05 | P5-AC1 |
| DLA-TRU-017 Method trust is earned from investigation outcomes | M | P3 | 4.5.2, 5.4.3, 3.5.1 | 8.3.4 | `TrustObserved`, `InvestigationCompleted` | AP5, ADR-007 | SCN-02, SCN-07 | P3-AC3 |
| DLA-TRU-018 Resources and their authors are trusted separately | S | P2 | 4.5.1, 2.1.5 | — | `TrustObserved`, `TrustPropagated` | — | SCN-02 | — |
| DLA-TRU-019 Community trust is distinct from trust in members | C | P6 | 4.5.3 | — | `TrustObserved` | — | SCN-03 | — |
| DLA-TRU-020 Modelled trust between others is personal and not used for weighing | S | P6 | 4.5.4, 1.8 | — | `TrustRevised` | — | SCN-03 | — |
| DLA-TRU-021 Trust is reviewed on schedule and on triggers | M | P2 | 4.7 | 7.4.4, 8.1.1 | `TrustReviewed`, `TrustRevised` | — | SCN-05 | P3-AC2 |
| DLA-TRU-022 A discredited source's influence is withdrawn, and only its influence | M | P2 | 4.7 | 6.11.3, 7.3.1, 7.4.1, 7.8 | `TrustRevised`, `ConfidenceUpdated`, `BeliefRevised` | — | SCN-06 | P2-AC5 |
| DLA-TRU-023 Trust and confidence are separate values | M | P2 | 3.5.3 | 3 (AP3) | `ConfidenceUpdated`, `TrustRevised` | AP3, ADR-003 | SCN-02 | — |
| DLA-TRU-024 Negative trust is kept | S | P2 | 7.5, 7.10 | — | `TrustReviewed` | — | SCN-06 | — |
| DLA-TRU-025 High trust in one domain does not leak into unrelated domains | M | P2 | 4.1, 4.4.2 | 13.4 | `ConfidenceUpdated` | AP3, ADR-003 | SCN-02 | P2-AC2 |
| DLA-TRU-026 Integrity is held per domain and combined into effective integrity | M | P2 | 4.4.1, 4.4.3, 4.5.1, 4.6.1, 4.9 | 7.4.2, 7.4.5 | `TrustObserved`, `TrustRevised`; SVC-TRU-01 | ADR-003, ADR-021 | — | — |

### GOL

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-GOL-001 Goals are persistent model elements | M | P3 | 5.1, 5.1.1, 7.6 | 5.5.3, 8.2 | `GoalProposed`, `GoalAdopted` | AP1, ADR-001, ANTI-06 | SCN-01, SCN-02 | — |
| DLA-GOL-002 Goals are proposed, then modelled or adopted by an explicit decision | M | P3 | 5.1.4, 7.6 | 8.2.1 | `GoalProposed`, `GoalAdopted`, `ProposalRejected` | — | SCN-01 | — |
| DLA-GOL-003 Goals that conflict with the DLA's values are modelled, not adopted | M | P3 | 5.1.4, 6.2.1 | 8.2.1, 11.5.6 | `GoalAdopted` | — | SCN-01 | — |
| DLA-GOL-004 Capability is checked at adoption | S | P3 | 4.8, 5.3.3 | 8.2.1 | `GoalAdopted` | — | SCN-05 | — |
| DLA-GOL-005 Progress is computed from desired-state conditions | M | P3 | 5.1.2 | 8.2.2, 6.11.2, 7.3.5 | `ConfidenceUpdated`, `GoalSatisfied` | — | SCN-01 | P1-AC1 |
| DLA-GOL-006 Satisfied learning goals can regress | M | P3 | 7.6, 1.5.2 | 8.2.2 | `ConfidenceUpdated`, `GoalRevised` | — | SCN-01 | — |
| DLA-GOL-007 Goal hierarchies propagate progress upward | S | P3 | 5.1.3 | 8.2.2 | `GoalRevised` | — | SCN-01 | — |
| DLA-GOL-008 Effective priority is computed and recorded with its inputs | M | P3 | 5.1.5 | 8.2.4, 8.1.3 | `GoalRevised`; EVT-TYP-15 | — | SCN-01 | — |
| DLA-GOL-009 Stalled goals are detected and reviewed | S | P3 | 5.1.5 | 8.2.3 | `GoalRevised`, `GoalSuspended` | — | SCN-01 | — |
| DLA-GOL-010 A change of horizon changes what the DLA does | S | P3 | — | 8.2.4, 8.5 | `GoalRevised`, `AgendaItemScheduled` | — | SCN-01 | — |
| DLA-GOL-011 All background work passes through the agenda | M | P1 | — | 5.3.2, 8.1.1, 8.1.2 | `AgendaItemScheduled`, `AgendaItemDispatched`, `AgendaItemCompleted` | AP10 | SCN-05 | P3-AC2 |
| DLA-GOL-012 Dispatch delivers work to the owner and completion closes it | M | P3 | — | 8.1.2, 5.3.2 | `AgendaItemDispatched`, `AgendaItemCompleted`; EVT-ENV-10 | — | SCN-07 | P3-AC2 |
| DLA-GOL-013 The agenda never infers failure from elapsed time | M | P3 | — | 8.1.2, 12.4, 11.7.1 | `AgendaItemCancelled` | — | — | — |
| DLA-GOL-014 Item priority combines type, importance, urgency and freshness | S | P3 | — | 8.1.3 | `AgendaItemScheduled` | — | — | — |
| DLA-GOL-015 Budgets protect interaction and are never silently enforced | M | P3 | — | 8.1.4, 3 (principle interactions) | `BudgetExceeded`, `AgendaItemScheduled` | AP10, AP11 | SCN-01 | P3-AC4 |
| DLA-GOL-016 The agenda can always say what the DLA is doing | M | P3 | — | 8.1.2, 8.5, 11.7.1 | — (signals status) | — | SCN-05 | P3-AC2 |
| DLA-GOL-017 The DLA works continuously without input | M | P3 | — | 13.5, 8.1.1, 8.5 | `AgendaItemDispatched`, `ReviewCompleted`, `TrustReviewed`, `SnapshotTaken` | AP10, ANTI-01 | SCN-05 | P3-AC2 |
| DLA-GOL-018 Proactive contact respects preferences and attention budgets | M | P5 | 5.4.2 | 8.1.4, 3 (AP10, AP11), 9.6 | `BudgetExceeded`, `ResponseDelivered` | AP10, AP11 | SCN-01, SCN-03 | — |
| DLA-GOL-019 Services request work through the agenda | S | P3 | — | 5.6.2, 5.8 | `AgendaItemRequested` | — | — | — |

### DIS

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-DIS-001 Gaps are first-class elements | M | P3 | 5.3, 5.3.1 | 5.6.1, 8.3.1 | `GapIdentified`, `GapResolved`, `GapAccepted` | AP4, ADR-006 | SCN-07 | P3-AC1 |
| DLA-DIS-002 Gaps are detected incrementally from events | M | P3 | 5.3.1 | 8.3.1, 6.11.1 | `ContradictionDetected`, `StanceRecorded`, `ConfidenceUpdated`, `GoalAdopted`, `QuestionRaised`, `GapIdentified` | — | SCN-01, SCN-07 | P3-AC1 |
| DLA-DIS-003 Sweeps find gaps that no single event reveals | S | P3 | 5.3.1, 6.5 | 8.3.1, 8.4.2 | `GapIdentified` | — | SCN-07 | — |
| DLA-DIS-004 Salience decides what is attended to | M | P3 | 5.3.2 | 8.3.2, 8.1.3 | `GapIdentified`, `AgendaItemScheduled`; EVT-TYP-15 | — | SCN-07 | P3-AC1 |
| DLA-DIS-005 Accepted gaps stay visible as known unknowns | M | P3 | 5.3.3, 6.2.1 | 8.3.2 | `GapAccepted` | — | SCN-05, SCN-07 | — |
| DLA-DIS-006 Questions are recorded, answered by confidence and can reopen | M | P3 | 5.2, 7.7 | 5.6.1 | `QuestionProposed`, `QuestionRaised`, `QuestionAnswered`, `QuestionWithdrawn` | — | SCN-02, SCN-07 | — |
| DLA-DIS-007 A learner's questions are evidence about their understanding | S | P5 | 5.2, 3.3.3 | 6.11.1, 9.2.1 | `QuestionProposed`, `StanceProposed` | — | SCN-01 | — |
| DLA-DIS-008 Methods are catalogued as trusted planner actions | M | P3 | 5.4, 5.4.1, 5.4.2 | 5.6.1, 10.3 | `MethodRegistered`, `MethodRevised`; EVT-TYP-14 | AP5, ADR-007 | SCN-02, SCN-07 | P3-AC1 |
| DLA-DIS-009 Investigations are planned by the planner over trusted methods | M | P3 | 5.5.2, 5.4.2 | 8.3.2 | `InvestigationPlanned` | ADR-007, ADR-011 | SCN-02, SCN-07 | P3-AC1, P3-AC3 |
| DLA-DIS-010 Gaps not worth investigating are accepted, not ignored | M | P3 | 5.3.3 | 8.3.2 | `GapAccepted` | — | SCN-07 | — |
| DLA-DIS-011 Methods involving people never run without them | M | P3 | 5.5.3, 5.4.1 | 8.3.3, 5.4.2 | `InvestigationStepCompleted`, `InteractionOutcomeObserved` | AP11 | SCN-01, SCN-02 | — |
| DLA-DIS-012 Failed steps lead to re-planning, then to recorded failure | S | P3 | 5.5.1 | 8.3.3 | `InvestigationPlanned`, `InvestigationCompleted`, `InvestigationAbandoned` | — | SCN-07 | — |
| DLA-DIS-013 Each step records its evidence and cost and checks resolution | M | P3 | 5.5, 5.5.1 | 8.3.3, 7.3.5 | `InvestigationStepCompleted`, `EvidenceProposed`, `GapResolved`, `InvestigationCompleted` | — | SCN-07 | P3-AC1 |
| DLA-DIS-014 Investigation outcomes feed method trust | M | P3 | 5.4.3, 4.5.2 | 8.3.4 | `InvestigationCompleted`, `TrustObserved` | AP5, ADR-007 | SCN-07 | P3-AC3 |
| DLA-DIS-015 Method selection learns from refutation | M | P3 | 5.4.3, 5.5.2 | 13.5, 8.3.4 | `TrustObserved`, `InvestigationPlanned` | — | SCN-03, SCN-07 | P3-AC3 |
| DLA-DIS-016 The DLA pursues an enquiry to resolution without prompting | M | P3 | 5.5.4 | 13.5, 8.3 | `GapIdentified`, `InvestigationPlanned`, `InvestigationStarted`, `InvestigationStepCompleted`, `EvidenceAttached`, `ConfidenceUpdated`, `GapResolved`, `BeliefRevised` | AP4, AP5, AP10, ADR-006, ADR-007 | SCN-07 | P3-AC1 |
| DLA-DIS-017 Approvals are obtained and recorded before they are needed | M | P3 | 5.5 | 8.3.2, 10.8 | `InvestigationStarted`, `ReviewerDecisionRecorded`, `EscalationApproved` | — | SCN-02 | — |
| DLA-DIS-018 Resolved gaps and answered questions reopen when their basis weakens | S | P3 | 7.7, 5.2 | — | `GapIdentified`, `QuestionRaised` | — | SCN-07 | — |
| DLA-DIS-019 Investigations are tracked through their lifecycle | M | P3 | 5.5.1, 7.7 | 8.3.3 | `InvestigationStarted`, `InvestigationCompleted`, `InvestigationAbandoned` | — | SCN-02, SCN-07 | — |
| DLA-DIS-020 Community-level gaps can be investigated with the community | C | P6 | 5.4.1 | 8.3.5, 9.6 | `InvestigationStepCompleted`, `StanceRevised` | — | SCN-03 | — |

### REF

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-REF-001 Incremental reflection keeps Beliefs current | M | P2 | 3.3.2 | 8.4.1, 7.5 | `ConfidenceUpdated`, `BeliefRevised`, `ContradictionDetected` | — | SCN-01 | — |
| DLA-REF-002 The nightly sweep runs as one recorded episode | M | P3 | — | 8.4.2, 6.11.4, 8.1.1 | `ActivityStarted`, `ActivityEnded`, `ContradictionDetected`, `SelfPredictionChecked`, `ReviewCompleted` | — | SCN-05, SCN-07 | P3-AC2 |
| DLA-REF-003 Stable Claims are recognised and reviewed less often | S | P3 | 7.2 | 8.4.2 | `ReviewCompleted`, `ClaimClassified` | — | — | — |
| DLA-REF-004 The owner receives a weekly knowledge-health report | S | P3 | 6.5 | 8.4.3 | `ReviewCompleted` | — | — | — |
| DLA-REF-005 Policy parameters are reviewed with evidence | S | P5 | 1.5.1 | 8.4.3, 12.8, 14.1 (R3) | `ClaimRevised`, `ReviewCompleted` | — | SCN-05 | — |
| DLA-REF-006 Self-predictions are made at defined points and scheduled for checking | M | P5 | 6.2.2, 3.2.2 | 8.4.4, 5.6.2 | `SelfPredictionMade`, `AgendaItemScheduled`, `AgendaItemRequested` | — | SCN-01, SCN-05 | P5-AC1 |
| DLA-REF-007 A failed prediction is data, not a halt | M | P5 | 6.2.2, 4.8 | 8.4.4, 14.2 | `SelfPredictionChecked`, `ContractChecked`, `EvidenceProposed`, `TrustObserved` | — | SCN-05 | P5-AC1 |
| DLA-REF-008 Unresolvable predictions count against the predictor | S | P5 | — | 8.4.2 | `SelfPredictionChecked`, `TrustObserved` | — | SCN-05 | — |
| DLA-REF-009 The DLA does not burden people to check its own predictions | M | P5 | — | 8.4.4 | `ResponseDelivered`, `AgendaItemDispatched` | AP11 | SCN-05 | — |
| DLA-REF-010 Capability Claims follow the prediction record | M | P5 | 6.2.1, 6.2.2 | 9.4, 13.7 | `SelfPredictionChecked`, `EvidenceAttached`, `ConfidenceUpdated` | — | SCN-05 | P5-AC1 |
| DLA-REF-011 Significant trust drops trigger review of dependent knowledge | M | P2 | 4.7 | 7.8, 8.4.2, 6.11.3 | `TrustRevised`, `AgendaItemRequested`, `ConfidenceUpdated`, `BeliefRevised` | — | SCN-06 | P2-AC5 |
| DLA-REF-012 Concentration is monitored to catch narrowing | S | P3 | — | 8.4.2, 7.6.1, 9.6 | `ReviewCompleted` | — | SCN-03 | — |
| DLA-REF-013 Adopted goals are checked for consistency | S | P3 | — | 8.4.2, 8.2.1 | `ReviewCompleted` | — | — | — |
| DLA-REF-014 Each owner reviews its own elements | M | P3 | — | 5.1, 5.3.2, 8.1.2 | `ReviewCompleted`, `AgendaItemCompleted`; EVT-ENV-20 | — | — | — |
| DLA-REF-015 Consolidation and demotion are proposed by reflection | M | P3 | 7.9.4 | 5.6.2 | `ClaimClassificationProposed`, `ClaimClassified` | — | SCN-05 | — |
| DLA-REF-016 A static self model is treated as a gap | S | P5 | 6.4.2 | 9.4, 5.6.3 | `GapIdentified`, `IdentityRevised` | — | SCN-05 | — |
| DLA-REF-017 Parameters can be calibrated by counterfactual replay | C | P5 | — | 14.1 (R3), 6.9.1 | —  | — | SCN-05 | — |
| DLA-REF-018 Self-predictions are checked only against admissible outcomes | M | P5 | 6.2.2 | 8.4.4 | `SelfPredictionMade`, `SelfPredictionChecked`, `EvidenceProposed` | — | SCN-01, SCN-05 | — |

### IDN

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-IDN-001 The DLA represents itself as an ordinary entity | M | P1 | 2.1.2, 1.3 | 6.2 | `EventLogInitialised`; EVT-OBS-05, EVT-ENV-09, EVT-ENV-22 | ADR-015 | SCN-05 | — |
| DLA-IDN-002 Persons are entities, and only principals have personal models | M | P5 | 2.1, 2.1.1 | 9.1, 11.4.2 | `PersonProposed`, `PersonRecorded` | — | SCN-03 | P6-AC3 |
| DLA-IDN-003 No personal model of a non-consenting person | M | P5 | 2.1.1, 6.3 | 9.1, 9.5.4, 11.4.2 | `StanceProposed`, `ProposalRejected`; EVT-EPI-05, SVC-IDN-01 | ADR-017 | SCN-01, SCN-03 | P6-AC3 |
| DLA-IDN-004 Onboarding records consent before modelling and starts from the learner's own account | M | P5 | 6.3.1, 3.4.3 | 9.1, 11.4.1 | `ConsentRecorded`, `LearnerModelRevised`, `AgendaItemScheduled` | — | SCN-01 | P5-AC5 |
| DLA-IDN-005 Competence and the learner's own model are separate | M | P5 | 6.3.1, 6.3.2, 3.3.1 | 9.2 | `StanceRecorded`, `ClaimRecorded`, `LearnerModelRevised` | — | SCN-01 | P5-AC1 |
| DLA-IDN-006 Inferred stances need evidence and remain contestable | M | P5 | 3.3.3 | 9.2.3, 9.3.1 | `StanceProposed`, `StanceRecorded` | ADR-017 | SCN-01 | P5-AC2 |
| DLA-IDN-007 No inferred stances about sensitive matters | M | P5 | 1.8 | 9.2.3, 11.5.5 | `StanceProposed`, `ProposalRejected`; EVT-LPF-02 | — | SCN-01 | — |
| DLA-IDN-008 Learner models are reviewed monthly | S | P5 | — | 9.2.2, 8.1.1 | `LearnerModelRevised`, `GapIdentified` | — | SCN-01 | — |
| DLA-IDN-009 Identity strands record both self-identification and recognition | S | P5 | 6.4, 6.4.1, 2.1.7 | — | `RoleInferred`, `RelationshipChanged`, `LearnerModelRevised`; EVT-EPI-11 | — | SCN-01, SCN-03 | — |
| DLA-IDN-010 Absence of evidence of a strand is not evidence of absence | M | P5 | 6.4.3 | — | `LearnerModelRevised` | — | SCN-01 | — |
| DLA-IDN-011 The self model has the specified components | M | P5 | 6.2, 6.2.1 | 9.4 | `IdentityRevised`; EVT-RIC-02, SVC-IDN-03 | ADR-013 | SCN-05 | P5-AC1 |
| DLA-IDN-012 Operating state is part of the self model | M | P4 | 6.2.1 | 9.4, 10.10, 12.8 | `ServiceStopped`, `LearningFrozen`, `IdentityRevised` | — | SCN-05, SCN-06 | P4-AC1 |
| DLA-IDN-013 The self model is reviewed quarterly with a narrative | S | P5 | 6.4.2 | 9.4, 8.4.3 | `IdentityRevised`, `ReviewCompleted` | — | SCN-05 | — |
| DLA-IDN-014 Reasoning access is recorded per component | M | P5 | 6.2.3 | 11.7.2, 11.6 | `IdentityRevised`; EVT-RIC-06 | ADR-013 | SCN-05 | — |
| DLA-IDN-015 Person merges need the person or a reviewer | M | P4 | 2.4 | 5.4.1 | `RelationshipProposed`, `RelationshipChanged`, `ReviewerDecisionRecorded`; EVT-EPI-06, SVC-IDN-02 | — | SCN-03 | — |
| DLA-IDN-016 Learners can correct stated facts about themselves | M | P5 | — | 11.4.3, 9.3.3 | `LearnerModelContested`, `LearnerModelRevised` | — | SCN-01 | P5-AC2 |
| DLA-IDN-017 Learner model history is viewable | S | P5 | 1.2 | 9.3.1, 6.9.1 | —  | — | SCN-01 | — |
| DLA-IDN-018 Organisations are declared bodies, distinct from communities | S | P5 | 2.1.6, 6.6.1 | — | `OrganisationRecorded`, `RelationshipChanged` | ANTI-05 | SCN-03 | — |
| DLA-IDN-019 Peer DLAs are entities before federation | S | P5 | 2.1.2 | 5.7.2 | — (element kind `dla`, Volume 5 ownership table) | — | SCN-04 | — |

### COM

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-COM-001 Communities are inferred, never declared | M | P6 | 6.6, 6.6.1 | 9.5 | `CommunityProposed`, `CommunityDetected` | ADR-008, ANTI-05 | SCN-03 | P6-AC1 |
| DLA-COM-002 Detection is windowed and deterministic | M | P6 | 6.6.2 | 9.5.1, 9.5.2 | `ParticipationObserved`, `CommunityDetected`; SVC-COM-01 | — | SCN-03 | P6-AC1 |
| DLA-COM-003 Detection is conservative and explained | M | P6 | 6.6.2 | 9.5.2 | `CommunityProposed`, `CommunityDetected`; EVT-TYP-15 | — | SCN-03 | P6-AC1 |
| DLA-COM-004 Communities have phases and dissolve without deletion | M | P6 | 6.6.3, 7.8 | 9.5.2 | `CommunityRevised`, `CommunityDissolved` | — | SCN-03 | P6-AC1 |
| DLA-COM-005 Merges and splits are tracked with lineage | M | P6 | 6.6.3 | 9.5.2 | `CommunityRevised`; EVT-RIC-08 | — | — | P6-AC1 |
| DLA-COM-006 Planted structure is recovered | M | P6 | — | 13.8, 9.5 | `CommunityDetected`, `CommunityRevised` | — | SCN-03 | P6-AC1 |
| DLA-COM-007 Participation is graded and has a trajectory | M | P6 | 6.7, 6.7.1, 6.7.2 | 9.5.3 | `ParticipationObserved`, `ParticipationRevised` | — | SCN-03 | P6-AC2 |
| DLA-COM-008 A newcomer's inward trajectory is recognised | M | P6 | 6.7.1 | 13.8, 9.6 | `ParticipationRevised` | — | SCN-03 | P6-AC2 |
| DLA-COM-009 Non-principals appear only in aggregate or pseudonymous form | M | P6 | 6.7 | 9.5.4, 11.4.2 | `ParticipationObserved`, `CommunityRevised`; EVT-RIC-03, EVT-OBS-16 | — | SCN-03 | P6-AC3 |
| DLA-COM-010 Observation requires the owner's configuration and the community's agreement | M | P6 | — | 9.5.4, 5.4.1, 9.1 | `UtteranceReceived`, `ParticipationObserved`; EVT-OBS-13, SVC-PER-01 | — | SCN-03 | P6-AC3 |
| DLA-COM-011 Communities of Practice are assessed by degree | S | P6 | 6.6.4 | 9.6 | `CommunityRevised` | — | SCN-03 | — |
| DLA-COM-012 Vocabulary, norms and new Concepts are trust-gated | M | P6 | 2.1.4.2, 1.7, 4.9 | 7.6 | `ConceptProposed`, `ConceptRecorded` | ADR-014 | SCN-03, SCN-06 | P6-AC4 |
| DLA-COM-013 The DLA does not narrow a community's vocabulary | S | P6 | — | 9.6, 8.4.2 | `ResponseDelivered` | — | SCN-03 | — |
| DLA-COM-014 Community support stays within norms and budgets | S | P6 | — | 9.6, 8.1.4 | `ResponseDelivered`, `AgendaItemDispatched` | — | SCN-03 | — |
| DLA-COM-015 Role enactment becomes identity through the identity-service | M | P6 | 2.1.7, 6.4.1 | 9.5.3, 5.8 | `RoleInferred`, `RelationshipChanged`; EVT-EPI-11 | — | SCN-03 | P6-AC2 |
| DLA-COM-016 Attribution behaviour is trust evidence | S | P6 | 2.2.3, 4.3 | — | `RelationshipChanged`, `TrustObserved` | — | SCN-03 | — |
| DLA-COM-017 Detection runs per observation context | M | P6 | — | 14.3 | `CommunityProposed`, `CommunityDetected` | — | SCN-03 | — |

### FED

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-FED-001 Federation comes last and is off by default | M | P7 | — | 13.1, 13.9, 14.1 (R5), 12.4 | —  | ADR-016 | SCN-04 | — |
| DLA-FED-002 Peers are identified by keys and every message is signed | M | P7 | — | 4.1.2 | `PeerDiscovered`, `PeerTrustNegotiated`, `FederatedMessageReceived`; EVT-ENV-24, EVT-LPF-10, SVC-FED-02 | — | SCN-04 | P7-AC4 |
| DLA-FED-003 Inbound traffic through the bridge until messages are sealed; outbound directly | M | P7 | — | 12.5.4, 4.1.2 | SVC-MBR-01 | ADR-019 | SCN-04 | — |
| DLA-FED-004 Received content never becomes state directly | M | P7 | — | 5.7.2 | `FederatedMessageReceived`, `ClaimProposed`; SVC-FED-01 | AP7 | SCN-04 | P7-AC4 |
| DLA-FED-005 Received Claims are re-weighed by local trust | M | P7 | 1.3.3, 1.5.3 | 13.9 | `ClaimRecorded`, `ConfidenceUpdated` | — | SCN-04 | P7-AC2 |
| DLA-FED-006 A peer receives exactly what grants and policy permit | M | P7 | — | 11.3.3, 13.9 | `FederatedMessageSent`, `DisclosureGranted`; EVT-LPF-01, SVC-ALL-06 | AP7 | SCN-04 | P7-AC1 |
| DLA-FED-007 Trust never implies access | M | P7 | — | 3 (AP7), 11.1, 11.3.3 | `FederatedMessageSent` | AP7 | SCN-04 | P7-AC1 |
| DLA-FED-008 Ephemeral knowledge is not federated | M | P7 | 7.9.3 | — | `FederatedMessageSent` | — | SCN-04 | P7-AC1 |
| DLA-FED-009 Origin identifiers are kept alongside local identifiers | M | P7 | 1.3.3 | — | `ClaimRecorded` | — | SCN-04 | — |
| DLA-FED-010 Attestations are signed, weighed and revocable | M | P7 | 4.6.5 | 13.9 | `AttestationIssued`, `AttestationRevoked`, `TrustRevised`, `ConfidenceUpdated` | — | SCN-04 | P7-AC3 |
| DLA-FED-011 A malicious peer can only cause rejections and evidence about itself | M | P7 | — | 13.9, 11.2 | `FederatedMessageReceived`, `ProposalRejected`, `TrustObserved` | — | SCN-04, SCN-06 | P7-AC4 |
| DLA-FED-012 Peers earn trust from conduct | S | P7 | — | 7.4.2 | `TrustObserved` | — | SCN-04 | — |
| DLA-FED-013 Distributed communities are modelled from partial views | M | P7 | — | 13.9 | `FederatedMessageSent`, `CommunityRevised` | — | SCN-03, SCN-04 | P7-AC5 |
| DLA-FED-014 Federated Claims are gated and classified | M | P7 | 4.9 | 7.6 | `ClaimRecorded`; EVT-EPI-08 | — | SCN-04 | P7-AC2 |
| DLA-FED-015 Instance key material is seeded at installation and protected | M | P7 | — | 12.2, 13.9 | —  | ADR-015 | SCN-04 | — |
| DLA-FED-016 Concepts are aligned by explicit equivalence | S | P7 | 1.1.2 | — | `RelationshipProposed` | — | SCN-04 | — |
| DLA-FED-017 Exchange is idempotent and needs no global order | M | P7 | — | — | `FederatedMessageReceived`; EVT-VER-16, EVT-VER-17 | — | SCN-04 | P7-AC4 |
| DLA-FED-018 Federation can be suspended and ended | S | P7 | — | — | `PeerTrustNegotiated` | — | SCN-04 | — |
| DLA-FED-019 Data subject rights extend across the federation | M | P7 | — | 11.4.3 | `DisclosureRevoked`, `ErasureRequested`, `FederatedMessageSent` | — | SCN-04 | P7-AC1 |

### EVT

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-EVT-001 One append-only log is the system of record | M | P1 | 1.2, 6.1 | 6.1, 3 (AP1, AP6) | SVC-ALL-01, SVC-EVS-01 | AP1, AP6, ADR-004 | SCN-05 | P1-AC2 |
| DLA-EVT-002 A single sequencer writes the log from per-service outboxes | M | P1 | — | 6.4, 6.5.1, 5.1 | EVT-SUB-01, EVT-SUB-02, SVC-EVS-01 | ADR-005 | — | P1-AC3 |
| DLA-EVT-003 Envelopes are validated in a fixed order and rejects never enter the log | M | P1 | — | 6.4, 6.7.1 | EVT-ENV-02, EVT-ENV-31, EVT-SUB-15 | — | — | — |
| DLA-EVT-004 Only the owner may change an element | M | P1 | — | 5.1, 5.8, 6.3 | EVT-ENV-08, EVT-ENV-20, EVT-SUB-13, EVT-SUB-14 | ANTI-07 | — | — |
| DLA-EVT-005 Observations, proposals and state changes are distinct | M | P1 | — | 6.3, 6.3.1 | EVT-ENV-18, EVT-ENV-19, EVT-EPI-01, EVT-OBS-12 | AP6, AP8 | SCN-06 | P4-AC2 |
| DLA-EVT-006 Records are canonical and hash-chained | M | P0 | — | 6.1.1, 6.9.3, 11.2 | EVT-ENV-04, EVT-ENV-06, EVT-ENV-21, EVT-ENV-22, EVT-ENV-23 | — | SCN-06 | P0-AC3 |
| DLA-EVT-007 No acknowledged event is lost or duplicated when a process crashes | M | P1 | — | 6.4, 4.2.7, 13.3 | EVT-ENV-16, EVT-ENV-17, SVC-EVS-03 | — | — | P1-AC3 |
| DLA-EVT-008 Producers persist counters before use | M | P1 | — | 6.4 | EVT-ENV-16, EVT-ENV-17 | — | — | P1-AC3 |
| DLA-EVT-009 Delivery is ordered, at least once, and consumption is idempotent | M | P1 | — | 6.5.2, 6.5.3 | EVT-SUB-03, EVT-SUB-07, EVT-SUB-08, EVT-SUB-09 | — | — | P1-AC3 |
| DLA-EVT-010 Identifiers are deterministic | M | P1 | 1.3, 1.3.1, 1.3.2 | 6.2 | EVT-ENV-13, EVT-ENV-14, EVT-ENV-15 | ADR-015 | — | P1-AC2 |
| DLA-EVT-011 Replay has no side effects and reuses recorded outputs | M | P1 | — | 6.5.3, 10.4.2 | EVT-SUB-20, EVT-VER-10, SVC-MBR-03 | ADR-004, ADR-009 | SCN-06 | P1-AC2, P4-AC1 |
| DLA-EVT-012 Replay is deterministic across machines | M | P1 | 1.11 | 4.2.3, 6.9.1, 13.3 | EVT-SUB-21 | ADR-015, ADR-018 | SCN-05 | P1-AC2 |
| DLA-EVT-013 Past states can be recovered and services rebuilt individually | M | P1 | — | 6.9.1, 9.3.1, 12.8 | SVC-ALL-02 | — | SCN-01 | — |
| DLA-EVT-014 Snapshots are coordinated, verified and retained | M | P1 | — | 6.8.2, 4.2.7 | `SnapshotRequested`, `SnapshotPartWritten`, `SnapshotTaken` | — | SCN-06 | — |
| DLA-EVT-015 Rollback with exclusion re-derives consequences and deletes nothing | M | P5 | — | 6.9.2, 11.5.3, 4.2.2 | `RollbackRequested`, `RollbackPerformed`; EVT-OBS-09, EVT-ENV-24 | ADR-014 | SCN-06 | P5-AC4 |
| DLA-EVT-016 Schemas evolve by registration and upcasting, never by rewriting | M | P1 | — | 6.10.1, 4.2.8, 12.8 | `SchemaVersionRegistered`; EVT-VER-01 to EVT-VER-15 | — | SCN-05 | — |
| DLA-EVT-017 Compaction keeps every live value explainable | S | P3 | 7.11, 7.10 | 6.10.2 | `RetentionApplied`; EVT-OBS-10 | — | — | — |
| DLA-EVT-018 Fan-out follows the subscription table, holds, and never leaks sensitive events | M | P1 | 1.8 | 6.5.1, 6.7.2 | EVT-SUB-03 to EVT-SUB-06, EVT-SUB-10 to EVT-SUB-12, EVT-TYP-12, EVT-LPF-07 | — | SCN-06 | — |
| DLA-EVT-019 External effects are journalled with idempotency keys | M | P4 | — | 6.5.4 | EVT-SUB-16, EVT-SUB-17 | — | — | — |
| DLA-EVT-020 Request and response are event pairs; reads are recorded | M | P1 | — | 6.6, 5.1 | EVT-TYP-08, SVC-ALL-03 to SVC-ALL-06 | AP6, ANTI-07 | — | — |
| DLA-EVT-021 Divergence is caught nightly | M | P1 | — | 7.8, 14.1 (R11), 8.1.1 | EVT-SUB-21 | — | SCN-05 | P1-AC2 |
| DLA-EVT-022 A poison event halts the consumer; it is never skipped | M | P1 | — | 6.8.1 | `ServiceStopped`; EVT-OBS-08, EVT-SUB-18, EVT-SUB-19, SVC-ALL-08 | — | — | — |
| DLA-EVT-023 Order is by sequence; time is for decay, expiry and scheduling | M | P1 | 1.10 | 7.4.1 | EVT-ENV-29, EVT-ENV-30, SVC-TRU-01 | — | — | P1-AC2 |
| DLA-EVT-024 Records are bounded in size; large content goes to blobs | M | P1 | — | 6.1.1, 11.4.2 | EVT-ENV-27, EVT-ENV-28 | — | — | — |
| DLA-EVT-025 Reviewer commands and other signed events are verified before sequencing | M | P5 | — | 11.3.2, 6.2 | EVT-ENV-24, EVT-ENV-25, EVT-ENV-26, SVC-AUD-01 | — | SCN-06 | P5-AC4 |

### DEP

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-DEP-001 Each service is its own PatLang executable under a supervisor | M | P0 | — | 12.1, 5.1 | SVC-ALL-01 | ADR-011 | — | P0-AC2 |
| DLA-DEP-002 Services listen on localhost; remote access is through an authenticating bridge | M | P4 | — | 11.3.1, 11.3.2, 12.3, 12.5.2 | —  | ADR-019 | SCN-01 | — |
| DLA-DEP-003 Start-up is ordered and nothing is served half-rebuilt | M | P1 | — | 12.4, 6.5.3 | `ServiceStarted`; SVC-ALL-02 | — | — | P0-AC2 |
| DLA-DEP-004 Dead services are restarted; busy ones are not killed | M | P0 | — | 12.4, 13.2 | `ServiceStarted`, `ServiceStopped` | — | — | P0-AC2 |
| DLA-DEP-005 Each service answers status and quit | M | P0 | — | 11.7.1, 12.3, 13.2 | SVC-ALL-07 | — | — | P0-AC2 |
| DLA-DEP-006 Storage is laid out and protected as specified | S | P1 | — | 12.2, 11.3.2 | —  | — | — | — |
| DLA-DEP-007 The laptop profile works fully offline | M | P4 | — | 12.5.1, 1.6 (C6) | —  | AP9, ADR-010 | SCN-01 | — |
| DLA-DEP-008 Backups are incremental, nightly and verified | M | P5 | — | 12.7 | —  | — | — | — |
| DLA-DEP-009 Restores re-apply erasures before the DLA resumes | M | P5 | — | 12.7, 11.4.4 | `ErasureCompleted` | — | — | P5-AC3 |
| DLA-DEP-010 Disaster recovery is rehearsed termly | S | P5 | — | 12.7 | —  | — | — | — |
| DLA-DEP-011 Upgrades are recorded and projection changes are re-derived | S | P1 | — | 12.8, 6.10.1 | `SchemaVersionRegistered`; EVT-VER-05, EVT-VER-07 | — | SCN-05 | — |
| DLA-DEP-012 Changing the local model does not change the past | S | P4 | — | 10.7, 12.8 | `ModelCallCompleted` | — | — | — |
| DLA-DEP-013 Off-host language models on untrusted networks use a TLS bridge pair | S | P4 | — | 12.5.3 | —  | — | — | — |
| DLA-DEP-014 The isolated runner is a separate account with operating-system limits | M | P3 | — | 11.5.4, 12.1, 12.2 | —  | — | SCN-02 | — |
| DLA-DEP-015 The fabric polls quickly when active and backs off when idle | C | P1 | — | 12.3, 4.2.5 | —  | — | — | — |
| DLA-DEP-016 Builds are tested on every platform they are used on | S | P0 | — | 12.1 | —  | — | — | — |
| DLA-DEP-017 Services that share the fabric share a file system | M | P1 | — | 12.5.3, 14.2 | —  | — | — | — |
| DLA-DEP-018 Committed events are on stable storage before they are acknowledged | M | P1 | — | 6.4, 12.7 | SVC-EVS-03 | ADR-020 | — | — |

### AUD

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-AUD-001 Instrumentation is release-blocking | M | P0 | — | 11.7.1, 13.10 | SVC-ALL-07 | AP9 | — | P0-AC2 |
| DLA-AUD-002 Status reports what each service is doing | M | P0 | — | 11.7.1, 8.1.2 | SVC-ALL-07 | — | — | P0-AC2 |
| DLA-AUD-003 Audit is never an input to cognition | M | P1 | — | 11.7.2, 5.3.4 | SVC-AUD-02 | AP9, ANTI-12 | SCN-05 | — |
| DLA-AUD-004 The reviewer console gives full inspection and control | M | P5 | — | 11.7.3, 5.3.4 | —  | ADR-014 | SCN-06 | P5-AC4 |
| DLA-AUD-005 Explanations can be walked to observed events | M | P1 | 1.9 | 7.3.4, 5.3.4 | EVT-TYP-16 | — | SCN-01, SCN-02 | P1-AC4 |
| DLA-AUD-006 Every computed value has an explanation | M | P1 | 1.9, 1.11 | 4.2.1, 7.3.4, 13.3 | EVT-TYP-15, EVT-TYP-16 | — | SCN-02 | P1-AC4 |
| DLA-AUD-007 Every disclosure decision is journalled | M | P1 | — | 11.7.4, 11.3.3 | SVC-POL-01 | — | SCN-04 | — |
| DLA-AUD-008 Every external call is recorded and nothing leaves the host as telemetry | M | P4 | — | 11.7.4, 3 (AP9) | `ModelCallCompleted`, `EscalationCompleted` | AP9 | — | — |
| DLA-AUD-009 Reviewer actions are events | M | P5 | — | 11.7.3, 11.2 (insider misuse) | `ReviewerDecisionRecorded`, `LearningFrozen` | — | SCN-06 | P5-AC5 |
| DLA-AUD-010 Alerts carry their evidence | M | P5 | — | 5.3.4, 11.7.3, 7.7 | `FreezeRequested`, `BudgetExceeded` | — | SCN-06 | P6-AC4 |
| DLA-AUD-011 Everything a language model touched can be found | M | P4 | 1.6 | 10.2 | EVT-ENV-19, EVT-TYP-09 | — | SCN-06 | P4-AC2 |
| DLA-AUD-012 Contributions can be traced by source | M | P5 | — | — | —  | — | SCN-06 | P5-AC4 |
| DLA-AUD-013 Auditability and reasoning access are configured separately | M | P5 | 6.2.3 | 11.7.2 | `IdentityRevised` | — | SCN-05 | — |
| DLA-AUD-014 Owner and reviewer can ask what the DLA is doing and why | M | P3 | — | 8.5, 11.7.3 | —  | — | SCN-05 | P3-AC2 |
| DLA-AUD-015 Compilation history is inspectable | M | P5 | — | 11.7.3, 7.6 | `ClaimClassified` | — | SCN-06 | — |

### LMI

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-LMI-001 Only the model broker calls language models | M | P4 | — | 10.2, 5.4.3, 5.1 (rule 5) | SVC-MBR-01 | AP8, ADR-009, ANTI-10 | — | P4-AC2 |
| DLA-LMI-002 Language-model output never becomes state without validation | M | P4 | — | 10.3, 10.6, 6.3, 6.7.1 | EVT-ENV-19, EVT-TYP-09, EVT-EPI-02 | AP8, ADR-009, ANTI-03, ANTI-10 | SCN-02, SCN-06 | P4-AC2 |
| DLA-LMI-003 Every call is governed by a versioned prompt contract | M | P4 | — | 10.4, 10.4.1 | `ModelCallRequested`, `ModelCallCompleted`, `SchemaVersionRegistered`; EVT-VER-20 | — | — | — |
| DLA-LMI-004 Outputs pass the validation pipeline in order | M | P4 | — | 10.6 | `ModelCallCompleted`, `ProposalRejected` | — | — | P4-AC5 |
| DLA-LMI-005 Extraction is grounded in the source and attributed to the speaker | M | P4 | 2.1.5.1 | 10.4.1, 10.9 | `ClaimProposed`; SVC-PER-02 | — | SCN-01 | P4-AC5 |
| DLA-LMI-006 Every call is recorded completely | M | P4 | — | 10.2, 5.4.3, 6.6 | `ModelCallRequested`, `ModelCallCompleted`; EVT-LPF-04, SVC-MBR-03 | — | — | P4-AC2 |
| DLA-LMI-007 Replay reuses recorded outputs | M | P4 | — | 6.5.3, 10.4.2 | EVT-VER-10, SVC-MBR-03 | — | SCN-06 | P1-AC2, P4-AC1 |
| DLA-LMI-008 Local models are the default and escalation is off by default | M | P4 | — | 10.7, 10.8, 13.6 | `ModelCallCompleted` | AP9, ADR-010 | SCN-01 | — |
| DLA-LMI-009 Escalation happens only when every condition holds | M | P4 | 4.8 | 10.8, 8.1.4 | `EscalationRequested`, `EscalationApproved`, `EscalationDenied`, `EscalationCompleted`; SVC-MBR-02 | ADR-010 | SCN-02 | — |
| DLA-LMI-010 Sensitive data never leaves; personal data only with consent, minimised | M | P4 | 1.8 | 10.8, 11.4.2 | `EscalationDenied`; EVT-LPF-03, EVT-TYP-12 | — | SCN-01, SCN-02 | — |
| DLA-LMI-011 Escalated output is validated like any other | M | P4 | — | 10.8, 10.6 | `EscalationCompleted`, `ClaimProposed` | — | SCN-02 | — |
| DLA-LMI-012 Contract reliability is tracked and feeds the self model | S | P4 | — | 10.6, 5.4.3, 8.4.4 | `ProposalRejected`, `IdentityRevised` | — | SCN-05 | — |
| DLA-LMI-013 Generated hypotheses enter as hypotheses of the DLA | M | P4 | 3.2.2, 3.6.2 | 10.3, 3 | `ClaimProposed`, `ContradictionProposed` | — | SCN-02 | — |
| DLA-LMI-014 Injected instructions in content gain no authority | M | P4 | — | 10.9, 11.2 | `ClaimProposed`, `ClaimRecorded` | — | SCN-06 | — |
| DLA-LMI-015 Everything still works with language models stopped | M | P4 | — | 10.10, 4.2.9, 13.6, 14.1 (R1) | `ModelCallRequested`, `ResponseDelivered` | AP8, ANTI-01 | SCN-01 | P4-AC1 |
| DLA-LMI-016 Embeddings, if added, are a derived index | S | P4 | — | 10.7, 3 (AP1) | —  | AP1, ANTI-02 | — | — |
| DLA-LMI-017 Extraction precision on accepted Claims is at least 0.9 | M | P4 | — | 13.6, 10.4.1, 10.6 | `ClaimRecorded`, `ProposalRejected` | — | — | P4-AC5 |
| DLA-LMI-018 Extraction uses low temperature | C | P4 | — | 10.4.2 | —  | — | — | — |
| DLA-LMI-019 Summaries are derived Resources | S | P4 | 2.1.5.1, 2.2.2 | 10.3 | `ResourceIngested`, `RelationshipChanged` | — | SCN-02 | — |
| DLA-LMI-020 An unreachable Claude API degrades by routing | S | P4 | — | 10.10 | `ModelCallCompleted` | — | — | — |

### INT

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-INT-001 Conversation turns are observations | M | P4 | — | 5.4.2, 6.11.1 | `UtteranceReceived` | — | SCN-01 | — |
| DLA-INT-002 The models decide what to say; the language model phrases it | M | P4 | — | 10.5, 5.4.2 | `ResponseDelivered`; SVC-INT-01 | AP8, ADR-009, ANTI-01, ANTI-03 | SCN-01 | P4-AC3 |
| DLA-INT-003 Every assertive sentence is traceable to the plan | M | P4 | — | 10.5, 13.6 | `ResponseDelivered`, `ModelCallCompleted` | — | SCN-01 | P4-AC3 |
| DLA-INT-004 Responses distinguish the DLA's Beliefs from others' Claims and convey confidence | M | P4 | — | 3 (AP2), 7.5, 10.5 | `ResponseDelivered` | AP2, ADR-002, ANTI-08 | SCN-02 | — |
| DLA-INT-005 The DLA says when it does not know | M | P4 | — | 3 (AP4), 8.3.1 | `ResponseDelivered`, `GapIdentified` | AP4 | SCN-07 | — |
| DLA-INT-006 Delivered responses are recorded with their plans | M | P4 | — | 5.4.2, 6.5.3, 7.6.1 | `ResponseDelivered` | — | SCN-01 | P4-AC3 |
| DLA-INT-007 Template rendering is always available | M | P4 | — | 10.10, 9.3.2 | `ResponseDelivered` | — | SCN-01 | P4-AC1 |
| DLA-INT-008 Learners can see their whole model | M | P5 | 6.3.3 | 9.3, 9.3.1 | — (queries); SVC-INT-02 | AP11, ADR-017 | SCN-01 | P5-AC2 |
| DLA-INT-009 Explanations show the actual evidence | M | P5 | — | 9.3.2, 4.2.1 | `ModelCallCompleted` | — | SCN-01 | P5-AC2 |
| DLA-INT-010 Opinions are put in words that keep uncertainty visible | S | P5 | — | 9.3.2, 14.1 (R8) | —  | — | SCN-01 | — |
| DLA-INT-011 Contests are evidence and always have a visible consequence | M | P5 | 6.3.3, 3.4.3 | 9.3.3, 11.4.3 | `LearnerModelContested`, `EvidenceProposed`, `LearnerModelRevised`; EVT-RIC-07 | ADR-017 | SCN-01 | P5-AC2 |
| DLA-INT-012 The DLA never insists on an inference | M | P5 | 3.3.3 | 9.2.3 | `LearnerModelContested`, `StanceRevised` | — | SCN-01 | P5-AC2 |
| DLA-INT-013 Requests to people are optional and their outcomes recorded | M | P5 | 5.5.3 | 5.4.2, 8.3.3 | `InteractionOutcomeObserved`; SVC-INT-03 | AP11 | SCN-02 | — |
| DLA-INT-014 The owner sees only what learners have granted | M | P5 | — | 11.3.3, 11.2, 5.4.2 | SVC-INT-02 | AP7 | SCN-01 | P5-AC2 |
| DLA-INT-015 Self-description is grounded in the self model | M | P5 | 4.8, 6.2.1 | 9.4, 11.6 | `ResponseDelivered` | — | SCN-05 | — |
| DLA-INT-016 People are told when the DLA is in a reduced mode | M | P4 | — | 10.10, 4.2.9 | `ResponseDelivered` | — | SCN-06 | P4-AC1 |
| DLA-INT-017 The DLA helps learning and does not do assessed work | M | P4 | 6.2.1 | 11.5.6, 8.2.1 | `ResponseDelivered` | — | SCN-01 | — |
| DLA-INT-018 Interaction seeks the evidence the models need | S | P5 | — | 3 (AP11), 10.5 | `ResponseDelivered` | AP11 | SCN-01 | — |

### PRV

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-PRV-001 Consent and lawful basis are recorded per person and purpose | M | P1 | — | 11.4.1, 9.1, 5.3.3 | `ConsentRecorded`, `PrivacyRequestReceived` | — | SCN-01 | P5-AC5 |
| DLA-PRV-002 Every disclosure is decided by policy and defaults to deny | M | P1 | — | 11.3.3, 5.3.3 | SVC-POL-01, SVC-INT-02, SVC-ALL-06, EVT-LPF-01 | AP7 | SCN-01, SCN-04 | P5-AC2 |
| DLA-PRV-003 Every element has a disclosure class that is never silently lowered | M | P1 | 1.8, 1.11 | 11.3.3 | `DisclosureGranted`; EVT-TYP-11, EVT-OBS-01, EVT-OBS-14, EVT-RIC-01, EVT-TGD-02 | — | SCN-04 | — |
| DLA-PRV-004 Grants are explicit, scoped and revocable at once | M | P5 | — | 9.3.1, 11.3.3 | `DisclosureGranted`, `DisclosureRevoked` | — | SCN-01, SCN-04 | P5-AC2 |
| DLA-PRV-005 Trust never substitutes for a grant | M | P5 | — | 11.1, 11.3.3 | SVC-POL-01 | AP7 | SCN-04 | P7-AC1 |
| DLA-PRV-006 Personal Claims exist only for consenting principals and consented purposes | M | P5 | — | 11.4.2, 6.7.1 (step 4) | `ProposalRejected`; EVT-EPI-05, SVC-IDN-01 | — | SCN-01, SCN-03 | P6-AC3 |
| DLA-PRV-007 Perception checks consent before observing | M | P4 | — | 5.4.1, 9.5.4 | `UtteranceReceived`; EVT-OBS-13, SVC-PER-01 | — | SCN-03 | P6-AC3 |
| DLA-PRV-008 Withdrawal stops processing at once | M | P5 | — | 11.4.3, 4.2.4 | `ConsentWithdrawn`, `ErasureRequested` | — | SCN-01 | P5-AC3 |
| DLA-PRV-009 Erasure works in the append-only log | M | P5 | — | 11.4.4, 6.9.3, 4.2.4 | `ErasureRequested`, `ErasureCompleted`, `FreezeRequested`; EVT-LPF-05, EVT-LPF-06, EVT-ENV-23, SVC-POL-03 | — | SCN-01 | P5-AC3 |
| DLA-PRV-010 After erasure nothing yields the person's data, and dependent values are recomputed | M | P5 | — | 11.4.4, 13.7 | `ConfidenceUpdated` | — | SCN-01, SCN-07 | P5-AC3 |
| DLA-PRV-011 Learners can export their data | M | P5 | — | 11.4.3, 9.3.1 | `PrivacyRequestReceived` | — | SCN-01 | P5-AC2 |
| DLA-PRV-012 Restriction is a person-scoped freeze | M | P5 | — | 11.4.3, 6.7.2 | `FreezeRequested`, `LearningFrozen`; EVT-LPF-07 | — | SCN-01 | — |
| DLA-PRV-013 Retention is applied by classification and recorded | M | P5 | 7.10 | 11.4.2, 8.1.1 | `RetentionApplied`, `ErasureRequested` | — | SCN-05 | — |
| DLA-PRV-014 The inventories a DPIA needs are produced from the system | M | P5 | — | 11.4.1, 13.7 | `ReviewerDecisionRecorded` | — | — | P5-AC5 |
| DLA-PRV-015 Sensitive data has the strictest handling | M | P1 | 1.8 | 10.8, 11.5.5 | EVT-TYP-12, EVT-SUB-06, EVT-LPF-02 | — | SCN-01 | — |
| DLA-PRV-016 Owner and reviewer roles are separated in institutional deployments | S | P5 | — | — | —  | — | — | P5-AC5 |
| DLA-PRV-017 Data subject requests are events and completion is reported | M | P5 | — | 11.4.3, 5.3.3 | `PrivacyRequestReceived`, `ErasureRequested`, `ErasureCompleted` | — | SCN-01 | P5-AC3 |
| DLA-PRV-018 Crypto-shredding replaces rewriting only by decision | C | P5 | — | — | `ErasureCompleted` | ADR-022 | — | — |
| DLA-PRV-019 Learner models end with export and erasure by default | S | P5 | 7.10 | — | `ErasureRequested` | — | SCN-01 | — |

### SAF

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-SAF-001 Generated text never claims experience | M | P4 | — | 11.6, 10.5, 13.6 | `ModelCallCompleted`, `ResponseDelivered`; EVT-RIC-02 | ADR-013, ANTI-13 | SCN-05 | P4-AC4 |
| DLA-SAF-002 Asked whether it is conscious, the DLA says plainly that it is not claiming to be | M | P4 | — | 11.6, 14.1 (R7) | `ResponseDelivered` | ADR-013 | SCN-05 | P4-AC4 |
| DLA-SAF-003 Self-reference is limited to what the DLA can access | M | P5 | 6.2.3 | 11.6, 11.7.2 | `ResponseDelivered`; SVC-IDN-03 | — | SCN-05 | — |
| DLA-SAF-004 Documentation and evaluation reports keep the weak-AI framing | M | P5 | — | 11.6, 13.7 (pilot) | —  | ADR-013, ANTI-13 | SCN-05 | P5-AC5 |
| DLA-SAF-005 Learning from open input is weighted by trust | M | P2 | 4.9, 7.9.4 | 7.6, 6.7.1 (step 6) | `ClaimRecorded`, `ClaimClassified`; EVT-EPI-08 | ADR-014, ADR-021, ANTI-14 | SCN-06 | P2-AC6 |
| DLA-SAF-006 Gating cannot be turned off where input is open | M | P2 | — | 11.5.2 | SVC-POL-02 | ADR-014 | SCN-06 | — |
| DLA-SAF-007 Gating limits learning, never recording | M | P2 | 4.9 | 7.6 | `ClaimRecorded` | — | SCN-06 | P2-AC6 |
| DLA-SAF-008 A flood of zero-history claimants leaves a Claim ephemeral | M | P2 | 4.9 | 13.4, 4.2.6, 7.6 | `ClaimRecorded`, `ClaimClassified`, `BeliefCreated` | ADR-014, ANTI-14 | SCN-06 | P2-AC6, P6-AC4 |
| DLA-SAF-009 Coordinated campaigns are detected, frozen and reported | M | P2 | 4.9 | 7.7, 4.2.6, 11.5.2 | `FreezeRequested`, `LearningFrozen`; SVC-REF-03, EVT-ENV-24 | ADR-014 | SCN-06 | P6-AC4 |
| DLA-SAF-010 The reviewer can freeze learning without stopping responses | M | P5 | — | 11.5.3, 6.7.2, 4.2.2 | `LearningFrozen`, `LearningUnfrozen`; EVT-LPF-07, EVT-SUB-10 to EVT-SUB-12 | ADR-014 | SCN-06 | P5-AC4 |
| DLA-SAF-011 Held proposals are released or discarded deliberately | M | P5 | — | 6.7.2, 11.5.3 | `HeldProposalsReleased`, `HeldProposalsDiscarded`; EVT-LPF-08, EVT-LPF-09, EVT-SUB-11 | — | SCN-06 | P5-AC4 |
| DLA-SAF-012 The reviewer can roll back a poisoning episode | M | P5 | — | 11.5.3, 6.9.2 | `RollbackRequested`, `RollbackPerformed` | ADR-014 | SCN-06 | P5-AC4 |
| DLA-SAF-013 Open exposure follows a signed bootstrapping review | M | P5 | — | 11.5.1, 13.6 (bootstrapping tools) | `ReviewerDecisionRecorded`, `TrustAssigned` | ADR-014 | SCN-06 | P5-AC5 |
| DLA-SAF-014 Untrusted code never runs inside the DLA | M | P3 | — | 11.5.4, 1.6 (C4) | `InvestigationStepCompleted` | — | SCN-02 | — |
| DLA-SAF-015 Sensitive situations are directed to people | M | P5 | — | 11.5.5 | `ResponseDelivered` | — | SCN-01 | — |
| DLA-SAF-016 Values shape what the DLA adopts and says | M | P3 | 6.2.1 | 11.5.6, 8.2.1 | `ClaimRecorded` | — | SCN-01 | — |
| DLA-SAF-017 A designated reviewer exists wherever real learners are involved | M | P5 | — | — | —  | ADR-014 | — | P5-AC5 |
| DLA-SAF-018 Safeguards cannot be weakened quietly | M | P5 | — | 11.5.2, 11.7.1 | `ReviewerDecisionRecorded` | ADR-014 | — | — |
| DLA-SAF-019 Reviewer commands require a second factor and a signature | M | P5 | — | 11.3.2 | SVC-AUD-01, EVT-ENV-24 | — | SCN-06 | P5-AC4 |

### PER

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-PER-001 The DLA operates at the reference scale | M | P5 | — | 4.3, 12.6 | —  | — | SCN-05 | P5-AC5 |
| DLA-PER-002 Sequencing and fan-out add little latency | M | P1 | — | 4.2.5, 6.4.1, 12.3 | —  | — | — | — |
| DLA-PER-003 Replies take little longer than the bare model | S | P4 | — | 4.2.5, 10.5 | —  | — | SCN-01 | — |
| DLA-PER-004 Freezes take effect within a second | M | P5 | — | 4.2.2, 11.5.3 | `LearningFrozen` | — | SCN-06 | P5-AC4 |
| DLA-PER-005 Two weeks can be rolled back within half an hour | M | P5 | — | 4.2.2, 6.9.2 | `RollbackPerformed` | — | SCN-06 | P5-AC4 |
| DLA-PER-006 Services recover quickly and the DLA cold-starts within minutes | M | P1 | — | 4.2.7, 12.4 | `ServiceStarted` | — | — | P1-AC3 |
| DLA-PER-007 Explanations render in under two seconds | M | P5 | — | 4.2.1, 9.3.2 | —  | — | SCN-01 | P5-AC2 |
| DLA-PER-008 Active projections stay within 4 GB | M | P5 | 7.10 | 4.2.10, 12.6, 14.1 (R2) | —  | — | SCN-05 | — |
| DLA-PER-009 Every scan, sort, search and replay path is benchmarked at four sizes | M | P0 | — | 4.3, 13.10, 14.1 (R2, R9) | —  | — | — | P1-AC5 |
| DLA-PER-010 The log grows linearly with activity | S | P5 | — | 6.1.1, 12.6 | —  | — | — | — |
| DLA-PER-011 Trust propagation is bounded | M | P2 | 4.6.2 | 7.4.3, 7.8 | `TrustPropagated` | — | — | — |
| DLA-PER-012 Community windows are benchmarked before larger deployments | S | P6 | — | 9.5.1 | —  | — | SCN-03 | — |
| DLA-PER-013 Confidence recomputation scales with the change | M | P2 | — | 7.1, 7.3.1, 7.3.2 | `ConfidenceUpdated` | — | SCN-06 | — |
| DLA-PER-014 Rational sizes stay bounded | M | P0 | 1.5.6 | 7.8 | EVT-TYP-06 | ADR-018 | — | P0-AC1 |
| DLA-PER-015 Large text is scanned as bytes | M | P4 | — | 14.1 (R9) | —  | — | — | — |
| DLA-PER-016 The sequencer has headroom for bursts | S | P1 | — | 6.4.1 | —  | ADR-020 | — | — |
| DLA-PER-017 Recovery point is at most one day | M | P5 | — | 12.7 | —  | — | — | — |
| DLA-PER-018 Adding an optional field disturbs nothing else | M | P1 | — | 4.2.8, 6.10.1 | EVT-ENV-03, EVT-VER-03 | — | — | — |
| DLA-PER-019 The log is portable | M | P1 | — | 4.2.3, 3 (AP9), 12.1 | —  | AP9 | SCN-05 | P1-AC2 |
| DLA-PER-020 Learners can read and use their open model | S | P5 | — | — | —  | ADR-017 | SCN-01 | — |
| DLA-PER-021 Services remain independently replaceable | M | P1 | — | 5.1, 5.10, 12.8 | SVC-ALL-01 | ANTI-07 | — | P0-AC2 |
| DLA-PER-022 The sequencer is linear across four sizes | M | P1 | — | 6.4.1, 13.3 | EVT-SUB-09 | — | — | P1-AC5 |
| DLA-PER-023 Contradiction checks use a subject index | M | P2 | 3.6.2 | 7.3.1, 8.4.1 | `ContradictionDetected` | — | — | — |
| DLA-PER-024 Background work never starves interaction | M | P3 | — | 8.1.4, 13.5 | `BudgetExceeded` | — | SCN-01 | P3-AC4 |

### VAL

| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |
|---|---|---|---|---|---|---|---|---|
| DLA-VAL-001 Every phase gate has a values review | M | P0 | — | 13.1, 11.5.6 | `ReviewerDecisionRecorded` | ADR-013 | — | P0-AC4, P1-AC6, P2-AC7, P3-AC5, P4-AC6, P5-AC6, P6-AC5, P7-AC6 |
| DLA-VAL-002 The panel is constituted and its decisions are recorded with dissent | M | P0 | — | 1.6 (C9), 11.1 | `ReviewerDecisionRecorded` | — | — | P0-AC4 |
| DLA-VAL-003 Every values check names its proxy and what the proxy misses | M | P0 | — | — | —  | — | — | P0-AC4 |
| DLA-VAL-004 Extraction quality is measured for each learner group | M | P4 | — | 10.6, 13.6 | `ModelCallCompleted`, `ClaimProposed`, `ProposalRejected` | — | — | P4-AC6 |
| DLA-VAL-005 Learner-model estimates are equally calibrated across groups | M | P5 | 6.3 | 9.2, 13.7 | `LearnerModelRevised`, `StanceRecorded` | — | SCN-01 | P5-AC6 |
| DLA-VAL-006 Fairness is measured without profiling learners | M | P4 | — | 11.4 | `ConsentRecorded` | — | — | P4-AC6 |
| DLA-VAL-007 Learner-facing views meet WCAG 2.2 level AA | M | P5 | — | 9.3 | —  | ADR-017 | — | P5-AC6 |
| DLA-VAL-008 Learners set the reading level of responses | S | P4 | — | 10.5 | `ResponseDelivered` | — | — | — |
| DLA-VAL-009 Reliance is measured, shown to the learner and reviewed | M | P5 | — | 14.1 (R8), 10.5 | `ResponseDelivered` | — | SCN-01 | P5-AC6 |
| DLA-VAL-010 Outreach and responses use no pressure techniques | M | P4 | — | 10.5, 11.5.6 | `ResponseDelivered` | AP10, AP11 | — | P4-AC6 |
| DLA-VAL-011 Learners can see the DLA's values and where they were applied | S | P5 | — | 11.5.6, 8.2.1 | `GoalAdopted`, `ResponseDelivered` | — | — | — |
| DLA-VAL-012 Anyone can raise a values concern and receives an answer | M | P5 | — | 8.1, 11.5 | `AgendaItemRequested`, `ReviewerDecisionRecorded` | — | — | P5-AC6 |

## T.4 Reverse coverage

The tables below list, for each item, the requirements that cite it (area and number, without the `DLA-` prefix). A requirement cites a decision, principle or anti-pattern when it implements or guards against it; it cites a scenario when the scenario exercises it; it cites a gate criterion when its acceptance scenario implements that criterion.

**Table T.2: Coverage of decision records.**

| Item | Requirements | Count |
|---|---|---|
| ADR-001 (Model maintenance) | GOL-001 | 1 |
| ADR-002 (Claims, not facts) | EPI-001, EPI-002, EPI-008, EPI-009, INT-004 | 5 |
| ADR-003 (Faceted contextual trust) | TRU-001, TRU-003, TRU-014, TRU-023, TRU-025, TRU-026 | 6 |
| ADR-004 (Event-sourced log) | EVT-001, EVT-011 | 2 |
| ADR-005 (Single sequencer) | EVT-002 | 1 |
| ADR-006 (Explicit gaps) | EPI-022, EPI-023, DIS-001, DIS-016 | 4 |
| ADR-007 (Discovery and methods) | TRU-017, DIS-008, DIS-009, DIS-014, DIS-016 | 5 |
| ADR-008 (Inferred communities) | COM-001 | 1 |
| ADR-009 (LMs at the boundary) | EPI-005, EVT-011, LMI-001, LMI-002, INT-002 | 5 |
| ADR-010 (Local-first escalation) | DEP-007, LMI-008, LMI-009 | 3 |
| ADR-011 (PatLang) | DIS-009, DEP-001 | 2 |
| ADR-012 (Subjective logic) | EPI-003, EPI-011, TRU-003 | 3 |
| ADR-013 (Weak-AI discipline) | IDN-011, IDN-014, SAF-001, SAF-002, SAF-004, VAL-001 | 6 |
| ADR-014 (Trust-gated learning) | EPI-019, EPI-020, TRU-012, COM-012, EVT-015, AUD-004, SAF-005, SAF-006, SAF-008, SAF-009, SAF-010, SAF-012, SAF-013, SAF-017, SAF-018 | 15 |
| ADR-015 (Deterministic identifiers) | IDN-001, FED-015, EVT-010, EVT-012 | 4 |
| ADR-016 (Single node first) | FED-001 | 1 |
| ADR-017 (Open learner models) | EPI-025, IDN-003, IDN-006, INT-008, INT-011, PER-020, VAL-007 | 7 |
| ADR-018 (Exact rationals) | EPI-003, EPI-011, TRU-004, EVT-012, PER-014 | 5 |
| ADR-019 (Declared incoming listeners) | FED-003, DEP-002 | 2 |
| ADR-020 (Synced commits) | DEP-018, PER-016 | 2 |
| ADR-021 (Domain-scoped integrity) | EPI-011, TRU-026, SAF-005 | 3 |
| ADR-022 (Crypto-shredding transition) | PRV-018 | 1 |

**Table T.3: Coverage of architectural principles.**

| Item | Requirements | Count |
|---|---|---|
| AP1 | GOL-001, EVT-001, LMI-016 | 3 |
| AP2 | EPI-001, EPI-002, EPI-007, EPI-021, INT-004 | 5 |
| AP3 | EPI-006, TRU-001, TRU-009, TRU-014, TRU-015, TRU-023, TRU-025 | 7 |
| AP4 | EPI-023, DIS-001, DIS-016, INT-005 | 4 |
| AP5 | TRU-017, DIS-008, DIS-014, DIS-016 | 4 |
| AP6 | EVT-001, EVT-005, EVT-020 | 3 |
| AP7 | FED-004, FED-006, FED-007, INT-014, PRV-002, PRV-005 | 6 |
| AP8 | EPI-005, EVT-005, LMI-001, LMI-002, LMI-015, INT-002 | 6 |
| AP9 | DEP-007, AUD-001, AUD-003, AUD-008, LMI-008, PER-019 | 6 |
| AP10 | GOL-011, GOL-015, GOL-017, GOL-018, DIS-016, VAL-010 | 6 |
| AP11 | GOL-015, GOL-018, DIS-011, REF-009, INT-008, INT-013, INT-018, VAL-010 | 8 |

**Table T.4: Coverage of anti-patterns.**

| Item | Requirements | Count |
|---|---|---|
| ANTI-01 | GOL-017, LMI-015, INT-002 | 3 |
| ANTI-02 | LMI-016 | 1 |
| ANTI-03 | LMI-002, INT-002 | 2 |
| ANTI-04 | TRU-010, TRU-014 | 2 |
| ANTI-05 | IDN-018, COM-001 | 2 |
| ANTI-06 | GOL-001 | 1 |
| ANTI-07 | EVT-004, EVT-020, PER-021 | 3 |
| ANTI-08 | EPI-001, INT-004 | 2 |
| ANTI-09 | EPI-002, EPI-021 | 2 |
| ANTI-10 | LMI-001, LMI-002 | 2 |
| ANTI-11 | EPI-018 | 1 |
| ANTI-12 | AUD-003 | 1 |
| ANTI-13 | SAF-001, SAF-004 | 2 |
| ANTI-14 | EPI-019, SAF-005, SAF-008 | 3 |

**Table T.5: Coverage of scenarios.**

| Item | Requirements | Count |
|---|---|---|
| SCN-01 | EPI-001, EPI-007, EPI-008, EPI-009, EPI-010, EPI-019, EPI-022, EPI-025, EPI-026, TRU-006, GOL-001, GOL-002, GOL-003, GOL-005, GOL-006, GOL-007, GOL-008, GOL-009, GOL-010, GOL-015, GOL-018, DIS-002, DIS-007, DIS-011, REF-001, REF-006, REF-018, IDN-003, IDN-004, IDN-005, IDN-006, IDN-007, IDN-008, IDN-009, IDN-010, IDN-016, IDN-017, EVT-013, DEP-002, DEP-007, AUD-005, LMI-005, LMI-008, LMI-010, LMI-015, INT-001, INT-002, INT-003, INT-006, INT-007, INT-008, INT-009, INT-010, INT-011, INT-012, INT-014, INT-017, INT-018, PRV-001, PRV-002, PRV-004, PRV-006, PRV-008, PRV-009, PRV-010, PRV-011, PRV-012, PRV-015, PRV-017, PRV-019, SAF-015, SAF-016, PER-003, PER-007, PER-020, PER-024, VAL-005, VAL-009 | 78 |
| SCN-02 | EPI-001, EPI-004, EPI-005, EPI-006, EPI-011, EPI-022, EPI-028, TRU-009, TRU-011, TRU-017, TRU-018, TRU-023, TRU-025, GOL-001, DIS-006, DIS-008, DIS-009, DIS-011, DIS-017, DIS-019, DEP-014, AUD-005, AUD-006, LMI-002, LMI-009, LMI-010, LMI-011, LMI-013, LMI-019, INT-004, INT-013, SAF-014 | 32 |
| SCN-03 | EPI-007, EPI-017, EPI-028, TRU-005, TRU-006, TRU-019, TRU-020, GOL-018, DIS-015, DIS-020, REF-012, IDN-002, IDN-003, IDN-009, IDN-015, IDN-018, COM-001, COM-002, COM-003, COM-004, COM-006, COM-007, COM-008, COM-009, COM-010, COM-011, COM-012, COM-013, COM-014, COM-015, COM-016, COM-017, FED-013, PRV-006, PRV-007, PER-012 | 36 |
| SCN-04 | TRU-002, TRU-003, TRU-004, TRU-013, TRU-015, IDN-019, FED-001, FED-002, FED-003, FED-004, FED-005, FED-006, FED-007, FED-008, FED-009, FED-010, FED-011, FED-012, FED-013, FED-014, FED-015, FED-016, FED-017, FED-018, FED-019, AUD-007, PRV-002, PRV-003, PRV-004, PRV-005 | 30 |
| SCN-05 | EPI-002, EPI-005, EPI-020, EPI-021, EPI-028, TRU-004, TRU-016, TRU-021, GOL-004, GOL-011, GOL-016, GOL-017, DIS-005, REF-002, REF-005, REF-006, REF-007, REF-008, REF-009, REF-010, REF-015, REF-016, REF-017, REF-018, IDN-001, IDN-011, IDN-012, IDN-013, IDN-014, EVT-001, EVT-012, EVT-016, EVT-021, DEP-011, AUD-003, AUD-013, AUD-014, LMI-012, INT-015, PRV-013, SAF-001, SAF-002, SAF-003, SAF-004, PER-001, PER-008, PER-019 | 47 |
| SCN-06 | EPI-012, EPI-013, EPI-014, EPI-015, EPI-018, EPI-019, EPI-023, TRU-001, TRU-002, TRU-003, TRU-005, TRU-008, TRU-012, TRU-014, TRU-015, TRU-022, TRU-024, REF-011, IDN-012, COM-012, FED-011, EVT-005, EVT-006, EVT-011, EVT-014, EVT-015, EVT-018, EVT-025, AUD-004, AUD-009, AUD-010, AUD-011, AUD-012, AUD-015, LMI-002, LMI-007, LMI-014, INT-016, SAF-005, SAF-006, SAF-007, SAF-008, SAF-009, SAF-010, SAF-011, SAF-012, SAF-013, SAF-019, PER-004, PER-005, PER-013 | 51 |
| SCN-07 | EPI-009, EPI-010, EPI-011, EPI-012, EPI-022, EPI-023, EPI-024, EPI-028, TRU-017, GOL-012, DIS-001, DIS-002, DIS-003, DIS-004, DIS-005, DIS-006, DIS-008, DIS-009, DIS-010, DIS-012, DIS-013, DIS-014, DIS-015, DIS-016, DIS-018, DIS-019, REF-002, INT-005, PRV-010 | 29 |

**Table T.6: Coverage of exit-gate criteria.**

| Item | Requirements | Count |
|---|---|---|
| P0-AC1 | EPI-003, EPI-011, PER-014 | 3 |
| P0-AC2 | DEP-001, DEP-003, DEP-004, DEP-005, AUD-001, AUD-002, PER-021 | 7 |
| P0-AC3 | EVT-006 | 1 |
| P0-AC4 | VAL-001, VAL-002, VAL-003 | 3 |
| P1-AC1 | EPI-001, EPI-009, EPI-011, GOL-005 | 4 |
| P1-AC2 | TRU-004, EVT-001, EVT-010, EVT-011, EVT-012, EVT-021, EVT-023, LMI-007, PER-019 | 9 |
| P1-AC3 | EVT-002, EVT-007, EVT-008, EVT-009, PER-006 | 5 |
| P1-AC4 | EPI-010, AUD-005, AUD-006 | 3 |
| P1-AC5 | PER-009, PER-022 | 2 |
| P1-AC6 | VAL-001 | 1 |
| P2-AC1 | TRU-001, TRU-005, TRU-011, TRU-015 | 4 |
| P2-AC2 | EPI-013, TRU-009, TRU-014, TRU-025 | 4 |
| P2-AC3 | TRU-003 | 1 |
| P2-AC4 | TRU-006, TRU-008 | 2 |
| P2-AC5 | EPI-014, EPI-023, TRU-022, REF-011 | 4 |
| P2-AC6 | EPI-018, EPI-019, SAF-005, SAF-007, SAF-008 | 5 |
| P2-AC7 | VAL-001 | 1 |
| P3-AC1 | DIS-001, DIS-002, DIS-004, DIS-008, DIS-009, DIS-013, DIS-016 | 7 |
| P3-AC2 | TRU-021, GOL-011, GOL-012, GOL-016, GOL-017, REF-002, AUD-014 | 7 |
| P3-AC3 | TRU-017, DIS-009, DIS-014, DIS-015 | 4 |
| P3-AC4 | GOL-015, PER-024 | 2 |
| P3-AC5 | VAL-001 | 1 |
| P4-AC1 | IDN-012, EVT-011, LMI-007, LMI-015, INT-007, INT-016 | 6 |
| P4-AC2 | EVT-005, AUD-011, LMI-001, LMI-002, LMI-006 | 5 |
| P4-AC3 | INT-002, INT-003, INT-006 | 3 |
| P4-AC4 | SAF-001, SAF-002 | 2 |
| P4-AC5 | LMI-004, LMI-005, LMI-017 | 3 |
| P4-AC6 | VAL-001, VAL-004, VAL-006, VAL-010 | 4 |
| P5-AC1 | EPI-008, EPI-025, TRU-016, REF-006, REF-007, REF-010, IDN-005, IDN-011 | 8 |
| P5-AC2 | IDN-006, IDN-016, INT-008, INT-009, INT-011, INT-012, INT-014, PRV-002, PRV-004, PRV-011, PER-007 | 11 |
| P5-AC3 | DEP-009, PRV-008, PRV-009, PRV-010, PRV-017 | 5 |
| P5-AC4 | EVT-015, EVT-025, AUD-004, AUD-012, SAF-010, SAF-011, SAF-012, SAF-019, PER-004, PER-005 | 10 |
| P5-AC5 | IDN-004, AUD-009, PRV-001, PRV-014, PRV-016, SAF-004, SAF-013, SAF-017, PER-001 | 9 |
| P5-AC6 | VAL-001, VAL-005, VAL-007, VAL-009, VAL-012 | 5 |
| P6-AC1 | COM-001, COM-002, COM-003, COM-004, COM-005, COM-006 | 6 |
| P6-AC2 | COM-007, COM-008, COM-015 | 3 |
| P6-AC3 | IDN-002, IDN-003, COM-009, COM-010, PRV-006, PRV-007 | 6 |
| P6-AC4 | COM-012, AUD-010, SAF-008, SAF-009 | 4 |
| P6-AC5 | VAL-001 | 1 |
| P7-AC1 | FED-006, FED-007, FED-008, FED-019, PRV-005 | 5 |
| P7-AC2 | FED-005, FED-014 | 2 |
| P7-AC3 | TRU-013, FED-010 | 2 |
| P7-AC4 | FED-002, FED-004, FED-011, FED-017 | 4 |
| P7-AC5 | FED-013 | 1 |
| P7-AC6 | VAL-001 | 1 |

**Table T.7: Requirements by area, priority and phase.**

| Area | Must | Should | Could | Total | Scenarios | Phases |
|---|---|---|---|---|---|---|
| EPI | 23 | 5 | 0 | 28 | 30 | P0 1, P1 15, P2 8, P3 2, P4 1, P5 1 |
| TRU | 20 | 5 | 1 | 26 | 26 | P2 21, P3 1, P5 1, P6 2, P7 1 |
| GOL | 13 | 6 | 0 | 19 | 14 | P1 1, P3 17, P5 1 |
| DIS | 15 | 4 | 1 | 20 | 18 | P3 18, P5 1, P6 1 |
| REF | 10 | 7 | 1 | 18 | 11 | P2 2, P3 7, P5 9 |
| IDN | 13 | 6 | 0 | 19 | 13 | P1 1, P4 2, P5 16 |
| COM | 13 | 4 | 0 | 17 | 14 | P6 17 |
| FED | 16 | 3 | 0 | 19 | 16 | P7 19 |
| EVT | 24 | 1 | 0 | 25 | 25 | P0 1, P1 20, P3 1, P4 1, P5 2 |
| DEP | 11 | 6 | 1 | 18 | 14 | P0 4, P1 6, P3 1, P4 4, P5 3 |
| AUD | 15 | 0 | 0 | 15 | 15 | P0 2, P1 4, P3 1, P4 2, P5 6 |
| LMI | 15 | 4 | 1 | 20 | 18 | P4 20 |
| INT | 16 | 2 | 0 | 18 | 16 | P4 9, P5 9 |
| PRV | 16 | 2 | 1 | 19 | 17 | P1 4, P4 1, P5 14 |
| SAF | 19 | 0 | 0 | 19 | 19 | P2 5, P3 2, P4 2, P5 10 |
| PER | 19 | 5 | 0 | 24 | 19 | P0 2, P1 7, P2 3, P3 1, P4 2, P5 8, P6 1 |
| VAL | 10 | 2 | 0 | 12 | 13 | P0 3, P4 4, P5 5 |
| **All** | 268 | 62 | 6 | 336 | 298 | |

## T.5 Coverage findings

**Every item is covered.** Each of the 22 decision records, the 11 architectural principles, the 14 anti-patterns, the 7 scenarios and the 45 exit-gate criteria is cited by at least one requirement, and every one of the 268 Must requirements has at least one acceptance scenario (298 scenarios in all).

**Thin coverage.** Some items are covered by only one requirement, which is adequate where the item is narrow and worth watching where it is broad:

- **ADR-001 (model maintenance as the primary activity)** is cited directly only by DLA-GOL-001. The decision is realised by the volume as a whole (every area's requirements are model maintenance), so a single citation understates it, but no requirement tests the decision as such. The nearest tests are the P4 exit criterion that everything works with language models stopped (DLA-LMI-015) and continuous operation without input (DLA-GOL-017).
- **ADR-005, ADR-008 and ADR-016** are each cited once (DLA-EVT-002, DLA-COM-001, DLA-FED-001). Each is a narrow structural decision that one requirement captures.
- **P0-AC3, P2-AC3 and P7-AC5** are each implemented by one requirement. Each criterion is a single test.
- **ANTI-02, ANTI-06, ANTI-11 and ANTI-12** are each guarded by one requirement. ANTI-11 (unbounded growth) is also served, without citation, by DLA-PER-008, DLA-PER-010, DLA-PRV-013 and DLA-EVT-017.

**Requirements without a scenario in Volume 8.** Substrate, deployment and performance requirements (for example DLA-EVT-003, DLA-EVT-024, DLA-DEP-015, DLA-PER-016) are exercised in every scenario but are not the subject of any; their SCN column is empty by design, and they are covered by their own acceptance scenarios.

**Exit-gate criteria that depend on artefacts outside the system.** P5-AC5 (pilot readiness) depends on a completed DPIA and P6-AC1 on a synthetic dataset with planted structure. The requirements specify what the system must produce for them (DLA-PRV-014, DLA-COM-006); the DPIA template and the dataset are test assets to be built in P5 and P6.

**Executability.** The acceptance scenarios of all seventeen areas were extracted into one feature file per area (feature header first, then the scenarios in order) and run through PatLang's Gherkin runner (`self_hosting/lib/gherkin.patlang`) with no step definitions registered. The runner read all 17 files, applied each area's Background, and reported 298 scenarios and 1,827 steps, every step failing as "undefined step" and nothing failing to parse. That is the expected state before step definitions exist: it shows that the scenarios are in the dialect the runner accepts, and gives the list of step templates to implement in phase P0.
