# Chapter 7: Lifecycles and Knowledge Types

Every model element kind has a lifecycle: a set of states and the events that move an element between them. This chapter gives the state machine for each kind, then specifies the three knowledge types (foundational, operational, ephemeral), how Claims migrate between them, and how retention and retirement keep the models from growing without bound.

## 7.1 General rules

1. Every transition is caused by exactly one event, emitted by the kind's owning service (Volume 5 lists ownership).
2. Transitions not shown in a kind's state machine are invalid. The owning service rejects any proposal that would require one, with `ProposalRejected` and a reason.
3. No element is ever deleted from the log. Terminal states (retired, dissolved, completed, abandoned) end an element's active life; it remains queryable and explainable. The single exception is erasure of personal data under data protection law, handled by the mechanism in ADD chapter 11.
4. Every element's state at any past sequence number can be recovered by replay.

## 7.2 Claim

**Figure 7.1: Claim lifecycle.**

```mermaid
stateDiagram-v2
    [*] --> proposed : ClaimProposed
    proposed --> active : ClaimRecorded
    proposed --> [*] : ProposalRejected
    active --> contested : ClaimRevised by model-service (after ContradictionDetected, or evidence both ways)
    contested --> active : ClaimRevised by model-service (after ContradictionResolved, kept)
    active --> stable : ReviewCompleted by model-service (stability criteria met)
    stable --> active : EvidenceAttached / ConfidenceUpdated (material change)
    stable --> contested : ClaimRevised by model-service (after ContradictionDetected)
    contested --> retired : ContradictionResolved (rejected) then ClaimRetired
    active --> retired : ClaimRetired
    stable --> retired : ClaimRetired
    active --> expired : ClaimRetired reason=expired (ephemeral only)
    expired --> [*]
    retired --> [*]
```

Only the model-service changes a Claim's state. Contradiction events come from the reflection-service; the model-service consumes them and records the resulting transition itself (Volume 5, chapter 4).

The knowledge lifecycle (claim created, evidence added, trust evaluated, confidence updated, relationships established, contradictions identified, revision performed, claim stabilised or retired) is realised by this state machine plus the events that run within the `active` state. Walking through it:

- A Claim usually begins as a **proposal** (from perception, from a person, from inference). The model-service validates it: the claimant exists, the proposition is well formed, the domain can be assigned, disclosure rules are satisfied, and for proposals from open input the trust-gating rule (Chapter 4, section 4.9) decides whether it is recorded into operational or foundational classification or only as ephemeral. Acceptance emits `ClaimRecorded`; rejection emits `ProposalRejected`.
- In **active**, Evidence is attached (`EvidenceAttached`), confidence is computed (`ConfidenceUpdated`, which already incorporates trust in sources, so "trust evaluated" is part of this step), Relationships are established (`RelationshipChanged`), and classification may change (`ClaimClassified`).
- If a Contradiction involving the Claim is detected, or its evidence becomes substantially two-sided (`b ≥ 0.3` and `d ≥ 0.3`), it becomes **contested**.
- A Claim becomes **stable** when a review finds its confidence has been steady (projected probability within 0.05) across a policy number of reviews with no new contrary evidence. Stable Claims are reviewed less often, which is a key control on review cost.
- **Retirement** ends a Claim's active life: it has been rejected after a contradiction, superseded by a refined Claim from the same claimant, has fallen below minimum relevance (low confidence, unreferenced, beyond its retention period), or a reviewer has retired it.
- **Expiry** applies only to ephemeral Claims (section 7.9).

A **revision** (`ClaimRevised`) changes the proposition's form (adding a structured form, sharpening wording, adding a scope qualifier) without changing what is claimed in substance. A change in substance is a new Claim that supersedes the old.

## 7.3 Stance and Belief

```
          StanceRecorded / BeliefCreated
[*] ──────────────────────────────────▶ held
held ── StanceRevised / BeliefRevised (position or opinion changes) ──▶ held
held ── StanceRevised (withdrawn) ──▶ withdrawn ──▶ [*]
```

Stances have a simple lifecycle, but each revision is significant: a learner's Stance moving from accept to reject on a misconception Claim is direct evidence of learning, and the DLA's Belief moving from suspend to accept is a change in what it will tell people. Both are recorded with rationale.

## 7.4 Evidence

```
[*] ── EvidenceProposed ──▶ proposed ── EvidenceAttached ──▶ accepted
proposed ── ProposalRejected ──▶ [*]
accepted ── EvidenceRejected ──▶ rejected
accepted ── superseded by corrected evidence ──▶ superseded
```

## 7.5 Trust relation

```
[*] ── first TrustObserved / TrustAssigned / TrustPropagated ──▶ active
active ── TrustRevised / TrustReviewed / TrustPropagated ──▶ active
active ── review finds trustee erased or relation unused beyond retention (TrustReviewed, archived=true) ──▶ archived
```

Trust relations are never retired for being negative. A strongly negative trust relation is valuable knowledge. They are archived only when the trustee no longer exists for the DLA (erased, or a resource permanently gone) or when a relation with very little evidence has gone unused beyond its retention period.

## 7.6 Goal

**Figure 7.2: Goal lifecycle.**

```mermaid
stateDiagram-v2
    [*] --> proposed : GoalProposed
    proposed --> adopted : GoalAdopted
    proposed --> [*] : ProposalRejected
    adopted --> active : agenda schedules work
    active --> suspended : GoalSuspended
    suspended --> active : GoalRevised (resumed)
    active --> satisfied : GoalSatisfied
    active --> abandoned : GoalAbandoned
    suspended --> abandoned : GoalAbandoned
    satisfied --> active : GoalRevised (regression detected)
    satisfied --> [*]
    abandoned --> [*]
```

Modelled-but-not-adopted goals (a learner's goal the DLA does not work towards) stay in `proposed`-equivalent state `modelled`, which is not shown: they are recorded by `GoalAdopted` with `adopted_by_dla = false` and do not enter the agenda. A satisfied goal can return to active if its desired state stops holding (a competence Claim's confidence decays below threshold), because learning goals can regress.

## 7.7 Question, Gap, Investigation

```
Question:      open ── QuestionAnswered ──▶ answered ── answer confidence falls ──▶ open
               open ── QuestionWithdrawn ──▶ withdrawn

Gap:           open ── InvestigationStarted ──▶ investigating ── GapResolved ──▶ resolved
               open/investigating ── GapAccepted ──▶ accepted ── salience rises ──▶ open
               resolved ── resolving Claims weaken ──▶ open

Investigation: planned → running ⇄ paused → completed | failed ; any non-terminal → abandoned
```

Gaps and Questions can reopen. Knowledge is never finished, and a resolution that rested on Claims that later weaken no longer resolves anything.

## 7.8 Community and Participation

```
Community:     emerging → active → declining → dissolved
               declining → active (revival)
               any → (merge/split) recorded by CommunityRevised with predecessor/successor links

Participation: inferred at a mode; ParticipationRevised moves between modes in either direction;
               closed (valid_to set) when signals vanish for the closure period.
```

## 7.9 Knowledge types

Every Claim has a classification. Classification governs how much the Claim may support, how often it is reviewed, how it decays and how long it is retained.

### 7.9.1 Foundational

**Definition.** Claims that support extensive reasoning and are expected to change rarely: mathematical and logical principles, well-established scientific principles, the core semantics of the programming languages the DLA teaches, the DLA's own trust and belief policies, its values.

**Properties.**

- No decay of confidence evidence. Foundational Claims are instead reviewed on a long schedule (default: annually) and whenever contrary evidence arrives.
- They may serve as premises for inference anywhere.
- Contradictions involving them receive high severity (Chapter 3, section 3.6.3) and immediate review.
- Becoming foundational requires high confidence (`b ≥ 0.85`, `u ≤ 0.1`), multiple independent sources, and either long stability or reviewer approval.
- They remain Claims: attributed, evidenced, with non-zero uncertainty, revisable (AP2; ANTI-09 forbids exempting them).

**Examples.** "The sum of the interior angles of a Euclidean triangle is 180 degrees." "In Java, object variables hold references." "A source's trust is scoped to a domain" (a Claim of the DLA's own trust policy, claimant: the DLA's designers).

### 7.9.2 Operational

**Definition.** Claims that support current activities and change as those activities progress: module specifications and timetables, project status, a learner's current assignments and goals, the current state of a community's discussion, the DLA's current configuration.

**Properties.**

- Confidence evidence decays at the rate of the Claim's decay class (Chapter 1, section 1.5.2): `standard`, 0.998 a day, by default; `volatile`, 0.99 a day, for knowledge that changes as activities move on, such as timetables, project status, community state and the DLA's own capabilities.
- Reviewed when the associated Activity, Goal or period changes (end of term, project milestone) and on a medium schedule (default: monthly).
- Retained while referenced by an active Goal, model or Investigation, then for a retention period (default: two years after last reference for non-personal Claims; personal Claims follow the learner's retention terms).

**Examples.** "The OOP module's second assignment is due on 14 March." "Ama's current goal is to pass the OOP module with a good mark." "The study group is currently discussing generics."

### 7.9.3 Ephemeral

**Definition.** Short-lived, context-bound Claims: what is on the page the learner is reading, what was said in the last few exchanges, the content of a tool result used once.

**Properties.**

- Expire at `expires_at` (default: 24 hours after creation, or at the end of the Activity, whichever is later) unless promoted.
- Do not support inference outside their Activity.
- Are not shared in federation.
- Their events are subject to compaction after expiry (section 7.11).

**Examples.** "The current page says that `ArrayList` is backed by an array." "Ben just said they are confused about the `equals` method."

### 7.9.4 Migration between types

**Figure 7.3: Classification migration.**

```mermaid
flowchart LR
    E[Ephemeral] -->|promotion: referenced by a goal, evidence from other activities, gated source trust| O[Operational]
    O -->|consolidation: high confidence, independent sources, stability, approval| F[Foundational]
    F -->|demotion: contrary evidence, scope narrowed| O
    O -->|activity ended and unreferenced| R[Retired]
    E -->|expiry| X[Expired]
```

**Promotion (ephemeral → operational).** An ephemeral Claim is promoted when it becomes relevant beyond its moment: an adopted Goal references it, evidence for it arrives from another Activity, or the person it concerns confirms it. Promotion from open input is trust-gated: the claimant's gating weight (Chapter 4, section 4.9) must exceed a threshold, so a flood of statements from unknown sources stays ephemeral and expires. This is the main defence against conversational manipulation reshaping the knowledge model: whatever is said, only what is corroborated or comes from trusted sources outlives the conversation.

**Consolidation (operational → foundational).** Requires the foundational entry conditions (section 7.9.1). Consolidation is proposed by the reflection-service during review and, by default, approved by a human reviewer for the first year of a DLA's operation, then automatically when conditions are met with a reviewer able to reverse it.

**Demotion (foundational → operational).** Follows substantial contrary evidence, a contradiction resolved by scope split, or a reviewer's decision. Demotion is not failure: the history of a principle that turned out to need qualification is part of what the DLA knows.

**Retirement.** Operational Claims whose Activities have ended and that nothing references are retired after their retention period. Foundational Claims are retired only through demotion and then retirement, never directly.

## 7.10 Retention

Unbounded growth of Claims and events is a recognised architectural risk (ADD chapter 14, R2 and R4). The retention policy controls it without losing explainability:

| Element | Retention |
|---------|-----------|
| Ephemeral Claims | Expire per section 7.9.3; event payloads compacted after 30 days (section 7.11). |
| Operational Claims (non-personal) | Retired two years after last reference; retained in the log. |
| Personal Claims (learner models) | For the learner's agreed retention period (default: the learner's enrolment plus one year), then erased (ADD chapter 11). |
| Retired Claims | Retained in the log indefinitely unless personal; excluded from projections after a further period (default one year) to bound memory, still recoverable by replay. |
| Trust relations | Archived per section 7.5. |
| Model call logs | Prompt and response text retained 90 days by default (they may contain personal data), metadata indefinitely. |
| Activities | Retained with their Claims. |

Retention jobs are scheduled by the agenda-service and recorded as `RetentionApplied` events listing what was affected.

## 7.11 Compaction

The event log is append-only, but some events have no long-term value: the turns of an ephemeral conversation that produced no lasting Claims, routine `TrustReviewed` decay events, superseded projection hints. Compaction replaces the payloads of such events, after their retention period, with a compact digest (the event's envelope, a content hash of the original payload and a summary of its effect), while keeping the event in sequence. Replay from before a compaction point uses the snapshot taken at compaction (ADD chapter 6) rather than re-deriving state from compacted events.

Compaction never applies to events that a non-retired element's provenance or explanation record refers to, so every live value remains explainable down to its evidence.
