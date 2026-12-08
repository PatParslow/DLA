# Chapter 2: Model Maintenance Theory

## 2.1 The core proposition

The DLA is founded on one hypothesis:

> Cognition consists principally of the maintenance of models.

An intelligent system, on this view, is one that continually creates models, revises them, connects them to each other, evaluates them against experience, and retires them when they stop being useful. Answers, recommendations, decisions and actions are products of that activity. They matter, but they are downstream of it: an answer is only as good as the model it was read off.

The hypothesis is the basis of ADR-001 (model maintenance as the primary activity) and of the first architectural principle, AP1 (models are fundamental), set out in ADD chapter 3 (`02-architecture/03-architectural-principles.md`). This chapter explains what the hypothesis means, where it comes from, what it implies for the architecture, where it may be wrong, and how two worked examples look when the hypothesis is taken seriously.

A word on terms. In this suite "model" never means "language model" unless it says so. A **model** is a coherent, maintained structure of model elements that represents something: a learner, a community, a body of knowledge, the DLA itself. A **model element** is any instance of an ontology kind (a Claim, a Stance, a Trust relation, a Goal, a Gap and so on; see Ontology chapter 1, `04-ontology/01-foundations.md`). In the implementation every model is a projection of the event log (ADD chapter 6, `02-architecture/06-event-architecture.md`).

## 2.2 The five operations of model maintenance

Model maintenance is not one activity but a family of five. Each has a direct counterpart in the DLA's event catalogue, and the correspondence is deliberate: if the theory says cognition is these operations, the architecture should make each of them a recorded, inspectable event rather than an implicit side effect.

### 2.2.1 Create

A new model element comes into existence because something has been observed, inferred or proposed that the existing models do not already cover. A learner says something the DLA has not heard before; a document makes a claim not yet in the knowledge model; a pattern of participation appears among people who had not previously interacted.

In the DLA, creation always passes through a proposal. A language model extracting candidate claims from a conversation emits `ClaimProposed`; the owning service (model-service) validates it and emits `ClaimRecorded` or `ProposalRejected`. Creation of a Stance follows the same path (`StanceProposed` then `StanceRecorded`), as does creation of a Goal (`GoalProposed` then `GoalAdopted`) and a Community (`CommunityProposed` then `CommunityDetected`). The two-step form exists because creating a model element is a cognitive commitment and must be checked, not merely performed.

### 2.2.2 Revise

An existing element changes because new evidence bears on it. Confidence in a Claim rises or falls (`ConfidenceUpdated`); a Stance moves from accept to suspend (`StanceRevised`, or `BeliefRevised` when the holder is the DLA itself); a Trust relation is updated after an interaction (`TrustRevised`); a learner model is revised (`LearnerModelRevised`).

Revision is the operation most systems handle worst, because most systems store current state and overwrite it. The DLA stores the revision as an event, so the previous state, the new state and the reason for the change are all retained. A revised element is still the same element: its identifier does not change, its revision number increments, and its history is the sequence of events that touched it.

### 2.2.3 Connect

An element is related to others. Evidence is attached to a Claim (`EvidenceAttached`); a Claim is linked to the Concept it concerns; two Concepts are related as prerequisite and dependent; a person is related to a Role in a Community (`RelationshipChanged`, `RoleInferred`, `ParticipationRevised`).

Connection is where much of the meaning lies. The architectural thesis holds that relationships are the primary social substrate, and the folksonomological reification work (Chapter 5) argues that meaning is a property of relationships rather than of isolated items. A Claim with no connections can be stored but barely used: it supports no inference, conflicts with nothing, and answers no question.

### 2.2.4 Evaluate

An element is tested against other elements or against the world. Reflection-service checks whether accepted Claims are consistent (`ContradictionDetected`); it checks whether self-predictions held (`SelfPredictionChecked`); it reviews trust relations whose evidence has aged (`TrustReviewed`); it runs scheduled reviews of a model (`ReviewCompleted`).

Evaluation is distinct from revision. Evaluation asks whether an element still fits; revision changes it. Evaluation can conclude that nothing needs to change, and that conclusion is itself recorded, because "reviewed and found sound on this date" is information that "never reviewed" lacks.

### 2.2.5 Retire

An element stops taking part in reasoning. A Claim superseded by better evidence, an ephemeral Claim that has expired, a Goal that has been satisfied or abandoned, a Community that has dissolved: each is retired (`ClaimRetired`, `GoalSatisfied`, `GoalAbandoned`, `CommunityDissolved`).

Retirement is not deletion. A retired element stays in the log, stays explainable, and can be cited in history ("the DLA used to believe X; it stopped on this date because of this evidence"). The only exception is erasure of personal data under data protection law, which is handled by a separate mechanism (ADD chapter 11, `02-architecture/11-security-privacy-safety-audit.md`). Retirement is also the main defence against unbounded growth (ANTI-11): a system that only ever adds elements will eventually reason over so much stale material that its models become incoherent.

## 2.3 Where the idea comes from: mental models

The idea that cognition centres on models is old, and the DLA builds on it rather than inventing it.

### 2.3.1 Craik: the small-scale model

Kenneth Craik, in *The Nature of Explanation* (Craik, 1943), proposed that an organism carries in its head a small-scale model of external reality and of its own possible actions, and uses it to try out alternatives, anticipate events and react to situations before they arise. Thought, on Craik's account, is the manipulation of such models, and its usefulness comes from the model sharing a relational structure with what it models: the model works because relations within it parallel relations in the world.

Two features of Craik's proposal carry directly into the DLA. The first is that a model is valuable because it supports **prediction**: it lets the holder ask "what would happen if?" without having to act. The DLA's self-predictions (Chapter 8) are the most explicit form of this, but every Claim with a confidence is implicitly a prediction about what further evidence will show. The second is that what matters is **relational structure**. A model is not a store of facts but a structure whose parts constrain each other, which is why the DLA treats relationships as first-class (AP1) and why understanding is defined below as coherence.

### 2.3.2 Johnson-Laird: reasoning with mental models

Philip Johnson-Laird's *Mental Models* (Johnson-Laird, 1983) developed the idea into a theory of reasoning. People, on this account, reason not primarily by applying formal rules of inference but by constructing models of the possibilities consistent with what they have been told, and reading conclusions off those models. Errors arise systematically when people construct one model and fail to consider alternatives that would falsify their conclusion.

This matters for the DLA in two ways. It gives a principled account of **learner error**: a learner's mistake is often evidence of a specific model, not random noise, and identifying the model is more useful than correcting the output (section 2.8). And it suggests what the DLA should do for itself: actively look for alternative models that would overturn its current conclusions. That is the job of contradiction detection and of discovery's treatment of Gaps (Chapter 7).

### 2.3.3 Building machines that learn and think like people

Lake, Ullman, Tenenbaum and Gershman (2017) argued that systems that learn and think like people should build causal models of the world that support explanation and understanding, rather than merely solving pattern-recognition problems; should ground learning in intuitive theories of physics and psychology; and should use compositionality and learning-to-learn so that knowledge can be recombined and extended to new tasks. Their argument was directed at machine learning research, but it identifies the same contrast this volume draws between answer-centric and model-centric systems. A system that predicts the next token or the next answer well may still lack a model that supports explanation, transfer and revision. The DLA's architecture places such models at its centre and uses statistical language models at the boundary, for perception and expression, in line with the division of labour the modelling-the-self work proposes (ADR-009; Chapter 10).

## 2.4 Where the idea comes from: belief revision and reason maintenance

Mental-model theory says what cognition operates on. Two traditions in artificial intelligence and logic say how a set of beliefs should change, and the DLA borrows from both.

### 2.4.1 AGM belief revision

Alchourrón, Gärdenfors and Makinson (1985) set out a formal theory of how a rational agent's belief set should change when it receives new information. The theory distinguishes three operations: **expansion** (adding a belief consistent with the existing set), **contraction** (removing a belief and whatever depends on it) and **revision** (adding a belief that conflicts with the existing set, which requires giving something up to restore consistency). Its postulates capture a principle of minimal change: when beliefs must be given up, give up as little as possible.

The DLA takes three things from this tradition. First, the vocabulary: creating a Claim the DLA comes to accept is an expansion; retiring one is a contraction; accepting a Claim that conflicts with existing Beliefs is a revision and must be resolved, not merely appended. Second, the principle of minimal change, which reflection-service applies when resolving a Contradiction: prefer revising the less entrenched Stance. Third, the idea of **entrenchment**: some beliefs are harder to give up than others. The DLA's classification of Claims into foundational, operational and ephemeral (Ontology chapter 7, `04-ontology/07-lifecycles-and-knowledge-types.md`) is a practical form of entrenchment ordering.

The DLA departs from AGM in one important respect. AGM belief sets are crisp: a sentence is believed or it is not. The DLA's Stances carry subjective-logic opinions with explicit uncertainty (Chapter 6). Revision therefore often means moving mass between belief, disbelief and uncertainty rather than flipping a sentence in or out of a set. And the DLA never exempts any Claim from revision, however entrenched (ANTI-09): foundational knowledge is reviewed rarely, not never.

### 2.4.2 Doyle's truth maintenance system

Jon Doyle's truth maintenance system (Doyle, 1979) addressed a practical problem: when a reasoning system changes one belief, how does it know which other beliefs were derived from it and must be reconsidered? Doyle's answer was to record, for every belief, its **justifications**: the beliefs it was derived from, including assumptions made in the absence of contrary evidence. When a supporting belief is withdrawn, the system follows the dependency records and withdraws or re-derives whatever depended on it.

The DLA's provenance requirements are a direct descendant of this idea. Every Claim's evidence, every confidence's explanation record, and every event's causation identifier together form a dependency network. When a source is found to be unreliable (SCN-06), the DLA can follow the network from that source to every piece of evidence it supplied, every Claim that evidence supported, and every Belief that rests on those Claims, and queue each for review. Without recorded justifications this would be impossible: the system would know a source was bad but not what it had been told by it.

Doyle's distinction between monotonic justifications and assumptions ("believe this unless told otherwise") also has a counterpart. The DLA's base rates and bootstrap trust assignments (`TrustAssigned`) are assumptions in this sense: they hold until evidence displaces them, and they are recorded as assumptions, so that they are not later mistaken for evidence.

## 2.5 Four derived definitions

If cognition is model maintenance, several familiar terms can be given working definitions in terms of it. The definitions are not offered as complete philosophical analyses; they are offered because each has a measurable counterpart in the architecture, which makes the theory testable within the system.

### 2.5.1 Learning is model improvement

A learner has learnt when their model has improved: when it predicts better, covers more cases, conflicts less with evidence, or connects to more of what they already know. On this definition, memorising an answer is learning only to the extent that it improves a model. The DLA's competence estimates are therefore not scores on items but Claims about models ("Ama's model of reference semantics predicts aliasing correctly in method calls"), each with evidence and confidence.

For the DLA itself, learning is the improvement of its own models: better calibrated confidence, more accurate trust, more successful self-predictions. Each of these is measurable from the log.

### 2.5.2 Understanding is coherence

A holder understands a domain when their models of its parts fit together: claims support each other, predictions derived from one part agree with predictions derived from another, and no unresolved contradictions remain among the claims that matter. Understanding on this definition is graded and structural. It cannot be read from any single Claim. The DLA can estimate it for a region of its knowledge model by looking at the density of support relations, the absence of open Contradictions, and the confidence of the Claims involved.

### 2.5.3 Reflection is models applied to models

Reflection occurs when a system's models take its own models as their subject. Checking whether two Beliefs are consistent, reviewing whether a trust relation is still justified, noticing that confidence in a domain has outrun the evidence: each is a model (of consistency, of trust dynamics, of calibration) applied to another model. The DLA's reflection-service exists to perform exactly this work (ADD chapter 8, `02-architecture/08-goals-discovery-reflection.md`).

### 2.5.4 Identity is a persistent self-model

A system has an identity, in the sense used here, when it maintains a persistent, revisable model of itself: its capabilities, limitations, interests, values, goals, relationships and the roles it enacts in different communities. Identity on this definition is not a fixed record or a label but a model that changes as the system changes, and a self model that never changes is probably inaccurate (Chapter 8). The definition is functional. It says nothing about experience, and ADR-013 forbids reading it as a claim about experience (Chapter 3).

## 2.6 Why model-centric rather than answer-centric

Most AI architectures are answer-centric: they are organised so that the response to a request is as good as possible. The DLA is model-centric: it is organised so that its models are as good as possible, and responses are derived from them.

The difference shows up in where effort and storage go. In an answer-centric architecture, the persistent stores hold inputs to answering (documents, embeddings, conversation logs) and the computation happens at answer time. In a model-centric architecture, the persistent stores hold the models themselves (Claims, Stances, Trust relations, Goals, Gaps), computation happens continuously as evidence arrives and as the agenda schedules reviews, and answering is a comparatively thin process that reads current model state and phrases it.

This has a consequence for what can be explained. An answer-centric system asked "why did you say that?" can at best point to the documents it retrieved. A model-centric system can point to the Claims it relied on, their evidence, the trust it placed in each source and why, and the events that produced each of those. Explanation becomes a query over the log rather than a reconstruction after the fact.

## 2.7 Competing viewpoints, and where the hypothesis may be wrong

The model maintenance hypothesis is a hypothesis. The DLA is designed on it because it is fruitful for the problem the DLA addresses, not because it is settled. Several serious positions disagree with it, and the architecture should be read with them in mind.

### 2.7.1 Competence without explicit models

The success of large statistical language models is the most immediate challenge. These systems perform well on many tasks that seem to require understanding, and they do so without any explicit, inspectable model of the kind the DLA maintains. If competence can arise from statistical pattern learning alone, perhaps explicit model maintenance is unnecessary.

The DLA's response is not to deny the competence but to locate it. A language model is very good at mapping text to text, and the DLA uses it for exactly that: extracting candidate structure from what learners say and phrasing what the DLA says back (AP8). What a language model does not provide is a persistent, attributable, revisable account of what a particular learner believes, which sources a particular community trusts, or why a particular belief changed last Tuesday. Those are the things an educational participant needs to hold, and they are what the DLA maintains. Whether a language model "has" internal models in some sense is an open research question; whether it has models the DLA can audit, revise under policy, and show to a learner is not, and the answer is no.

### 2.7.2 Embodied, enactive and situated views

A second family of positions holds that cognition is not primarily a matter of internal representation at all, but of skilled engagement with an environment, or of participation in social practice. On these views, much of what an expert knows is never represented as claims; it shows up in what they do.

The DLA takes this seriously in two ways. First, it adopts the situated view of learning as participation in communities of practice (Lave and Wenger, 1991; Wenger, 1998), and models participation, roles and trajectories directly (Chapter 9). Second, its Methods include apprenticeship and observation, which acknowledge that some knowledge is acquired by doing and watching rather than by being told. But the DLA is itself a text-based system without a body, and it does not pretend otherwise. Its models of a learner's skilled performance are Claims about that performance, with evidence drawn from what the learner produces. This is a real limit: there will be competences the DLA cannot represent well, and its learner models should carry high uncertainty about them rather than false precision.

### 2.7.3 Tacit and procedural knowledge

Closely related is the worry that a great deal of knowledge is tacit or procedural and resists being written down as propositions. A programmer's sense that a design "smells wrong" is real knowledge, but it may not be expressible as a Claim with evidence.

The architecture's partial answer is that Claims can be about procedures and judgements as well as facts ("Ben reliably identifies tight coupling in code review"), and that evidence can be behavioural. Its full answer is that the DLA does not need to capture all of a learner's knowledge to be useful; it needs to capture enough to support their development, and to know where its model is thin. A Gap that says "the DLA has little evidence about Ben's design judgement" is more useful than a confident but unfounded estimate.

### 2.7.4 Post-hoc models

A further possibility is that explicit models are often constructed after the fact to explain behaviour that was produced some other way. People confidently give reasons for choices that experiments show were driven by factors they did not mention. If this is common, a system that relies on stated models may be relying on rationalisations.

This applies to the DLA's models of learners: a learner's stated Stance may not be what drives their behaviour. The architecture handles this by keeping the learner's own Stance (what they say they believe) separate from the DLA's evidence-based Claims about them (what their behaviour indicates), and treating a divergence between the two as informative (Chapter 1, section 1.4.3). It also applies to the DLA's own self model, which is why self-predictions are checked against what actually happens rather than trusted (Chapter 8).

### 2.7.5 The cost of explicit maintenance

Finally, explicit model maintenance is expensive. Every Claim must be validated, attributed, related and reviewed. An answer-centric system avoids all of this cost. If the benefit of maintained models does not exceed their cost in practice, the hypothesis may be true of cognition and still a poor basis for an engineering design.

This is the objection the DLA is most exposed to, and it is an empirical one. The roadmap (ADD chapter 13, `02-architecture/13-roadmap.md`) is phased so that the value of maintained models can be checked early: phase P1 delivers persistent, evolving beliefs; P2 adds trust; P3 goals and discovery. If maintained models do not visibly improve the DLA's support for learners by the end of these phases, that is evidence against the design, and it should be reported as such. The research agenda (Chapter 11) lists "what constitutes effective model maintenance?" as an open question for this reason.

## 2.8 Worked example: a learner's model of object references

This example follows the first scenario in Chapter 1, section 1.4.1, through the DLA's event log. The scenario is part of SCN-01 (Volume 8). Event payloads are described rather than given in full; their schemas are in Volume 5. Sequence numbers are illustrative.

### 2.8.1 The first observation

Ama, studying object-oriented programming, tells `dla.pat-01` that their list ended up with three copies of the same point. Perception-gateway records the utterance and asks model-broker-service for candidate structure.

| Seq | Event | Producer | Content |
|---|---|---|---|
| 4101 | `UtteranceReceived` | perception-gateway | Ama's message and code |
| 4102 | `ModelCallCompleted` | model-broker-service | Local model call: extraction prompt, output, cost |
| 4103 | `StanceProposed` | perception-gateway | Holder Ama; Claim "assigning an object to a variable copies the object"; position accept; rationale: expectation stated in the message |
| 4104 | `StanceRecorded` | identity-service | Accepted as a learner Stance with opinion (0.33, 0.00, 0.67; 0.5): one supporting observation with W = 2 |

Perception-gateway does not create a Gap, and there is no "Gap proposed" event. A Gap is identified by discovery-service when it sees, for example, a learner Stance that conflicts with a well-supported Claim. The sequence continues:

| Seq | Event | Producer | Content |
|---|---|---|---|
| 4106 | `ContradictionDetected` | reflection-service | Ama's Stance conflicts with the DLA's Belief in the Claim "assignment copies the reference, not the object" (confidence (0.95, 0.00, 0.05; 0.5), foundational) |
| 4107 | `GapIdentified` | discovery-service | Does Ama's misconception extend beyond lists to parameter passing and aliasing generally? |
| 4108 | `ResponseDelivered` | interaction-service | A short explanation, plus a two-line probe: "Before you run this, what do you expect `b.x` to print?" |

The response at 4108 is a consequence of the Gap. The DLA does not know how general Ama's model is, so the most useful response combines a local fix with a probe that will produce evidence.

### 2.8.2 Evidence accumulates

Ama predicts that `b.x` will print the old value. It prints the new one. This is an `InteractionOutcomeObserved` event, and identity-service treats it as evidence on Ama's Stance: Ama's prediction was generated by the copying model. Two weeks later Ama's question about a cleared `ArrayList` arrives and is linked to the same Stance as further evidence. Ama's Stance now has three pieces of supporting evidence, and its opinion firms up.

The DLA's own model of Ama has meanwhile been revised. The Claim "Ama's model of reference semantics predicts aliasing correctly" has evidence against it from three observations, and its confidence has moved towards disbelief. This is the DLA's Claim about Ama, held separately from Ama's own Stance on the underlying Java Claim. Both are visible to Ama through the open learner model (ADR-017).

### 2.8.3 Discovery chooses a method

Discovery-service plans an investigation to resolve the Gap. Its candidate Methods include asking Ama directly, setting a tracing exercise, and suggesting a peer discussion with Chen, who worked through the same misconception last month and whose participation and consent settings permit the suggestion. The planner chooses the tracing exercise as cheapest for the evidence it yields (Chapter 7, section 7.6, shows the planner run). The exercise produces `InvestigationStepCompleted` events carrying Ama's predictions for six short programs.

Ama predicts four of six correctly once the programs involve explicit `new` calls, and fails the two involving method parameters. The investigation completes (`InvestigationCompleted`), and the outcome is precise: Ama's model has been repaired for assignment but not for parameter passing. The Gap is narrowed rather than closed, and a new, smaller Gap is identified for parameters.

### 2.8.4 Ama's model changes

After a session working through parameter passing, Ama states that "variables hold references to objects, and so do parameters". Perception-gateway proposes a Stance revision; identity-service records `StanceRevised` with Ama's position on the copying Claim moving to reject. Reflection-service resolves the Contradiction (`ContradictionResolved`) with the rationale that the learner revised their Stance, citing the events. Discovery-service records `GapResolved`.

The log now holds a complete account of how Ama's model changed: what it was, what evidence exposed it, which method was used, what the intermediate state was, and when and why it changed. Ama can see this history. Sam, Ama's lecturer, can see an aggregate of it if Ama has consented to that disclosure. Neither would be possible if the misconception had been noted only in a prompt.

## 2.9 Worked example: the DLA's model of a learner

The second example turns the lens around. The DLA's model of a learner is itself a model, maintained by the same five operations, and subject to the same failure modes.

### 2.9.1 Creation from thin evidence

When Dara first interacts with `dla.pat-01` at the start of a statistics module, the DLA's learner model for Dara is almost empty. It holds Dara's consent settings (`ConsentRecorded`), a Person element (`PersonRecorded`), and the module's operational Claims about what Dara is studying. Competence estimates do not yet exist. The DLA does not fill the gap with defaults presented as estimates: a competence Claim that has never received evidence has opinion (0, 0, 1; a), full uncertainty, and the interface shows it as "not yet known".

### 2.9.2 Revision from behaviour

Over three weeks, Dara's interactions supply evidence: correct worked answers, questions that reveal a confusion between standard deviation and standard error, and frequent requests to check answers before submission. Each is evidence on a specific Claim. The Claim "Dara distinguishes standard deviation from standard error" receives refuting evidence; the Claim "Dara can carry out a two-sample t-test with support" receives supporting evidence; and a Claim the DLA proposes about its own role, "Dara's correct answers in this module depend substantially on checking with the DLA", receives supporting evidence from the pattern of check requests. That last Claim matters for calibration (Chapter 1, section 1.4.3).

### 2.9.3 Connection to Dara's own Stances

Dara reports feeling "confident" about hypothesis testing. Identity-service records this as Dara's Stance on the Claim "Dara can carry out a two-sample t-test unaided", with position accept. The DLA's own confidence in the same Claim is low, because it has little evidence of unaided performance. Reflection-service notices the divergence. This is not a Contradiction between Claims; it is a calibration Gap: Dara's self-assessment and the evidence point in different directions. Discovery-service proposes an investigation whose Method is an unaided practice problem, offered to Dara with an explanation of why.

### 2.9.4 Contestation

Dara views the open learner model and disagrees with the DLA's low confidence in "Dara distinguishes standard deviation from standard error", saying the questions that produced the refuting evidence were asked early, before a lecture that cleared the confusion up. Dara's challenge is recorded as `LearnerModelContested` and enters as testimony Evidence on the Claim (ADR-017). The DLA does not simply defer, and it does not simply dismiss the testimony. The testimony moves the opinion towards uncertainty, and discovery-service raises a Question that a short check could answer. Dara answers two items correctly. The Claim is revised (`LearnerModelRevised`), and the explanation record cites both the testimony and the new evidence.

### 2.9.5 Retirement

At the end of the module, operational Claims about Dara's current assignments are retired; competence Claims persist but are reclassified for slower review. Ephemeral Claims about what Dara was looking at during particular sessions have long since expired. Retention follows Dara's consent settings and the classification of each Claim (ADD chapter 11).

### 2.9.6 What the example shows

The DLA's model of Dara is not a profile filled in once. It was created with full uncertainty, revised by behavioural evidence, connected to Dara's own Stances, evaluated against them, contested by Dara, revised again, and partly retired. Every step is an event. The model is better for having been contested, and the architecture made contestation cheap.

## 2.10 Architectural consequences

The hypothesis, taken seriously, produces specific architectural decisions. The table traces each to where it is specified.

| Consequence | Why it follows | Where specified |
|---|---|---|
| The model element, not the document, prompt or embedding, is the primary unit of computation | If cognition is maintenance of models, the system's state must be models | AP1; ADR-001; Ontology chapter 1 |
| Every model change is an event; models are projections of the log | Revision and retirement must keep history, and changes must be explainable | ADR-004; ADD chapter 6 |
| Creation passes through proposals that the owning service validates | Creating a model element is a commitment that must be checked | ADR-009; ADD chapter 6 |
| Claims are attributed and kept separate from Stances | Different holders hold different models of the same proposition | ADR-002; Ontology chapter 3 |
| Every Claim carries evidence and an explanation record | Reason maintenance requires recorded justifications | ADD chapter 7 |
| Classification governs review frequency and entrenchment | Not all beliefs should be equally easy to revise; none should be exempt | Ontology chapter 7; ANTI-09 |
| Reflection is a dedicated service with scheduled and triggered cycles | Evaluation of models is a distinct, continuous activity | ADD chapter 8 |
| An agenda drives work without conversation | Maintenance does not wait for a question | AP10; ADD chapter 8 |
| Retirement and retention are first-class | A system that only adds becomes incoherent | ANTI-11; Ontology chapter 7 |
| Language models propose; they do not write state | Statistical competence is valuable at the boundary but is not an auditable model | AP8; ADR-009; ANTI-10 |

The remaining chapters take up particular parts of this table. Chapter 6 treats confidence and trust; Chapter 7 treats Claims, Gaps and discovery; Chapter 8 the self model; Chapter 10 events. Chapter 3 takes the hypothesis to its most speculative extension and sets out the discipline that keeps that extension a research question.
