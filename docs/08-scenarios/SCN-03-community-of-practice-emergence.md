# SCN-03: A First-Year Programming Peer Group Becomes a Community of Practice

This scenario follows the first-year study group of the module CS1OOP from its first interactions in October 2026 to March 2027, event by event, as `dla.pat-01` sees it. Volume 7, chapters 5 and 6 describe the same group as a worked example of detection and of Community-of-Practice support; this scenario supplies the event sequence, the computed opinions with decay applied, the vocabulary gating that turns a phrase into a Concept, the split and later re-absorption of a sub-group, and the protections for people who never consented to be modelled. Nothing in it rests on a membership list: the Community is a pattern the DLA infers, and keeps inferring, from what people do.

## 1. Actors

| Actor | Identifier | Status |
|-------|------------|--------|
| Ama | `dla.pat-01/person/0000000214` | Consenting principal; consented to community modelling. |
| Chen | `dla.pat-01/person/0000000221` | Consenting principal; peer explainer from week 1. |
| Dara | `dla.pat-01/person/0000000224` | Consenting principal; organises the group's sessions. |
| Ben | `dla.pat-01/person/0000000219` | Consenting principal; joins in spring. |
| Eli | consenting principal of `dla.pat-01` | Newcomer from week 9. |
| p4, p5 | consenting principals, referred to here by their window labels | Other learners who consented. |
| n1, n2, and others | pseudonymous nodes only | Students in the channel who have not consented; never modelled individually. |
| `dla.pat-01` | `dla.pat-01/dla/0000000001` | Observer, and from week 11 a supporter within agreed limits. |

Weeks are teaching weeks of the module's channel: weeks 1–10 run from 12 October to 18 December 2026, and weeks 11–20 from 11 January 2027. The three weeks between are a declared break, which the community-service does not count as unmatched windows (Volume 7, chapter 5, section 5.7.2).

## 2. Preconditions

- The module forum is an observed channel under the convenor's agreement, recorded as `ConsentRecorded` (seq 12210) with the community notice shown to every participant: the DLA observes the forum, models only consenting learners individually, and treats everyone else in aggregate or pseudonymously (ADD chapter 9, section 9.5.4).
- The interfaces lab's shared channel, used by the Friday lab groups, is a second observed context under the lab tutor's agreement (`ConsentRecorded`, seq 12234), with the same notice. Community detection runs separately for each context (Volume 7, chapter 5, section 5.2).
- Learners who consented to community modelling: Ama, Chen, Dara, p4, p5 at the start; Eli and Ben later. Each consenting learner holds the onboarding-assigned integrity trust `(1/2, 0, 1/2)` in `general` (SCN-01).
- The DLA's ability trust in each principal as a source on `recursion` (`concept/0000000880`), from the fate of their checked statements: Ama `(4/7, 1/7, 2/7)`, Chen `(5/8, 1/8, 1/4)`, Dara `(3/5, 0, 2/5)`, p4 `(1/2, 0, 1/2)`, p5 `(2/5, 1/5, 2/5)`. Non-principals and Eli: `(0, 0, 1)`.
- Gating weight `g = b(integrity ⊗ ability)` (Ontology chapter 4, section 4.9): Ama 2/7 ≈ 0.286, Chen 5/16 ≈ 0.313, Dara 3/10, p4 1/4, p5 1/5, everyone else 0.
- Community policy `community-policy@2`: detection after three consecutive matched windows with at least three participants; cohesion from windows as evidence; `is_cop` by the weakest-element rule of Volume 7, chapter 6, section 6.1.3; support behaviours enabled at `b ≥ 1/2` and `u ≤ 1/3`; both opinions decayed at the operational-Claim rate (`k = 0.99` a day, `0.99⁷` a window) before each window's evidence is added.
- Concept policy `concept-policy@1`: a label becomes a proposed Concept when its gated usage count reaches 5 and at least 3 labellers with `g > 0` have used it (Ontology chapter 2, section 2.1.4.2).

## 3. Phase 1: windows and detection (weeks 1 to 3)

Each Sunday night the agenda dispatches a `community-window` item. The community-service builds the week's interaction graph from Activity and Relationship events and `ParticipationObserved` observations (edge weight: half interaction density, a quarter shared objects, a quarter shared tools, Volume 7, chapter 5, section 5.3.4), clusters it deterministically by greedy modularity agglomeration (GAP-15 notes that PatLang has no clustering library, so the community-service carries its own), and matches clusters to earlier candidates by participant overlap and domain similarity.

In week 1 the cluster {Ama, Chen, Dara} appears around the first recursion exercise. In week 2 it recurs with p4 (overlap 3/4). In week 3 it recurs again; a second cluster {p5, n1, n2} also appears, about revision timetables, and lapses two windows later. At the close of week 3 the first candidate has persisted for three windows with at least three participants, so the community-service proposes it and accepts it.

Cohesion takes each matched window as one unit of positive evidence, decayed at the `volatile` rate for community state, `0.99⁷` per window: after three windows `r = 1 + 0.99⁷ + 0.99¹⁴` (quantised), giving `(0.583, 0, 0.417)`. Without decay it would be `(3/5, 0, 2/5)`, the figure Volume 7 quotes. `is_cop` starts at `(0, 0, 1)`: no Community-of-Practice evidence has been assessed yet.

**Table 3.1: Detection events (close of week 3, Sunday 1 November).**

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 19897 | `AgendaItemDispatched` | agenda-service | `item_type: community-window`, `target: channel cs1oop-forum` | 19896 |
| 19902 | `CommunityProposed` | community-service | `principals: [Ama, Chen, Dara, p4]`, `pseudonymous_count: 0`, `windows: 3`, `signals`, `domain: [recursion, linked-lists]`, `channel_consent: event/0000012210` | 19897 |
| 19904 | `CommunityDetected` | community-service | `community: @self`, `phase: emerging`, `cohesion: (0.583, 0, 0.417)`, `is_cop: (0, 0, 1)`, `related_organisations: [CS1OOP]`, `explanation` (windows 1–3, clusters, internal weight shares, thresholds) | 19902 |
| 19906 | `ParticipationRevised` | community-service | `participation: @self`, `participant: Chen`, `mode: contributor`, `mode_opinion: (2/5, 1/5, 2/5)` | 19904 |
| 19909 | `ParticipationRevised` | community-service | Ama, `peripheral` | 19904 |
| 19911 | `ParticipationRevised` | community-service | Dara, `peripheral` | 19904 |
| 19913 | `ParticipationRevised` | community-service | p4, `peripheral` | 19904 |
| 19915 | `RoleInferred` | identity-service | `holder: Chen`, `role: peer explainer`, `context: community/0000019904`, `opinion`, `recognised_by: [Ama, Dara]` | 19914 (role evidence) |
| 19916 | `AgendaItemCompleted` | community-service | `item: 19897`, `cost` | 19897 |

One element per kind per event (EVT-ENV-13) is why each Participation has its own `ParticipationRevised`. Chen's mode opinion comes from the three windows since the mode was assigned: two consistent with `contributor`, one not, so `r = 2`, `s = 1` and `(2/5, 1/5, 2/5)`: thin evidence, and reported as thin. (Volume 7, chapter 5, section 5.4.2 describes the same counts but gives `(0.500, 0.167, 0.333)`, which corresponds to `r = 3`, `s = 1`.)

**Non-principal protection at detection.** The p5–n1–n2 cluster was a candidate for two weeks. Nothing about n1 or n2 was recorded outside the window computations and the aggregate count; when the candidate lapsed, nothing remained but the count. The detected Community's explanation record lists node labels for principals and anonymous counts for everyone else.

**What the learners see.** Ama, Chen and Dara each see in their open learner model: "I think you take part in a group working on recursion and linked lists with Chen and Dara (since week 1). Evidence: you posted in the same threads in three weeks and answered each other's questions." Each can contest it (ADR-017). p5 sees nothing yet.

## 4. Phase 2: attribution, trust evidence and a split (weeks 4 and 5)

In week 4, Dara posts a link to an online visualiser that draws Java objects and references as boxes and arrows. Ama re-shares it in the module-wide forum, crediting Dara ("Dara found this, it's great for the linked-list exercise"). The DLA records both acts as Activities with `shared_with` Relationships, the second with `credited: Dara`. The trust rules of ADD chapter 7, section 7.4.2 then produce two pieces of trust evidence: Ama's re-share with credit is positive integrity evidence for Ama in `general`, taking the assigned `(1/2, 0, 1/2)` to `(3/5, 0, 2/5)`; and Dara's find being passed on is positive ability evidence for Dara in the role domain `explorer`, from nothing to `(1/3, 0, 2/3)`. This is the attribution pattern of Ontology chapter 2, section 2.2.3 in a real group: everyone who sees Ama's credit learns something about the relationship as well as about the resource. Had Ama re-shared without credit, observers in the wider forum would have attributed the find to Ama, and the DLA would have recorded no evidence about Dara at all.

In weeks 2 to 4 a second pattern also appears: on Fridays, Ama, Chen and Dara work on the interfaces lab with two students who have not consented. Their work happens in the lab's own channel, a separate observation context, where the five form a cluster in each of those windows. At the close of week 4 (Sunday 8 November) the community-service proposes it and records a new Community, the "interfaces crew" (`community/0000021098`), created by `CommunityDetected` with cohesion `(1/2, 1/10, 2/5)` and `is_cop` `(1/5, 1/10, 7/10)` (Volume 5, chapter 6, section 6.4.2). It is not a split of the study group. The forum context still shows the study group with Ama, Chen, Dara and p4, and the lab context shows the crew. Ama, Chen and Dara belong to both, each with a Participation in each, because detection runs per context. Overlap within a single context remains open question OQ-04.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 20302 | `ActivityStarted` | perception-gateway | Dara's post, `activity_type: discussion` | observation |
| 20303 | `ResourceIngested` | perception-gateway | the visualiser page, `uploaded_by: Dara` | 20302 |
| 20311 | `RelationshipProposed` / 20312 `RelationshipChanged` | perception-gateway / model-service | `shared_with(Ama → module forum)`, `attributes: {credited: Dara}` | 20310 |
| 20313 | `TrustObserved` | model-service | `trustee: Ama`, `facet: integrity`, `domain: general`, `outcome: positive`, `cause_kind: credited re-share` | 20312 |
| 20314 | `TrustObserved` | model-service | `trustee: Dara`, `domain: role:explorer`, `facet: ability`, `outcome: positive` | 20312 |
| 20315 / 20316 | `TrustRevised` ×2 | trust-service | Ama `(3/5, 0, 2/5)`; Dara `(1/3, 0, 2/3)` | 20313 / 20314 |
| 21096 | `CommunityProposed` | community-service | lab context `channel_consent: 12234`, `principals: [Ama, Chen, Dara]`, `pseudonymous_count: 2`, `labels: ["interfaces crew"]` | 21094 |
| 21098 | `CommunityDetected` | community-service | `community: @self`, `phase: emerging` | 21096 |

## 5. Phase 3: Community-of-Practice evidence, repertoire and the move to active (weeks 4 to 8)

From week 4 the community-service assesses Community-of-Practice character each window: domain coherence `D`, engagement `E` and repertoire `P`, and records one unit of evidence according to the weakest of the three: positive if `min ≥ 1/2`, negative if `min < 1/4`, nothing in between (Volume 7, chapter 6, section 6.1.3). The values of `D`, `E` and `P` are Volume 7's (Table 6.1). The opinions below include the per-window decay the policy specifies; the undecayed counts are given alongside.

| Week | min(D, E, P) | Evidence | `is_cop` with decay | Undecayed |
|------|--------------|----------|---------------------|-----------|
| 4 | 0.05 | negative | (0.000, 0.333, 0.667) | (0, 1/3, 2/3) |
| 5 | 0.12 | negative | (0.000, 0.491, 0.509) | (0, 1/2, 1/2) |
| 6 | 0.35 | none | (0.000, 0.474, 0.526) | (0, 1/2, 1/2) |
| 7 | 0.62 | positive | (0.214, 0.359, 0.427) | (1/5, 2/5, 2/5) |
| 8 | 0.66 | positive | (0.352, 0.285, 0.364) | (1/3, 1/3, 1/3) |
| 9 | 0.48 | none | (0.342, 0.277, 0.380) | (1/3, 1/3, 1/3) |
| 10 | 0.63 | positive | (0.444, 0.225, 0.331) | (3/7, 2/7, 2/7) |
| 11 | 0.67 | positive | (0.517, 0.187, 0.296) | (1/2, 1/4, 1/4) |
| 12 | 0.69 | positive | (0.572, 0.159, 0.269) | (5/9, 2/9, 2/9) |

Repertoire is the late element. In weeks 4 and 5 the group has no gated vocabulary of its own. In week 5 Dara starts saying "print the boundary" for the habit of printing the values at a recursive call's base case to check it; Chen picks it up; by week 7 Ama, p4 and two non-principals use it too. Vocabulary convergence is trust-gated: each use counts its user's `g`, so the label's gated count after week 7 is 1649/560 ≈ 2.945 from 12 raw uses, four of them by people with `g = 0`. That is enough for the label to count as converged vocabulary in the repertoire measure, which looks at the share of a community's gated vocabulary that is its own, and the week-7 repertoire score passes 1/2. It is not yet enough to become a Concept.

| Week | Uses (labeller) | Raw uses | Gated count | Labellers with `g > 0` |
|------|-----------------|----------|-------------|------------------------|
| 5 | Dara, Chen | 2 | 49/80 ≈ 0.613 | 2 |
| 6 | Dara, Ama, Chen, n1 | 6 | 423/280 ≈ 1.511 | 3 |
| 7 | Dara, Ama, Chen, p4, n2, Ama | 12 | 1649/560 ≈ 2.945 | 4 |
| 8 | Ama, Chen, Dara, p4 | 16 | ≈ 4.093 | 4 |
| 9 | Chen, Dara, Eli, n1 | 20 | ≈ 4.705 | 4 |
| 10 | Ama, p5 | 22 | ≈ 5.191 | 5 |

In week 10 the gated count passes 5 with five gated labellers, and the community-service proposes a Concept from the label, with the label occurrences as evidence and the study group as originating community. The model-service, which owns Concepts, records it. Its definition Claim ("print the values at the base case to check a recursive function") is attributed to the community, not to the DLA. Had the same phrase been posted forty times by forty new accounts, the gated count would have stayed at 0 (DLA-COM-012); SCN-06 shows that case.

In week 8, Dara asks what the DLA does with the group's discussions. The interaction-service explains what it observes and why, and asks what the group wants. The group agrees that the DLA may observe the group thread, may produce a fortnightly summary of how the group's tools and practice are being used for Dara and Chen as stewards, may suggest resources to its own principals but must not post in the thread, and should not model the group's social channel at all. The agreement is recorded as a second `ConsentRecorded` event, with the Community as subject, and as norm Claims with the community as claimant; the subscription for the social channel is removed (`SubscriptionChanged`). The same week the phase rule is met (8 windows of persistence, role differentiation at least 1/3, one repertoire element), and the Community becomes `active`. Cohesion after 8 windows, decayed: `(0.760, 0, 0.240)`.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 23960 | `ConsentRecorded` | policy-service | `outcome: given`, `purposes: [observe-thread, steward-summaries]`, `sources_included: [group thread]`, community subject | 23958 (`PrivacyRequestReceived`) |
| 23962 | `ClaimRecorded` ×4 (one per event) | model-service | norm Claims, claimant the Community | 23960 |
| 23966 | `SubscriptionChanged` | event-service | social channel adapter removed | 23960 |
| 23971 | `CommunityRevised` | community-service | `phase: active`, `previous_phase: emerging`, `cohesion: (0.760, 0, 0.240)`, `is_cop`, `explanation` | 23970 |
| 25120 | `ConceptProposed` | community-service | `preferred_label: "print the boundary"`, `label_basis` (22 uses, gated 5.191), `originating_community: 19904` | 25118 |
| 25122 | `ConceptRecorded` | model-service | `concept: @self`, `explanation` with `parameters: {min_elements: 5, min_gated_labellers: 3}` | 25120 |

## 6. Phase 4: a newcomer and the DLA's supporting roles (weeks 9 to 15)

Eli starts reading the thread in week 9 and has never posted: `observer`, mode opinion `(1/3, 0, 2/3)` after one window, `(1/2, 0, 1/2)` after two. Engagement dips while the group absorbs a newcomer, and week 9's evidence is indecisive. In week 10, within Eli's outreach budget, the DLA offers Eli, in Eli's own chat with the DLA, a peripheral task: a short function in the thread awaiting review, chosen because Eli handled array bounds well in an exercise. The offer carries a self-prediction ("Eli will respond to this review request within a week"), checked from the log without asking Eli anything. Eli reviews the function in week 11 and finds an off-by-one error; Dara replies with thanks. Eli is now `peripheral`, mode opinion restarting at `(1/3, 0, 2/3)`, and reaches `(3/5, 0, 2/5)` by week 13, when Ama credits Eli's catch in a summary. Eli becomes a `contributor` in week 15 (`(1/3, 0, 2/3)`, rising to `(2/3, 0, 1/3)` by week 18). These opinions are Volume 7's Table (chapter 6, section 6.3.2), recomputed here and confirmed.

In week 11 `is_cop`, at `(0.517, 0.187, 0.296)`, passes the support threshold `b ≥ 1/2, u ≤ 1/3`; at week 10 it did not (`b = 0.444`). The undecayed figures reach the same decision in the same weeks. From week 11 the DLA's supporting roles are enabled, each within the week-8 agreement:

- **Ethnographer.** A fortnightly summary for Dara and Chen: which tools and resources the group uses, how vocabulary is changing, which questions go unanswered, all from aggregate signals. It names no non-principal and ranks no one.
- **Explorer.** When a principal asks about something the group is working on, the DLA may suggest a resource to that principal, attributed with the DLA as claimant. It does not post in the thread.
- **Newcomer support.** As with Eli: only for the DLA's own principals, only in their own conversations, within budget, and never again after three ignored offers until asked.
- **Countering narrowing.** When the DLA suggests vocabulary, it offers the community's own terms and less common alternatives, not only the dominant one (ADD chapter 9, section 9.6). In weeks 12 to 15 the concentration monitor nevertheless finds the group's recursion vocabulary narrowing towards "unwinding", a word the DLA had used in its own explanations; the week-15 sweep records the finding (`ReviewCompleted`, `finding_kind: concentration`), and the week-16 steward summary says so. Dara replies that "unwinding" is how the group talks about returns and asks the DLA to use it; the request becomes a norm Claim with the community as claimant (Volume 7, chapter 6, section 6.9).

Echoes are not evidence. When Eli asks the DLA for a person to ask about linked lists, the DLA says that Chen has offered to help this term (Chen agreed to be listed). Eli asks Chen. Chen's recognition signal does not rise from that request, because its causation chain reaches the DLA's `ResponseDelivered` (ADD chapter 7, section 7.6.1). It rises in week 13 when Ama, independently, asks Chen about something else and credits the answer.

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 24811 | `ParticipationRevised` | community-service | Eli, `mode: observer`, `mode_opinion: (1/3, 0, 2/3)` | 24806 (window) |
| 25233 | `SelfPredictionMade` | reflection-service | Eli will respond within a week | 25232 (`AgendaItemRequested` from interaction-service) |
| 25236 | `ResponseDelivered` | interaction-service | `proactive: true`, peripheral task offer to Eli | 25234 |
| 33402 | `SelfPredictionChecked` | reflection-service | `result: holds` | 33401 |
| 33415 | `ParticipationRevised` | community-service | Eli, `mode: peripheral`, `previous_mode: observer` | 33410 |
| 33420 | `CommunityRevised` | community-service | `is_cop: (0.517, 0.187, 0.296)`, explanation notes support enabled | 33419 |
| 36880 | `ReviewCompleted` | reflection-service | `finding_kind: concentration`, `about: [19904, recursion]` | sweep |

## 7. Phase 5: practitioners, Ben, and re-absorption (weeks 14 to 18)

Chen reaches `practitioner` in week 14 and `recognised-expert` in data structures in week 18, on four independent recognition acts in four weeks and modelled trust from members averaging 0.74; the DLA's own ability trust in Chen on data structures is `(0.81, 0.04, 0.15)`, and Chen's competence Claims are strong, so the three views of Chen's expertise agree (Volume 7, chapter 6, section 6.4). Ama, explaining aliasing to Ben in week 16 (SCN-01, 18 February), moves from `contributor` to `practitioner` with the `peer explainer` strand recognised by Ben. Ben joins the group's windows in week 14 and is `peripheral`.

The interfaces crew's context goes quiet when the interfaces lab ends in week 11. After six windows in which the lab channel shows no matching cluster, the community-service records the crew as `dissolved` with reason `quiet`. Its members' Participations in the crew are closed, and their Participations in the study group, a different context, are untouched. This is not a merge: the crew was never part of the study group's context. Nothing is deleted, and the crew's history stays queryable (DLA-COM-004).

| Seq | Event type | Producer | Key payload fields | Causation |
|-----|-----------|----------|--------------------|-----------|
| 40710 | `CommunityDissolved` | community-service | `community: 21098`, `reason: quiet`, `last_active_window` | 40708 |
| 40711 | `ParticipationRevised` ×3 | community-service | Ama, Chen and Dara in the crew closed; study-group Participations unchanged | 40710 |
| 39420 | `ParticipationRevised` | community-service | Ama, `mode: practitioner` | window 16 |
| 39421 | `RoleInferred` | identity-service | Ama, `peer explainer`, `recognised_by: [Ben]`, `self_identified: false` | 39419 |

Cohesion for the study group after 18 matched windows, decayed, is `(0.841, 0, 0.159)`; undecayed it would be `(9/10, 0, 1/10)`.

## 8. Non-principal protection, throughout

Five rules held in every window:

1. **No personal Participation for non-principals.** n1, n2 and the crew's two non-consenting students exist only as pseudonymous nodes inside window computations and as counts (`pseudonymous_count`) in proposals. No `ParticipationRevised`, no `RoleInferred`, no Stance and no competence Claim was ever recorded for them (DLA-COM-009, DLA-IDN-003).
2. **Their words are attributed but not learned from.** Their uses of "print the boundary" were recorded as observations and counted at `g = 0`. The cost is real: the community's most active non-consenting contributor shaped its vocabulary, and the DLA's model under-represents that contribution. The design accepts this because the alternative is a personal trust history for someone who never agreed to one.
3. **Aggregates, not names.** The steward summaries say "two regular contributors who are not using the DLA answer most array questions", never who.
4. **Consent is not retroactive.** When one of the crew's non-consenting students consents in week 17, their earlier pseudonymous window data is not linked to their new Person element. Linking would need the person's own confirmation through a `same_as` proposal (DLA-IDN-015); the student is offered it and declines, so their Participation starts in week 17.
5. **Stopping on request.** The social channel the group excluded was never observed after week 8, and its adapter subscription was removed, not merely filtered.

## 9. What each person sees

**Ama, Chen, Dara, Eli (open learner model and community view).** Their own Participation with its trajectory and evidence; their identity strands with `recognised_by`; the Community's description (domain, cohesion and `is_cop` in words, repertoire including "print the boundary", norms they agreed); a contest control on each. They do not see each other's modes or a ranking (Volume 7, chapter 3, section 3.6).

**Dara and Chen as stewards.** The fortnightly summaries, which describe the group's practice and the DLA's own influence on it, including the narrowing finding.

**Pat (owner).** Community-level statistics for the module, with cohorts below five suppressed.

**Sam (reviewer console).** Every window's explanation record, the gated counts, the consent records, the subscription change, and the concentration finding; non-principals appear there as pseudonymous nodes too, because the audit view cannot show what was never recorded.

## 10. Failure branches

| Branch | Trigger | Handling |
|--------|---------|----------|
| A member contests the Community | Dara: "we're not a group, we just share a lab" | `LearnerModelContested` on Dara's Participation; testimony evidence against the mode; the Participation is shown with Dara's view beside it, and if Dara asks, closed for Dara; the Community persists for others while the pattern does. |
| The group withdraws its agreement | `ConsentWithdrawn` for the community subject | thread observation stops at once; supporting roles disabled; existing community-level elements retained under the original terms or erased if the group asks. |
| Week with no decisive evidence | `min(D, E, P)` between 1/4 and 1/2 | no `is_cop` evidence; decay alone moves the opinion towards uncertainty (weeks 6 and 9). |
| A burst of new accounts repeats a phrase | many `g = 0` labellers | gated count unchanged; repertoire unchanged; coordination statistics checked (SCN-06). |
| Clustering cost grows | a larger cohort in a later year | the window computation is benchmarked at four sizes before deployment at a larger scale (DLA-PER-012). |

## 11. Postconditions

- Community `community/0000019904` active, cohesion `(0.841, 0, 0.159)` at week 18, `is_cop` passing the support threshold from week 11, repertoire including the Concept "print the boundary" and the community's norms.
- Community `community/0000021098` dissolved with successor `19904`.
- Participations for consenting principals with trajectories (Eli observer → peripheral → contributor; Ama peripheral → contributor → practitioner; Chen contributor → practitioner → recognised-expert).
- Trust evidence from attribution recorded for Ama (integrity) and Dara (explorer).
- No personal element for any non-consenting participant.

## 12. Requirements and design exercised

- **Requirements (Volume 1).** DLA-COM-001 to DLA-COM-004 and DLA-COM-006 to DLA-COM-016 (inference, windows, conservative detection, phases and quiet dissolution, per-context detection, trajectories, newcomer recognition, non-principal protection, observation agreements, CoP assessment by degree, gated vocabulary and Concepts, no narrowing, support within norms, role enactment through the identity-service, attribution as trust evidence); DLA-IDN-002, DLA-IDN-003, DLA-IDN-009, DLA-IDN-015, DLA-IDN-018; DLA-TRU-005, DLA-TRU-019, DLA-TRU-020; DLA-EPI-007, DLA-EPI-017 (echoes); DLA-REF-012 (concentration monitoring); DLA-GOL-018 (outreach budgets); DLA-DIS-015, DLA-DIS-020; DLA-PRV-006, DLA-PRV-007; DLA-FED-013 (partial views, which SCN-04 continues); DLA-PER-012.
- **Ontology.** Chapter 1, sections 1.5.2, 1.7; chapter 2, sections 2.1.4.2, 2.1.7, 2.2.3, 2.3; chapter 4, sections 4.5.3, 4.5.4, 4.9; chapter 6, sections 6.4, 6.6, 6.7; chapter 7, section 7.8.
- **ADD.** Chapter 7, sections 7.4.2, 7.6, 7.6.1; chapter 8, section 8.4.2 (concentration monitoring); chapter 9, sections 9.5, 9.6; chapter 11, section 11.4.2.
- **Volume 7.** Chapter 5, sections 5.2–5.7 (detection pipeline and per-context detection, phases, dissolution); chapter 6, sections 6.1–6.9 (`is_cop`, modes, newcomer support, narrowing). **Volume 5.** Chapter 6, section 6.4 (`CommunityProposed`, `CommunityDetected`, `CommunityRevised`, `CommunityDissolved`, `ParticipationRevised`). **Volume 6.** Chapter 9 (GAP-15).
- **Principles and decisions.** AP1, AP7, AP11; ADR-008 (communities inferred and dynamic), ADR-014 (gating), ADR-017; ANTI-05 (no static membership list), ANTI-14 (no ungated learning of vocabulary).
