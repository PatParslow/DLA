# Chapter 7: Claims, Gaps and Discovery

## 7.1 Why the DLA stores claims, not facts

Traditional information systems store facts. A database row saying a student is enrolled on a module, a knowledge-base triple saying Java supports single inheritance of classes, a document chunk in a vector store: each is treated, once stored, as true until someone overwrites it. Nothing in the storage records who asserted it, on what evidence, with what confidence, or how it has changed.

The DLA stores **Claims** instead (AP2, ADR-002). A Claim is a reified proposition, always attributed to a claimant, with Evidence, provenance, a confidence opinion, a classification and a revision history. "Java supports single inheritance of classes" is a Claim, asserted by (among others) the Java Language Specification as a Resource. "Ama understands recursion" is a Claim, asserted by the DLA on the basis of evidence from Ama's work. Nothing is exempt: even the DLA's foundational assumptions, such as its own trust principles, are Claims, revisable in principle.

The distinction is between certainty and its absence. A fact implies that the question is closed. A Claim acknowledges that someone said it, that there are reasons to accept it to some degree, and that it could be revised. For a learning system this is not pedantry. Learning is the revision of what one holds to be the case (Chapter 2). A system that stores facts has no representation of the thing learning changes.

The decision has consequences across every part of the architecture. They are taken in turn.

## 7.2 Consequences of claims, not facts

### 7.2.1 Storage

A Claim is a structured element, not a row or a string. Its storage holds the proposition (in a normalised form with a content hash, so that the same proposition asserted by different claimants is recognised as one Claim), the claimant or claimants, attached Evidence items (each with its own source, method and opinion), the current confidence opinion and its explanation record, the classification, the lifecycle state, and the revision number. Stances on the Claim are stored separately, each with its holder. In the implementation all of this is a projection of the event log: model-service rebuilds it by replaying `ClaimRecorded`, `EvidenceAttached`, `ConfidenceUpdated`, `ClaimClassified`, `ClaimRevised` and `ClaimRetired` events (ADD chapter 6, `02-architecture/06-event-architecture.md`).

Storage is therefore larger per item than a fact store. The design accepts this. The alternative is a store that cannot answer "who said so?", "on what evidence?" or "how sure are we?", which are the questions a learning participant most needs to answer. Unbounded growth is controlled by classification, retention and retirement (ANTI-11), not by stripping attribution.

### 7.2.2 Trust

Because every Claim has a claimant and every Evidence item has a source, trust can be applied to claims at all. A fact store cannot discount anything by trust: it has nothing to attach trust to. In the DLA, confidence is computed from evidence discounted by trust in each source and method (Chapter 6, section 6.8). If trust in a source later changes, every Claim it supported can be found and re-evaluated. Unattributed knowledge is an anti-pattern (ANTI-08) precisely because it breaks this link.

### 7.2.3 User interface

A DLA presenting Claims can show the learner what a fact-based system cannot: who claims this, how strongly it is supported, where opinion is divided, and how the DLA's view has changed. The interface should present Claims as claims ("the Java Language Specification states…", "most sources agree, but one disputes…", "I was confident of this until last week, when…"). It should not present them as bare assertions, except where confidence is high and attribution would be noise, and even then attribution must be one step away.

This also changes how the DLA talks about learners. "You understand recursion" becomes "the evidence from your last three exercises suggests you can write recursive functions on lists; I haven't seen you work with trees yet". The learner can inspect and contest the Claim (ADR-017).

### 7.2.4 Versioning

A Claim has a history, and the history is part of what the Claim is. When confidence changes, the previous value, the new value and the evidence that caused the change are all retained as events. A revised Claim keeps its identifier (`dla.pat-01/claim/0000001834` remains that Claim through every revision) and increments its revision number. This lets the DLA answer temporal questions ("what did you believe about this in October?"), explain its own development, and roll back a period of learning if a human reviewer finds it was corrupted (ADR-014).

### 7.2.5 Federation

When two DLAs exchange knowledge, they exchange Claims, not facts. A Claim received from `dla.reading-cop-01` arrives with its claimant chain intact: the peer DLA attests that some source claimed it, with some evidence. The receiving DLA records the peer as a further claimant, discounts the evidence by its own trust in the peer and in the original sources, and holds its own Stance. It never adopts the peer's confidence as its own. Content hashes let the two DLAs recognise that they hold the same proposition even though their identifiers differ. Facts could not federate this way: there would be no way to tell a peer's well-supported finding from its guess (Volume 7).

### 7.2.6 Reasoning

Reasoning over Claims is reasoning under uncertainty. Rules in the DLA's logic stores (`logic_store_named("claims")` and others; ADR-011) operate on Claims and Stances with their opinions, not on bare propositions. A derived Claim inherits uncertainty from the Claims it was derived from, and its Evidence records the derivation (Method: logical inference), so that if a premise is revised, the conclusion can be found and re-derived. Contradiction detection is a rule: two accepted Claims whose propositions are incompatible, or a Stance that conflicts with a well-supported Claim, produce `ContradictionDetected`. A fact store cannot represent a contradiction except as corruption; the DLA represents it as a model element and a Gap.

### 7.2.7 Discovery

Finally, Claims make discovery possible. A low-confidence Claim that matters, a Claim with dissenting evidence, a Claim resting on a single source: each is a Gap, an identifiable place where investigation would reduce uncertainty. A fact store has no gaps; everything in it is equally true, and everything outside it is simply absent. The DLA's representation of uncertainty is what tells it where to look (section 7.5).

## 7.3 Stances, and why misconceptions are first-class

### 7.3.1 Claims and Stances

A Claim records that a proposition has been asserted, by whom and on what evidence. It does not record who accepts it. That is the job of a **Stance**: a holder's position on a Claim (accept, reject or suspend), with an opinion and a rationale. A Stance held by the DLA itself is a **Belief**; the events `BeliefCreated` and `BeliefRevised` are Stance events with holder self (ADR-002; Ontology chapter 3, `04-ontology/03-epistemic-elements.md`).

Keeping Claims and Stances apart has an immediate payoff: the DLA can represent that different holders take different positions on the same Claim. The Claim "assignment of an object variable in Java copies the reference, not the object" can carry, at once, the DLA's accepting Belief (high confidence), Ama's rejecting Stance (Ama believes objects are copied), Ben's suspending Stance (Ben is not sure), and the first-year group's accepting community Stance. These coexist without contradiction in the store, because they are positions held by different holders. A Contradiction arises only when positions that must be reconciled conflict, such as two of the DLA's own Beliefs, or when the DLA judges that a learner's Stance conflicts with a Claim well enough supported that the learner would benefit from resolving it.

### 7.3.2 Misconceptions as learner Stances

A learner misconception is a learner Stance: the learner accepts a Claim the DLA has good reason to reject, or rejects one the DLA has good reason to accept. Representing misconceptions this way, rather than as error flags or notes in a prompt, has several consequences.

**Misconceptions are attributed and evidenced.** The DLA does not merely note "Ama is confused about references". It records the specific Claim Ama accepts, the evidence that Ama accepts it (what Ama said and did), and the DLA's confidence that Ama holds this Stance. This is the level of detail needed to design an activity that exposes the model (Chapter 2, section 2.8).

**Misconceptions have structure.** Because Stances attach to Claims, and Claims relate to Concepts, the DLA can see that several of a learner's Stances share a root ("variables hold values" underlies Stances about assignment, parameter passing and list mutation). Repairing the root repairs all of them.

**Misconceptions are respected as models.** A learner's Stance is a coherent model that usually makes correct predictions in familiar cases. Representing it as a Stance with an opinion and a rationale reflects that. It is not "wrong data" to be cleaned up; it is a model the learner holds for reasons, to be engaged with.

**Misconceptions can belong to communities.** A study group can converge on a misconception (Chapter 5, section 5.13). The community's Stance is recorded and attributed, and the DLA can address the group, not merely individuals.

**Learners own their Stances.** Identity-service owns learner Stances as part of the learner model. The learner can view them, and contest the DLA's account of them (`LearnerModelContested`). A learner who says "I don't think that, I was testing what would happen" supplies testimony that revises the Stance.

**The DLA's own misconceptions are possible.** Because the DLA's Beliefs are Stances too, the DLA can be wrong in the same structured way, and its Beliefs can be revised by evidence, including a learner's counter-argument. A design in which learners have Stances but the DLA has facts would make the DLA an oracle.

## 7.4 Classification

Every Claim has a classification: **foundational** (supports extensive reasoning, changes rarely: mathematical principles, well-established scientific principles, the DLA's trust principles), **operational** (supports current activities and changes with them: module specifications, project status, a learner's current assignment) or **ephemeral** (short-lived context: what is on the current page, what was said a minute ago). Classification governs review frequency, retention and how much a Claim may support (Ontology chapter 7, `04-ontology/07-lifecycles-and-knowledge-types.md`).

Classification is a practical entrenchment ordering (Chapter 2, section 2.4.1), with one firm rule: foundational knowledge is reviewed rarely, but it is never exempt from review (ANTI-09). A foundational Claim that is never reviewed is a fact by another name.

## 7.5 Gaps as knowledge

### 7.5.1 Representing ignorance

Most systems focus on what they know. The DLA treats what it does not know as important information in its own right (AP4, ADR-006). It represents explicitly:

- **Gaps**: recognised absences or weaknesses in knowledge. A missing Claim ("the DLA has no Claim about how this module is assessed"); a low-confidence Claim that matters ("the DLA's confidence that Dara can carry out a t-test unaided is mostly uncertainty"); a Contradiction (every Contradiction gives rise to a Gap); an unexplained observation ("three learners made the same unusual error this week"); a learner's missing prerequisite.
- **Questions**: active, articulated uncertainty: something someone wants to know. A Question may express a Gap and may be answered by Claims (`QuestionRaised`, `QuestionAnswered`, `QuestionWithdrawn`).
- **Contradictions**: recorded conflicts (`ContradictionDetected`, `ContradictionResolved`).
- **Uncertainty** within opinions: the u term of every confidence and trust opinion.

Gaps are first-class model elements with their own lifecycle: identified (`GapIdentified`), resolved (`GapResolved`), or accepted (`GapAccepted`), the last meaning that the DLA has decided the Gap is not worth resolving now, for a recorded reason. Accepting a Gap is not forgetting it. A Gap accepted because no method was available may be reopened when one becomes available.

### 7.5.2 Gaps support curiosity

Curiosity, in a system, is behaviour directed at reducing its own uncertainty where reducing it is worthwhile. Gaps make that possible. With Gaps represented, the agenda can prioritise them by how much the uncertainty matters (how many Goals or Claims depend on it), how cheaply it could be reduced (which Methods apply and at what cost), and how long it has been open. Discovery-service works through the prioritised Gaps between conversations, without waiting to be asked (AP10). A DLA with no Gap representation has nothing to be curious about: its knowledge is a set of stored items and its ignorance is invisible.

### 7.5.3 Gaps support metacognition

A sophisticated learner understands not only what is known but what remains unknown, and knows roughly how well they know what they know. The DLA aims to model this for itself, and to support it in learners.

For itself: the DLA's self model includes self-trust per domain (Chapter 8), calibrated against checked self-predictions. Its Gaps tell it, and anyone inspecting it, where its knowledge is thin. This lets it say "I don't know" accurately, and say "I'm not sure, and here is why" with substance.

For learners: the learner model can hold Gaps on the learner's behalf ("you haven't yet worked with recursion on trees"), and the DLA can help learners articulate their own Questions. A learner who can say what they don't understand, precisely, is most of the way to understanding it. The DLA can model this in learners through the open learner model, where Gaps in the learner's knowledge are shown alongside competences, not hidden.

## 7.6 Discovery as a first-class activity

### 7.6.1 Two questions

Knowledge does not appear on its own; it is discovered. An answer-centric system asks, of every uncertainty:

> What is the answer?

The DLA asks instead:

> How should this be investigated?

The second question treats the uncertainty as something to be reduced by a chosen method, at a cost, producing evidence of a known kind and trustworthiness. It allows the answer "it isn't worth investigating", and it makes the process of finding out visible and reusable. It is also a better model for learners: a learner who learns how to investigate has learnt something more durable than an answer (AP5, ADR-007).

The objective of discovery is to reduce uncertainty, not merely to produce an answer. An investigation that ends by showing the question is harder than it looked, or that the evidence is genuinely balanced, has succeeded if it reduced uncertainty about the state of knowledge, even if it reduced no uncertainty about the proposition.

### 7.6.2 The discovery workflow

The workflow, specified in ADD chapter 8 (`02-architecture/08-goals-discovery-reflection.md`), is:

1. A Gap is identified (`GapIdentified`).
2. Candidate Methods are selected according to the Gap's kind and the Methods' preconditions.
3. An Investigation is planned (`InvestigationPlanned`): a sequence of Method applications chosen by the planner, with a budget.
4. The Investigation runs (`InvestigationStarted`, `InvestigationStepCompleted`), producing Evidence.
5. Models are updated (`EvidenceAttached`, `ConfidenceUpdated`, Stance revisions).
6. The Investigation ends (`InvestigationCompleted` or `InvestigationAbandoned`), and the Gap is resolved, narrowed into new Gaps, or accepted.

### 7.6.3 Method selection is planning

Choosing a method is itself a reasoning task. The DLA uses PatLang's goal-oriented action planner for it: each Method is a planner action with preconditions, effects and a cost (ADR-007; Volume 6). The planner finds the cheapest sequence of Method applications that produces the evidence a Gap needs.

The following example, run with the PatLang v2 interpreter, plans an investigation of the Gap from Chapter 2: does Ama's misconception about object references extend beyond lists?

```patlang
# Methods as planner actions: preconditions, effects, cost.
# The gap: does Ama's misconception about object references survive a worked trace?
rule_add("available", ["ama"], [])
action_add("literature_review", [], [["evidence", ["published_account"]]], [], 4)
action_add("write_probe_program", [], [["artefact", ["probe"]]], [], 2)
action_add("run_trace_with_learner", [["artefact", ["probe"]], ["available", ["ama"]]],
  [["evidence", ["observed_prediction"]]], [], 3)
action_add("peer_discussion", [["evidence", ["observed_prediction"]]],
  [["evidence", ["peer_explanation"]]], [], 2)
print(plan([["evidence", ["observed_prediction"]]]))
print(plan([["evidence", ["observed_prediction"]], ["evidence", ["peer_explanation"]]]))
print(plan([["evidence", ["published_account"]]]))
```

Output:

```
[[write_probe_program, [], []], [run_trace_with_learner, [], []]]
[[write_probe_program, [], []], [run_trace_with_learner, [], []], [peer_discussion, [], []]]
[[literature_review, [], []]]
```

To obtain direct evidence of what Ama predicts, the planner chooses to write a probe program and then run a trace with Ama (cost 5). If the Gap also calls for a peer explanation, it extends the plan with a peer discussion, whose precondition (an observed prediction to discuss) the earlier steps satisfy. If the Gap only needs a published account of the misconception, a literature review suffices. The precondition `available(ama)` is a fact in the rule store; in the DLA it would be derived from Ama's consent and current activity, so a Method that needs the learner cannot be planned when the learner is not available or has not consented.

In the full design, the cost of a Method combines its resource cost with an adjustment for how far its evidence is trusted for the Gap's domain, so that a cheap Method producing weakly trusted evidence does not automatically win. Each planned Investigation records the plan and the alternatives considered, so that method choice is explainable.

## 7.7 Methods as objects with their own trust

### 7.7.1 What a Method is

A **Method** is a means of acquiring knowledge, modelled explicitly (Ontology chapter 5, `04-ontology/05-goals-questions-gaps-methods.md`): desk study, observation, measurement, experiment, simulation, logical inference, literature review, peer discussion, apprenticeship, reflection, benchmarking. Each has preconditions (what must be true to use it), effects (what kind of evidence it produces), a cost, and a record of how far the evidence it produces is trusted. Methods are registered and revised as model elements (`MethodRegistered`, `MethodRevised`).

### 7.7.2 Why methods need trust

Different methods produce evidence of different strength in different domains. A controlled experiment is strong evidence about a program's behaviour and weak evidence about what a learner understands. A learner's self-report is weak evidence about their competence and strong evidence about their confidence. A literature review is strong evidence about what the field holds and weak evidence about this particular module's rules. A language-model summary of a document is evidence about what the document probably says, never about whether it is right.

The DLA represents this as trust in Methods, keyed by domain like any other trust relation: the DLA's trust in "direct experiment" for "program behaviour" is high; its trust in "learner self-report" for "competence" is moderate. Method trust is one of the two discounts applied to every Evidence item (Chapter 6, section 6.8), alongside trust in the source.

Method trust is also revised by evidence. If investigations using a particular Method repeatedly produce evidence later contradicted by stronger methods, trust in that Method for that domain falls. If peer discussion turns out to be an unusually reliable way of exposing misconceptions in a particular community, trust in it there rises. The DLA learns how to find things out, as well as what it found.

### 7.7.3 Guarding against methodological fixation

Rising trust in successful Methods has a risk. The more the DLA trusts a Method, the more the planner will choose it, the more evidence it will produce, and the more it will be trusted. This is Einstellung: Luchins (1942) found that people who had solved several problems one way kept using that way when a simpler one was available (Chapter 3, section 3.7.2). A DLA that always sets a tracing exercise because tracing exercises have worked will miss cases where a conversation would have been quicker and better.

The architecture's defences mirror those against suggestion-driven narrowing (Chapter 5, section 5.14). Method trust decays towards uncertainty without fresh evidence, so an untried Method is not permanently disadvantaged. The planner's cost function can include an exploration allowance for Methods with high uncertainty in a domain. And reflection-service can monitor the diversity of Methods chosen for comparable Gaps over time, treating a steady narrowing as a signal for review.

## 7.8 Worked example: a Gap from uncertainty to resolution

SCN-07 (Volume 8) follows a Gap from uncertainty to resolution in full. This compact version continues the confidence example of Chapter 6, section 6.8.

**The Gap.** The Claim "Java's `ArrayList.remove(int)` shifts subsequent elements to the left" has confidence about (0.607, 0.157, 0.236): fairly well supported by a trusted textbook, disputed by a forum post from a source of uncertain reliability. Ben has asked about it, so it matters now. Discovery-service identifies a Gap: the Claim matters, has substantial uncertainty, and has unresolved dissent (`GapIdentified`, correlation with Ben's question).

**Method selection.** Candidate Methods: consult the language documentation (desk study, cost low, evidence trusted highly for API behaviour); run a short program (experiment, cost low, evidence trusted very highly for program behaviour); ask Sam (peer discussion, cost moderate, Sam's availability uncertain). The planner chooses desk study followed by experiment: both cheap, and together they give independent evidence from two Methods.

**Investigation.** `InvestigationPlanned` records the plan and alternatives. The documentation states that the method shifts subsequent elements to the left (`InvestigationStepCompleted`, Evidence: documentation passage, source the language's API documentation). Model-service attaches it (`EvidenceAttached`). A four-line program removes index 1 from `[a, b, c]` and prints `[a, c]` (`InvestigationStepCompleted`, Evidence: experiment output, Method direct experiment). It is attached too.

**Model update.** Confidence is recomputed with the two new items, each strongly supporting and each discounted by high trust in its source and Method, fused with the earlier evidence: belief rises well above 0.9 and uncertainty falls sharply (`ConfidenceUpdated`, explanation record listing all four items). The forum post's dissent remains in the record, now outweighed. Trust-service records negative evidence on the forum source in the domain of Java API behaviour (`TrustObserved`). On inspection, the forum post was about `LinkedList` iteration, not `ArrayList.remove(int)`. Perception-gateway had mis-extracted its Claim. The forum evidence is therefore withdrawn with a recorded reason (`EvidenceRejected`, reason: mis-extraction), the negative trust evidence on the forum source is reversed by a further `TrustRevised` citing the rejection, and the error is recorded against the extraction step (evidence on trust in that extraction prompt for this kind of source), not against the forum's author.

**Resolution.** `InvestigationCompleted`; `GapResolved`; `QuestionAnswered` for Ben, with the answer, the evidence and, because Ben is learning, a short note on how the question was investigated, so that next time Ben can run the four-line program first.

The example shows each strand of this chapter at work: an attributed Claim with dissent; confidence separate from trust; a Gap identified because uncertainty mattered; a Method chosen by planning; Methods with their own trust; models updated by evidence; a source error and an extraction error told apart because provenance was kept; and a learner shown how, not just what.

## 7.9 Summary of consequences

| Decision | Consequence | Reference |
|---|---|---|
| Claims, not facts | Attributed, evidenced, versioned, classified elements; content hashes for identity of propositions | AP2; ADR-002; Ontology chapter 3 |
| Stances separate from Claims | Many holders, many positions, one Claim; Beliefs are the DLA's Stances | ADR-002 |
| Misconceptions as learner Stances | Structured, evidenced, contestable; repaired at the root | ADR-017; ADD chapter 9 |
| Classification with no exemption | Review and retention by class; foundational Claims still reviewed | Ontology chapter 7; ANTI-09 |
| Gaps, Questions, Contradictions first-class | Curiosity and metacognition become computable; Gaps can be accepted for a recorded reason | AP4; ADR-006 |
| Discovery as a core activity | "How should this be investigated?" before "What is the answer?" | AP5; ADR-007; ADD chapter 8 |
| Methods as planner actions with trust | Method choice explainable; evidence discounted by method trust; fixation monitored | ADR-007; ADD chapter 8 |
