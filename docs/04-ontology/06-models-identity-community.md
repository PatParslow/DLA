# Chapter 6: Models, Identity and Community

Earlier chapters defined model elements. This chapter defines the **models** built from them: the self model, learner models, identity, communities and participation, and the knowledge, trust and goal models. A model is a named, owned view over elements, together with the derived values its owning service maintains (Chapter 1, section 1.2.1). Each model below is specified by its owner, its contents (as queries over elements), its derived values and the events that maintain it.

## 6.1 Models as projections

Every model is a projection of the event log. The owning service subscribes to the events that affect the model's elements, applies them in order, and holds the result in memory and in the relevant rule store. Models are never the system of record; any model can be discarded and rebuilt by replay.

**Table 6.1: Models and their owners.**

| Model | Owner service | Subject | Built from |
|-------|---------------|---------|-----------|
| Knowledge model | model-service | the concept graph and Claims about it | Concepts, Claims, Evidence, Relationships, Resources |
| Trust model | trust-service | the trust network | Trust relations, TrustObserved history, explanation records |
| Goal model | goal-service | intents of the DLA, learners, communities | Goals, goal Relationships, progress |
| Self model | identity-service (with reflection-service) | the DLA itself | Claims about self, Beliefs, self-trust, self-predictions, identity strands, own Goals |
| Learner model (one per consenting learner) | identity-service | one learner | Claims about the learner, the learner's Stances, Goals, Participation, identity strands, consent |
| Community model (one per Community) | community-service | one Community | Community element, Participation, shared vocabulary, norms, practices, stance clusters |

## 6.2 The self model

The self model is the DLA's model of itself. It is maintained like every other model and is subject to the same discipline: its contents are attributed Claims with evidence and opinions, it can be wrong, and it is revised when evidence says it is wrong.

### 6.2.1 Contents

| Component | Representation | Example |
|-----------|----------------|---------|
| Capabilities | Claims `can(self, capability, scope)` with confidence from self-prediction checks and outcomes | `can(self, explain, concept/recursion)` at `(0.72, 0.08, 0.20)` |
| Limitations | Claims `cannot(self, ...)`, accepted Gaps of kind `self-knowledge` | `cannot(self, assess, artefact-type/essay)` with high uncertainty |
| Self-trust | Trust relations with trustor = trustee = self, per domain (Chapter 4, section 4.8) | ability in `judging-readiness` at `(0.40, 0.25, 0.35)` |
| Values | Claims of modality `norm` with claimant = the DLA's designers and owner, foundational classification | "Support the learner's own development rather than substitute for it." |
| Interests | Claims `interested_in(self, concept)`, derived from Goal structure and investigation history | `interested_in(self, concept/trust-propagation)` |
| Goals | The DLA's own Goals (Chapter 5) | "Maintain an accurate model of my own capabilities." |
| Relationships | Trust and Relationships with the self as one end | recommender trust in `dla.reading-cop-01` |
| Identity strands | Role enactments of the self in communities (section 6.4) | "tutor in the OOP module tutorials"; "contributor in the trust-research reading group" |
| Self-predictions | Claims of modality `prediction` about the DLA's own behaviour, with check status (section 6.2.2) | "Learners given worked example W will answer follow-up F correctly in ≥ 60% of cases." |
| Operating state | Claims about current configuration: models available, learning frozen or not, escalation budget | "Learning frozen in domain `politics` since 2027-02-03 by reviewer." |

### 6.2.2 Self-predictions

A self-prediction has two parts: a prediction Claim, which the reflection-service proposes and the model-service records like any Claim, and a self-prediction record owned by the reflection-service that tracks its check. The Claim has modality `prediction`, claimant self, whose proposition states an expected observable outcome of the DLA's own action, a check condition, and a check time. When the reflection-service, which owns self-predictions, records one (`SelfPredictionMade`), it also schedules a check with the agenda: at the check time (or when the predicted observation occurs), the outcome is compared with the prediction and the comparison is recorded as data (`SelfPredictionChecked`, carrying `ContractChecked` details). A failed prediction is a normal result, recorded and learned from; it is never a halting contract failure.

The check result is Evidence (`self-prediction-check` kind) for the corresponding capability Claim and a `TrustObserved` event for self-trust in the domain. This is the mechanism by which the self model learns. It follows the requirement, from the modelling-the-self work, that self-model predictions be stated as Design by Contract conditions and checked against what actually happens: the self model is not allowed to be a flattering story the DLA tells; it is held to its predictions.

**Grounding.** A check is only as good as the outcome it is compared with, and comparing a prediction with the DLA's own judgement would be circular: self-trust would become evidence for self-trust. A prediction is therefore checked only against an **admissible outcome**, whose source is independent of the judgement the prediction tests:

- **an instrument**: the exercise checker, a quiz engine, the isolated runner, the validation pipeline's verdict;
- **a person's own act or statement**: a learner's recorded answer, a reviewer's assessment, a learner confirming that a goal was met;
- **a measurement in the log**: elapsed time, compute spent, whether an event occurred by a time.

The DLA's own judgement in the capability being tested is never admissible. "The learner will understand recursion", checked against the DLA's own competence Claim about that learner, would be the DLA grading itself. The reflection-service makes a prediction only if its check condition names an admissible observable. Otherwise it reformulates the prediction against one ("will answer the follow-up exercise correctly", which the checker marks) or does not make it. The check records the outcome's source (`outcome_source`), and the resulting Evidence for the capability Claim takes that source as its source, weighed by trust in that source, not by self-trust.

**Example.** Before a tutorial, the DLA predicts: "Ama, after the aliasing walkthrough, will correctly predict the output of exercise 3." Check condition: Ama's answer to exercise 3 matches the expected output. Check time: end of the tutorial Activity. Ama answers correctly. Evidence +1 for `can(self, explain, concept/object-reference-semantics)`, positive self-trust evidence in that domain. Had Ama answered incorrectly, the negative evidence would lower self-trust in the domain (with weight β = 2), and the reflection-service would consider whether the walkthrough, the prediction, or the learner model of Ama was at fault.

### 6.2.3 What the self model is not

The self model is a functional representation that lets the DLA reason about its own capabilities, predict its own behaviour and explain itself. It is not, and is never described as, evidence of experience or awareness (ADR-013). Two consequences follow for the design:

- The self model's contents are fully instrumented for external audit (ADD chapter 11), including whether a given component's outputs are available to the DLA's own reasoning as labelled model state (its reasoning access: opaque, or transparent in Metzinger's sense), so an auditor can always see what the DLA could and could not "see" of itself.
- Text the DLA generates about itself is constrained by what the self model contains. The interaction-service must not phrase output implying the DLA has inspected internal states that its architecture does not make available to its reasoning, and must not assert subjective states (DLA-SAF requirements).

## 6.3 Learner models

A learner model is the DLA's model of one learner who has consented to being modelled.

### 6.3.1 Contents

| Component | Representation |
|-----------|----------------|
| Competence | Claims `understands(learner, concept)` and `can(learner, skill, scope)`, claimant usually the DLA, with confidence from Evidence (assessments, observations, explanations given to peers, self-report weighted per Chapter 3, section 3.4.3). |
| The learner's own model of the domain | The learner's Stances (stated or inferred) on Claims in the domain, including misconceptions (stance-claim Contradictions). |
| Goals | Goals owned by the learner, with adoption status. |
| Questions | Questions the learner has asked, open and answered. |
| Interests | Claims `interested_in(learner, concept)`, chiefly from the learner's own testimony and choices. |
| Participation and identity | Participation in Communities; identity strands (section 6.4). |
| Preferences and constraints | Claims about how the learner wants to be supported (pace, modality, times not to be contacted), from their own testimony. |
| Consent and disclosure | The current consent record; disclosure grants (who may see what). |
| History | All of the above over time, available by replay. |

### 6.3.2 Competence is distinct from the learner's own model

A learner can be competent at producing correct code while holding an incorrect explanation of why it works, and can hold a correct explanation while still making errors. Representing competence (Claims about the learner) and the learner's model (the learner's Stances) separately lets the DLA see both, and target support correctly: practice where competence lags, conceptual work where the learner's Stances conflict with well-supported Claims.

### 6.3.3 The open learner model

Learner models are open (ADR-017; Bull and Kay). The interaction-service provides views through which a learner can:

- see every Claim about them, its confidence, and its explanation record in plain language ("I think you understand recursion fairly well: you solved four of five recursive exercises and explained base cases correctly to Ben last week");
- see every Stance the DLA has inferred for them, with the evidence;
- see their Goals and the DLA's view of their progress;
- contest any element. A contest is recorded as `LearnerModelContested`, creating testimony Evidence from the learner (weighted as self-report), and may trigger a probe-learner investigation to gather fresh evidence;
- see who else can see their model, and change disclosure grants.

Openness has architectural consequences: every learner-model value needs an explanation that can be rendered for a non-specialist, every inference about a learner must rest on evidence that can be shown to them, and the learner's own testimony is a first-class source in their model, not a comment field.

### 6.3.4 Learner model and privacy

Learner models are `personal` by default. Competence and stance Claims about a learner are never shared with other learners, with peer DLAs or with external services without a disclosure grant from the learner (or, for institutional reporting, a grant under the institution's lawful basis recorded in policy). Erasure of a learner's data removes their learner model entirely (ADD chapter 11 describes how erasure works in an event-sourced log).

## 6.4 Identity

Identity is the persistent, revisable structure in a self or learner model that describes who the holder is. The DLA represents identity following identity theory's view of identity as "the meanings that persons attach to the multiple roles they typically play" (Stryker and Burke), as the folksonomological reification work applied it to digital communities.

### 6.4.1 Identity strands

An **identity strand** is a role an entity enacts in a context: an `enacts_role` Relationship between the entity and a Role, scoped to a Community or Activity type, with an opinion and evidence.

| Field | Meaning |
|-------|---------|
| `holder` | The person or DLA. |
| `role` | The Role enacted (explorer, reviewer, peer explainer, mentor, tutor...). |
| `context` | The Community (or Activity type) in which it is enacted. |
| `opinion` | How well supported the inference is. |
| `recognised_by` | Entities whose behaviour shows they recognise the holder in this role (they ask the holder to explain, they re-share the holder's finds with credit). |
| `self_identified` | Whether the holder identifies with the strand (their own testimony). |
| `since`, `until` | Validity. |

A person's identity is the set of their strands. The folksonomological reification work distinguishes the individual's own view of their identity from the digital social identity others perceive, and notes that the views of others go a long way towards forming the individual's identity. The DLA represents both: `recognised_by` records others' perception, and `self_identified` records the holder's own. Mismatches are informative. A learner who is recognised by peers as a good explainer but does not self-identify as one may benefit from that being pointed out; a learner who self-identifies as an expert but is not recognised as one may be in a different situation.

### 6.4.2 Identity revision

Identity changes as roles change. The identity-service revises strands from role inference (`RoleInferred`), from Participation changes, from testimony, and on review. Revisions are `IdentityRevised` events (for the self) or `LearnerModelRevised` events (for learners). A periodic identity review compares current strands with those of a year ago and records a narrative summary Claim ("over the year, Ama moved from reader to peer explainer in the first-year study group and started contributing to the department's coding club") whose evidence is the strand history.

"A self model that never changes is probably inaccurate." The identity review flags strands that have not been revisited in a long period for re-examination, and the reflection-service treats a static self model as a `self-knowledge` Gap.

### 6.4.3 Distributed identity

A person's identity is distributed across the communities in which they participate, and the DLA sees only part of it. A learner may be a novice in programming and an expert musician. The DLA represents only strands it has evidence for, and never treats the absence of evidence of a strand as evidence of absence. In federation, identity is further distributed: another DLA may hold strands for the same person, and sharing them requires the person's grant (Volume 7).

## 6.5 Knowledge, trust and goal models

These three models are views over the kinds defined in Chapters 2 to 5.

- **Knowledge model**: the concept graph with all Claims, Evidence and Relationships, and the derived confidence values. Its main derived structures are per-Concept summaries (number of Claims, sources, mean uncertainty, open Gaps), which drive coverage-gap detection and help people see where the DLA's knowledge is thin.
- **Trust model**: all Trust relations with their derivations and explanations, plus derived indexes for propagation (recommender graph per domain and facet). Its key derived structure is the propagation cache: best paths per key, invalidated when any relation on the path changes.
- **Goal model**: all Goals with hierarchy, dependencies, effective priority and progress. Its key derived structure is the ordered list of adopted goals by effective priority, handed to the agenda-service.

## 6.6 Community

A **Community** is an emergent, inferred pattern of participation. Communities are not containers (ANTI-05).

| Field | Type | Meaning |
|-------|------|---------|
| `labels` | list | The names participants use for it, attributed. A community may have several names, or none. |
| `domain` | concept ids | What it is about. |
| `practices` | concept ids | Practices it is organised around (Concepts of type `practice`). |
| `repertoire` | concept ids + label clusters | Its shared vocabulary, artefacts and ways of doing things. |
| `norms` | claim ids | Norm Claims observed to apply in it. |
| `detection_basis` | explanation record | Why the DLA thinks it exists (section 6.6.2). |
| `cohesion` | Opinion | How strongly the pattern holds. |
| `phase` | enum | `emerging`, `active`, `declining`, `dissolved` (section 6.6.3). |
| `related_organisations` | organisation ids | Formal bodies it overlaps with. |
| `is_cop` | Opinion | Confidence that it is a Community of Practice (section 6.6.4). |

### 6.6.1 Why communities are inferred

A community exists because participants interact, trust develops, language evolves, practices emerge and goals converge. None of this is captured by a membership list. A module's enrolment list is an Organisation-like declaration; the community of students who actually help each other through the module is a pattern in their interactions, partly inside and partly outside the enrolment. The DLA represents the declared structure as Organisations and `member_of` Relationships, and the real community as an inferred Community with graded Participation.

### 6.6.2 Detection

The community-service detects candidate communities from co-occurrence signals, each computed over a sliding window from Activity and Relationship events:

| Signal | Computed from |
|--------|---------------|
| Interaction density | Activities with overlapping subjects; `responds_to` Relationships |
| Shared objects | Activities directed at the same Goals, Concepts or Resources |
| Shared tools | Activities using the same Resources and channels |
| Vocabulary convergence | Overlap in labels used by participants, beyond the base rate for the domain |
| Mutual trust | Direct trust relations (modelled, between participants) above threshold |
| Role differentiation | Participants enacting complementary roles (explorers and reviewers, askers and explainers) |
| Persistence | Recurrence of the pattern across windows |

A candidate is a set of entities whose pairwise signal scores exceed thresholds, found by community detection over the weighted interaction graph. A candidate becomes a `CommunityProposed` event when it persists for a minimum number of windows (default: three weekly windows) and has at least three participants; the community-service accepts it as `CommunityDetected`, with an explanation record listing the signals and their values. Detection is deliberately conservative: a spurious community wrongly groups people, which can lead to wrong inferences and to unwanted disclosure within the group.

### 6.6.3 Phases

Communities emerge, become active, decline and dissolve. Phase is recomputed each window:

- **emerging**: detected, persistence below the active threshold, vocabulary and roles still forming.
- **active**: persistent signals, differentiated roles, a recognisable repertoire.
- **declining**: interaction density and recurrence falling for several windows.
- **dissolved**: signals below detection thresholds for a sustained period (`CommunityDissolved`). The Community element remains, with its history; dissolution is an event in the community's life, not a deletion.

The folksonomological reification work anticipated "a culture where transient ad hoc communities are formed, do their jobs, and are dissolved". Representing dissolution, and merges and splits (`CommunityRevised` with predecessor and successor links), is what lets the DLA model such communities.

### 6.6.4 Communities of Practice

A Community is a Community of Practice to the degree that it shows Wenger's three characteristics: a shared domain of interest, joint engagement (members interact and help each other), and a shared practice (a repertoire of resources, ways of addressing problems, stories). The `is_cop` opinion is computed from: domain coherence (the community's activities concentrate on a domain), engagement (interaction density and role differentiation), and repertoire (vocabulary convergence and shared artefacts beyond what the domain alone predicts). Volume 7 describes how the DLA supports CoPs once detected.

## 6.7 Participation

**Participation** is the specialised Relationship between an entity and a Community.

| Field | Type | Meaning |
|-------|------|---------|
| `participant` | entity id | Person or DLA. |
| `community` | community id | |
| `mode` | enum | `observer`, `peripheral`, `contributor`, `practitioner`, `recognised-expert`. |
| `mode_opinion` | Opinion | Confidence in the mode assignment. |
| `signals` | map | Current values of the inputs (section 6.7.1). |
| `trajectory` | list of (mode, since) | Mode history. |
| `self_reported` | mode or null | What the participant says about their own participation. |

### 6.7.1 Inferring mode

Mode is inferred from five kinds of signal: trust (others' modelled trust in the participant within the community's domain), participation (frequency and recurrence of the participant's activities in the community), interaction (breadth of the participant's interaction partners), contribution (content produced, questions answered, artefacts added) and recognition (others seeking the participant out, crediting their contributions, deferring to their judgement).

| Mode | Typical signal profile |
|------|------------------------|
| observer | reads; little or no contribution; few interactions |
| peripheral | occasional contributions, mostly questions; interacts with a few members |
| contributor | regular contributions; answers some questions; growing range of partners |
| practitioner | sustained contribution across the domain; enacts complementary roles; trusted in the domain |
| recognised-expert | others seek them out and defer to them; high recognition and trust in the domain |

The thresholds are rules in the community rule store, and every assignment has an explanation record. Movement from observer towards practitioner is the trajectory Lave and Wenger described as legitimate peripheral participation; the `trajectory` field records it, and Volume 8, SCN-03, follows learners along it.

### 6.7.2 Participation is not membership

Participation has no "member/non-member" boundary. Someone who has read a community's discussions for a month is an observer participant, which is a real and important relationship. Treating observers as non-members would lose exactly the lurking newcomers the folksonomological reification work noted were once expected to read before contributing, and whom a supportive DLA might help move inward.
