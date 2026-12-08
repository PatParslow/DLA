# SCN-01: A Student Learning Object-Oriented Programming over an Academic Year

Ama is a first-year student on the module CS1OOP (Object-Oriented Programming in Java) in the 2026–27 academic year. This scenario follows `dla.pat-01` through Ama's year: consent and onboarding, the goals Ama brings and the goals the module implies, a misconception about object references that the DLA records as Ama's Stance rather than correcting by fiat, the probes and tutorials that produce evidence, a contest Ama makes in the open learner model, the work Ama does with peers, and the week in April when the exam date moves. Every opinion in the scenario is computed with the operators and parameters of Ontology chapter 1 in exact rational arithmetic, with evidence weights quantised to multiples of 1/1,000,000; decimals are shown to three places.

## 1. Actors

| Actor | Identifier | Role in the scenario |
|-------|------------|----------------------|
| Ama | `dla.pat-01/person/0000000214` | Learner; consenting principal; data subject. |
| Ben | `dla.pat-01/person/0000000219` | Learner; Ama's study partner from February. |
| Dara | `dla.pat-01/person/0000000224` | Learner; appears as a candidate peer explainer. |
| Sam | `dla.pat-01/person/0000000203` | Module lecturer and the deployment's designated human reviewer. |
| Pat | owner of `dla.pat-01` | Operates the DLA for the module; sees only what learners grant. |
| `dla.pat-01` | `dla.pat-01/dla/0000000001` | The DLA's self element. |

Services that act: interaction-service, perception-gateway, model-broker-service, policy-service, identity-service, model-service, trust-service, goal-service, discovery-service, reflection-service, agenda-service, audit-service, event-service.

## 2. Preconditions

- `dla.pat-01` has completed bootstrapping (ADD chapter 11, section 11.5.1), with Sam's sign-off recorded as a `ReviewerDecisionRecorded` event. Learning freezes: none in force.
- Ama's Person element was created from the module enrolment list during bootstrapping (`PersonRecorded`, seq 214), with `is_principal: true` and no `consent_ref`. Nothing else about Ama exists.
- Concepts exist for `java` (`concept/0000000410`), `recursion` (`concept/0000000880`), `object reference semantics` (`concept/0000000903`) and `interfaces` (`concept/0000000917`). The foundational Claim "In Java, object variables hold references to objects" is `claim/0000000951`, with the DLA's Belief `accept`.
- The Claim "Assigning one object variable to another copies the object" (`claim/0000014630`) was recorded on 12 October from another learner's tutorial statement; the DLA's Belief on it is `reject`.
- The module specification (a Resource ingested in bootstrapping) lists four learning outcomes. LO2 is "explain and predict the behaviour of object references, including aliasing"; LO3 is "design a small class hierarchy using interfaces appropriately".
- Trust relations held by the DLA, used throughout as the model-service's read-model values (they belong to relations exercised across all forty learners and stay within ±0.005 of these values during the period, which is below the recomputation threshold of ADD chapter 7, section 7.3.2):

| Trustee, domain, facet | Evidence `r`, `s` | Opinion |
|------------------------|-------------------|---------|
| Exercise checker (Resource), `object reference semantics`, ability | 40, 0 | `(20/21, 0, 1/21)` ≈ (0.952, 0, 0.048) |
| Weekly practice quiz (Resource), `object reference semantics`, ability | 20, 0 | `(10/11, 0, 1/11)` ≈ (0.909, 0, 0.091) |
| Method `measurement`, `object reference semantics` | 12, 0 | `(6/7, 0, 1/7)` ≈ (0.857, 0, 0.143) |
| Method `probe-learner`, `object reference semantics` | 6, 0 | `(3/4, 0, 1/4)` |
| Method `observation`, `object reference semantics` | 4, 0 | `(2/3, 0, 1/3)` |
| Self, `judging-understanding:object reference semantics`, ability | 8, 1 | `(8/11, 1/11, 2/11)` ≈ (0.727, 0.091, 0.182) |
| Self, `judging-understanding:interfaces`, ability | 6, 1 | `(2/3, 1/9, 2/9)` |
| Method `probe-learner`, `interfaces` | 5, 0 | `(5/7, 0, 2/7)` |

## 3. Phase 1: onboarding and consent (Monday 21 September 2026)

Ama opens the module's DLA chat for the first time. The interaction-service starts an onboarding Activity and presents the consent terms (version `learner-terms@3`, a versioned Claim in the policy store): what the DLA models, from which sources, for which purposes, who sees what by default, retention (enrolment plus one year), and how to withdraw. Ama accepts modelling from conversations with the DLA, probe exercises and the weekly practice quizzes, declines "use my posts in the module forum" for now, and declines external processing (Claude escalation) of anything personal. The terms explain that declining costs Ama nothing in the service the DLA provides.

The policy-service records the consent. The identity-service then sets Ama's `consent_ref` and creates the learner model assembly (`LearnerModelRevised`), and asks the agenda for a monthly identity review. Because the owner's onboarding policy assigns every newly consenting learner modest trust in their own reports about their interests, goals and preferences (without such an assignment a self-report would be discounted by the default opinion for unknown sources `(0, 0, 1)` and contribute nothing, Ontology chapter 3, section 3.5.1, step 3), the interaction-service proposes it and the trust-service records it.

**Table 1.1: Onboarding events.**

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 9601 | `ActivityStarted` | interaction-service | `activity: @self`, `activity_type: conversation`, `subject: [Ama, self]` | none |
| 9603 | `PrivacyRequestReceived` | interaction-service | `person: Ama`, `request_kind: consent`, `details: {terms: learner-terms@3, accept: [conversations, probes, practice-quizzes], decline: [forum, external_processing]}` | 9601 |
| 9604 | `ConsentRecorded` | policy-service | `consent: @self:event`, `outcome: given`, `purposes`, `sources_included`, `external_processing: false`, `lawful_basis: consent` | 9603 |
| 9605 | `LearnerModelRevised` | identity-service | `learner: Ama`, `reason: onboarding`, `components: [consent_ref]` | 9604 |
| 9606 | `AgendaItemRequested` | identity-service | `item_type: identity-review`, `target: Ama`, `due_at: 21 Oct` | 9605 |
| 9607 | `AgendaItemScheduled` | agenda-service | `item: @self:event`, `recurrence: monthly` | 9606 |
| 9608 | `TrustAssignmentProposed` | interaction-service | `trustor: self`, `trustee: Ama`, `domain: self-report`, `facet: ability`, `opinion: (3/5, 0, 2/5)`, `assigner: Pat (onboarding policy)` | 9604 |
| 9609 | `TrustAssigned` | trust-service | `derivation: assigned`, `evidence: {r: 3, s: 0, W: 2}` | 9608 |
| 9610 | `TrustAssignmentProposed`, then 9611 `TrustAssigned` | interaction-service, trust-service | integrity, `general`, `(1/2, 0, 1/2)` | 9604 |

The bootstrapping conversation then records Ama's own account as testimony, so the learner model starts from what Ama says rather than from inference (ADD chapter 9, section 9.1, step 5). Ama says: "I want to pass OOP with a good mark. I like making small games." Extraction runs through the model broker under `extract-claims@3` on the local model. The goal-service records Ama's goal as Ama's own, and adopts it after the values check (the goal is consistent with "support the learner's own development"). The model-service records the interest Claim; its evidence is Ama's testimony with the ×1.5 self-report modifier for interests (Ontology chapter 3, section 3.4.3), discounted by the assigned self-report trust `(3/5, 0, 2/5)`, which is itself discounted by Ama's assigned integrity `(1/2, 0, 1/2)` (Ontology chapter 4, section 4.4.3), and by the testimony method `(0.6, 0.1, 0.3)`, giving `(0.077, 0, 0.923)`: some evidence, much uncertainty, which is right for one sentence on the first day.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 9614 | `UtteranceReceived` | interaction-service | `speaker: Ama`, `text: "I want to pass OOP with a good mark. I like making small games."` | none |
| 9615 / 9616 | `ModelCallRequested` / `ModelCallCompleted` | perception-gateway / model-broker-service | `contract: extract-claims@3`, `route: local` | 9614 / 9615 |
| 9617 | `GoalProposed` | perception-gateway | `owner: Ama`, `statement: "Pass CS1OOP with a good mark"`, `horizon: 2027-05-24` | 9616 |
| 9618 | `ClaimProposed` | perception-gateway | `proposition: interested_in(Ama, game-development)`, `claimant: Ama`, `modality: assertion` | 9616 |
| 9620 | `GoalAdopted` | goal-service | `goal: @self` (G0), `adopted_by_dla: true`, `values_check: passed`, `effective_priority: 4/5` | 9617 |
| 9621 | `ClaimRecorded` | model-service | `classification: operational`, `confidence: (0.077, 0, 0.923)`, `explanation` | 9618 |
| 9624–9629 | `GoalProposed` ×3, `GoalAdopted` ×3 | identity-service, goal-service | sub-goals from LO2 (G1), LO3 (G2) and recursion (G3), `parent: G0` | 9620 |

G1's desired state is `understands(Ama, object reference semantics) with b ≥ 0.7, u ≤ 0.25`; G2's is the same condition on `interfaces`. On G2's adoption the discovery-service finds that polymorphism, a prerequisite of interfaces, has no competence evidence for Ama and raises a `learner-prerequisite` Gap; it is accepted for now (`GapAccepted`, reason "no evidence yet; reconsider after week 6") because no probe should be sent in a learner's first fortnight.

**What Ama sees.** The open learner model shows one goal with three sub-goals, an interest ("you said you like making small games"), the consent choices with a control to change them, and an empty competence section headed "no evidence yet". **What Pat sees.** That Ama has enrolled and consented; nothing more, because Ama has granted Pat nothing beyond enrolment status (DLA-INT-014).

## 4. Phase 2: first evidence (Friday 2 October)

Ama's first weekly practice quiz includes two questions on reference semantics: question 3 (correct) and question 7, which asks what `p2.move(1, 0)` does to `p1` after `p2 = p1` (wrong: Ama answers that `p1` is unchanged). The VLE quiz results arrive as an `ExternalSignalReceived` observation. The model-service records the competence Claim `understands(Ama, object reference semantics)` with the DLA as claimant (`claim/0000013118`) and two `measurement` Evidence items. Each item, raw weight 1, is discounted by the quiz's ability trust and the measurement method's trust: `(1/3, 0, 2/3)` becomes `(0.260, 0, 0.740)`, about 0.7018 units of evidence. One supports, one refutes, so the Claim's confidence is `(0.206, 0.206, 0.588)`, projected probability exactly 1/2: as much evidence each way, and a good deal of uncertainty. The open learner model renders it "mixed evidence".

## 5. Phase 3: the misconception as a Stance (Wednesday 14 October)

In a chat session, Ama writes: "I made `p2 = p1` so I could move `p2` without touching `p1`, but both moved. Is that a bug in the game library?" The extraction call returns a question, and a stance: Ama appears to accept that assignment copies the object. The proposition already exists as `claim/0000014630`, so no new Claim is proposed; the perception-gateway proposes only Ama's Stance on it. The identity-service records it as inferred, with the opinion the inference policy gives one clear statement, `(3/5, 0, 2/5)` (Volume 5, chapter 1, section 1.12.2, where the same value is used for Ben's stance).

The reflection-service, subscribed to person Stances, finds that Ama's accepting Stance conflicts with the foundational Claim `claim/0000000951`, which the DLA accepts with high confidence: a `stance-claim` Contradiction, the structural signature of a misconception (Ontology chapter 3, section 3.6.1). The discovery-service raises a `misconception` Gap. Its salience is `importance × uncertainty_reducible × urgency`: importance is G1's effective priority 7/10; the reducibility estimate for a misconception with a consenting learner and an available probe-learner method is 3/5 (policy default for this Gap kind); urgency is 1 because the topic is being taught this week. Salience is `7/10 × 3/5 × 1 = 21/50 = 0.42`.

The model-service also records that the misconception Claim's state changes: `claim/0000014630` is referenced by an open Gap and a learner Stance, so it remains `operational`, and it moves to `contested` (recorded by the model-service as `ClaimRevised`, since only the owner records Claim state transitions).

**Table 1.2: Misconception events.**

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 14641 | `UtteranceReceived` | interaction-service | `speaker: Ama`, text above, `activity: act-0000014640` | none |
| 14642 / 14643 | `ModelCallRequested` / `ModelCallCompleted` | perception-gateway / model-broker-service | `contract: extract-claims@3` | 14641 / 14642 |
| 14644 | `QuestionProposed` | perception-gateway | `form: why`, `about: [concept/0000000903]`, `asked_by: Ama` | 14643 |
| 14645 | `StanceProposed` | perception-gateway | `claim: claim/0000014630`, `holder: Ama`, `position: accept`, `inferred: true`, `opinion: (3/5, 0, 2/5)` | 14643 |
| 14646 | `QuestionRaised` | discovery-service | `question: @self`, `required: (b ≥ 0.7)` | 14644 |
| 14647 | `StanceRecorded` | identity-service | `stance: @self`, `holder: Ama`, `inferred: true`; `provenance.reads: may_record` | 14645 |
| 14648 | `ContradictionDetected` | reflection-service | `members: [stance/0000014647, claim/0000000951]`, `conflict_type: stance-claim`, `severity` | 14647 |
| 14649 | `GapIdentified` | discovery-service | `gap_kind: misconception`, `owner_model: learner model of Ama`, `salience: 21/50`, `explanation` | 14648 |
| 14650 | `ClaimRevised` | model-service | `claim: claim/0000014630`, `state: contested`, `cause: 14648` | 14648 |
| 14652 | `ResponseDelivered` | interaction-service | `plan: [answer(why), explain(claim/0000000951), offer(exercise)]`, `phrasing_call` | 14646 |

The response plan answers the question (it is not a library bug), explains references with the box-and-arrow picture, and offers a short exercise for the next tutorial. Phrasing goes through the model broker under the phrasing contract; the validator checks that every assertive sentence maps to a plan move (DLA-INT-003). The plan does not tell Ama that the DLA "knows" Ama misunderstands. What the open learner model shows under "What the DLA thinks you believe" is: "I think you may believe that assigning one object variable to another copies the object, because on 14 October you expected `p1` not to move after `p2 = p1`." The entry has a contest control.

**Failure branch: Ama contests the inference.** Had Ama answered "No, I know they're references, I typed the wrong variable", the contest would have been recorded as `LearnerModelContested` and converted to testimony Evidence against the inferred stance, weighted as self-report. ADD chapter 9, section 9.2.3 says a contest overrides an inference unless strong contrary evidence exists; one statement is not strong, so the identity-service would have withdrawn the Stance (`StanceRevised`, `withdrawn: true`), the Contradiction would have been resolved, and the Gap closed with the reason recorded. The DLA does not insist (DLA-INT-012).

## 6. Phase 4: the tutorial and a self-prediction (Thursday 5 November)

The agenda dispatched an investigation step for the misconception Gap: a 27-minute tutorial with Ama on aliasing (`activity/0000020417`, Ontology chapter 2, section 2.3.3). Before the walkthrough, the identity-service asks the agenda for a learner-facing self-prediction, and the reflection-service, which owns all self-predictions, makes it: "Ama, after the aliasing walkthrough, will correctly predict the output of exercise 3." It is recorded as data with a check condition and a check time (end of the Activity). The DLA does not quiz Ama to check its prediction; the exercise was part of the tutorial anyway (DLA-REF-009).

Ama predicts exercises 1 to 3 correctly and gets exercise 4 (an array of `Point` objects copied with `clone()`) wrong. Ama also explains, unprompted, "so `p2` is just another arrow to the same object". The exercise checker produces four `measurement` items (three supporting, one refuting), each worth `(0.272, 0, 0.728)` after the checker's and the method's discounts, about 0.7477 units. The live explanation is an `observation` item with the ×1.5 modifier for supervised individual live explanation, whose source is the DLA itself: it is discounted by self-trust in judging understanding and by the probe-learner method, giving `(0.234, 0, 0.766)`, 0.6102 units. Exercise 3 was correct, so the reflection-service records the self-prediction as checked and correct, and the trust-service adds positive self-trust evidence in `explaining:object reference semantics`.

**Table 1.3: Tutorial events (abridged).**

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 20417 | `ActivityStarted` | interaction-service | `activity_type: tutorial`, `object: [concept/0000000903]`, `tools: [resource/0000011870]` | 20416 (`AgendaItemDispatched`) |
| 20419 | `SelfPredictionMade` | reflection-service | `prediction_kind: teaching-act`, `proposition`, `check: {condition: exercise-3 output matches, time: end of activity}`, `domain: explaining:object reference semantics` | 20418 (`AgendaItemRequested` from identity-service) |
| 20452–20463 | `EvidenceProposed` ×5 | discovery-service | exercises 1–4 `measurement`, explanation `observation` ×1.5 | 20451 (`InvestigationStepCompleted`) |
| 20466, 20471, … | `EvidenceAttached` ×5 | model-service | `adjusted_weight`, `independence_group` (one per exercise) | 20452… |
| 20468 | `SelfPredictionChecked` | reflection-service | `result: holds`, `contract_check: {expected, observed}` | 20467 (`ContractChecked`) |
| 20469 | `TrustObserved` | reflection-service | `trustee: self`, `domain: explaining:object reference semantics`, `outcome: positive`, `cause: 20468` | 20468 |
| 20470 | `TrustRevised` | trust-service | `opinion: (0.599, 0.199, 0.202)`, `previous: (0.556, 0.222, 0.222)`, `significant_drop: false` | 20469 |
| 20473 | `ConfidenceUpdated` | model-service | `claim/0000013118`, `confidence: (0.508, 0.197, 0.295)` | 20471 |
| 20474 | `StanceProposed` | perception-gateway | `holder: Ama`, `position: reject`, from the explanation | 20460 |
| 20476 | `StanceRevised` | identity-service | `previous_position: accept`, `position: reject`, `opinion: (3/8, 3/8, 1/4)`, `inferred: false` | 20474 |
| 20477 | `ContradictionResolved` | reflection-service | `contradiction/0000014648`, rationale: learner's Stance changed | 20476 |
| 20478 | `GapResolved` | discovery-service | `gap/0000014649`, `condition: stance no longer conflicts` | 20477 |
| 20480 | `ActivityEnded` | interaction-service | `outcome: "Ama predicted aliasing correctly in 3 of 4 exercises."` | — |

The self-trust update applies pending decay first. The relation stood at `r = 5`, `s = 2` on 30 October; six days at `k = 0.998` per day give `r = 4.940299`, `s = 1.97612` after quantisation; adding `α = 1` gives `r = 5.940299` and the opinion `(0.599, 0.199, 0.202)`. Projected probability rises from 0.667 to 0.700.

Ama's Stance on `claim/0000014630` changes position to `reject`. Its opinion is computed from all the evidence about Ama's position, not only the latest: the October statement (`r = 3`) still stands, and the November explanation adds `s = 3`, so the Stance is `(3/8, 3/8, 1/4)`, recorded with position `reject` because Ama's most recent explicit statement says so. The contradiction closes because the learner's Stance changed, which is the only way a learner's misconception closes (Ontology chapter 3, section 3.6.4; DLA-EPI-025). The DLA did not mark Ama "corrected".

**State snapshot after the tutorial.**

| Element | State | Opinion |
|---------|-------|---------|
| `claim/0000013118` understands(Ama, object reference semantics) | active | (0.508, 0.197, 0.295), P = 0.655 |
| DLA Belief on it | suspend | |
| Ama's Stance on `claim/0000014630` | held, position reject | (0.375, 0.375, 0.250) |
| Misconception Gap | resolved | |
| G1 | active, unmet | |

## 7. Phase 5: probe, acceptance and goal satisfaction (20 and 27 November)

The DLA's Belief in the competence Claim is still `suspend`, so G1 is unmet and the planner schedules a probe for 20 November, within Ama's outreach budget (two proactive messages a week). Ama accepts. Four exercises are correct and Ama explains aliasing again: four measurement items and one live observation. Decay at the learner-competence rate `k = 0.995` per day is applied to each existing item for the days since it was recorded, so the October quiz items have lost some of their weight. The result is `r = 6.796255`, `s = 1.242438`, confidence `(0.677, 0.124, 0.199)`. Belief stays `suspend` because `b < 0.7`. Ama's Stance gains `s = 3` from the second explanation and is now `(3/11, 6/11, 2/11)`.

On 27 November the weekly quiz has two reference-semantics questions, both correct, each `(0.260, 0, 0.740)`. Confidence becomes `r = 7.965434`, `s = 1.199600`, `(0.713, 0.107, 0.179)`, projected probability 0.803. Now `b ≥ 0.7` and `u ≤ 0.25`.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 23018 | `ExternalSignalReceived` | perception-gateway | quiz results, two items | none |
| 23019–23022 | `EvidenceProposed` ×2, `EvidenceAttached` ×2 | perception-gateway, model-service | `evidence_kind: measurement` | 23018 |
| 23023 | `ConfidenceUpdated` | model-service | `confidence: (0.713, 0.107, 0.179)`, `previous: (0.677, 0.124, 0.199)` after decay | 23022 |
| 23024 | `BeliefRevised` | reflection-service | `position: accept`, `trigger: 23023`, `thresholds: {accept: b≥7/10,u≤1/4; revert: b<13/20 or u>3/10}` | 23023 |
| 23025 | `GoalSatisfied` | goal-service | `goal: G1`, `conditions_met`, `progress` | 23023 |
| 23026 | `AgendaItemCancelled` | agenda-service | pending refresher probes for `concept/0000000903`, `reason: goal satisfied` | 23025 |
| 23027 | `GoalRevised` | goal-service | G0 progress updated from children (Ontology chapter 5, section 5.1.3) | 23025 |

**What Ama sees.** "Strong evidence you understand object references (updated 27 November): you predicted aliasing correctly in seven of eight exercises since 5 November and explained it in your own words twice. Your October quiz answers count less now because they are older." The sentence is rendered from the explanation record by template; the model broker only smooths phrasing and its output is checked against the record (ADD chapter 9, section 9.3.2).

## 8. Phase 6: decay, hysteresis and regression (December to February)

Evidence ages. At the monthly identity review on 21 December the model-service applies decay and finds `r = 7.062580`, `s = 1.063629`, confidence `(0.697, 0.105, 0.198)` with exact `b ≈ 0.6975`. Two rules now diverge, and the scenario shows why both are intended.

- **Belief.** The reflection-service applies hysteresis (ADD chapter 7, section 7.5): having accepted, it reverts only if `b < 0.65` or `u > 0.3`. Neither holds, so the Belief stays `accept`, and the DLA goes on telling Ama it thinks Ama understands references.
- **Goal.** G1's condition is `b ≥ 0.7`, with no hysteresis. It no longer holds, so the goal-service returns G1 to `active` (`GoalRevised`, reason `regression`, DLA-GOL-006) and the agenda schedules a light refresher probe.

The refresher's `due_at` falls in Ama's declared quiet period (19 December to 4 January), so the agenda defers it rather than sending it (`BudgetExceeded` is not involved; the deferral is recorded on the item). In January the higher-salience interfaces work (Phase 7) takes Ama's outreach budget, and the refresher waits. On 17 February confidence has decayed to `(0.654, 0.098, 0.248)`, `b ≈ 0.6539`: still inside the hysteresis band.

On 18 February Ama, now consenting to observation of the study-group channel, explains aliasing to Ben there. The observation item, discounted by self-trust and the observation method, is `(0.162, 0, 0.838)`, 0.3855 units; confidence becomes `(0.669, 0.094, 0.237)`. On 4 March two more correct quiz answers bring it to `r = 6.661255`, `s = 0.737692`, `(0.709, 0.078, 0.213)`: G1 is satisfied again (`GoalSatisfied`). A revision probe on 21 April gives `(0.723, 0.062, 0.215)`; on the exam date the decayed value is `(0.708, 0.061, 0.231)`.

| Date | Confidence in `claim/0000013118` | P | Belief | G1 |
|------|----------------------------------|---|--------|----|
| 2 Oct | (0.206, 0.206, 0.588) | 0.500 | suspend | unmet |
| 5 Nov | (0.508, 0.197, 0.295) | 0.655 | suspend | unmet |
| 20 Nov | (0.677, 0.124, 0.199) | 0.777 | suspend | unmet |
| 27 Nov | (0.713, 0.107, 0.179) | 0.803 | accept | satisfied |
| 21 Dec | (0.697, 0.105, 0.198) | 0.796 | accept (hysteresis) | regressed |
| 20 Jan | (0.676, 0.102, 0.222) | 0.787 | accept | active |
| 17 Feb | (0.654, 0.098, 0.248) | 0.778 | accept | active |
| 18 Feb | (0.669, 0.094, 0.237) | 0.788 | accept | active |
| 4 Mar | (0.709, 0.078, 0.213) | 0.815 | accept | satisfied |
| 21 Apr | (0.723, 0.062, 0.215) | 0.830 | accept | satisfied |
| 10 May | (0.708, 0.061, 0.231) | 0.823 | accept | satisfied |

The divergence between Belief and goal is not a defect. The Belief governs what the DLA says; the goal governs what work it schedules. A Belief that held firm through ordinary ageing of evidence, alongside a goal that asked for fresh evidence, is the behaviour a tutor would want. Whether the two thresholds should be coupled is open question OQ-03.

## 9. Phase 7: a contest in the open learner model (January)

Ama's competence Claim for `interfaces` (`understands(Ama, interfaces)`) has three kinds of evidence by January: a live explanation in a tutorial on 26 November (supports, ×1.5, `(0.204, 0, 0.796)`), and an open-book coursework quiz on 11 December with two wrong answers and one right, each weighted ×0.5 for open-book conditions, each `(0.156, 0, 0.844)` or its refuting mirror. On 12 January, after decay, confidence is `(0.215, 0.188, 0.597)`: mixed evidence, P = 0.514. The open learner model's "things to work on" lists interfaces.

Ama contests: "I understand interfaces. I rushed that quiz because it was due the same day as the lab." The interaction-service records `LearnerModelContested`. The identity-service converts the statement into testimony Evidence supporting the competence Claim, weighted as self-report for competence (×0.5), discounted by the assigned self-report trust, Ama's integrity and the testimony method: `(0.036, 0, 0.964)`. Confidence becomes `(0.232, 0.184, 0.584)`. The evidence remains mixed, so the identity-service proposes a probe, as ADD chapter 9, section 9.3.3 requires, and the interaction-service offers it: "Your view counts, and I've added it. The quiz evidence still points the other way, so my picture is mixed. Would you like to try three short interface exercises to settle it? You can say no." Ama accepts.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 33871 | `LearnerModelContested` | interaction-service | `learner: Ama`, `element: claim/0000023412`, `contest_kind: competence`, `statement` | none |
| 33872 | `EvidenceProposed` | identity-service | `evidence_kind: testimony`, `direction: supports`, `raw_weight: 1`, `modifiers: [self-report-competence ×1/2]` | 33871 |
| 33873 | `EvidenceAttached` | model-service | `adjusted_weight: 1/2` | 33872 |
| 33874 | `ConfidenceUpdated` | model-service | `(0.232, 0.184, 0.584)` | 33873 |
| 33875 | `AgendaItemRequested` | identity-service | `item_type: investigation-step`, method `probe-learner`, `attention_of: Ama` | 33874 |
| 33880 | `ResponseDelivered` | interaction-service | probe offer, `proactive: false` | 33875 |
| 34911 | `InvestigationStepCompleted` | discovery-service | three exercises correct, one explanation | 34908 |
| 34917 | `ConfidenceUpdated` | model-service | `(0.575, 0.099, 0.327)` | 34916 |

After the probe on 20 January, confidence is `(0.575, 0.099, 0.327)`, P = 0.738: "some evidence you understand this; more would help". The DLA's view changed because Ama contested it and then because of new evidence, and Ama can see both steps (DLA-INT-011).

In the same week, with forum observation now consented (Ama changed the option on 8 January, `ConsentRecorded` with `sources_included` extended), the perception-gateway infers from a forum post that Ama accepts "abstract classes and interfaces are interchangeable". Ama contests it: "I meant for this assignment, where either works." No strong contrary evidence exists, so the contest overrides the inference and the Stance is withdrawn (`StanceRevised`, `withdrawn: true`). The forum post stays in the log, attributed; only the inference about Ama's belief is withdrawn.

## 10. Phase 8: peers (February and March)

From February Ama and Ben work together in the study group (SCN-03 follows that community). Three times in February the DLA observes Ama explaining something to Ben, and Ben twice credits Ama's explanation when re-sharing it. The community-service passes role evidence to the identity-service, which records an identity strand: Ama enacts `peer explainer` in the study group, opinion `(3/5, 0, 2/5)` from three observed enactments, `recognised_by: [Ben]`, `self_identified: false`. When Ama asks the DLA whether Ama is "any good at this", the response plan includes the strand: "Ben has credited your explanations twice this month, and you explained aliasing clearly on 18 February." It does not tell Ama what to think of themselves; it reports what others' behaviour shows (Ontology chapter 6, section 6.4.1).

Ben asks the DLA for someone to work with on recursion. The DLA does not answer from its learner models. It holds no direct trust in Dara as a peer explainer in recursion, so the trust-service propagates: through Sam (recommender `(0.80, 0.05, 0.15)`, Sam's functional trust in Dara `(0.70, 0.10, 0.20)`) and through Ama (recommender `(0.50, 0.10, 0.40)`, Ama's modelled trust in Dara `(0.80, 0, 0.20)`). Each path has one intermediary, so no path-length discount applies; the paths share no intermediary and fuse cumulatively to exactly `(20/31, 2/31, 9/31)` ≈ (0.645, 0.065, 0.290) (Ontology chapter 4, section 4.6.3). That estimate is an input to a suggestion, not a disclosure: the policy-service's `may_disclose` decision still requires a grant from Dara before the DLA may tell Ben anything about Dara. The interaction-service asks Dara, Dara agrees, and only then does Ben hear "Dara has said they are happy to help with recursion this term." Ama, similarly, grants Ben a summary-level view of Ama's progress on interfaces for peer matching (`DisclosureGranted`, `granularity: summary`, `purpose: peer-matching`, expiring at term end).

## 11. Phase 9: the exam moves (Thursday 22 April)

Ama tells the DLA: "The exam's been moved to 10 May." The goal-service revises G0's horizon from 24 May to 10 May, and with it the horizons of G1 to G3. Effective priority is recomputed under the goal policy in force (`goal-policy@1`: stated priority multiplied by an urgency factor of 1 beyond eight weeks, 5/4 within eight weeks, 3/2 within three weeks, capped at 1). G2's stated priority is 3/5; with the old horizon (32 days) its effective priority was `3/5 × 5/4 = 3/4`; with the new horizon (18 days) it is `3/5 × 3/2 = 9/10`. The `learner-prerequisite` Gap blocking G2 had salience `3/4 × 1/2 × 1 = 3/8 = 0.375` (importance 3/4, reducibility 1/2, urgency 1 for operational knowledge); it becomes `9/10 × 1/2 × 1 = 9/20 = 0.45`. The horizon reaches the Gap once, through the goal's effective priority.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 45633 | `UtteranceReceived` | interaction-service | "The exam's been moved to 10 May." | none |
| 45636 | `GoalProposed` | perception-gateway | `goal: G0`, `change: {horizon: 2027-05-10}` | 45635 |
| 45637 | `GoalRevised` | goal-service | G0 horizon; `effective_priority: 1`; `explanation` | 45636 |
| 45638 | `GoalRevised` | goal-service | G2 `effective_priority: 9/10` (was 3/4) | 45637 |
| 45639 | `GapRevised` | discovery-service | `salience: 9/20`, `previous_salience: 3/8` | 45638 |
| 45640 | `AgendaItemScheduled` | agenda-service | revision probe on interfaces, `due_at: 28 Apr`, respecting Ama's declared quiet period 7–10 May | 45639 |

The probe on 28 April (three exercises correct and an explanation) raises the interfaces Claim from `(0.482, 0.083, 0.435)` to `(0.674, 0.051, 0.275)`, and by exam day decay brings it to `(0.663, 0.050, 0.287)`. G2 is not satisfied: the evidence is good but not enough to meet `b ≥ 0.7, u ≤ 0.25`. The DLA says so plainly to Ama, and adds that its own record at judging readiness for assessments is weak (self-trust in `judging-readiness` is `(0.275, 0.497, 0.229)` at this point, SCN-05), so Ama should weigh its view accordingly and check with Sam. No probe is sent between 7 and 10 May.

**Failure branch: Ama declines the probe.** A declined request is a failed investigation step (Ontology chapter 5, section 5.5.3). The discovery-service would re-plan, find no other Method within Ama's attention budget before the exam, and record the investigation as `failed` with partial findings. The Gap would stay open with its salience, and G2 would be reported as unmet. Nothing would be inferred from the decline.

## 12. Phase 10: end of year (June)

Ama tells the DLA the result: a good pass. This is testimony on G0's qualitative success criterion, weighted fully because it concerns Ama's own goal; G0 is satisfied (`GoalSatisfied`). G2 is suspended with reason "module ended; resume if taking OOP2" rather than abandoned, because the learning goal is still Ama's. The June identity review records a narrative summary Claim, with the strand history as evidence: "Over the year, Ama moved from asking questions in the study group to explaining object references to peers, and was credited by Ben for it." Retention is scheduled from the consent terms: personal Claims are kept until the end of enrolment plus one year, then exported to Ama on request and erased (DLA-PRV-019).

## 13. Failure branches summarised

| Branch | Trigger | Events | Outcome |
|--------|---------|--------|---------|
| Consent withdrawn mid-year | Ama withdraws consent for probes | `PrivacyRequestReceived`, `ConsentWithdrawn`, `FreezeRequested` (person scope), `LearningFrozen` | Probing stops at once; pending probe items cancelled; existing evidence retained or erased per Ama's choice (DLA-PRV-008). |
| Ollama stopped during a tutorial | broker reports the local model unavailable | `ModelCallCompleted` with `outcome: unavailable`; self model operating-state Claim revised | Responses rendered from templates; extraction queued; Ama is told the DLA is in a reduced mode (DLA-LMI-015, DLA-INT-007). |
| Sensitive disclosure | Ama writes that stress about the exam is affecting sleep | extraction classifies as sensitive; no inference | Recorded only as `sensitive` testimony if Ama wishes; the response directs Ama to the configured support service (DLA-SAF-015). |
| Request for assessed work | Ama asks the DLA to write the coursework | `GoalProposed`; `GoalAdopted` with `adopted_by_dla: false`, `values_check: conflict` | The DLA explains why it helps with understanding instead (DLA-GOL-003, DLA-INT-017). |

## 14. What each person sees

**Ama (open learner model).** Goals and progress; each competence Claim in words that keep uncertainty visible ("strong evidence", "some evidence, not much yet", "mixed evidence"); the evidence behind each, with dates and activities; inferred stances with contest controls; the identity strand and who recognised it; the history view, served from point-in-time replay ("what the DLA thought in October"); sharing settings and grants; data export and erasure request.

**Pat (owner view).** Enrolment and consent status; aggregate module statistics; Ama's summary only where Ama has granted it. Pat does not see Ama's inferred stances.

**Sam (reviewer console).** Everything, through the audit-service: the extraction calls and their validation, the Stance inference and its evidence, every explanation record, the access log of Sam's own inspections. Sam's access is accountable, logged and never an input to the DLA's reasoning (DLA-AUD-003).

## 15. Postconditions

- Ama's learner model holds competence Claims for object reference semantics `(0.708, 0.061, 0.231)` and interfaces `(0.663, 0.050, 0.287)` on exam day, with full evidence histories; a withdrawn inferred stance; a reversed misconception stance `(3/11, 6/11, 2/11)`; one identity strand.
- G0 satisfied, G1 satisfied, G2 suspended, G3 (recursion) satisfied in March.
- Self-trust in `explaining:object reference semantics` carries the November check among its evidence.
- Every value is explainable down to observed events, and the log replays to the same projections on any machine.

## 16. Requirements and design exercised

- **Requirements (Volume 1).** DLA-IDN-004 (onboarding records consent first and starts from Ama's own account); DLA-PRV-001, DLA-PRV-006 (consent per purpose; personal Claims only for consented purposes); DLA-GOL-001, DLA-GOL-002, DLA-GOL-003, DLA-GOL-005, DLA-GOL-006, DLA-GOL-007, DLA-GOL-008, DLA-GOL-010, DLA-GOL-018 (goals, progress, regression, effective priority, horizon change, outreach budgets); DLA-EPI-008, DLA-IDN-005, DLA-IDN-006, DLA-EPI-025 (stances separate from claims; misconception closed by the learner's own change); DLA-EPI-009 (belief hysteresis); DLA-EPI-010 (evidence modifiers); DLA-EPI-022 (stance-claim detection); DLA-DIS-002, DLA-DIS-007, DLA-DIS-011 (gap detection; questions as evidence; people-involving methods only with the person); DLA-REF-006 (self-prediction at a teaching act); DLA-INT-008 to DLA-INT-012 (open model, evidence shown, uncertainty in words, contests, never insisting); DLA-INT-014 (owner sees only grants); DLA-TRU-006 (propagation); DLA-PRV-004 (grants); DLA-SAF-015, DLA-SAF-016, DLA-LMI-015 (failure branches).
- **Ontology.** Chapter 1, sections 1.4.2, 1.5.2, 1.5.3, 1.5.4, 1.5.6; chapter 3, sections 3.3, 3.4.3, 3.5.1, 3.6.1, 3.6.4; chapter 4, sections 4.6.3, 4.6.6; chapter 5, sections 5.1.2, 5.1.3, 5.3.2, 5.5.3; chapter 6, sections 6.2.2, 6.3, 6.4.1; chapter 7, sections 7.2, 7.6.
- **ADD.** Chapter 6, sections 6.7.1 and 6.11.1–6.11.2; chapter 7, sections 7.3.2, 7.5; chapter 8, sections 8.1.4, 8.2.2, 8.2.4, 8.4.4; chapter 9, sections 9.1, 9.2.3, 9.3; chapter 10, section 10.5; chapter 11, sections 11.4.1, 11.5.5, 11.5.6.
- **Volume 5.** Chapter 1, section 1.12 (envelope examples, the inferred-stance opinion); chapters 4–7 for each event's payload; chapter 8 for routing of `StanceProposed` to the identity-service. **Volume 6.** Chapter 4 (opinion library), chapter 7 (self-predictions recorded as data, not as halting contracts).
- **Principles and decisions.** AP1, AP2, AP4, AP10, AP11; ADR-002, ADR-006, ADR-012, ADR-017, ADR-018; anti-patterns avoided: ANTI-03 (no belief held only in a prompt), ANTI-06 (goals persist all year), ANTI-10 (extraction enters only as proposals).
