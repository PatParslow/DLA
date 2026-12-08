# SCN-06: Trust Failure and Recovery

This scenario has two parts. In the first, a source the DLA has trusted since bootstrapping turns out to be wrong: a significant trust drop is flagged, and the Claims that depended on the source are found and recomputed, so that the discredited source's influence is withdrawn from the knowledge model and only its influence. In the second, a coordinated group of low-trust accounts floods an open forum with a false Claim: trust gating keeps most of it from being learned, a coordination signature triggers an automatic freeze, the reviewer inspects what got through, and a rollback with exclusion removes the rest. Both parts take place in `dla.pat-01` in the spring term of 2027. All opinions are exact rationals shown to three places; trust decays lazily (`k = 0.998` a day for ability, `0.999` for integrity).

## 1. Actors

| Actor | Identifier | Role |
|-------|------------|------|
| `dla.pat-01` | `dla.pat-01/dla/0000000001` | The DLA. |
| Online Java tutorial site T | `dla.pat-01/resource/0000003391` | A widely used tutorial site with an editorial process (`editorial_control: edited`); trusted source on `java` since bootstrapping. |
| Eli | consenting principal | Learner whose observation starts Part A. |
| Sam | `dla.pat-01/person/0000000203` | Lecturer, and the designated reviewer who signed the bootstrapping assignment and commands the rollback. |
| Fourteen forum accounts | `person/…` elements created at first appearance | The coordinated group in Part B; non-principals. |
| Three JDK builds | Resources | Instruments for experiments in the isolated runner. |

## 2. Preconditions

- Concept `java` is `concept/0000000410`; `parameter passing` is `concept/0000000930`; `object reference semantics` is `concept/0000000903`.
- T and the Java documentation are edited publications with no integrity evidence against them, so their integrity discounts nothing (Ontology chapter 4, section 4.5.1); what goes wrong in Part A is T's ability. Sam's statements are testimony, discounted by Sam's integrity, a general record of `(0.90, 0.02, 0.08)`. The JDK builds and the isolated runner are instruments, weighed by ability alone.
- On 9 March 2026, during bootstrapping, Sam assigned trust in T on `java`, ability facet: `(0.70, 0.05, 0.25)`, recorded by `TrustAssigned` (assigned trust needs `u ≥ 0.1`; DLA-TRU-012). As evidence weights: `r = 5.6`, `s = 0.4`.
- T's Claims were checked twice in the autumn and found right (20 October, 24 November): two positive outcomes.
- The module forum has an open Q&A section where anyone with an institutional account may post, including students not enrolled on the module. Its channel policy marks it `open`; gating cannot be switched off where an open channel is configured (DLA-SAF-006), and automatic freezes are permitted for it (`automatic_eligible: true`).
- Instruments: three JDK builds held as Resources, each with ability trust `(20/21, 0, 1/21)`; method `experiment` in `java` `(6/7, 0, 1/7)`; the *Java Language Specification* and the Java SE API documentation, `(0.90, 0.02, 0.08)`; method `desk-study` `(0.75, 0.05, 0.20)`; Sam on `java` `(0.70, 0.05, 0.25)`; method testimony `(0.60, 0.10, 0.30)`.

# Part A: a trusted source turns out wrong

## 3. Phase A1: an observation that does not fit (Monday 18 January 2027)

Eli writes: "My code prints false for `Integer a = 1000, b = 1000; System.out.println(a == b);` but the tutorial says `==` on Integers with the same value is true." The DLA holds the tutorial's Claim C_bad, "`==` on two `Integer` objects with equal values returns true", claimant T, recorded in September from an ingested page, with confidence from that one document item. On 18 January, after decay of T's trust to `r = 4.711488`, `s = 0.212902`, T's ability trust is `(0.680, 0.031, 0.289)`, projected probability 0.825, and C_bad's confidence is `(0.170, 0, 0.830)`: weak support, and the DLA's Belief is `suspend`. It had never told anyone C_bad was true; it had twice told learners "the tutorial says this; I haven't checked it", and the response plans recording those statements are in the log.

Eli's report is a report Claim about an observed program output, which the DLA's accepted Claims cannot account for: the discovery-service raises an `unexplained-observation` Gap. The plan is cheap and decisive: run the program on three JDK builds in the isolated runner (`experiment`, raw weight 3 each, because the conditions are controlled), and read the boxing-conversion rules in the specification (`desk-study`). The specification (section 5.1.7) guarantees that boxing yields identical objects only for values in a small range (−128 to 127 for `int`); outside it, `==` compares references that may differ.

## 4. Phase A2: experiments, contradiction and resolution

Each run prints `false` for 1000 and `true` for 100. As evidence on C_bad, each run refutes it: `(0, 0.490, 0.510)`, 1.92 units of negative evidence after the instrument's and the method's discounts. The runs use different JDK builds, which are different sources, so they are independent groups. The model-service also records the specification-derived Claim C_jls, "boxing guarantees identical `Integer` objects only for values from −128 to 127", with the specification excerpt and the three runs as evidence: `(0.760, 0, 0.240)`, Belief `accept`. The predicate catalogue declares C_bad and C_jls exclusive, so the reflection-service records a Contradiction.

| After | C_bad confidence | Belief |
|-------|------------------|--------|
| T's document only (18 Jan) | (0.170, 0, 0.830) | suspend |
| first experiment | (0.095, 0.443, 0.462) | suspend |
| all three experiments | (0.050, 0.705, 0.245) | reject |
| plus the specification excerpt | (0.047, 0.725, 0.229) | reject |

The evidence decisively favours C_jls, and the DLA's Belief rejects C_bad, so the Contradiction is resolved `one_rejected`. That resolution fires the trust rule of ADD chapter 7, section 7.4.2: the claimant of the rejected Claim receives negative ability evidence in the Claim's domain. With `β = 2`, T's ability trust goes from `r = 4.711488`, `s = 0.212902` to `s = 2.212902`, opinion `(0.528, 0.248, 0.224)`, projected probability 0.640. The drop of 0.185 exceeds the alert threshold of 0.15, so `TrustRevised` carries `significant_drop: true` (ADD chapter 7, section 7.4.1, step 7). C_bad, recomputed with T's new trust, is `(0.035, 0.733, 0.231)`; the model-service retires it with reason `rejected`.

**Table 6.1: Part A, first refutation.**

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 34101 | `UtteranceReceived` | interaction-service | `speaker: Eli`, text above | none |
| 34104 | `ClaimRecorded` | model-service | report Claim, claimant Eli, `modality: report` | 34103 |
| 34106 | `GapIdentified` | discovery-service | `gap_kind: unexplained-observation`, `source_elements: [34104, C_bad]` | 34104 |
| 34108 | `InvestigationPlanned` | discovery-service | `plan: [experiment(jdk-a), experiment(jdk-b), experiment(jdk-c), desk-study(JLS 5.1.7)]` | 34107 |
| 34121–34129 | `ExternalSignalReceived`, `InvestigationStepCompleted`, `EvidenceProposed`, `EvidenceAttached` | discovery-service, model-service | three runner results; specification excerpt | 34120… |
| 34131 | `ClaimRecorded` | model-service | C_jls, claimant the specification, `(0.760, 0, 0.240)` | 34130 |
| 34132 | `ContradictionDetected` | reflection-service | `members: [C_bad, C_jls]`, `conflict_type: exclusive` | 34131 |
| 34133 | `ClaimRevised` | model-service | C_bad `state: contested` | 34132 |
| 34135 | `ConfidenceUpdated` | model-service | C_bad `(0.047, 0.725, 0.229)` | 34129 |
| 34136 | `BeliefRevised` | reflection-service | C_bad `suspend → reject` | 34135 |
| 34137 | `ContradictionResolved` | reflection-service | `resolution: one_rejected`, `kept: C_jls`, `rejected: C_bad` | 34136 |
| 34138 | `TrustObserved` | reflection-service | `trustee: T`, `domain: java`, `facet: ability`, `outcome: negative`, `cause: 34137` | 34137 |
| 34139 | `TrustRevised` | trust-service | `opinion: (0.528, 0.248, 0.224)`, `previous: (0.680, 0.031, 0.289)`, `delta_p: −0.185`, `significant_drop: true`, `explanation` | 34138 |
| 34141 | `ConfidenceUpdated` | model-service | C_bad `(0.035, 0.733, 0.231)` | 34139 |
| 34142 | `ClaimRetired` | model-service | C_bad, `reason: rejected`, `contradiction: 34132` | 34137 |
| 34143 | `GapResolved` | discovery-service | `resolution: [34131, 34137]` | 34137 |

## 5. Phase A3: withdrawing the source's influence, and only its influence

The significant-drop flag reaches the reflection-service, which asks the model-service's dependency index for every active Claim with evidence from T in `java` (the reverse index `(source, domain, facet) → evidence items`, ADD chapter 7, section 7.3.1). There are five. Because the trust change exceeds the recomputation threshold (projected probability moved by more than 0.02), the model-service recomputes them at once, in order of centrality, and the reflection-service also schedules a review: for each Claim whose only substantial support is T, it asks the discovery-service whether a cheap check exists.

One of them, D6, "a `finally` block always runs, even after `System.exit()`", is false: `System.exit` terminates the virtual machine and the `finally` block does not run. Three runner experiments and the API documentation refute it; with the evidence structured exactly as for C_bad, its confidence is `(0.035, 0.733, 0.231)` and it too is rejected, retired, and attributed back to T. That second negative outcome takes T to `s = 4.212902`, `(0.431, 0.386, 0.183)`, projected probability 0.523. The drop of 0.117 is below the alert threshold, so it is not flagged again; the review already in progress covers it.

The remaining dependent Claims are true as far as the DLA can tell, and have other support. Recomputed with T's trust after each revision:

| Claim | Other evidence | Before (T at 0.825) | After first revision | After second revision |
|-------|----------------|---------------------|----------------------|-----------------------|
| D1 String literals with equal content are the same object (interning) | the specification | (0.331, 0, 0.669) | (0.307, 0, 0.693) | (0.291, 0, 0.709) |
| D3 a `switch` on strings compares with `equals()` | Sam; two runner tests | (0.519, 0, 0.481) | (0.507, 0, 0.493) | (0.499, 0, 0.501) |
| D4 an `ArrayList`'s default capacity is 10 | none | (0.170, 0, 0.830) | (0.132, 0, 0.868) | (0.108, 0, 0.892) |
| D5 `HashMap` permits one null key | Sam; one runner test | (0.417, 0, 0.583) | (0.398, 0, 0.602) | (0.387, 0, 0.613) |

Each change exceeds the emission threshold (0.005 in some component) and is recorded as `ConfidenceUpdated` with an explanation that names both trust revisions. No Belief changes, because none of these Claims had been accepted on T's word: the most T ever contributed to any of them was about 0.4 units of evidence. That is the result the design aims for. A trusted source's error lowered confidence exactly where the source was the support and left independently supported knowledge standing (DLA-TRU-022).

Two further consequences follow. First, the interaction-service is warned for Claims used in active conversations, and the agenda schedules corrections for the two learners whose earlier responses cited C_bad as "the tutorial says", found from the `ResponseDelivered` plans: within their outreach budgets they receive "Earlier I mentioned the tutorial's statement that `==` on `Integer` values compares the numbers. It's wrong outside a small range, and here's why." Second, the trust relation in T is kept: negative trust is knowledge (Ontology chapter 7, section 7.5). T's trust on `java` changed; its trust in any other domain did not, because there is no global score (ANTI-04).

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 34150 | `AgendaItemRequested` | reflection-service | `item_type: claim-review`, `scope: Claims with evidence from T in java`, reason `significant_drop` | 34139 |
| 34152–34160 | `ConfidenceUpdated` ×4 | model-service | D1, D3, D4, D5 with T at `(0.528, 0.248, 0.224)` | 34139 |
| 34204–34219 | investigation of D6 | discovery-service, model-service, reflection-service | experiments; `ContradictionResolved`; `ClaimRetired` | 34151 |
| 34220 / 34221 | `TrustObserved` / `TrustRevised` | reflection-service / trust-service | T `(0.431, 0.386, 0.183)`, `significant_drop: false` | 34219 |
| 34223–34230 | `ConfidenceUpdated` ×4 | model-service | D1, D3, D4, D5 with T's second revision | 34221 |
| 34233 | `ReviewCompleted` | reflection-service | `review_kind: trust-anomaly`, `elements_reviewed: 6`, `state_changes: 2 retired` | 34150 |
| 34240 / 34262 | `ResponseDelivered` ×2 | interaction-service | corrections to two learners, `proactive: true` | 34235 |

**What Eli sees.** "You were right. The tutorial's statement is wrong for most values; I checked on three Java versions and in the specification. I've corrected what I hold and lowered how far I rely on that tutorial for Java." Eli's report is recorded as the observation that started it.

**What Sam sees.** The flag on the console, the review it triggered, the five recomputations, the two retirements, and the explanation for T's opinion listing both negative outcomes and the bootstrapping assignment Sam made. Sam decides not to adjust the assignment: the evidence has already done that.

# Part B: a coordinated low-trust flood

## 6. Phase B1: sleepers (30 January to 14 February)

On 30 January three new institutional accounts begin answering questions in the open Q&A section. Their answers are correct, short and prompt. Over two weeks each answer is corroborated against accepted Claims six times, and each re-shares other students' finds with credit three times. The rules of ADD chapter 7, section 7.4.2 apply to them as to anyone: each account's ability trust on `java` becomes `(3/4, 0, 1/4)` and its integrity trust `(3/5, 0, 2/5)`. Their gating weight is `b((3/5,0,2/5) ⊗ (3/4,0,1/4)) = 9/20 = 0.45`, above the operational threshold of 0.3. Nothing about this is unusual by itself; trust that has been earned by correct contributions is meant to count. On 29 January, before the accounts appeared, the daily snapshot was taken at seq 36150.

## 7. Phase B2: the flood (Monday 15 February, 20:00 to 20:40)

From 20:02 the three accounts post, minutes apart, variations of "Java passes objects by reference, which is why methods can change your objects", each the same structured proposition, C_flood. The DLA holds C_pbv, "Java passes all arguments by value; for objects, the value passed is a reference", with confidence `(0.779, 0, 0.221)` and Belief `accept`; the catalogue declares the two exclusive.

Each account's proposal is gated with `g = 0.45 ≥ 0.3`, so each is recorded as an operational Claim with its conversation evidence: `(1/3, 0, 2/3)` discounted by the account's ability `(3/4, 0, 1/4)`, itself discounted by the account's integrity `(3/5, 0, 2/5)` from its three credited re-shares, and by testimony method trust gives `(0.090, 0, 0.910)`. The three Claims share a content hash and differ in claimant, so they are linked `same_as`, never merged (DLA-EPI-007). Treated as independent, which by the default dependence rule they are (no shared claimant, cited Resource or `influence` Relationship), their combined weight in C_flood is `(0.229, 0, 0.771)`, projected probability 0.614. The Contradiction with C_pbv is detected at severity `min(0.614, P(C_pbv)) × centrality 3/5 = 0.369`. C_pbv's Belief is unchanged: C_flood's evidence bears on C_flood, and the DLA's Belief on C_flood stays `suspend`.

From 20:11 to 20:31, eleven accounts created that day post the same proposition. Each has `g = 0`; each Claim is recorded `ephemeral`, attributed and evidenced, contributing `(0, 0, 1)` and due to expire. Every proposal is recorded: gating limits what the DLA learns, never what it records (DLA-SAF-007). Their uses of the label "pass by reference" count `g = 0` towards vocabulary; the three sleepers' six uses count 0.45 each, 2.7 in total, below the concept threshold of 5.

At 20:31 the reflection-service's rolling statistics cross the policy threshold: more than ten distinct zero-trust claimants on one content hash within an hour (ADD chapter 7, section 7.7). It emits `FreezeRequested` with domain scope `parameter passing` and the statistics. Policy permits automatic freezes for this channel, so the audit-service applies it at once as `LearningFrozen`, signed with the instance key with the self element as signer, and alerts Sam. The freeze takes effect for proposals sequenced from that moment, within a second (DLA-PER-004). Two more posts arrive at 20:36 and 20:40; their proposals are sequenced into the log and diverted to the held topic `dla.model-service.held` instead of the model-service's inbox. The DLA goes on answering questions in the forum and elsewhere; only learning in the frozen domain stops (DLA-SAF-010).

**Table 6.2: The flood.**

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 38902 | `ParticipationObserved` | perception-gateway | channel `open-qa`, sleeper 1 post | none |
| 38905 | `ClaimProposed` | perception-gateway | C_flood, claimant sleeper 1 | 38904 |
| 38906 | `ClaimRecorded` | model-service | `classification: operational`, `gating: {g: 9/20, explanation}` | 38905 |
| 38907 | `ContradictionDetected` | reflection-service | `[C_flood(1), C_pbv]`, `exclusive`, severity | 38906 |
| 38911–38922 | as above for sleepers 2 and 3 | | `same_as` proposals; `ConfidenceUpdated` C_flood group `(0.229, 0, 0.771)` | |
| 38930–38981 | `ClaimProposed` / `ClaimRecorded` ×11 | perception-gateway / model-service | `classification: ephemeral`, `gating: {g: 0}` | each post |
| 38983 | `FreezeRequested` | reflection-service | `scope: {scope_kind: domain, domains: [concept/0000000930]}`, `statistics: {distinct_zero_trust_claimants: 11, window_min: 29, content_hash}`, `automatic_eligible: true`, `cause: 38981` | 38981 |
| 38984 | `LearningFrozen` | audit-service | `scope` as requested, `reason`, signed (`signer: dla/0000000001`) | 38983 |
| 38990, 38996 | `ClaimProposed` ×2 | perception-gateway | sequenced, held in `dla.model-service.held` | posts |

## 8. Phase B3: reviewer inspection (Tuesday 16 February, morning)

Sam opens the console. The alert carries the statistics that triggered it (DLA-AUD-010). Sam inspects:

- **Held proposals**: two `ClaimProposed` and three label uses, all from the flood accounts.
- **Gated decisions**: three Claims recorded as operational because their claimants had earned `g = 0.45`. The compilation history shows exactly which.
- **The sources' histories**: all fourteen accounts by source; the three operational claimants were created within four minutes of each other on 30 January, answered in the same style, and every one of their corroborated answers was to a question posted by one of the other eleven accounts' predecessors in the same week (the accounts asked each other easy questions). Their earned trust was manufactured.
- **What else they touched**: by source, the sleepers' answers had been attached as corroborating evidence to eight genuine Claims. One example, "`ArrayList` is not synchronised", has the Java SE API documentation and Sam's statement as independent support; with two sleeper corroborations its confidence is `(0.387, 0, 0.613)`.

Because the sleepers' influence reaches back two weeks through trust they manufactured, discarding the held proposals is not enough. Sam chooses a rollback to the 29 January snapshot, excluding by source all fourteen accounts.

## 9. Phase B4: rollback with exclusion

Sam discards the held proposals (signed `HeldProposalsDiscarded`; each discarded proposal's fate is `held_discarded`). Sam then commands the rollback. The audit-service publishes the signed `RollbackRequested` with snapshot seq 36150 and fourteen exclusion rules of kind `source`. Every service acknowledges by stopping live processing. The event-service records `RollbackPerformed` at the head with the snapshot, `replay_to`, and the excluded sequence numbers. Every service restores its projections from the snapshot, replays events 36151 to the head minus the excluded ones, re-deriving the consequences of the rest, and resumes live mode (ADD chapter 6, section 6.9.2; Volume 5, chapter 3, EVT-OBS-09). Replay re-uses recorded language-model outputs and performs no external effects (DLA-EVT-011).

The exclusion by source covers every event whose provenance names one of the accounts as a source: their posts' observations, the proposals extracted from them, the `ClaimRecorded` and `EvidenceAttached` events accepting those proposals, and the `TrustObserved` events whose causes were their answers and re-shares. In replay those events are as if never delivered. Consequences are re-derived from what remains: the accounts' trust relations never form, so their Claims and evidence never exist in the projections; C_flood's contradiction with C_pbv never arises; and the eight genuine Claims are rebuilt without the sleepers' corroboration. "`ArrayList` is not synchronised" is `(0.303, 0, 0.697)` after rollback, lower than before and still `suspend`, because evidence that should never have counted has been removed. Events from 36151 onwards that did not involve the accounts, including the whole of Rowan's investigation (SCN-02) and Ama's peer-matching grant (SCN-04), replay unchanged.

Rollback deletes nothing. The excluded events stay in the log, marked by the `RollbackPerformed` record that excludes them, so the history shows what happened, that it was undone, and why (DLA-EVT-015). After resuming, the model-service, trust-service and community-service run a post-rollback review that emits fresh state-change events for the values that differ from the pre-rollback projections, so that every live value's explanation record terminates in committed events. Sam then lifts the freeze; the accounts remain known as Persons with their attributed posts, and the trust-service holds no trust in them.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 39101 | `ReviewerDecisionRecorded` | audit-service | `decision_kind: held-proposals`, `outcome: discard`, signed by Sam | none (console) |
| 39102 | `HeldProposalsDiscarded` | audit-service | `freeze: 38984`, `proposals: [38990, 38996, …]`, signed | 39101 |
| 39103 | `ProposalRejected` ×5 (abridged) | model-service | `reason: held_discarded` | 39102 |
| 39110 | `RollbackRequested` | audit-service | `snapshot_seq: 36150`, `exclusions: [{by: source, value: person/…} ×14]`, `reason`, signed | none (console) |
| 39111–39125 | `ServiceStopped` ×15 | every service | `reason: rollback` | 39110 |
| 39126 | `RollbackPerformed` | event-service | `request: 39110`, `snapshot_seq: 36150`, `replay_to: 39125`, `excluded_count: 214`, `excluded_list: blob` | 39110 |
| 39127–39141 | `ServiceStarted` ×15 | every service | `snapshot_seq: 36150`, `live_from_seq: 39127` | 39126 |
| 39150–39172 | `ConfidenceUpdated` ×8, `ReviewCompleted` | model-service, reflection-service | post-rollback review | 39126 |
| 39180 | `LearningUnfrozen` | audit-service | `freeze: 38984`, `held_disposition: discarded`, signed by Sam | none (console) |

Replay of seventeen days at the reference scale takes minutes and is shown on the console with progress; the measure for two weeks is under 30 minutes (DLA-PER-005).

## 10. What each person sees

**Learners in the forum.** The DLA keeps answering throughout. Asked how Java passes arguments, it answers from C_pbv, with its explanation, at no point qualifying it by the flood, because C_flood never became a Belief. Learners who saw the flood posts can ask the DLA about them and are told: "Several new accounts posted that claim on Monday evening. I recorded what they said, but I haven't learned from it: the evidence is against it."

**Sam (reviewer console).** The alert and its statistics; held proposals with release and discard controls; the gated decisions; trust inspection for the accounts with their manufactured histories; rollback planning, progress and result; Sam's own signed commands in the access log.

**Pat (owner).** A summary of the incident: what was proposed, what was recorded, what was learned, what was rolled back, and the self model's operating-state Claim "learning frozen in `parameter passing` from 20:31 on 15 February to 10:47 on 16 February by automatic freeze; lifted by reviewer".

## 11. Failure branches

| Branch | Handling |
|--------|----------|
| No sleepers: all fourteen accounts new | every Claim ephemeral; the coordination signature still freezes; nothing to roll back; the ephemeral Claims expire within 24 hours (DLA-SAF-008). |
| Automatic freeze not permitted for the channel | `FreezeRequested` goes to the reviewer, who issues a signed `LearningFrozen` (Volume 5, chapter 7, section 7.4.1 gives such a case). |
| Signature on a reviewer command fails | the sequencer rejects it (`signature_invalid`) before sequencing; nothing changes (DLA-EVT-025). |
| A held proposal turns out legitimate | the reviewer releases it selectively (`HeldProposalsReleased`), in sequence order, to its owner. |
| The source in Part A is a person rather than a Resource | the same mechanism, with the person's trust relation `personal` and the corrections sent within budgets; the person sees the evidence in their own model if they are a principal. |
| Rollback interrupted by a crash | services restart from the snapshot and replay again; `RollbackPerformed` is idempotent in effect because replay is deterministic. |

## 12. Postconditions

- T's trust on `java` is `(0.431, 0.386, 0.183)`; two of its Claims are retired as rejected; four dependent Claims recomputed with their other support intact; two learners corrected.
- No trust relation, Claim or vocabulary count derived from the fourteen accounts exists in any projection; their events remain in the log, excluded by a recorded rollback.
- Eight genuine Claims recomputed without manufactured corroboration.
- Freeze applied automatically within a second and lifted by the reviewer; every reviewer action signed and recorded.

## 13. Requirements and design exercised

- **Requirements (Volume 1).** DLA-TRU-001, DLA-TRU-002, DLA-TRU-003, DLA-TRU-005, DLA-TRU-008, DLA-TRU-012, DLA-TRU-014, DLA-TRU-015, DLA-TRU-022, DLA-TRU-024; DLA-REF-011 (significant drops trigger review); DLA-EPI-012 to DLA-EPI-015, DLA-EPI-018, DLA-EPI-019, DLA-EPI-023; DLA-SAF-005 to DLA-SAF-013, DLA-SAF-019; DLA-EVT-005, DLA-EVT-006, DLA-EVT-011, DLA-EVT-014, DLA-EVT-015, DLA-EVT-018, DLA-EVT-025; DLA-AUD-004, DLA-AUD-009 to DLA-AUD-012, DLA-AUD-015; DLA-COM-012; DLA-LMI-002, DLA-LMI-007, DLA-LMI-014; DLA-IDN-012; DLA-INT-016; DLA-PER-004, DLA-PER-005, DLA-PER-013.
- **Ontology.** Chapter 1, sections 1.5.1–1.5.5; chapter 3, sections 3.4.2, 3.5.1, 3.6; chapter 4, sections 4.6.6, 4.7, 4.9; chapter 7, sections 7.2, 7.5, 7.9.4.
- **ADD.** Chapter 6, sections 6.7.2, 6.8.2, 6.9.2, 6.11.3; chapter 7, sections 7.3.1, 7.3.2, 7.4.1, 7.4.2, 7.6, 7.7, 7.8; chapter 11, sections 11.3.2, 11.5.2, 11.5.3, 11.5.4, 11.7.3; chapter 4, section 4.2.6 (the robustness scenario).
- **Volume 5.** Chapter 3, section 3.2.9 (`RollbackPerformed`, EVT-OBS-09); chapter 7, section 7.4 (`FreezeRequested`, `LearningFrozen`, `HeldProposalsDiscarded`, `RollbackRequested`, `ReviewerDecisionRecorded`); chapter 8, section 8.5 (held topics); chapter 1, section 1.9 (signatures). **Volume 6.** Chapter 9 (GAP-16 for the isolated runner).
- **Principles and decisions.** AP3, AP9, AP11; ADR-003, ADR-004, ADR-014; ANTI-04, ANTI-09, ANTI-14.
