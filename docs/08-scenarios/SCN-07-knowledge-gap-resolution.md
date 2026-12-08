# SCN-07: A Knowledge Gap from Uncertainty to Resolution

This scenario follows one Gap through its whole life in `dla.pat-01`: the low-confidence Claim "Spaced practice improves retention compared with massed practice", which the Ontology uses as its worked example of confidence (chapter 3, section 3.5.2) and of investigation planning (chapter 5, section 5.5.4). Here the investigation is given in full, event by event: detection, salience, planning with method costs, a failed step and re-planning, the steps that succeed, resolution, method-trust feedback, a Belief change, and then the less tidy part, in which a qualifying study and two failed replications test the Belief's hysteresis and the Gap reopens. All opinions are exact rationals shown to three places; the Claim is operational knowledge of the `standard` decay class, so its evidence decays at `k = 0.998` a day (Ontology chapter 1, section 1.5.2).

## 1. Actors

| Actor | Identifier | Role |
|-------|------------|------|
| `dla.pat-01` | `dla.pat-01/dla/0000000001` | Investigator; the Gap is in its own knowledge model. |
| Chen | `dla.pat-01/person/0000000221` | Learner whose question raises the Claim's importance. |
| Sam | `dla.pat-01/person/0000000203` | Lecturer; candidate expert; earlier testimony on the Claim. |
| Eli | consenting principal | Earlier testimony against the Claim. |
| Pat | owner | Sets the DLA's own revision-support goal. |

## 2. Preconditions (1 March 2027)

- Concept `learning-science` is `concept/0000001290`. The Claim C, "Spaced practice improves retention compared with massed practice", structured `improves(spaced-practice, retention, massed-practice)`, claimant a review article R1, domain `learning-science`, base rate 1/2, classification operational, is `claim/0000002871`.
- Its evidence is the Ontology's four items, with the same trust values:

| Item | Kind | Source (trust, `learning-science`: ability; integrity) | Direction | Method (trust) | Strength |
|------|------|---------------------------------------------|-----------|----------------|----------|
| e1 | document | review article R1 (0.85, 0.05, 0.10); reviewed, no integrity doubt | supports | literature-review (0.80, 0.05, 0.15) | (17/75, 0, 58/75) ≈ (0.227, 0, 0.773) |
| e2 | document | blog post R2, which cites R1 (0.30, 0.20, 0.50); unreviewed, author unknown: presumption (1/2, 0, 1/2) | supports | literature-review | (1/25, 0, 24/25) = (0.040, 0, 0.960) |
| e3 | conversation | Sam (0.70, 0.05, 0.25); integrity (0.90, 0.02, 0.08) | supports | testimony (0.60, 0.10, 0.30) | (63/500, 0, 437/500) = (0.126, 0, 0.874) |
| e4 | conversation | Eli (0.20, 0.10, 0.70); integrity (0.60, 0.05, 0.35) | refutes | testimony | (0, 3/125, 122/125) = (0, 0.024, 0.976) |

  e1 and e2 share an independence group (R2 cites R1) and fuse by averaging to `(0.143, 0, 0.857)`; the groups then fuse cumulatively. Sam's and Eli's testimony is discounted by their integrity as well as their ability (`ω_I ⊗ ω_A`). R1 is a reviewed publication with no integrity evidence against it, so its integrity costs nothing. The blog post R2 is unreviewed, so it is weighed like its author's testimony, and its author is unknown, so the presumption of good faith applies (Ontology chapter 4, sections 4.4.3 and 4.5.1). The stored weights are `r = 623100/1000000`, `s = 49180/1000000`, and the confidence is `(0.233, 0.018, 0.748)`, projected probability 0.607. These values reproduce Ontology chapter 3, section 3.5.2 and Volume 6, chapter 4, section 4.4 exactly. (The evidence was recorded in the week before 1 March, and the small decay since is absorbed in this starting state.) The DLA's Belief on C is `suspend`.
- Method trust in `learning-science`: `literature-review` `(0.80, 0.05, 0.15)`, `desk-study` `(0.75, 0.05, 0.20)`, `ask-expert` `(0.70, 0.05, 0.25)`.
- The library's discovery service is reachable through an institutional account whose credentials the owner renews each term. A second binding of `literature-review` searches open-access indexes only.

## 3. Phase 1: detection and salience (Monday 1 March)

Pat sets the DLA's own goal for the term: "help learners plan their revision for the May exams", with the desired state including `C with b ≥ 0.7, u ≤ 0.25`, because the DLA intends to recommend spacing revision over several weeks and should not recommend what it does not have good grounds for. The goal-service adopts it with effective priority 7/10 and a horizon of 10 May.

The same afternoon Chen asks the DLA: "Is it better to revise a little each day or do it all the weekend before?" The Question's target proposition is C, and Chen's context (a learner's quick check) needs moderate confidence; the DLA's present `(0.233, 0.018, 0.748)` does not meet it.

The discovery-service's incremental rules fire on `GoalAdopted`: a Claim referenced by an adopted goal has `u = 0.748`, above the low-confidence threshold of 0.4. It raises a `low-confidence` Gap. Salience is `importance × uncertainty_reducible × urgency`:

- importance: the goal's effective priority, 7/10;
- uncertainty_reducible: estimated from the best available plan's expected evidence. If the plan yields three primary studies of the expected kind (each, discounted by current trust, worth `(51/125, 0, 74/125)` ≈ (0.408, 0, 0.592), that is `51/37` ≈ 1.378 units), the Claim's uncertainty would fall from 0.748 to 0.294, so reducibility is `1 − 0.294/0.748 ≈ 0.607`;
- urgency: C is operational knowledge, so 1. The goal's horizon has already entered importance through its effective priority (Ontology chapter 5, section 5.3.2).

Salience is `7/10 × 0.607 × 1 ≈ 0.425`, above the consideration threshold, and the agenda schedules a `gap-consideration` item for the night.

The DLA answers Chen at once, from what it has and with its uncertainty visible: "The evidence I have leans towards a little each day, but it's thin: one review article, a blog that repeats it, and two people's experience. I'm looking into it properly and will tell you what I find." (DLA-INT-005.)

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 40501 | `GoalProposed` | interaction-service | `owner: self`, Pat's instruction, desired state on C | 40500 (owner view) |
| 40502 | `GoalAdopted` | goal-service | `adopted_by_dla: true`, `effective_priority: 7/10`, `horizon: 2027-05-10` | 40501 |
| 40503 | `GapIdentified` | discovery-service | `gap_kind: low-confidence`, `scope: [claim/0000002871]`, `owner_model: knowledge model`, `salience ≈ 0.425`, `detected_by: rule low-confidence-goal-ref`, `explanation` | 40502 |
| 40504 | `AgendaItemScheduled` | agenda-service | `item_type: gap-consideration`, `priority`, `due_at: 01:00` | 40503 |
| 40520 | `UtteranceReceived` | interaction-service | Chen's question | none |
| 40523 | `QuestionRaised` | discovery-service | `form: which`, `target_proposition: C`, `asked_by: Chen`, `gap: 40503` | 40522 |
| 40525 | `ResponseDelivered` | interaction-service | plan: answer with confidence, promise follow-up | 40523 |

## 4. Phase 2: planning (night of 1–2 March)

The discovery-service formulates the planning goal: "evidence of kind `experiment` or `document` from a Resource with ability trust `b ≥ 0.7`, total expected weight at least 3, on C". It collects candidate Methods whose effects can contribute and builds the planning state from the rule stores: which Resources are held locally (only R1 and R2), whether search access is available (the facts say yes, from the credentials' recorded validity), and who is reachable (Sam, within an expert-attention budget of one request a week).

Costs are reduced to a planning number by the weighting for the DLA's own investigations (elapsed time 0.05 per hour, local compute 0.001 per second, a person's attention 1 per minute, intrusion 2 per level), then divided by the projected probability of method trust (Ontology chapter 5, section 5.5.2):

| Method binding | Cost vector | Scalar | Method trust P | Planning cost |
|----------------|-------------|--------|----------------|---------------|
| `desk-study` over local Resources | cannot reach the goal: R1 is already counted and R2 depends on it | — | — | — |
| `literature-review[library]` | 24 h, 1,800 s | 3.0 | 0.875 | 3.429 |
| `literature-review[open-access]` | 6 h, 1,500 s | 1.8 | 0.875 | 2.057 |
| `desk-study` of retrieved studies | 2 h, 1,200 s | 1.3 | 0.850 | 1.529 |
| `ask-expert(Sam)` | 48 h, Sam 10 min, intrusion 1 | 14.4 | 0.825 | 17.455 |

The library binding's precondition includes "the library index covers the primary literature", which the open-access binding's does not; the planner's state marks the open-access index as likely to return fewer studies, so its expected weight for three studies falls short of 3 and it cannot satisfy the goal alone. The cheapest plan that reaches the goal state is `literature-review[library]` followed by `desk-study(retrieved)`, planning cost 4.958. The alternative through Sam costs 18.98. The investigation is planned with a budget (21 days elapsed, 1 hour of compute, no money, no attention) and started. Before starting, the reflection-service records a self-prediction: "this investigation will resolve the Gap within budget".

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 40611 | `AgendaItemDispatched` | agenda-service | gap-consideration | 40504 |
| 40612 | `InvestigationPlanned` | discovery-service | `investigation: @self`, `targets: [gap]`, `plan: [literature-review[library](spacing-effect), desk-study(retrieved)]`, `budget`, `planner: {actions, costs, trust_reads}`, `explanation` | 40611 |
| 40613 | `SelfPredictionMade` | reflection-service | `prediction_kind: investigation`, `proposition: resolves within budget` | 40612 |
| 40614 | `InvestigationStarted` | discovery-service | `transition: start`, `gaps_investigating: [40503]` | 40612 |
| 40615 | `GapRevised` | discovery-service | `state: investigating` | 40614 |
| 40616 | `AgendaItemCompleted` | discovery-service | `item: 40611` | 40612 |

## 5. Phase 3: a failed step and re-planning (2 March)

The first step is dispatched at 02:10. The library's discovery service refuses the DLA's request: the institutional credentials expired at the end of February and the owner had not yet renewed them. The step's action returns `false`. The discovery-service records the step as failed with its cost so far and the reason. A failure of access is not evidence about the Method's ability in `learning-science`, so no method-trust evidence follows; the facts in the planning state are corrected (`search access: false` for the library binding), and the owner is notified that the credentials need renewal.

The discovery-service re-plans from the current state, excluding the failed method instance (ADD chapter 8, section 8.3.3). With the library unavailable, the candidates are the open-access binding followed by desk study (planning cost 3.587, but a lower expected yield) and the route through Sam (18.98). Because expected yield is uncertain rather than impossible, and because the open-access route costs nobody's attention, the planner chooses it, and adds `ask-expert(Sam)` as a contingent step to run only if fewer than three suitable studies are retrieved. The re-plan is recorded with `replan_of`.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 40631 | `AgendaItemDispatched` | agenda-service | `item_type: investigation-step`, step 1 | 40614 |
| 40633 | `InvestigationStepCompleted` | discovery-service | `step: 1`, `method: literature-review[library]`, `outcome: failed`, `cost: {compute: 12 s}`, `evidence_proposals: []`, `next: replan` | 40631 |
| 40634 | `AgendaItemRequested` | discovery-service | `item_type: outreach`, `target: Pat`, reason "library credentials expired" | 40633 |
| 40635 | `InvestigationPlanned` | discovery-service | `replan_of: 40612`, `plan: [literature-review[open-access], desk-study(retrieved), contingent ask-expert(Sam)]`, `explanation` | 40633 |

**Failure branch: no route remains.** Had the open-access index also failed and Sam declined, re-planning would have found nothing within budget, and the investigation would have been recorded as `failed` with its partial findings (DLA-DIS-012). The Gap would remain open, its reducibility estimate lowered, and the next consideration would wait for the credentials.

## 6. Phase 4: the steps that succeed (2 to 18 March)

The open-access search returns nine candidates; five are primary experimental studies of spacing in learning, from different research groups, with full texts available. The contingent step to ask Sam is therefore not needed and is cancelled. The desk study reads each study's results section and records one `document` Evidence item per study, reporting independent experimental results, raw weight 3, each study treated as trusted like R1 in `learning-science` and obtained by literature review.

Before attaching them, the model-service applies the independence rules (Ontology chapter 1, section 1.5.5). Items are dependent when they rest on the same finding: a shared source or Resource, one item's grounds including the other's source, overlapping grounds, or a `derived_from` or `influence` Relationship. Citing the same background literature does not count. The five studies have different authors and report their own data, so each is a primary item with no grounds beyond its own experiment. One further check matters: R1 is a review, and if any of the five were among the studies R1 summarised, e1 and that study would rest on the same experiment and must share an independence group. R1 was published before all five, so none can be in it. The five studies are five independent groups.

Each study contributes `(51/125, 0, 74/125)` ≈ (0.408, 0, 0.592), that is `51/37` ≈ 1.378 units of positive evidence. The desk study reads one study every second day from 10 March, and each attachment first decays the stored weights for the days since the last update (`k = 0.998` a day, quantised):

| After | Confidence in C | Belief |
|-------|-----------------|--------|
| starting state, 1 March | (0.233, 0.018, 0.748) | suspend |
| study 1, 10 March | (0.493, 0.012, 0.495) | suspend |
| study 2, 12 March | (0.621, 0.009, 0.370) | suspend |
| study 3, 14 March | (0.698, 0.007, 0.295) | suspend |
| study 4, 16 March | (0.748, 0.006, 0.246) | accept |
| study 5, 18 March | (0.784, 0.005, 0.211) | accept |

After the fourth study, `b ≥ 0.7` and `u ≤ 0.25` hold, and the reflection-service revises the Belief from `suspend` to `accept`. After the fifth, on 18 March, the stored weights are `r = 7.43928`, `s = 0.047535`, and the projected probability is 0.890. Had all five studies been attached on 1 March, with no decay, the result would be `(0.786, 0.005, 0.209)`, the figure of Ontology chapter 5, section 5.5.4 and Volume 6, chapter 4. The small difference is the seventeen days of decay the investigation took.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 40702 | `InvestigationStepCompleted` | discovery-service | `step: 2`, `method: literature-review[open-access]`, `outcome: retrieved 5 primary studies`, `cost` | 40700 |
| 40703 | `AgendaItemCancelled` | agenda-service | contingent `ask-expert(Sam)`, `reason: not needed` | 40702 |
| 40704–40708 | `ResourceIngested` ×5 | discovery-service | the five studies, `content_hash`, `authors` | 40702 |
| 40811 | `EvidenceProposed` | discovery-service | study 1, `evidence_kind: document`, `raw_weight: 3`, `independence_group: s1`, excerpt reference | 40810 |
| 40812 | `EvidenceAttached` | model-service | `adjusted_weight: 3`, note: independence check against R1 | 40811 |
| 40813 | `ConfidenceUpdated` | model-service | `(0.493, 0.012, 0.495)`, `explanation` | 40812 |
| … | as above for studies 2–4 | | | |
| 41291 | `BeliefRevised` | reflection-service | `position: accept`, `trigger: 41290` (study 4's `ConfidenceUpdated`), `thresholds` | 41290 |
| 41402 | `ConfidenceUpdated` | model-service | `(0.784, 0.005, 0.211)`, `evidence_weights: {r: 7439280/1000000, s: 47535/1000000, W: 2}` | 41401 |

## 7. Phase 5: resolution and feedback (18 March)

After each step the discovery-service checks the Gap's resolution condition. After the fifth study it holds: the evidence of the required kinds exceeds weight 3 and C now satisfies the goal's condition. The Gap is resolved; the investigation completes. The self-prediction holds (16 days elapsed of 21, 41 minutes of compute of 60), and is recorded as checked.

Method-trust feedback compares each Method's evidence with the direction of the resolution (Ontology chapter 5, section 5.4.3):

| Method | Evidence pointed | Trust before | Trust after | P before → after |
|--------|------------------|--------------|-------------|------------------|
| `literature-review` (open-access binding) | towards the resolution | (0.800, 0.050, 0.150) | (0.814, 0.047, 0.140) | 0.875 → 0.884 |
| `desk-study` | towards the resolution | (0.750, 0.050, 0.200) | (0.773, 0.045, 0.182) | 0.850 → 0.864 |
| `literature-review` (library binding) | no evidence (access failure) | unchanged | | |
| `ask-expert` | not run | unchanged | | |

Sam's and Eli's earlier conversational evidence pointed towards and away from the resolution respectively, but neither asserted a Claim of their own: their statements are evidence items on the DLA's Claim. The trust rules of ADD chapter 7, section 7.4.2 fire on Claims corroborated or rejected, not on individual evidence items, so neither receives trust evidence from this resolution, and Eli's account of their own revision experience is not held against them.

Chen's Question is answered: the answer Claim C now meets the asker's required confidence. The DLA tells Chen, and the revision-support goal's progress moves.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 41404 | `GapResolved` | discovery-service | `resolution: [41402]`, `investigation: 40612`, `condition` | 41402 |
| 41405 | `InvestigationCompleted` | discovery-service | `outcome`, `spent`, `method_feedback: [literature-review +, desk-study +]` | 41404 |
| 41406 / 41407 | `TrustObserved` ×2 | discovery-service | methods, `learning-science`, positive, `cause: 41405` | 41405 |
| 41408 / 41409 | `TrustRevised` ×2 | trust-service | as in the table | 41406 / 41407 |
| 41410 | `SelfPredictionChecked` | reflection-service | `result: holds` | 41405 |
| 41411 | `QuestionAnswered` | discovery-service | `question: 40523`, `answer: claim/0000002871`, `answer_confidence` | 41404 |
| 41413 | `ResponseDelivered` | interaction-service | to Chen; `proactive: true` (within budget) | 41411 |

**What Chen sees.** "I said I'd look into it. Five experimental studies from different groups found that spreading practice out improves how much people remember later, compared with cramming. I'm now fairly confident: a little each day is better. Here are the studies." The explanation link shows every item, its source and its discount.

## 8. Phase 6: a qualifying study, two failed replications, and hysteresis (April to June)

An operational Claim's evidence decays, but at the `standard` rate a well-supported finding holds for months. At the monthly review on 15 April, 28 days after resolution, the stored weights decay to `r = 7.033736`, `s = 0.044944`, and C is `(0.775, 0.005, 0.220)`. Nothing changes.

On 17 April a large preregistered study is ingested that finds no spacing advantage for a specific kind of material (highly integrated procedural tasks practised in a single session) while confirming it for factual material. It does not refute C; it qualifies it. As a `qualifies` item with raw weight 3 it contributes evenly to both sides, `(0.204, 0.204, 0.592)`, after the same discounts. Two more days' decay and the new item give `r = 7.694818`, `s = 0.733953`, and C is `(0.738, 0.070, 0.192)`: still `accept` on its own terms. The qualification is recorded as a candidate scope refinement for C: the reflection-service proposes a reformulation with a scope qualifier, to be reviewed at the termly review.

On 12 May, in the middle of the revision weeks, an unreviewed preprint reports a failed replication: in a classroom setting, spacing showed no advantage. The preprint's authors are unknown to the DLA, so it is weighed like a stranger's testimony, under the presumption of good faith (Ontology chapter 4, section 4.5.1). Its refutation, raw weight 3, contributes `(0, 0.204, 0.796)`. C becomes `r = 7.319171`, `s = 1.210686`, `(0.695, 0.115, 0.190)`. Belief mass is now below 0.7, so without hysteresis the belief policy would revert the Belief to `suspend`. With the hysteresis of ADD chapter 7, section 7.5, reversion requires `b < 0.65` or `u > 0.3`, and neither holds. The Belief stays `accept`, and the DLA goes on recommending spaced revision through the exam period, now mentioning the exception for procedural material and the unreviewed replication.

On 21 June, after the exams, a second failed replication is ingested, this one peer-reviewed and from an independent group, so it is weighed like the original studies. After five weeks' decay C stood at `(0.684, 0.113, 0.203)`. The new refutation, `(0, 0.408, 0.592)`, takes it to `r = 6.755905`, `s = 2.495893`, `(0.600, 0.222, 0.178)`, below 0.65. The Belief reverts to `suspend`. The resolution that rested on C no longer holds, and the Gap reopens (Ontology chapter 7, section 7.7). Its salience is now low: the revision-support goal's horizon has passed and the goal is satisfied, so its importance falls to the knowledge-model floor. The discovery-service considers it and accepts it, with the reason "re-evidence before next revision season, including the replications" and a `reconsider_above` threshold. The accepted Gap remains visible as a known unknown.

| Date | Event | Confidence in C | b | u | Belief | Without hysteresis |
|------|-------|-----------------|---|---|--------|--------------------|
| 18 Mar | resolution | (0.784, 0.005, 0.211) | 0.784 | 0.211 | accept | accept |
| 15 Apr | review (decay) | (0.775, 0.005, 0.220) | 0.775 | 0.220 | accept | accept |
| 17 Apr | qualifying study | (0.738, 0.070, 0.192) | 0.738 | 0.192 | accept | accept |
| 12 May | unreviewed failed replication | (0.695, 0.115, 0.190) | 0.695 | 0.190 | accept | suspend |
| 21 Jun | peer-reviewed failed replication | (0.600, 0.222, 0.178) | 0.600 | 0.178 | suspend | suspend |

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 44811 | `ConfidenceUpdated` | model-service | `(0.775, 0.005, 0.220)`, `trigger: review` | 44810 (`AgendaItemDispatched`) |
| 44812 | `ReviewCompleted` | model-service | `review_kind: claim-review`, Belief unchanged | 44810 |
| 44960 | `ResourceIngested` | perception-gateway | the preregistered study, `editorial_control: peer-reviewed` | none |
| 44966 | `EvidenceAttached` | model-service | `direction: qualifies`, `adjusted_weight: 3` | 44965 |
| 44967 | `ConfidenceUpdated` | model-service | `(0.738, 0.070, 0.192)` | 44966 |
| 44970 | `ClaimProposed` | reflection-service | scope-qualified reformulation of C, for review | 44967 |
| 47711 | `ResourceIngested` | perception-gateway | the replication preprint, `editorial_control: none` | none |
| 47714 | `EvidenceAttached` | model-service | `direction: refutes`, `adjusted_weight: 3`, integrity: presumption of good faith | 47713 |
| 47715 | `ConfidenceUpdated` | model-service | `(0.695, 0.115, 0.190)`; the reflection-service applies hysteresis and records no Belief change | 47714 |
| 50310 | `ResourceIngested` | perception-gateway | the published replication, `editorial_control: peer-reviewed` | none |
| 50316 | `EvidenceAttached` | model-service | `direction: refutes`, `adjusted_weight: 3` | 50315 |
| 50317 | `ConfidenceUpdated` | model-service | `(0.600, 0.222, 0.178)` | 50316 |
| 50318 | `BeliefRevised` | reflection-service | `accept → suspend`, `trigger: 50317`, `thresholds: {revert: b < 13/20 or u > 3/10}` | 50317 |
| 50319 | `GapRevised` | discovery-service | `state: open`, `reason: resolving Claim weakened`, `salience` | 50318 |
| 50320 | `QuestionReopened` | discovery-service | `question: 40523`, `reason: answer confidence fell` | 50318 |
| 50330 | `GapAccepted` | discovery-service | `reason: re-evidence before next revision season, including the replications`, `reconsider_above` | 50329 |

The hysteresis band did what it is for. Without it, the DLA would have stopped recommending spaced revision in the middle of the exam period on the strength of one unreviewed preprint, and could have flipped back if a rebuttal appeared a week later. With it, the DLA kept a stable position while learners needed advice, recorded every change in the evidence and told learners about it, and let go of the Belief when a reviewed, independent replication pushed the evidence past the reversion threshold. Whether this threshold is right for advice of this kind is open question OQ-03.

## 9. What each person sees

**Chen and other learners.** The answer to the question, with the evidence and the confidence in words; in May, if they ask again, "the studies I read in March still point the same way, but a newer study found an exception for procedural tasks, and a not-yet-reviewed replication found no advantage in classrooms, so treat this as likely rather than settled"; in late June, "two replications have now failed, so I'm no longer confident spacing helps in every setting."

**Pat (owner).** The goal and its progress; the failed step and the request to renew the library credentials; the investigation's cost; the accepted Gap in the weekly knowledge-model health report.

**Sam (reviewer console).** The full investigation record: plans with costs and trust reads, the failed step, the re-plan, every evidence item with the independence check, every confidence explanation, method-trust updates, the Belief transitions with their thresholds.

## 10. Failure branches

| Branch | Handling |
|--------|----------|
| Fewer than three studies found | the contingent `ask-expert(Sam)` step runs within Sam's attention budget; Sam may decline at no cost, which fails the step and triggers re-planning. |
| A study turns out to be one of R1's included studies | the model-service places it in R1's independence group; it fuses by averaging with e1, and the plan needs further evidence. |
| An excerpt does not say what was claimed | `EvidenceRejected` with the reason; recomputation; integrity evidence against whoever supplied the excerpt reference. |
| Budget exhausted before resolution | `InvestigationAbandoned` with partial findings; the Gap remains open. |
| The qualifying study is mistaken for a refutation | it would add `s` only; the reflection-service's review of the scope reformulation would expose the mismatch; the evidence direction is a correctable classification recorded with its rationale. |

## 11. Postconditions

- C is `(0.600, 0.222, 0.178)` on 21 June, Belief `suspend`, with a pending scope reformulation.
- The Gap has passed through `open → investigating → resolved → open → accepted`, each transition an event with its reason.
- Method trust in `learning-science`: `literature-review` `(0.814, 0.047, 0.140)`, `desk-study` `(0.773, 0.045, 0.182)`.
- Chen's Question answered in March and reopened in June.

## 12. Requirements and design exercised

- **Requirements (Volume 1).** DLA-DIS-001 to DLA-DIS-006 (Gaps as elements, incremental detection, salience, accepted gaps, questions answered by confidence and reopening); DLA-DIS-008, DLA-DIS-009, DLA-DIS-010, DLA-DIS-012 to DLA-DIS-016, DLA-DIS-018, DLA-DIS-019 (methods as trusted planner actions, accepted gaps, re-planning after failure, step records, method-trust feedback, pursuit without prompting, reopening, lifecycle); DLA-EPI-009 (hysteresis); DLA-EPI-010, DLA-EPI-011, DLA-EPI-012 (evidence weighting, the confidence algorithm, dependence); DLA-TRU-017 (method trust); DLA-GOL-012 (dispatch and completion); DLA-REF-002; DLA-INT-005 (saying when it does not know).
- **Ontology.** Chapter 1, sections 1.4.2, 1.5.2–1.5.6; chapter 3, sections 3.3.2, 3.4.1, 3.5.1, 3.5.2; chapter 5, sections 5.2, 5.3.1–5.3.3, 5.4, 5.5.1–5.5.4; chapter 7, sections 7.2, 7.7, 7.9.2.
- **ADD.** Chapter 7, sections 7.3.2, 7.5; chapter 8, sections 8.1.2, 8.1.3, 8.3.1–8.3.4, 8.4.4; chapter 14, OQ-03.
- **Volume 5.** Chapter 5, sections 5.4 and 5.5 (`QuestionRaised`, `QuestionAnswered`, `QuestionReopened`, `GapIdentified`, `GapRevised`, `GapResolved`, `GapAccepted`), section 5.6 (investigation events). **Volume 6.** Chapter 4, section 4.4 (the same computation in PatLang), chapter 6 (planner bindings).
- **Principles and decisions.** AP4, AP5, AP10; ADR-006, ADR-007, ADR-012, ADR-018, ADR-021; ANTI-06 (the goal persisted through the term), ANTI-09 (no Claim exempt from revision).
