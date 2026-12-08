# ADR-017: Open learner models

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

The DLA builds a detailed model of each consenting learner: competence Claims per Concept with confidence and evidence, the learner's own Stances including inferred misconceptions, their Goals and the DLA's view of their progress, their Questions, interests, preferences, Participation in communities and identity strands ([Ontology chapter 6, section 6.3](../04-ontology/06-models-identity-community.md)). This model decides what the DLA does for the learner: which exercises it offers, which misconceptions it addresses, whom it suggests they ask, what it tells their tutor if they have granted that.

Models of people are often wrong. The DLA may infer that Dara holds the copy-on-assignment misconception from a hastily worded question, when Dara understands references perfectly and was asking about something else. It may rate Ama's competence in recursion low because Ama's correct solutions were produced in collaborative sessions, which are weighted down. It may place Eli as an observer in the study group when Eli takes part actively in a channel the DLA cannot see. The learner is often the person best placed to notice these errors, and for some components (their goals, interests and preferences) they are the best authority there is.

Bull and Kay's work on open learner modelling (2007) argues that learner models should invite the learner in: learners should be able to inspect, question and contest what the system believes about them, and doing so supports both model accuracy and learners' reflection on their own learning. There are also legal and ethical forces. Under UK GDPR, learners have rights of access to personal data about them and to rectification of inaccurate data, and automated inferences about people call for transparency. A hidden model of a learner's misconceptions and participation, used to steer their education, is the kind of processing those rights exist to check.

Openness is not free. Showing a learner "I think you hold a misconception about references" can discourage them if phrased badly, and showing raw opinions `(0.41, 0.22, 0.37)` helps nobody. Some model content concerns other people (a learner's Participation is partly inferred from others' behaviour towards them), which limits what can be shown.

## Problem

Can learners see and challenge the DLA's model of them, and if so, how does their challenge affect the model?

## Options considered

**Option A: closed learner models.** The model is internal; learners see only the DLA's behaviour. This avoids the work of making models presentable and avoids learners gaming or being discouraged by the model.

**Option B: read-only open models.** Learners can view their model but not contest it; corrections go through a tutor or an administrator. This provides transparency and supports access rights with less design complexity.

**Option C: open, contestable models with contests as evidence.** Learners can inspect every Claim and inferred Stance about them with its confidence and a plain-language explanation, see their Goals and progress, see who can see their model and change disclosure grants, and contest any element. A contest is recorded as testimony Evidence from the learner and can change the model.

## Decision

The DLA adopts **option C** (Bull and Kay, 2007; [Ontology chapter 6, section 6.3.3](../04-ontology/06-models-identity-community.md); [ADD chapter 9](../02-architecture/09-identity-learner-community.md)).

- The interaction-service provides open-learner-model views over the identity-service's learner model projection.
- Every learner-model value has an explanation record that can be rendered for a non-specialist ("I think you understand recursion fairly well: you solved four of five recursive exercises and explained base cases correctly to Ben last week").
- Every inferred Stance is shown with its evidence and flagged as inferred ([Ontology chapter 3, section 3.3.3](../04-ontology/03-epistemic-elements.md)).
- A contest emits `LearnerModelContested` and creates testimony Evidence from the learner, weighted as self-report for the kind of Claim (×0.5 for competence, ×1.5 for their own interests, goals and preferences, per [Ontology chapter 3, section 3.4.3](../04-ontology/03-epistemic-elements.md)), and may trigger a `probe-learner` investigation to gather fresh evidence. Resulting changes are `LearnerModelRevised` events.
- Learners see who can see their model and can change disclosure grants (`DisclosureGranted`, `DisclosureRevoked`).
- Past states are viewable by replay: "what the DLA thought you understood in October".

## Consequences

**Positive.** Errors in the model are found by the people best placed to find them. Dara contests the inferred misconception; the testimony evidence, weighted by the DLA's trust in Dara's self-knowledge in the domain, withdraws or weakens the Stance, and a probe confirms Dara's understanding. Ama sees that collaborative work was weighted down and asks for an individual exercise. Learners gain a view of their own learning that supports reflection. Access and rectification obligations are met by the normal operation of the system.

**Storage and events.** Contests add events and Evidence; explanations must be renderable, which may mean storing plain-language templates per operator and rule.

**Trust.** The DLA holds trust in each learner's self-knowledge per domain, earned from how their contests have fared against later evidence. A learner who contests accurately gains weight; one who contests every unfavourable judgement does not, because asymmetric trust updates apply.

**Privacy.** Views must show the learner only what concerns them. Participation and identity strands inferred from others' behaviour are shown as conclusions with evidence summarised so that other people's personal data is not disclosed. Disclosure-grant management in the view makes the learner the authority over who sees their model.

**Interaction.** Phrasing matters: misconceptions are presented as current understandings with evidence and a suggested next step, not as failures. The interaction-service's contracts for open-model views are among the most carefully designed. Views must indicate when a contest is pending and the model has not yet updated (ADR-004).

**Reasoning.** Every inference about a learner must rest on evidence that can be shown to them. Inferences that cannot be explained cannot be used in the learner model, which excludes opaque scoring.

**Performance and effort.** Rendering explanations for non-specialists, contest handling, probe investigations and disclosure management are substantial interface work.

**Negative.** Some learners may contest strategically to influence assessments the DLA reports to tutors; weighting self-report and probing mitigate but do not remove this. Openness constrains which modelling techniques the DLA can use.

**Neutral.** An open model is not an exhaustive dump. The view summarises where detail would expose other people's data or overwhelm the learner, and lets the learner go down to the evidence for any judgement; tutors' and reviewers' views are governed by the same disclosure grants, not by a separate hidden model.

## Rejected alternatives

**Option A** was rejected because hidden models of people's understanding and beliefs, used to steer their learning, are inaccurate without correction, conflict with access rights, and contradict the DLA's value of supporting the learner's own development. A learner who cannot see what the DLA thinks of them cannot reflect on it.

**Option B** was rejected because it makes learners spectators of errors they could correct, routes corrections through people with less knowledge of the learner's mind than the learner, and wastes the learner's testimony, which for goals, interests and preferences is the best evidence available.

## Compliance

1. **Coverage.** For a test learner, every Claim whose subject is the learner and every Stance the learner holds appears in the open-model view with a rendered explanation.
2. **Inferred flag.** Every inferred Stance shown is marked as inferred, with its evidence.
3. **Contest flow.** A test contests a competence Claim and confirms `LearnerModelContested`, a testimony Evidence item with the self-report modifier, a confidence recomputation, and an explanation record citing the contest.
4. **No third-party leakage.** A test confirms views contain no personal data about other people beyond what disclosure grants allow.
5. **History.** A test requests the view at an earlier sequence number and confirms it matches a replay to that point.

## Related

- **Principles:** AP11, AP3, AP7.
- **Requirements areas:** INT, IDN, PRV, AUD.
- **ADRs:** ADR-002 (learner Stances), ADR-003 (trust in self-knowledge), ADR-004 (history), ADR-012 (explainable opinions).
- **Anti-patterns:** ANTI-03 hidden state, ANTI-08 unattributed knowledge.
