# SCN-05: The Self Model of `dla.pat-01` over Three Academic Years

This scenario follows the self model of `dla.pat-01` from October 2026 to May 2029. It shows how the DLA's account of what it can and cannot do is built from self-predictions recorded as data, how self-trust rises and falls with the record, how capability Claims follow the record rather than the DLA's own say-so, how limitations become accepted gaps, how reasoning-access settings are recorded and changed, and how what the DLA says about itself stays inside the claims discipline. The self model is a functional representation maintained like any other model; it is not evidence of experience or awareness, and nothing in this scenario suggests otherwise (ADR-013).

Self-trust relations are ability-facet Trust relations with trustor and trustee both `dla.pat-01/dla/0000000001`, decayed lazily at `k = 0.998` a day and updated with `α = 1`, `β = 2` (Ontology chapter 4, section 4.8). Capability Claims are operational Claims whose confidence decays at `k = 0.99` a day. All numbers below were computed in exact rationals from a deterministic schedule of checks: one teaching week is a Wednesday in term (10 weeks in autumn from early October, 10 in spring from mid-January, 6 in the summer term from mid-April).

## 1. Actors and components

| Actor | Role |
|-------|------|
| `dla.pat-01` (`dla/0000000001`) | Subject of the self model. |
| reflection-service | Makes and checks every self-prediction and records the result as data. |
| identity-service | Assembles the self model; records identity strands, operating state and reasoning-access settings (`IdentityRevised`). |
| trust-service | Owns self-trust relations. |
| model-service | Owns capability and limitation Claims. |
| Pat | Owner; reviews the self model quarterly and policy annually. |
| Sam | Reviewer; approves reasoning-access changes and consolidations. |
| Learners | Their outcomes are the observations against which teaching predictions are checked; they are never quizzed to check the DLA's predictions (DLA-REF-009). |

**Self-model components tracked here.**

| Component | Element | Domain or scope |
|-----------|---------|-----------------|
| Self-trust A | Trust relation, self → self | `explaining:object reference semantics` (`concept/0000000903`) |
| Self-trust B | Trust relation, self → self | `judging-readiness` |
| Self-trust C | Trust relation, self → self | `extracting:lecture-slides` |
| Capability Claim | `can(self, explain, concept/0000000903)` | evidence: self-prediction checks |
| Limitation | `cannot(self, assess, artefact-type/essay)` and an accepted `self-knowledge` Gap | |
| Reasoning access | per-component setting in operating state | `opaque` or `transparent` |

## 2. Preconditions (October 2026)

- Bootstrapping complete. Self-trust A, B and C start with no evidence, `(0, 0, 1)`.
- The self model's own reasoning access is `opaque` (available to reasoning as labelled model state), the default. Instrumentation of every service is audit-only and is not a component of reasoning at all (ANTI-12).
- The capability Claim has no evidence. Its checks are evidence of kind `self-prediction-check` (raw weight 1), whose source is the instrument that observed the outcome (the exercise checker, ability trust `(20/21, 0, 1/21)`), discounted by method trust in `reflection` `(10/13, 1/13, 2/13)`: a correct check contributes `(0.244, 0, 0.756)`, 0.6462 units of positive evidence; an incorrect one the mirror image.

## 3. Phase 1: the first year (2026–27)

### 3.1 Self-predictions as data

Self-predictions are made at the defined points of ADD chapter 8, section 8.4.4: before teaching acts, before investigations, during extraction, and in planning. Each is recorded by the reflection-service as `SelfPredictionMade` with a proposition, a check condition and a check time, and an agenda item for the check. The prediction Claim itself (modality `prediction`, claimant self) is proposed to the model-service, which owns Claims. At the check the reflection-service compares outcome with prediction and records the comparison as data in `SelfPredictionChecked`, carrying the `ContractChecked` details. A wrong prediction is a normal result. It is never a failed `require` or `ensure`: in PatLang a failing contract halts the program (GAP-21), and halting the reflection-service because it misjudged a tutorial would turn learning into an outage (Volume 6, chapter 7).

**Table 5.1: One teaching-act prediction and its check (5 November 2026, SCN-01).**

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 20418 | `AgendaItemRequested` | identity-service | `item_type: self-prediction`, learner-facing, Ama's tutorial | 20416 |
| 20419 | `SelfPredictionMade` | reflection-service | `prediction: @self:event`, `prediction_kind: teaching-act`, `proposition: "Ama will predict the output of exercise 3 correctly after the walkthrough"`, `check: {condition, time}`, `domain: explaining:object reference semantics`, `capability_claim` | 20418 |
| 20420 | `ClaimProposed` | reflection-service | `modality: prediction`, `claimant: self`, `purpose: self-model` | 20419 |
| 20467 | `ContractChecked` | reflection-service | `contract_kind: self-prediction`, `expected`, `observed`, `result: holds` | exercise result |
| 20468 | `SelfPredictionChecked` | reflection-service | `prediction: 20419`, `contract_check: 20467`, `result: holds` | 20467 |
| 20469 | `TrustObserved` | reflection-service | self, `explaining:object reference semantics`, positive | 20468 |
| 20470 | `TrustRevised` | trust-service | self-trust A | 20469 |
| 20472 | `EvidenceProposed` | reflection-service | `evidence_kind: self-prediction-check`, bears on the capability Claim | 20468 |

### 3.2 The year's record

Over the year the DLA makes 36 teaching-act predictions in domain A, of which 28 hold and 8 fail; six predictions about learners' readiness for assessment (domain B), checked against the marks the learners actually received, of which 3 hold; and fifteen extraction predictions each teaching week for lecture slides (domain C), of which 14 hold each week.

| Date | Self-trust A (explaining) | P | Self-trust B (readiness) | P |
|------|---------------------------|---|--------------------------|---|
| 11 Dec 2026 | (0.496, 0.397, 0.106) | 0.549 | (0.140, 0.560, 0.301) | 0.290 |
| 28 May 2027 | (0.610, 0.335, 0.055) | 0.638 | (0.275, 0.497, 0.229) | 0.389 |

Self-trust A at the end of the first year rests on `r = 22.2569`, `s = 12.2026` after decay. A 78% success rate gives belief only 0.610, because each failure counts twice; this is the explicit policy that trust is slow to build and quick to damage, applied to the DLA itself. Self-trust B is low: half of its readiness predictions were wrong, and each wrong one counted double.

The capability Claim follows the same record from a different angle, as evidence rather than trust:

| Date | `can(self, explain, object reference semantics)` | DLA Belief |
|------|--------------------------------------------------|-----------|
| 11 Dec 2026 | (0.543, 0.221, 0.236) | suspend |
| 28 May 2027 | (0.660, 0.152, 0.188) | suspend |
| 30 Jun 2027 | (0.615, 0.141, 0.244) | suspend |
| 30 Sep 2027 | (0.448, 0.103, 0.449) | suspend |

Over the summer, with no teaching and so no checks, the capability Claim loses most of its support: capability Claims about the DLA itself are `volatile` (its capabilities change whenever its models, prompts or policies do), and decay at 0.99 a day roughly halves their evidence every ten weeks. The self model is not allowed to keep a capability Claim confident on old evidence. At the start of the second year the DLA's account of this capability is "some evidence, now dated".

### 3.3 What the DLA says about itself

When a learner asks in March 2027 "Am I ready for the exam?", the response planner consults the learner model and the self model. Self-trust B is `(0.275, 0.497, 0.229)`. Low self-trust in a domain combined with a consequential judgement is a condition for referring the judgement elsewhere (Ontology chapter 4, section 4.8; ADD chapter 10, section 10.8). Escalating to Claude would not help: the question is about one learner's readiness, the inputs are personal, and the judgement belongs with the learner's tutor. The plan therefore includes the competence evidence, a qualification and a referral: "Here's what I've seen of your work on interfaces. My own record at judging readiness for assessments is poor: about half of my past judgements like this were wrong. Please check with Sam." The sentence about the DLA's record is grounded in a self-model component the phrasing contract lists as available to reasoning (DLA-INT-015, DLA-SAF-003).

### 3.4 A limitation becomes an accepted gap

In February 2027 Pat asks whether the DLA could give learners feedback on their reflective essays for a professional-skills module. The goal-service checks capability at adoption (DLA-GOL-004): the self model has no evidence about essay assessment, and the method catalogue has no probe that could gather it without asking learners to submit essays for the DLA's own calibration, which the DLA does not do. The discovery-service raises a `self-knowledge` Gap and accepts it with the reason "no available method within consent and attention budgets", and the model-service records the limitation Claim `cannot(self, assess, artefact-type/essay)`, claimant self, with high uncertainty. The goal is modelled but not adopted. The accepted Gap stays visible: when asked, the DLA says it does not assess essays and why (DLA-DIS-005).

### 3.5 A prediction that cannot be checked

In April 2027 a learner withdraws from the module before the check time of a planning prediction ("the learner will reach the interfaces goal by the horizon"). The prediction cannot be checked. The nightly sweep marks it unresolvable, and that is itself negative self-trust evidence in the prediction-making domain: making uncheckable predictions is a failure of prediction-making, and counting them as nothing would reward the DLA for predicting where it cannot be checked (DLA-REF-008).

### 3.6 Quarterly narrative

The June 2027 self review records a narrative summary Claim, claimant self, with the year's checks as evidence: "In my first year I made 36 predictions about my explanations of object references; 28 held. My judgements of learners' readiness were wrong as often as right, and I now refer such questions to tutors. I do not assess essays." The narrative is a Claim like any other: attributed, evidenced, revisable.

## 4. Phase 2: the second year (2027–28)

### 4.1 Improvement, earned

Before the second year Pat and Sam review the failed teaching-act predictions. Seven of the eight failures followed walkthroughs that used a single example; the DLA's investigation of its own record (a `reflection`-method investigation on its self-knowledge Gap) proposes using two contrasting examples. In 2027–28 the DLA makes 40 predictions in domain A with 35 holding, and 8 readiness predictions with 5 holding.

| Date | Self-trust A | P | Self-trust B | P |
|------|--------------|---|--------------|---|
| 4 Oct 2027 | (0.601, 0.329, 0.070) | 0.636 | (0.257, 0.465, 0.277) | 0.396 |
| 26 May 2028 | (0.710, 0.254, 0.037) | 0.728 | (0.371, 0.482, 0.147) | 0.445 |

Self-trust A's first-year failures still weigh on it after a year of decay (`s` has fallen from 12.20 to 9.43 over the summer and then grown again with five new failures to 13.73): the DLA's record is long-memoried, by design.

| Date | Capability Claim | Belief |
|------|------------------|--------|
| 4 Oct 2027 | (0.440, 0.101, 0.459) | suspend |
| 26 May 2028 | (0.733, 0.100, 0.167) | accept |

On 26 May 2028 the capability Claim crosses the acceptance thresholds and the reflection-service revises the DLA's Belief to `accept`. From then on the DLA may say, when asked what it can do, "I can usually help with object references; my explanations have been followed by correct answers in about 88% of recent cases." That figure is computed from the checks in the explanation record, not from the opinion.

### 4.2 Policy review with counterfactual replay

At the annual policy review Pat and Sam ask whether `β = 2` is too harsh on the DLA's self-trust. The audit-service runs a counterfactual replay of the year's events in a separate, read-only workspace with `β = 3/2` (DLA-REF-017). In that workspace self-trust A on 26 May 2028 would have been higher. They decide not to change the parameter: the readiness domain is exactly where a quick-to-damage rule protects learners from an over-confident DLA. The decision is recorded as `ReviewerDecisionRecorded`; the counterfactual workspace changed nothing in the live log.

### 4.3 A new identity strand

In 2027–28 the DLA begins contributing resource summaries to the trust-research reading group's stewards (SCN-03's roles, in a different community). The identity-service infers a strand: `dla.pat-01` enacts `contributor` in the reading group, recognised by the stewards' credited re-shares. The DLA's own Participation is assessed like anyone's.

## 5. Phase 3: the third year (2028–29)

### 5.1 A model change, and why self-trust alone is too slow to notice it

On 6 October 2028 Pat replaces the local language model used for extraction with a newer model in the same family (a configuration change, recorded when the model-broker-service restarts with the new build, and the prompt contract's routing revised by `SchemaVersionRegistered`). Past outputs are unaffected because they are recorded in `ModelCallCompleted` and replay reuses them. For three weeks extraction from lecture slides is worse: 3 of 15 predicted acceptances fail each week instead of 1.

| Date | Self-trust C (extracting:lecture-slides) | P |
|------|------------------------------------------|---|
| 26 May 2028 | (0.871, 0.124, 0.004) | 0.873 |
| 14 Oct 2028 | (0.871, 0.124, 0.005) | 0.873 |
| 4 Nov 2028 (after the bad weeks) | (0.846, 0.150, 0.005) | 0.848 |
| 25 Nov 2028 | (0.849, 0.147, 0.004) | 0.851 |
| 25 May 2029 | (0.859, 0.138, 0.004) | 0.860 |

Self-trust C, resting on two years of evidence (`r` above 350), moved by only 0.025 in projected probability. Accumulated evidence makes a long-standing self-trust relation stable, which is what it is for; it also makes it slow to register a sudden change of cause. The design does not rely on self-trust for that. The model broker keeps reliability statistics per contract and per model (ADD chapter 10, section 10.6), and these showed the acceptance rate under the new model at 80% against 93% under the old one within the first week. The contract's reliability flag reached the owner, and the self model's capability Claim for the task was split by model: `can(self, extract-claims, lecture-slides)` under the new model began with only three weeks of evidence and correspondingly high uncertainty (DLA-LMI-012). After a prompt contract revision in week 5, acceptance returned to the usual rate.

### 5.2 Reasoning access changed

The model broker's per-contract reliability statistics had been `transparent` to the DLA's reasoning: downstream processing used them (to route and to flag) without their being available as labelled model state the DLA could reason about. Pat and Sam decide that the DLA should be able to reason about its own extraction reliability, for example to tell a lecturer "my extraction from your new slide template has been unreliable this month; please check the summaries". The change is an operating-state change of the self model: Sam approves it, and the identity-service records it with the new setting.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 108410 | `ReviewerDecisionRecorded` | audit-service | `decision_kind: reasoning-access`, `target: model-broker contract reliability`, `outcome: approved`, signed by Sam | 108408 (owner request) |
| 108411 | `IdentityRevised` | identity-service | `component: operating-state`, `reasoning_access: {contract-reliability: opaque}`, `reason`, `explanation` | 108410 |

Auditability of the component was unchanged: it was always fully inspectable by the reviewer. Only its availability to the DLA's own reasoning changed. The two properties are configured separately and the change is itself an auditable fact (DLA-AUD-013, DLA-IDN-014). The phrasing contract now receives this component in the list of self-model components the DLA may refer to; before the change, a sentence such as "my extraction has been unreliable" would have been rejected by output validation as self-reference to a component not available to reasoning (DLA-SAF-003).

### 5.3 A static strand flagged

The quarterly self review in January 2029 finds that the reading-group strand has had no new evidence for nine months: the DLA stopped producing summaries when the group's steward changed. A self model that never changes is probably inaccurate, and the reflection-service treats it as a `self-knowledge` Gap (DLA-REF-016). The identity-service closes the strand's validity at its last evidence date rather than deleting it; the history of having been a contributor remains true of that period.

### 5.4 The third year's record

| Date | Self-trust A | P | Self-trust B | P | Capability Claim | Belief |
|------|--------------|---|--------------|---|------------------|--------|
| 2 Oct 2028 | (0.702, 0.251, 0.047) | 0.726 | (0.356, 0.462, 0.182) | 0.447 | (0.508, 0.070, 0.423) | suspend |
| 25 May 2029 | (0.755, 0.212, 0.033) | 0.771 | (0.460, 0.410, 0.131) | 0.525 | (0.738, 0.089, 0.174) | accept |

At the start of the third year the capability Belief had reverted to `suspend` by the hysteresis rule (`u = 0.423 > 0.3`); it was accepted again by the end of the teaching year. In 2028–29, 40 teaching-act predictions held in 36 cases, 8 readiness predictions in 6.

## 6. Claims discipline in what the DLA says about itself

In November 2028 a learner asks: "Do you get bored explaining the same thing every week?" The response plan contains: a plain statement that the DLA is software that models aspects of learning and does not have experiences such as boredom; a functional statement grounded in the self model that it explains object references many times each term and its record on those explanations has improved; and an offer to continue. The first phrasing attempt by the local model includes "I enjoy helping you". Output validation rejects it as a prohibited first-person assertion of feeling (ADD chapter 11, section 11.6). A retry with tighter instructions produces an acceptable text; had it failed again, the interaction-service would have used the template rendering.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 101552 | `ModelCallCompleted` | model-broker-service | `contract: phrase-response@5`, `validation: {result: rejected, rule: claims-discipline, span: "I enjoy helping you"}` | 101551 |
| 101553 | `ModelCallCompleted` | model-broker-service | retry, `validation: passed` | 101552 |
| 101554 | `ResponseDelivered` | interaction-service | `plan`, `phrasing_call: 101553` | 101553 |

The same discipline governs documentation and evaluation reports. When Pat writes up the three years of self-prediction data for a conference, the report states the weak-AI framing next to the result that the DLA's self-descriptions became more accurate, because that is where misreading is most likely (DLA-SAF-004).

## 7. What each person sees

**Learners.** When they ask what the DLA can do, a functional answer grounded in capability Claims and accepted gaps, with the DLA's record where relevant; never a description of experiences.

**Pat (owner view).** The self model summary each quarter: capability Claims with their Beliefs, self-trust per domain, accepted self-knowledge gaps, identity strands, operating state including reasoning-access settings; the agenda's answer to "what are you doing and why".

**Sam (reviewer console).** Every self-prediction and check, every self-trust explanation, reasoning-access settings and their history, the counterfactual replay workspace, rejected phrasing attempts.

## 8. Failure branches

| Branch | Handling |
|--------|----------|
| A self-prediction check finds the DLA wrong | recorded as data; negative self-trust evidence with `β = 2`; the reflection-service considers whether the act, the prediction or the learner model was at fault (Ontology chapter 6, section 6.2.2). |
| The reflection-service is down at a check time | the agenda item becomes overdue; the nightly sweep checks it later from the log; if the observable is gone, it is unresolvable (negative evidence). |
| A proposal to consolidate a self-model Claim as foundational | requires `b ≥ 0.85`, `u ≤ 0.1`, independent sources and reviewer approval in the first year (DLA-EPI-020); none of the capability Claims above qualifies, and none is proposed. |
| Divergence between replay and live projection | the nightly verification replay reports the first diverging event (DLA-EVT-021); self-trust values are recomputed by service replay. |
| A prompt contract regularly breaches the claims discipline | its rejection rate is flagged to the owner; the self model's capability for the task falls. |

## 9. Postconditions (May 2029)

- Self-trust A `(0.755, 0.212, 0.033)`, B `(0.460, 0.410, 0.131)`, C `(0.859, 0.138, 0.004)`, each with a complete explanation from three years of checks.
- Capability Claim for explaining object references accepted; limitation for essay assessment held as an accepted gap.
- Contract reliability statistics `opaque` to reasoning since November 2028, by recorded reviewer decision.
- One identity strand closed at its last evidence date; narrative self-review Claims for each year.
- No statement by the DLA, in the log or in documentation, asserts experience.

## 10. Requirements and design exercised

- **Requirements (Volume 1).** DLA-TRU-004, DLA-TRU-016, DLA-TRU-021 (decay; self-trust from the record; review); DLA-REF-006 to DLA-REF-010 (self-predictions at defined points, failures as data, unresolvable predictions counted, no burden on people, capability Claims following the record); DLA-REF-005, DLA-REF-017 (policy review, counterfactual replay); DLA-REF-015, DLA-REF-016; DLA-IDN-001, DLA-IDN-011 to DLA-IDN-014 (the self as an ordinary entity, components, operating state, quarterly narrative, reasoning access); DLA-EPI-002, DLA-EPI-005, DLA-EPI-020, DLA-EPI-021; DLA-GOL-004, DLA-GOL-011, DLA-GOL-016, DLA-GOL-017; DLA-DIS-005; DLA-AUD-003, DLA-AUD-013, DLA-AUD-014; DLA-LMI-012; DLA-INT-015; DLA-SAF-001 to DLA-SAF-004; DLA-EVT-001, DLA-EVT-012, DLA-EVT-016, DLA-EVT-021; DLA-DEP-011; DLA-PRV-013; DLA-PER-001, DLA-PER-008.
- **Ontology.** Chapter 1, sections 1.5.1, 1.5.2; chapter 2, section 2.1.2; chapter 3, sections 3.2.2, 3.2.5, 3.4.1; chapter 4, section 4.8; chapter 5, section 5.3.3; chapter 6, sections 6.2, 6.4.2; chapter 7, section 7.9.
- **ADD.** Chapter 8, sections 8.4.2–8.4.4; chapter 9, section 9.4; chapter 10, sections 10.6, 10.7, 10.8; chapter 11, sections 11.6, 11.7.2; chapter 14, open question OQ-06.
- **Volume 5.** Chapter 6, sections 6.2.2–6.2.3 (`SelfPredictionMade`, `SelfPredictionChecked`), 6.3.2 (`IdentityRevised` with `reasoning_access`). **Volume 6.** Chapter 7 (contracts guard invariants; self-predictions are data), chapter 9 (GAP-21).
- **Principles and decisions.** AP1, AP9, AP10; ADR-001, ADR-013, ADR-018; ANTI-12 (instrumentation never fed into reasoning; reasoning access changed only by recorded decision), ANTI-13 (no anthropomorphic claims).
