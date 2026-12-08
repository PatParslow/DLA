# Chapter 9: Identity, Learner and Community Runtime

This chapter describes how the identity-service maintains the self model and learner models, how the open learner model is served, and how the community-service detects communities and infers participation at run time. The Ontology (chapter 6) defines the models; Volume 7 develops communities and Communities of Practice in depth.

## 9.1 Learner onboarding and consent

A learner model exists only for a person who has consented. Onboarding:

1. The owner or the learner initiates enrolment (the owner lists learners for a module; each learner is invited).
2. The interaction-service presents the consent terms: what the DLA will model, from which sources (conversations with the DLA; observed channels such as a module forum, if the learner agrees; assessment results, if the institution's basis and the learner's agreement allow), for what purposes, who can see what by default, retention, and how to withdraw. Terms are versioned Claims in the policy store.
3. The learner accepts (possibly with options declined, for example "do not use my forum posts"). The policy-service records `ConsentRecorded` with the terms version and options.
4. The identity-service creates the learner model assembly and the Person's `consent_ref`, and schedules the first identity review.
5. A short bootstrapping conversation records the learner's own goals, interests and preferences as testimony, giving the model a learner-authored starting point rather than an inferred one.

Without consent, a person may still appear as a claimant, an author or an observed community member (where the community's terms allow), but no Claims about their competence or Stances are inferred.

## 9.2 Learner model maintenance

### 9.2.1 Sources of evidence

| Source | Events | Typical Claims and Stances |
|--------|--------|----------------------------|
| Conversation with the DLA | `UtteranceReceived`, extraction proposals | questions asked, stances expressed, self-reported goals and interests, explanations given |
| Probe exercises (investigations) | `InvestigationStepCompleted`, evidence | competence evidence per Concept |
| Observed channels (with consent) | channel observations | peer explanations, questions, role enactment, participation |
| Assessment results (with basis and consent) | ingested Resources | measurement evidence |
| Contests | `LearnerModelContested` | testimony evidence |

### 9.2.2 Maintenance cycle

The identity-service maintains each learner model incrementally (on every relevant state-change event) and in a monthly review:

- **Incremental**: record stances (stated or inferred) from proposals; link new competence Claims and goals; update the assembly's summary views (strengths, open misconceptions, goals and progress).
- **Monthly review**: recompute the identity strands from role inference and participation; compare with the previous month and record changes (`LearnerModelRevised`); check for stale components (no evidence for months on a Concept still relevant to goals) and raise gaps; check for inferred stances older than a threshold that have never been confirmed, and lower their confidence or flag them for a light-touch probe.

### 9.2.3 Inferred stances

Inferring what someone believes from what they say and do is the most sensitive inference the DLA makes. The runtime rules are:

- An inferred stance needs at least one evidence item in which the learner's behaviour makes the stance the best explanation (an answer pattern, an explicit statement, an explanation given to a peer), and the inference's opinion reflects the evidence's strength.
- Inferred stances are always shown in the open learner model with their evidence, phrased tentatively ("I think you may believe that assigning one object variable to another copies the object, because...").
- A learner's contest overrides an inference unless strong contrary evidence exists, in which case the stance stays with lowered confidence and the disagreement is shown; the DLA never insists.
- Inferred stances about sensitive matters (beliefs about themselves, wellbeing) are not made at all. The DLA records what learners tell it about such matters as testimony, with `sensitive` disclosure, only if they choose to tell it.

## 9.3 The open learner model service

The interaction-service serves learner-facing views by reading the identity-service's learner model projection, with disclosure applied by the policy-service.

### 9.3.1 Views

| View | Content |
|------|---------|
| **Summary** | Goals and progress; strengths (high-confidence competence Claims); things to work on (weak prerequisites, open misconceptions); recent changes. |
| **Concept detail** | For one Concept: competence Claim, opinion in words and as a simple visual, evidence list with dates and activities, related stances, related goals. |
| **What the DLA thinks you believe** | Inferred and stated stances, each with evidence and a contest control. |
| **History** | How the model has changed: point-in-time views (served by point-in-time replay workspaces, cached per month). |
| **Sharing** | Who can see what; grants and revocations. |
| **Data** | Export of the learner's data; erasure request. |

### 9.3.2 Rendering explanations

Explanations are rendered from explanation records by templates first; a language model is used only to smooth phrasing, under a prompt contract that forbids adding content not in the record and is checked by comparing the output's mentioned evidence items against the record. A learner always sees the specific evidence, not a generated paraphrase of it.

Opinions are presented in words that keep uncertainty visible: "strong evidence you understand this" (`b ≥ 0.7`, `u ≤ 0.2`), "some evidence, not much yet" (high `u`), "mixed evidence" (`b` and `d` both substantial), "no evidence yet" (`u` near 1). The mapping is policy and is shown in the view's help.

### 9.3.3 Contests

A contest creates `LearnerModelContested` with the learner's statement. The identity-service converts it into testimony evidence against (or for) the contested element, weighted as self-report for competence Claims and fully for goals, interests and preferences. It recomputes, and if the contest concerns competence and the evidence remains mixed, it proposes a probe investigation, which the learner can accept or decline. The outcome, whatever it is, is shown to the learner.

## 9.4 Self model maintenance

The identity-service assembles the self model from the elements listed in Ontology chapter 6, section 6.2.1, with the reflection-service supplying self-prediction results and Beliefs.

- **Capabilities** are updated from self-prediction checks, investigation outcomes, extraction validation rates and the fate of the DLA's own Claims.
- **Limitations** are maintained from accepted self-knowledge gaps and from capabilities whose confidence is low with high certainty (the DLA has good evidence that it cannot do something).
- **Identity strands** of the DLA (tutor in a module, contributor in a reading group, technology steward in a CoP) are inferred like anyone's, from its activities and others' recognition.
- **Operating state** (models available, freezes, degraded modes) is recorded as operational Claims about itself, updated from substrate events.

A quarterly self-review produces a narrative summary Claim of how the self model has changed, with evidence. The interaction-service uses the self model when people ask what the DLA can do, when declining requests outside its capabilities, and when qualifying its own judgements with its self-trust ("I'm often wrong about this kind of judgement; please check with your tutor").

Self model presentation is constrained by the claims discipline (chapter 11, section 11.6): it describes functional capabilities and records, never experiences.

## 9.5 Community detection at run time

### 9.5.1 Windows

The community-service works in weekly windows (configurable). For each window it computes, from Activity, Relationship and Participation-observation events in the window:

- an interaction graph over entities (edge weight from interaction density, shared objects, shared tools);
- vocabulary profiles per entity (labels and Concept references, trust-gated);
- role enactment evidence per entity per context.

Graph computations are bounded by window size. At the reference scale (up to 300 observed people), a weekly window has thousands of edges, not millions; clustering is milliseconds to seconds. The scaling assumption must be benchmarked on synthetic windows of increasing size before deployment at larger scale.

### 9.5.2 Detection and tracking

1. **Cluster** the window's interaction graph (a modularity-based method over weighted edges, deterministic given ordered input, so replay reproduces it).
2. **Match** clusters to existing Communities by participant overlap and domain similarity. A matched cluster updates its Community's signals; an unmatched cluster becomes a candidate.
3. **Persist**: a candidate seen in three consecutive windows with at least three participants is proposed (`CommunityProposed`) and accepted (`CommunityDetected`) with an explanation record of its signals.
4. **Phase**: each Community's phase is recomputed from its signal trend (Ontology chapter 6, section 6.6.3).
5. **Merge and split**: when a Community's participants divide into two persistent clusters, or two Communities' clusters coincide over several windows, `CommunityRevised` records the split or merge with predecessor and successor links.

### 9.5.3 Participation and roles

For each participant in each Community, the community-service updates the five participation signals and recomputes mode by the rules in the community store (Ontology chapter 6, section 6.7.1), emitting `ParticipationRevised` when the mode or its confidence changes materially. It emits role-enactment evidence for the identity-service, which records `RoleInferred` and maintains identity strands.

### 9.5.4 Consent and communities

Observing a community requires both the owner's configuration and the community's agreement (for example, a module forum whose terms tell participants the DLA observes it). Participation for people who are not consenting principals is modelled only in aggregate or pseudonymous form: the community model can say "five regular contributors, two of whom answer most questions", without building personal models of non-principals. Personal participation is recorded only for consenting principals.

## 9.6 Supporting communities

When a Community shows Community-of-Practice character (`is_cop` confidence above threshold), the DLA can support it, always within the community's norms and through the interaction-service:

- **Newcomer support**: noticing observers and peripheral participants whose goals match the community's domain, and suggesting low-risk ways in (a question they could answer, a thread to read), within their outreach budgets.
- **Ethnographer role**: summarising for the community's stewards how its tools and practices are being used, from aggregate signals.
- **Explorer role**: bringing relevant Resources into the community, attributed, with the DLA as claimant.
- **Countering narrowing**: the folksonomological reification work warned that suggestion features can narrow a community's vocabulary. The DLA does not auto-suggest labels from the dominant vocabulary; when it suggests, it includes less common but relevant alternatives, supporting the Editor role.

Volume 7 specifies these roles, their limits and their evaluation.
