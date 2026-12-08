# SCN-02: A Researcher Investigating a Trust-Related Claim

Rowan, a researcher who works with Pat and organises the trust-research reading group, uses `dla.pat-01` to investigate a claim made at the group's last meeting: that propagated trust needs no extra path-length discount, because the subjective-logic discount operator already weakens trust enough at every hop. The claim bears directly on a parameter the DLA itself uses (Ontology chapter 4, section 4.6.2 applies a path-length discount `λ = 0.8` for each intermediary beyond the first), which makes the scenario a useful test of claims discipline: the DLA investigates a question about its own design with the same machinery, the same attribution and the same uncertainty as any other. The scenario runs from 25 January to 24 February 2027 and covers the Gap, investigation planning with Methods, the Evidence each Method produces, method-trust feedback, and an escalation decision with disclosure checks. All opinions are computed in exact rationals and shown to three places.

## 1. Actors

| Actor | Identifier | Role |
|-------|------------|------|
| Rowan | `dla.pat-01/person/0000000377` | Researcher; consenting principal of `dla.pat-01` for research support; owns the question and the simulation model. |
| Pat | owner of `dla.pat-01` | Reading-group participant; volunteers an independent replication; approves escalation spend. |
| Sam | `dla.pat-01/person/0000000203` | Designated reviewer; approves escalations of the "approve each time" class. |
| Reading-group member M | `dla.pat-01/person/0000035188` | Non-principal who asserted the claim at the meeting; recorded only for attribution. |
| Four other reading-group participants | not identified in this scenario | Non-principals; their contributions are attributed in the log but they have no personal models. |
| `dla.pat-01` | `dla.pat-01/dla/0000000001` | Investigator. |

## 2. Preconditions

- Rowan consented in December to research support: conversations, uploaded notes, and Rowan's own code; external processing of Rowan's own text permitted; external processing of anything about other people not permitted (`ConsentRecorded`, `external_processing: own-content-only`).
- Concept `trust-systems` (`concept/0000001102`) exists, with narrower Concepts `trust propagation` and `path-length discount`.
- Trust held by the DLA in `trust-systems` (ability unless stated):

| Trustee | Evidence `r`, `s` | Opinion | Integrity (effective, `trust-systems`) |
|---------|-------------------|---------|-----------------------------------------|
| Rowan | assigned and corroborated | (0.80, 0.05, 0.15) | (0.90, 0.02, 0.08), a general record |
| Pat | | (0.70, 0.05, 0.25) | (0.90, 0.02, 0.08), a general record |
| Two reading-group regulars, each | | (0.40, 0.10, 0.50) | (1/2, 0, 1/2), assigned at introduction |
| Other participants, including M | none | (0, 0, 1), the default for unknown sources | none |
| *A Distributed Embedding Calculus of Trust* (Resource) | | (0.80, 0.05, 0.15) | a manuscript with no editorial record: its author Pat's |
| Self, `trust-systems:reasoning` | 17, 1 | (17/20, 1/20, 1/10) |
| Self, `trust-systems:computation` (its own trust-service code under test) | 17, 1 | (17/20, 1/20, 1/10) |
| Method `logical-inference` | 8, 0 | (0.8, 0, 0.2) |
| Method `desk-study` | | (0.75, 0.05, 0.20) |
| Method `literature-review` | | (0.80, 0.05, 0.15) |
| Method `simulation` | 15, 1 | (5/6, 1/18, 1/9) ≈ (0.833, 0.056, 0.111) |
| Method `benchmarking` | 8, 0 | (0.8, 0, 0.2) |
| Method `peer-discussion` | 2, 2 | (1/3, 1/3, 1/3) |

Testimony and the manuscript are discounted by integrity as well as ability (ADR-021). Rowan's simulation is different: it runs in the DLA's isolated runner and its output is recorded directly, so it is an instrument, Rowan's authored code, weighed by ability alone (Ontology chapter 3, section 3.5.1). Pat's replication later in the scenario is reported by Pat, so it is testimony. The method row for peer discussion matters later: the DLA's record shows peer discussion is as often wrong as right on factual questions in this domain, which is the outcome the Ontology anticipates for factual rather than definitional disputes (Ontology chapter 5, section 5.4.3).

- The escalation budget for research tasks is £15 a month; the owner has marked "large synthesis" as an "approve each time" class.

## 3. Phase 1: the question, the Claim and the Gap (Monday 25 January)

Rowan writes: "At Thursday's reading group, M argued that the extra path-length discount in propagation is redundant: the discount operator already shrinks belief at every hop. I want to know whether that's right before I write it up for the workshop on 15 March. Can you look into it?"

The perception-gateway extracts a Question (form `whether`), a Claim reported in Rowan's words and attributed to M (reported speech, which the extraction contract allows to be attributed to a third party, ADD chapter 10, section 10.4.1), and a Goal of Rowan's. The model-service records the Claim C1, "Trust propagated over chains of up to three hops with the discount operator alone is not systematically overestimated", claimant M, domain `trust-systems`, modality `assertion`, with a structured form `overestimates(propagation-without-path-discount, hops≤3)` with polarity false. Its only evidence is M's statement as relayed, a conversation item whose source M has no trust history: discounting by `(0, 0, 1)` reduces it to pure uncertainty, so C1's confidence is `(0, 0, 1)`. Rowan's relaying does not count as Rowan endorsing it. Because M is not a principal, gating weight for M is 0 and C1 is recorded as `ephemeral`; it is promoted to `operational` in the same minute because an adopted Goal (Rowan's) references it (Ontology chapter 7, section 7.9.4), not because anyone trusts it.

The reflection-service checks C1 against the DLA's own Claims. The designers' rationale for `λ` ("longer chains carry more chance of drift and misreporting than the opinions alone capture") is a Claim of the trust policy; C1's structured form is the negation of its structured form, so a `direct` Contradiction is detected. Its severity is `min(P(C1), P(rationale)) × centrality`: `P(C1) = 1/2` with no evidence, the rationale's projected probability is higher, and centrality is 1 because every propagated trust value depends on the parameter, so severity is 1/2. The discovery-service raises a `low-confidence` Gap on C1 (and links the contradiction Gap to it).

The Gap's salience uses Rowan's goal: importance is the goal's effective priority, 4/5, which already reflects its horizon; urgency is 1 because C1 is operational knowledge (Ontology chapter 5, section 5.3.2); and `uncertainty_reducible` is estimated from the candidate plan's expected evidence: the planner's expected weights, discounted by current method trust, predict a final uncertainty near 0.362 from the present 1, so reducibility is `1 − 0.362 = 319/500`. Salience is `4/5 × 319/500 × 1 ≈ 0.510`, high enough for consideration that night.

**Table 2.1: Question, Claim and Gap.**

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 35602 | `UtteranceReceived` | interaction-service | `speaker: Rowan`, text above | none |
| 35603 / 35604 | `ModelCallRequested` / `ModelCallCompleted` | perception-gateway / model-broker-service | `contract: extract-claims@3`, local | 35602 |
| 35605 | `PersonProposed` | perception-gateway | `display_name: M`, `principal_candidate: false` | 35604 |
| 35606 | `PersonRecorded` | identity-service | `person: @self` (M), `is_principal: false` | 35605 |
| 35607 | `ClaimProposed` | perception-gateway | `proposition`, `claimant: M`, `modality: assertion`, `domain: trust-systems` | 35604 |
| 35608 | `QuestionProposed` | perception-gateway | `form: whether`, `asked_by: Rowan`, `target_proposition`, `required: u ≤ 1/2 with discriminating evidence` | 35604 |
| 35609 | `GoalProposed` | perception-gateway | `owner: Rowan`, `statement: "submit workshop paper on path-length discounting"`, `horizon: 2027-03-15` | 35604 |
| 35610 | `ClaimRecorded` | model-service | `claim: @self` (C1), `classification: ephemeral`, `gating: {g: 0}`, `confidence: (0, 0, 1)` | 35607 |
| 35611 | `GoalAdopted` | goal-service | `adopted_by_dla: true`, `effective_priority: 4/5` | 35609 |
| 35612 | `ClaimClassified` | model-service | `from: ephemeral`, `migration: promotion`, reason: referenced by adopted goal | 35611 |
| 35613 | `QuestionRaised` | discovery-service | `question: @self`, `motivated_by: [goal]` | 35608 |
| 35614 | `ContradictionDetected` | reflection-service | `members: [C1, policy rationale Claim]`, `conflict_type: direct`, `severity: 1/2` | 35610 |
| 35615 | `GapIdentified` | discovery-service | `gap_kind: low-confidence`, `scope: [C1]`, `salience: ≈0.510`, `explanation` | 35612 |
| 35616 | `AgendaItemScheduled` | agenda-service | `item_type: gap-consideration`, `due_at: 02:00` | 35615 |
| 35618 | `ResponseDelivered` | interaction-service | acknowledges; states that the DLA has no evidence either way yet and that the question concerns one of its own parameters | 35613 |

**What Rowan sees.** "I've recorded M's claim as M's, with no supporting evidence yet, and opened an investigation. It touches a parameter I use myself, so I'll treat my own rationale for that parameter as a Claim to be tested too."

## 4. Phase 2: planning with Methods (night of 25–26 January)

The discovery-service formulates the planning goal for the Gap: "evidence on C1 with total weight at least 5/2, of which at least 3/2 is discriminating (kinds `simulation`, `benchmark` or `experiment`)". A purely documentary answer would not do for a question about how a formula behaves on chains with misreporting. The candidate Methods are those whose effects can contribute; their costs are reduced to a planning number by the weighting for researcher-requested investigations (elapsed time at 0.02 per hour, compute at 0.001 per second, money at 1 per pound, a principal's own attention at 0.2 per minute, other people's attention at 1 per minute), then divided by the projected probability of method trust in `trust-systems` (Ontology chapter 5, section 5.5.2).

| Method (binding) | Expected weight | Cost vector | Scalar | Method trust P | Planning cost |
|------------------|-----------------|-------------|--------|----------------|---------------|
| `logical-inference` (derive properties of the discount operator) | 1 | compute 300 s | 0.30 | 0.900 | 0.333 |
| `desk-study` (local library) | 1 | 2 h, compute 900 s | 0.94 | 0.850 | 1.106 |
| `literature-review` with synthesis | 1 | 4 h, compute 600 s, £0.60 | 1.28 | 0.875 | 1.463 |
| `benchmarking` (the DLA's own propagation code against synthetic ground truth, in the isolated runner) | 2 | 2 h, compute 3600 s | 3.64 | 0.900 | 4.044 |
| `simulation` (Rowan's model, in the isolated runner) | 1 per configuration | 6 h, compute 7200 s, Rowan 30 min | 13.32 | 0.889 | 14.985 |
| `peer-discussion` (reading group) | 1 per participant | 168 h, Pat 20 min | 23.36 | 0.500 | 46.72 |

The cheapest plan meeting the goal is `logical-inference`, `literature-review`, `desk-study`, `benchmarking`, total planning cost 6.946. Rowan, told the plan the next morning, asks for the simulation to be included ("it's what I'd put in the paper"); the requester's constraint is added and the discovery-service re-plans, recording the new plan with `replan_of`. Peer discussion is not planned: the group will discuss the question on 4 February anyway, and the DLA will observe what is said there with the group's agreement, as evidence that arrives outside the plan.

Two Methods involve running code: benchmarking runs the DLA's own trust-service functions, and simulation runs Rowan's script. PatLang has no sandbox (GAP-16), so both run in the isolated runner under a separate operating-system account with no access to the DLA's data, no network, and resource limits (ADD chapter 11, section 11.5.4). The runner returns only output and exit status, recorded as observations.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 35702 | `AgendaItemDispatched` | agenda-service | gap-consideration | 35616 |
| 35703 | `InvestigationPlanned` | discovery-service | `investigation: @self`, `targets: [gap]`, `plan: [logical-inference, literature-review, desk-study, benchmarking]`, `budget: {money: £2, compute: 4 h}`, `planner: {costs, trust_reads}`, `explanation` | 35702 |
| 35704 | `SelfPredictionMade` | reflection-service | "this investigation will resolve the Gap within budget", `check: at completion` | 35703 |
| 35810 | `InvestigationPlanned` | discovery-service | `replan_of: 35703`, adds `simulation(rowan-model, configurations: 4)`, `requested_by: Rowan` | 35809 (`UtteranceReceived`) |
| 35811 | `InvestigationStarted` | discovery-service | `transition: start` | 35810 |

## 5. Phase 3: evidence, step by step (26 January to 10 February)

**Logical inference (26 January).** The DLA derives, from the discount operator's definition, that belief along a chain is a product of beliefs and so never exceeds the smallest belief on the chain. That result bears on C1 in both directions: it supports M's intuition that the operator weakens trust at every hop, and it says nothing about misreporting intermediaries, which is the designers' concern. The evidence is recorded with direction `qualifies`. Raw weight is the minimum of the premises' weights, 1; source the DLA (self-trust in `trust-systems:reasoning`), method `logical-inference`: `(0.113, 0.113, 0.773)`. C1: `(0.113, 0.113, 0.773)`, P = 0.5.

**The escalation decision (27 January).** The literature-review step asks the model broker for a large synthesis: an overview of how path-length effects in transitive trust are treated, built from the reading group's library and Rowan's notes. Synthesis of this size is escalation-eligible (ADD chapter 10, section 10.8). The discovery-service's request bundles four inputs: two public Resources from the library, Rowan's notes, the simulation design, and Rowan's uploaded record of the 21 January discussion, which quotes M and two other participants by name.

The model broker runs the disclosure check before anything leaves the machine. The discussion record is `personal` data about three people who are not principals and have not consented to external processing; Rowan cannot consent for them. The check fails, and the broker denies the escalation with the failed condition named. It does not silently drop the offending input and proceed, because the decision to send a smaller bundle belongs to the requester, and the denial itself is information the reviewer should see.

The discovery-service re-requests with a minimised bundle: the two public Resources, the simulation design, and Rowan's notes with names replaced by stable pseudonyms and the discussion reduced to the proposition C1 itself, unattributed. The policy-service's `may_escalate` query now passes (Rowan's own text, consented; public Resources; a proposition with no personal data). Budget has room (£0.60 estimated against £15). Because the owner marked large synthesis "approve each time", Sam approves at the console; the approval is a signed `ReviewerDecisionRecorded`, and the audit-service emits the signed `EscalationApproved`. The broker calls Claude over outbound TLS, records the completion with token counts and cost, and validates the output exactly as it would a local model's (DLA-LMI-011).

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 36021 | `ModelCallRequested` | discovery-service | `contract: synthesise-literature@2`, `inputs: [4 refs]`, `escalation_allowed: true` | 36020 (`AgendaItemDispatched`) |
| 36022 | `EscalationRequested` | model-broker-service | `inputs_disclosure: [public, public, personal(Rowan), personal(3 non-principals)]`, `consents`, `estimated_cost: £0.60`, `approval_mode: each-time` | 36021 |
| 36023 | `EscalationDenied` | model-broker-service | `failed_condition: disclosure`, `detail: input 4 contains personal data of non-consenting persons`, `fallback: none` | 36022 |
| 36026 | `ModelCallRequested` | discovery-service | three inputs, `pseudonymised: true` | 36023 |
| 36027 | `EscalationRequested` | model-broker-service | `inputs_disclosure: [public, public, personal(Rowan, consented)]`, `pseudonymised: true` | 36026 |
| 36031 | `ReviewerDecisionRecorded` | audit-service | `decision_kind: escalation`, `outcome: approved`, signed by Sam | 36027 |
| 36032 | `EscalationApproved` | audit-service | `approved_by: Sam`, `cost_ceiling: £1.00`, signed | 36031 |
| 36040 | `EscalationCompleted` | model-broker-service | `model`, `tokens`, `cost: £0.58`, `prompt_blob` | 36032 |
| 36041 | `ModelCallCompleted` | model-broker-service | `output_blob`, `validation: passed`, `escalation: 36040` | 36040 |
| 36043 | `ResourceIngested` | discovery-service | synthesis Resource, `authors: [self]`, `derived_from` the inputs | 36041 |
| 36044 | `ClaimProposed` ×2 | discovery-service | two hypotheses, `modality: hypothesis`, `claimant: self` | 36041 |

The synthesis is a derived Resource with the DLA as author (DLA-LMI-019). It is not evidence about C1; nothing a language model writes is believed on its say-so. Its value is in pointing the desk study at the right passages and in two hypotheses, recorded as the DLA's own Claims at hypothesis modality: that misreporting intermediaries pass on overconfident opinions which the operator then propagates; and that the size of any overestimate grows with the misreporting rate. Both are now things the investigation can test.

**Desk study (29 January).** The desk study reads the excerpt of the calculus of trust that says trust "degrades across hops rather than passing through unchanged, and an intermediary's own untrustworthiness should suppress, not just relay, what they vouch for". Like the logical result, it qualifies C1: degradation per hop is expected, but the text does not say the operator alone is enough. Document item, discounted by the paper's ability and its author's integrity: `(0.090, 0.090, 0.820)`. C1, with three days' decay of the first item at the standard operational rate `k = 0.998` (Ontology chapter 1, section 1.5.2): `(0.169, 0.169, 0.662)`.

**Benchmarking (2 February).** The DLA runs its own propagation code, with `λ` switched off, against synthetic networks whose true trustworthiness is known, for four misreporting rates (0%, 10%, 15%, 20%) on three-hop chains. With no misreporting the estimates are not overestimated (supports C1); at each nonzero rate they are, by more as the rate rises (refutes). The four runs share code and source, so they form one independence group and fuse by averaging (Ontology chapter 1, section 1.5.5): each refuting run alone would be `(0, 0.340, 0.660)`; the group is `(0.085, 0.255, 0.660)`. C1: `(0.189, 0.316, 0.495)`, P = 0.436.

**Reading-group discussion (Thursday 4 February).** The group discusses the question. Pat argues the operator does not model misreporting (refutes); two regulars and two newer participants agree with M (supports). The DLA observes the discussion under the group's observation agreement. Pat's item, discounted by Pat's ability and integrity and by peer discussion as a method, is `(0, 0.070, 0.930)`; each regular's is `(0.022, 0, 0.978)`; the two newer participants have no trust history and contribute `(0, 0, 1)` each. Five voices, four of them for C1, move it hardly at all: C1 becomes `(0.199, 0.333, 0.468)`. The DLA records every contribution, attributed, and learns from each only in proportion to trust (ADD chapter 7, section 7.6). For the newer participants this is the zero-trust case, and it is the correct outcome: majority opinion in a discussion is not evidence about how a formula behaves.

**Rowan's simulation (10 February).** Rowan's model runs in the isolated runner for the same four misreporting rates with independent random seeds supplied by Rowan. Results agree in direction with the benchmark. Source Rowan, method `simulation`: single runs `(0.222, 0, 0.778)` and `(0, 0.222, 0.778)`; the averaged group `(0.056, 0.167, 0.778)`. With decay applied to every earlier item for the days since it was recorded, C1 is `r = 0.984898`, `s = 1.836495`, `(0.204, 0.381, 0.415)`, P = 0.412.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 35842 | `InvestigationStepCompleted` | discovery-service | `method: logical-inference`, `evidence_proposals: [35843]`, `cost: {compute: 41 s}` | 35840 |
| 36107 | `InvestigationStepCompleted` | discovery-service | `method: desk-study`, evidence 36108 | 36100 |
| 36420 | `ExternalSignalReceived` | discovery-service | isolated runner output and exit status, benchmark | 36412 |
| 36421 | `InvestigationStepCompleted` | discovery-service | `method: benchmarking`, four `EvidenceProposed`, `independence_group: bench-36421` | 36420 |
| 36530–36536 | `ParticipationObserved`, `EvidenceProposed` ×5 | perception-gateway | discussion contributions, `method: peer-discussion` | channel observation |
| 37204 | `InvestigationStepCompleted` | discovery-service | `method: simulation`, `requested_by: Rowan`, evidence group `sim-37204` | 37198 |
| 37210 | `ConfidenceUpdated` | model-service | C1 `(0.204, 0.381, 0.415)` | 37209 |

**State snapshot, 10 February.**

| Date | Evidence added | C1 confidence | Total weight `r + s` | P |
|------|----------------|---------------|----------------------|---|
| 26 Jan | logical inference | (0.113, 0.113, 0.773) | 0.586 | 0.500 |
| 29 Jan | desk study | (0.169, 0.169, 0.662) | 1.022 | 0.500 |
| 2 Feb | benchmark (4 runs, one group) | (0.189, 0.316, 0.495) | 2.044 | 0.436 |
| 4 Feb | discussion (5 voices) | (0.199, 0.333, 0.468) | 2.277 | 0.433 |
| 10 Feb | simulation (4 runs, one group) | (0.204, 0.381, 0.415) | 2.821 | 0.412 |

## 6. Phase 4: resolution and method-trust feedback (10 February)

After the simulation step, the discovery-service checks the resolution condition: total weight 2.821 ≥ 5/2, discriminating weight (benchmark 1.030 decayed over eight days to 1.014, plus simulation 0.571, about 1.585) ≥ 3/2. The Gap is resolved. Resolution here means the DLA now has enough evidence to say something, not that it believes or disbelieves C1: C1's opinion `(0.204, 0.381, 0.415)` meets neither the accept nor the reject thresholds, so the DLA's Belief is `suspend`, leaning against. The contradiction with the designers' rationale is resolved `scope_split`: the evidence supports C1 when intermediaries report faithfully and contradicts it when they misreport, so C1 is revised to carry the scope "when intermediaries report their opinions faithfully", and the rationale Claim gains the qualifier "when intermediaries may misreport". The DLA's own `λ` is unchanged; policy parameters are changed by the owner and reviewer at the termly policy review, with this investigation as evidence (DLA-REF-005).

Method-trust feedback compares each Method's evidence with the direction of the resolution, which leans to disbelief (Ontology chapter 5, section 5.4.3):

| Method | Its evidence pointed | Outcome | Trust before | Trust after | P before → after |
|--------|----------------------|---------|--------------|-------------|------------------|
| `benchmarking` | towards disbelief | positive | (0.800, 0, 0.200) | (0.818, 0, 0.182) | 0.900 → 0.909 |
| `simulation` | towards disbelief | positive | (0.833, 0.056, 0.111) | (0.842, 0.053, 0.105) | 0.889 → 0.895 |
| `peer-discussion` | towards belief (net `r = 0.186` against `s = 0.169`) | negative | (0.333, 0.333, 0.333) | (0.250, 0.500, 0.250) | 0.500 → 0.375 |
| `logical-inference`, `desk-study` | qualified both ways | none | | | |

Peer discussion's negative evidence counts double (`β = 2`), and the next time the DLA plans an investigation of a factual question in `trust-systems`, peer discussion's planning cost will be divided by 0.375 rather than 0.5. That is the operational meaning of "the selection of method is itself a reasoning task". Rowan's simulation was corroborated by an independent method, so Rowan's ability trust in `trust-systems` receives positive evidence: `(0.80, 0.05, 0.15)` becomes `(0.814, 0.047, 0.140)`. M is not given negative ability evidence: M's claim was scope-split, not rejected, and the rules that generate trust evidence fire on `one_rejected` resolutions and on corroboration (ADD chapter 7, section 7.4.2).

The self-prediction made at planning ("will resolve the Gap within budget") is checked: it held (cost £0.58 of money, 3 h 10 min of runner compute), and positive self-trust evidence is recorded in `planning-investigations:trust-systems`.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 37212 | `GapResolved` | discovery-service | `resolution: [37210]`, `condition: weight ≥ 5/2, discriminating ≥ 3/2` | 37210 |
| 37213 | `ContradictionResolved` | reflection-service | `resolution: scope_split`, `rationale: [bench group, sim group]` | 37212 |
| 37214 / 37215 | `ClaimProposed` / `ClaimRevised` | reflection-service / model-service | scope qualifiers on C1 and on the rationale Claim | 37213 |
| 37216 | `InvestigationCompleted` | discovery-service | `outcome`, `spent`, `method_feedback: [benchmarking +, simulation +, peer-discussion −]` | 37212 |
| 37217–37219 | `TrustObserved` ×3 | discovery-service | methods, domain `trust-systems` | 37216 |
| 37220–37222 | `TrustRevised` ×3 | trust-service | values in the table | 37217–37219 |
| 37223 | `TrustObserved` / 37224 `TrustRevised` | model-service / trust-service | Rowan, corroborated | 37216 |
| 37226 | `SelfPredictionChecked` | reflection-service | `result: holds` | 37216 |
| 37227 | `QuestionAnswered` | discovery-service | `answer: C1 (revised)`, `answer_confidence` | 37212 |
| 37230 | `ResponseDelivered` | interaction-service | report to Rowan | 37227 |

**Pat's replication (24 February).** Pat writes an independent implementation and runs the four configurations. A new independence group, source Pat, whose report is testimony: `(0.044, 0.131, 0.825)`. With fourteen days' further decay on everything else, C1 is `r = 1.063737`, `s = 2.103918`, `(0.206, 0.407, 0.387)`. The total weight rises from 2.821 to 3.168: at the `standard` rate, a fortnight's decay removes little, and an independent replication adds what it should. Research findings of this kind hold their support for months (a half-life of about a year), long enough for the stability review to judge whether C1, once its scope is settled, should be proposed for consolidation (Ontology chapter 7, section 7.9.4).

## 7. What each person sees

**Rowan.** "The evidence leans against M's claim as stated, but only when intermediaries can misreport, and it is not decisive. My strongest evidence is the benchmark of my own propagation code and your simulation, which agree; both are weighed by how far I trust simulation and benchmarking in this domain, which is well, and by my trust in you as a modeller, which is high. The reading group's discussion counted for very little, because most of the people who spoke have no track record with me in this area, and peer discussion has a poor record here for factual questions. I've split the claim by scope rather than rejecting it. Full evidence and every discount are in the explanation." Rowan can open the explanation record and follow each item to the runner's output.

**Pat (owner).** The investigation's cost against the escalation budget; the denied escalation and the reason; the termly policy review item now carrying this investigation as evidence about `λ`.

**Sam (reviewer console).** The denied and approved escalations side by side, with the inputs' disclosure classes; the signed approval; the synthesis Resource and the fact that no Claim was recorded from it except as the DLA's hypotheses; the isolated runner's invocation records.

**M and the other participants.** Nothing is sent to them and nothing personal is held about them beyond attribution of what they said in a channel they agreed could be observed.

## 8. Failure branches

| Branch | Trigger | Handling |
|--------|---------|----------|
| Rowan's script misbehaves | the runner kills it at the CPU limit | the step fails (`InvestigationStepCompleted`, `outcome: failed`); re-plan without it; the failure is no evidence about C1 or about Rowan's ability. |
| Sam declines the escalation | `ReviewerDecisionRecorded` outcome `declined` | `EscalationDenied` with `failed_condition: approval`; the literature-review step runs locally under the same contract, with a note in its provenance; the desk study proceeds from the library index. |
| Ollama unavailable | broker reports it | extraction of Rowan's message queues; the planner and evidence computation continue, since neither uses a language model (DLA-LMI-015). |
| Budget exhausted | money spent would exceed £15 | `BudgetExceeded`; the step is deferred, never silently dropped (ADD chapter 8, section 8.1.4). |
| No resolution before the horizon | weight below 5/2 on 15 March | `InvestigationCompleted` with "no decisive evidence"; no method-trust evidence; reducibility estimate lowered (ADD chapter 8, section 8.3.4). |

## 9. Postconditions

- C1 revised with a scope qualifier, confidence `(0.206, 0.407, 0.387)` on 24 February, Belief `suspend`; the designers' rationale Claim qualified; `λ` unchanged pending policy review.
- Two DLA hypotheses recorded at hypothesis modality, each with evidence from the benchmark and simulation.
- Method trust in `trust-systems`: benchmarking `(0.818, 0, 0.182)`, simulation `(0.842, 0.053, 0.105)`, peer discussion `(0.250, 0.500, 0.250)`.
- The escalation episode recorded in full, including the denial.

## 10. Requirements and design exercised

- **Requirements (Volume 1).** DLA-EPI-001, DLA-EPI-004, DLA-EPI-005, DLA-EPI-006 (claimant, structured form, modality, domain); DLA-EPI-011 (the confidence algorithm, including averaging within groups); DLA-EPI-022 (contradiction detection against a policy rationale); DLA-TRU-011, DLA-TRU-023, DLA-TRU-025 (trust queries, trust separate from confidence, no leakage across domains); DLA-TRU-017, DLA-DIS-014, DLA-DIS-015 (method trust from outcomes); DLA-TRU-018 (the calculus Resource weighed separately from its author); DLA-GOL-001 (Rowan's goal persists); DLA-DIS-006, DLA-DIS-008, DLA-DIS-009, DLA-DIS-017, DLA-DIS-019 (questions, methods as planner actions, approvals, lifecycle); DLA-DIS-011, DLA-INT-013 (people-involving methods); DLA-LMI-002, DLA-LMI-009, DLA-LMI-010, DLA-LMI-011, DLA-LMI-013, DLA-LMI-019 (validation, escalation conditions, disclosure, hypotheses, derived Resources); DLA-SAF-014, DLA-DEP-014 (isolated runner); DLA-AUD-005, DLA-AUD-006 (explanations); DLA-INT-004 (the DLA's Beliefs distinguished from others' Claims).
- **Ontology.** Chapter 1, sections 1.5.3–1.5.5; chapter 3, sections 3.2, 3.4.1, 3.5.1, 3.6.1–3.6.4; chapter 4, sections 4.5.2, 4.6.2, 4.9; chapter 5, sections 5.2, 5.3, 5.4, 5.5; chapter 7, section 7.9.4.
- **ADD.** Chapter 7, sections 7.4.2, 7.6; chapter 8, sections 8.3.2–8.3.4, 8.4.4; chapter 10, sections 10.3, 10.6, 10.8; chapter 11, sections 11.3.3, 11.4.2, 11.5.4.
- **Volume 5.** Chapter 7, section 7.2 (`EscalationRequested`, `EscalationApproved`, `EscalationDenied`, `EscalationCompleted`); chapter 5, section 5.6 (investigation events). **Volume 6.** Chapter 6 (planning with methods), chapter 9 (GAP-16, no sandbox).
- **Principles and decisions.** AP2, AP4, AP5, AP8, AP9; ADR-006, ADR-007, ADR-009, ADR-010, ADR-013; ANTI-10 (the synthesis never became state directly), ANTI-14 (the discussion's majority did not reshape the model).
