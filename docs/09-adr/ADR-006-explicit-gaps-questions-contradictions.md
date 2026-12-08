# ADR-006: Explicit gaps, questions and contradictions

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

A system can only work on what it can represent. Most knowledge systems represent what they know and leave what they do not know implicit: an absent row, a low score, a query that returns nothing. That is adequate for answering questions, where ignorance shows itself only when someone asks. It is inadequate for the DLA, which is meant to notice its own ignorance and the ignorance of its learners, decide which parts of it matter, and act to reduce them without being asked (AP4, AP5).

Several different kinds of not-knowing arise in the DLA's domain, and they call for different responses. The DLA's confidence in "spaced practice improves retention compared with massed practice" is `(0.25, 0.03, 0.72)`: it leans in favour but rests on very little ([Ontology chapter 3, section 3.5.2](../04-ontology/03-epistemic-elements.md)). Two textbooks define "polymorphism" incompatibly. Ama has adopted a goal that involves interfaces but has only weak evidence of competence in polymorphism, a prerequisite. Ben accepts that assigning an object variable copies the object, contrary to a well-supported Claim. The DLA has no Claim at all about whether the module's assessment uses Java 17 or Java 21 features. A learner's program behaves in a way the DLA's model of Java does not predict. The DLA itself has little evidence about how accurately it judges essay quality.

Each of these is something a good teacher or researcher would keep in mind as a known unknown. Each also competes for limited attention: a lecturer's DLA cannot investigate everything, and some unknowns are not worth closing. And people articulate their own uncertainty as questions, which reveal what they are trying to understand and often what they misunderstand.

Contradictions deserve particular care. A system that stores attributed Claims and Stances (ADR-002) will accumulate incompatible ones. If contradictions are not represented, they are resolved implicitly by whichever Claim a query happens to find first, or they make inference unsound.

## Problem

How does the DLA represent uncertainty, articulated questions and conflicts in its models so that they can be prioritised, investigated, explained and reported?

## Options considered

**Option A: implicit gaps.** Uncertainty is represented only by low confidence values and missing Claims. Questions are conversation turns. Contradictions are detected at query time and resolved on the spot by preferring the higher-confidence Claim. This needs no extra element kinds and keeps the model small.

**Option B: a task list of open issues.** Unknowns and conflicts are written as free-text items on a to-do list that the agenda processes. This makes them visible and schedulable with little modelling effort, and people find a task list easy to read.

**Option C: explicit Gap, Question and Contradiction element kinds.** Gaps (with kinds, scope, owner model, salience and status), Questions (with asker, form, motivating goals and answers) and Contradictions (with members, conflict type, detecting rule, severity and resolution) are first-class model elements with lifecycles and events.

## Decision

The DLA adopts **option C**.

- **Gap** is a model element owned by discovery-service, with the kinds of [Ontology chapter 5, section 5.3.1](../04-ontology/05-goals-questions-gaps-methods.md): `missing-claim`, `low-confidence`, `contested`, `contradiction`, `unexplained-observation`, `learner-prerequisite`, `misconception`, `coverage`, `self-knowledge` and `stale`. Salience is `importance × uncertainty_reducible × urgency` (section 5.3.2). Gaps can be resolved, accepted as known unknowns with a reason, and reopened.
- **Question** is a model element owned by discovery-service ([Ontology chapter 5, section 5.2](../04-ontology/05-goals-questions-gaps-methods.md)), raised by `QuestionRaised` and answered when an answer Claim reaches the confidence the asker's context requires. Learners' questions are also learner-model evidence.
- **Contradiction** is a model element owned by reflection-service ([Ontology chapter 3, section 3.6](../04-ontology/03-epistemic-elements.md)), with conflict types `direct`, `exclusive`, `inferential`, `stance-claim`, `stance-stance`, `prediction-outcome` and `temporal`, detected by rules in the claims rule store, given a severity, and resolved only by an explicit `ContradictionResolved` with a rationale. Every Contradiction gives rise to a Gap.
- Detection runs incrementally on relevant events and in full sweeps during reviews, scheduled by the agenda-service ([ADD chapter 8](../02-architecture/08-goals-discovery-reflection.md)).

## Consequences

**Positive.** Each example in the Context section becomes an element the DLA can rank, plan for and explain. The spaced-practice Claim yields a `low-confidence` Gap whose salience is high because the DLA's goal of supporting revision depends on it. Ben's misconception yields a stance-claim Contradiction and a `misconception` Gap in their learner model, which stays open as a learning opportunity until Ben's Stance changes, rather than being "resolved" by the DLA overriding them. The self model can report accepted Gaps in its own capabilities, so the DLA can tell people what it cannot help with.

**Storage and events.** Three more element kinds with lifecycles and some twenty events (`GapIdentified`, `GapResolved`, `GapAccepted`, `QuestionRaised`, `QuestionAnswered`, `QuestionWithdrawn`, `ContradictionDetected`, `ContradictionResolved` and their proposals). Gaps can be numerous; salience thresholds and acceptance keep the active set manageable, and resolved Gaps follow normal retention.

**Trust.** `ContradictionResolved` with `one_rejected` is trust evidence: claimants on the losing side receive negative ability evidence in the domain ([Ontology chapter 4, section 4.7](../04-ontology/04-trust.md)). This makes the resolution process consequential and therefore something to audit.

**Privacy.** Learner Gaps and Contradictions are `personal`. A misconception Gap is exactly the kind of judgement a learner should be able to see and contest (ADR-017).

**Interaction.** The DLA can say "I don't know whether the assessment uses Java 21 features; I've asked the module leader" or "the two textbooks disagree here; this is how each defines it", because it holds those states explicitly. It can also decline to pursue a learner's tangent and say why (an accepted Gap).

**Reasoning.** Contradiction detection needs structured propositions and a predicate catalogue with contradiction specifications (`exclusive`, `functional`). Text-only Claims are compared by the model broker only for candidate pairs sharing subjects and domain, and the language model's judgement enters as a proposal at hypothesis strength ([Ontology chapter 3, section 3.6.2](../04-ontology/03-epistemic-elements.md)).

**Performance.** Incremental detection on every `ClaimRecorded`, `ClaimRevised`, `StanceRecorded` and `BeliefCreated` adds work to the hot path; it is bounded by the relevance threshold (`b ≥ 0.2`) and by indexing Claims by predicate and subject. Full sweeps are scheduled off-peak.

**Implementation effort.** Moderate to high: detection rules, salience computation and Gap lifecycle management are substantial, and a poorly tuned salience function either floods the agenda or starves it. Tuning is an ongoing operational task.

**Negative.** Making unknowns explicit makes them numerous. A DLA with a few hundred active Concepts and forty learners can identify far more Gaps than it will ever pursue, and the agenda then spends effort ranking work that will never be done. The thresholds that keep the active set manageable also hide the Gaps below them, so a poorly calibrated salience function can make an important unknown as invisible as having no Gap model at all. Contradictions between text-only Claims depend on model-broker candidates entering at hypothesis strength, so they are found later and less reliably than contradictions between structured Claims.

**Neutral.** Nothing in this decision obliges the DLA to resolve every Gap or Contradiction. Accepting a Gap as a known unknown (`GapAccepted` with a reason) and resolving a Contradiction as `accepted_as_disagreement` are legitimate end states, and both remain visible and can be reopened when new evidence arrives.

## Rejected alternatives

**Option A** was rejected because implicit ignorance cannot be prioritised, explained or reported. A low confidence value does not say whether the Claim matters, whether it can be investigated, or whether someone has decided not to pursue it. Query-time conflict resolution silently discards one side, which is exactly what ADR-002 forbids, and gives different answers depending on which query runs first.

**Option B** was rejected because free-text task items have no structure for the DLA to reason over: they cannot carry salience computed from Goals, cannot link to the Claims and Contradictions they concern, cannot reopen when the Claims that closed them weaken, and cannot be handed to the planner as goal states (ADR-007). A to-do list is also how goals degrade into transient prompts (ANTI-06).

## Compliance

1. **Every Contradiction has a Gap.** A replay check confirms each `ContradictionDetected` is followed by a `GapIdentified` of kind `contradiction` referencing it.
2. **No silent conflict resolution.** A test records two Claims with a declared exclusive predicate and confirms that a Contradiction exists and that neither Claim's state changes without a `ContradictionResolved` event.
3. **Learner contradictions are not overridden.** A test confirms that a stance-claim Contradiction involving a learner is not resolved by any event other than a learner Stance revision or a DLA Belief revision.
4. **Salience inputs recorded.** Every Gap's salience has an explanation record listing importance, reducibility and urgency.
5. **Reopening.** A test weakens the Claim that resolved a Gap below threshold and confirms the Gap returns to `open`.

## Related

- **Principles:** AP4 (unknowns matter), AP5, AP2.
- **Requirements areas:** DIS, EPI, REF, IDN.
- **ADRs:** ADR-002, ADR-007 (discovery acts on Gaps), ADR-001, ADR-017.
- **Anti-patterns:** ANTI-01 chatbot drift, ANTI-06 goal amnesia, ANTI-09 facts without revision.
