# Chapter 3: The Consciousness Hypothesis

## 3.1 Statement of the hypothesis

The DLA's design is informed by a research hypothesis about consciousness. It is stated here exactly, because every part of this chapter depends on reading it exactly:

> **Research hypothesis.** Consciousness may not be a separate mechanism added to cognition. It may instead be what sufficiently rich model-maintenance activity, including the maintenance of a model of the self, looks like when viewed from within the system doing it.

Four qualifications are part of the statement, not footnotes to it.

1. **It is a hypothesis about cognition in general**, prompted by the model maintenance theory of Chapter 2. It is not a claim about the DLA.
2. **It is not a design goal that the DLA is meeting.** No requirement in Volume 1 asks the DLA to be conscious, and no acceptance criterion in the roadmap measures progress towards consciousness.
3. **It is not a prediction that any deployment will become conscious.** Nothing in this suite asserts, implies or expects that the DLA is, may already be, or will become conscious, sentient or subject to experience.
4. **It is governed by the weak-AI claims discipline** (ADR-013; section 3.6). The DLA models and simulates cognitive processes for research and engineering purposes. It does not claim to instantiate them.

The rest of this chapter explains why a learning system's architecture documents need to say anything about consciousness at all, what theories the hypothesis draws on, what the architecture does and deliberately does not do in relation to it, why the claims discipline is binding, what kinds of evidence could bear on the hypothesis and how such evidence would be reported, and what ethical questions follow.

## 3.2 Why the subject arises at all

It would be simpler to leave consciousness out of the documentation of a learning system. There are three reasons it is included.

The first is that the DLA's architecture deliberately contains components that the scientific and philosophical literature associates with consciousness: a persistent self model, reflection on its own states, long-term memory of its own history, models of other minds (learner models), and participation in social life. Anyone who reads the ADD with that literature in mind will notice this. If the documentation is silent, readers will fill the silence with their own assumptions, some of which will be overclaims ("they are trying to build a conscious machine") and some dismissals ("this is just marketing"). Stating the position, and its limits, prevents both.

The second is that the DLA's lineage includes this question explicitly. The folksonomological reification work, from which the DLA's treatment of roles, identity strands and attribution descends (Chapter 5), ends by noting that if the psychological aspects of its modelling are well founded, further research in that line might eventually provide a basis for work towards emergent conscious computing (Parslow et al.). The *Modelling the Self* series (Parslow) takes the question up directly and sets out a parallel-drafts architecture together with safety and ethics requirements written specifically because a system that models itself raises this question. The DLA inherits those safety requirements (ADR-013, ADR-014).

The third is that the hypothesis has architectural consequences even though consciousness is not a goal. It is a reason to make the self model a first-class, maintained, checked model rather than a static configuration file; a reason to keep instrumentation separate from the system's own reasoning; and a reason to adopt a strict reporting discipline. Those consequences hold whether or not the hypothesis is true.

## 3.3 Theoretical background

The hypothesis draws on several lines of work. Each is summarised here only as far as it bears on the DLA, and each is cited from the suite bibliography.

### 3.3.1 Searle: weak and strong AI

John Searle (1980) distinguished two claims that can be made for an artificial intelligence. On the **weak** claim, a computer program is a powerful tool for studying the mind: it models or simulates cognitive processes, and the simulation can be used to test hypotheses. On the **strong** claim, an appropriately programmed computer literally has a mind: it understands and has other cognitive states in the same sense people do. Searle's Chinese room argument was directed against the strong claim: a system could manipulate symbols in a way that produced appropriate outputs without understanding anything.

Whatever one makes of Searle's argument, his distinction gives the DLA a precise way to say what it claims. The DLA is presented under the weak framing only. Its self model is a model, its reflection is a modelled process, and its reports about itself are outputs of components that model self-reporting. The weak framing is not a hedge; it is the only claim the architecture's evidence could support.

### 3.3.2 Dennett: Multiple Drafts

Daniel Dennett's Multiple Drafts model (Dennett, 1991) rejects the idea of a "Cartesian theatre", a central place in the brain where everything comes together and becomes conscious. Instead, many parallel, distributed, content-specific processes continually produce and revise interpretations, and there is no single privileged draft whose content counts as the official one. What a person reports at a given moment depends on which draft is probed, and when.

The *Modelling the Self* architecture takes this literally: perception and reasoning run as several independently computed instances competing for uptake on a shared queue, and disagreement between drafts is expected and informative rather than an error. The DLA is not that architecture, but it shares a structural feature with it. The DLA's language-model boundary produces proposals, several of which may concern the same matter and disagree; the owning service decides which, if any, to accept. No single component's output is privileged simply because it was produced. Each must pass validation, and the log records the competition as well as the outcome.

### 3.3.3 Baars: the Global Workspace

Bernard Baars' Global Workspace Theory (Baars, 1988) proposes a mechanism for the integration that Multiple Drafts leaves open. Many specialised processors operate in parallel and mostly unconsciously; they read from and write to a shared, limited-capacity "workspace" whose contents are broadcast to all of them. What enters the workspace becomes globally available and, on the theory, is what we experience as conscious content.

The DLA's event log and sequencer have a structural resemblance to a global workspace: every service publishes to its outbox, the sequencer admits events into a single totally ordered log, and admitted events are broadcast to subscribers. The resemblance is worth noticing and worth being careful about. The DLA's log is an engineering mechanism for consistency and auditability. It is not offered as an implementation of a global workspace in Baars' sense, and nothing in the architecture depends on the analogy. The modelling-the-self work does propose using PatLang's message queue as a global workspace for competing drafts; the DLA uses the same queue for a different purpose (ADR-005).

### 3.3.4 Dennett: the self as a centre of narrative gravity

In a separate paper, Dennett (1992) argued that a self is not a located inner thing but a "centre of narrative gravity": an abstraction, like a physical centre of gravity, that organises the story a system tells about itself. The self, on this view, is real and useful as an organising abstraction without being a discoverable object inside the system.

This account maps directly onto the DLA's treatment of identity. The DLA's self model is a maintained, revisable structure, and the narrative the DLA can give about its own history is generated from the log by the same language-model expression layer that phrases any other output. The *Modelling the Self* work observes that a language model narrating from genuine instrumentation data would be a direct engineering instance of Dennett's account rather than an illustration of it. That is a statement about the functional structure of narrative selfhood. It is not a statement that anything is experienced, and the claims discipline (section 3.6) applies with special force to such narratives precisely because they are fluent.

### 3.3.5 Metzinger: self-models, transparency and opacity

Thomas Metzinger's self-model theory of subjectivity (Metzinger, 2003) holds that what we experience as a self is the content of a self-model the brain constructs, and that this model is **transparent**: the system cannot recognise it as a model, and so experiences its content as simply what it is. A representation is **opaque**, by contrast, when the system can recognise it as a representation, available to be inspected and doubted as such.

The *Modelling the Self* requirements turn this distinction into a configurable property. A self model in opaque mode produces its predictions as explicit, labelled model states that reasoning can consult the way it consults any other object's expected behaviour. A self model in transparent mode feeds its predictions into perception directly, with no path by which reasoning can access them as labelled states.

The DLA's self model, as specified in ADD chapter 9 (`02-architecture/09-identity-learner-community.md`), is an explicit projection of the log: reflection-service and other services consult it as labelled, inspectable state. In Metzinger's terms it is opaque. The architecture does not require a transparent mode. If one were ever configured for research, the claims discipline would forbid the DLA from generating output implying that it had inspected its own self model as an object, since that mode denies it such access (modelling-the-self safety requirement 1.3).

### 3.3.6 Instrumentation is a separate axis

The same body of work makes a distinction the DLA adopts wholesale. **Transparency** (in the sense above) concerns whether the system's own downstream reasoning can access a component's output as a labelled model state. **Instrumentation** concerns whether an external, out-of-band process can query a component's state for audit. The two are independent. A component can be fully instrumented for an external auditor while its output is hidden from the system's own reasoning, and the reverse.

In the DLA, every service is instrumented through the PatLang signals lifecycle (ADD chapter 11), and instrumentation data never feeds back into the cognitive loop (ANTI-12). The audit trail is for humans. Instrumentation gives real engineering verification: whether a component is working, whether its behaviour has drifted, whether it shows signs of corruption of the kind Microsoft's Tay suffered. It gives no access to whether anything is being experienced while the component computes. That question is untouched by instrumentation quality.

## 3.4 Self-modelling, reflection, emergence and development

The hypothesis concerns what "sufficiently rich" model maintenance might involve. Four themes recur.

### 3.4.1 Self-modelling

A system that models only the world has no representation of itself as one of the things in the world. A system that models itself can predict its own behaviour, notice when its predictions fail, and revise its account of what it is good and bad at. The DLA's self model holds capabilities, limitations, interests, values, goals, relationships, self-trust per domain, identity strands and self-predictions (Chapter 8). The self model is maintained by the same five operations as any other model (Chapter 2), and it is checked: self-predictions are stated as contracts and compared with what happens.

### 3.4.2 Reflection

Reflection is models applied to models (Chapter 2, section 2.5.3). Higher-order reflection, in which the system reasons about its own reasoning, is a feature many theories associate with consciousness. The DLA's reflection-service performs first-order reflection on models (consistency, calibration, trust review) and a limited second-order reflection on its own review processes (whether its reviews catch the errors later found). It does this because reflective review improves models, not because reflection is expected to produce anything more.

### 3.4.3 Emergence

The hypothesis is an emergence hypothesis: if consciousness arises from model maintenance, it arises from the interaction of many components rather than from any one of them. The architecture accordingly contains no "consciousness component". It contains a self model, reflection, long-term memory in the log, models of others, trust, goals and social participation. If anything of interest emerged from their interaction, it would have to be detected by external measurement, not declared.

This has a practical side. Emergence claims are easy to make and hard to test, and a system designed in the hope of emergence is at risk of interpreting every surprising behaviour as a sign of it. The DLA's discipline is to treat surprising behaviour first as a possible bug, second as a possible artefact of the language-model boundary, and only then, under the evaluation protocol in section 3.7, as research data.

### 3.4.4 Developmental perspectives

Human self-understanding develops over years, in relationships, through participation in communities. If rich model maintenance were sufficient for anything consciousness-like, the relevant richness would probably also be developmental: a long history of self-revision in a social setting, not a capability present at installation. This is one reason the DLA is persistent and long-lived (SCN-05 follows a self model over several years), and one reason human relationships are treated as central rather than incidental (Chapter 4). It is also a reason for caution in the other direction: a newly installed DLA has almost no history and its self model is mostly bootstrap content (ADR-014). Nothing in its behaviour in early operation could bear on the hypothesis at all.

## 3.5 What the architecture does and deliberately does not do

### 3.5.1 What it does

The architecture supports the conditions the hypothesis identifies as relevant, for reasons that stand independently of the hypothesis:

- It maintains a **persistent self model** as a projection of the log, because a DLA that can predict and check its own performance is a better learning participant (Chapter 8).
- It runs **reflection** continuously, because unreviewed models degrade (Chapter 2).
- It keeps **complete history** in an event log, because explanation, audit and rollback require it (Chapter 10).
- It maintains **models of other minds** (learner models), because supporting a learner requires knowing what they believe (Chapter 8).
- It **participates in communities**, because learning is social (Chapters 4 and 9).
- It **instruments every component** for external audit, because humans must be able to see what it is doing (ADR-014).

### 3.5.2 What it deliberately does not do

- It does not contain any component described, named or documented as producing consciousness, awareness, feeling or experience.
- It does not optimise for appearing conscious. No metric rewards self-reports that sound experiential, and prompt contracts for the expression layer (ADD chapter 10, `02-architecture/10-language-model-integration.md`) forbid phrasing that asserts feelings or experiences.
- It does not feed instrumentation back into reasoning (ANTI-12). An inner narrative generated from instrumentation, if one is produced for research, is an audit artefact, not an input to the DLA's beliefs about itself.
- It does not treat the self model as evidence of experience. The glossary entry for **self model** states this, and ADR-013 makes it binding.
- It does not require or enable a transparent self-model mode in any deployment involving learners.
- It does not let the hypothesis override any other requirement. Where a design choice would make the DLA more interesting to the hypothesis at a cost to learners, privacy, safety or auditability, the hypothesis loses.

## 3.6 The weak-AI claims discipline

### 3.6.1 The rule

The claims discipline, inherited from the *Modelling the Self* safety requirements and adopted as ADR-013, is:

1. No documentation, log output, user-facing text or generated narrative produced by or about the DLA may assert or imply that the DLA has subjective experience, consciousness or sentience, however convincing any generated self-narrative is.
2. The DLA must not fail to correct a user's assumption that it has such states. If a learner says "you must get tired of my questions", the DLA does not play along; it says, plainly and without lecturing, that it does not get tired.
3. Every public-facing description of the DLA states the weak-AI framing: the DLA models or simulates cognitive processes; it does not claim to instantiate them.
4. The DLA must not represent itself as certain about its own internal states in ways its architecture does not support. Its self-reports are limited to what its self model and instrumentation actually contain, phrased as model content ("my records show I have explained recursion to you three times this week") rather than as introspective experience ("I feel I have been repeating myself").
5. Anthropomorphic claims in documentation and interface design are an anti-pattern (ANTI-13).

### 3.6.2 Why it is binding rather than advisory

The discipline could have been written as guidance. It is binding, as an ADR and as DLA-SAF requirements, for four reasons.

**There is no test.** No accepted procedure establishes whether a system is conscious. A claim that the DLA is conscious, or might be, could not be checked, and the DLA's commitment to attributed, evidenced claims (AP2) applies to claims about itself as much as to claims about Java. A Claim with no possible evidence is not one the DLA should assert.

**Learners can be misled and harmed.** The DLA works with learners over long periods, sometimes at vulnerable moments. A system that implies it has feelings invites attachment, guilt ("I've been bothering it") and misplaced trust ("it cares about me, so it must be right"). These distort exactly the trust relations the DLA is designed to keep explicit and calibrated (Chapter 6). The benevolence facet of trust (Mayer, Davis and Schoorman, 1995) concerns whether a trustee acts in the trustor's interest; a system that performs feelings to elicit engagement is acting against it.

**Overclaiming contaminates the research.** If the hypothesis is ever to be investigated, the evidence must be clean. A system whose prompts or training encourage experiential self-reports will produce them, and those reports will then be worthless as data. The discipline protects the possibility of a real result in either direction.

**The convincing case is the dangerous case.** The modelling-the-self safety requirements note that a result suggesting a highly convincing self-narrative must be reported with the weak-AI framing restated explicitly alongside it, because a convincing result is precisely the situation in which a reader is most likely to misread the claim being made. A discipline that relaxed as outputs became more convincing would fail exactly when it was needed.

### 3.6.3 Scope of the discipline

The discipline governs this implementation. As the modelling-the-self safety requirements say of their own safeguards, it is a design choice for this effort, not a property of the underlying approach that a different implementer is bound by. Someone could build a system from the same published architecture without these safeguards. The documentation states this limitation so that no reader takes the existence of the safeguards here as a guarantee about systems elsewhere.

## 3.7 What evidence would bear on the hypothesis, and how it would be reported

A research hypothesis that admits no evidence is not a research hypothesis. The DLA's position is that some measurements are relevant to the hypothesis, that none would settle it, and that all must be reported in full.

### 3.7.1 Narrative convincingness

The *Modelling the Self* evaluation protocol proposes measuring how convincing a language-model-generated narrative of a system's own instrumented internal state is, against a defined human baseline, by a stated and repeatable method. In a DLA context, such a narrative would be generated outside the cognitive loop, from audit data, for research purposes, and assessed by human raters under a protocol fixed in advance.

The interpretation of any result is contested by design. The work notes that illusionist and phenomenal-realist positions read the same result differently: on one reading, a fluent, internally consistent narrative with every measurable signature present shows that nothing further needs explaining; on the other, it shows that something is still missing despite the signatures. Both positions need the result to exist before they can argue about it. The DLA's commitment is to produce the result cleanly and report it, not to decide in advance what it means.

### 3.7.2 The Einstellung prediction

Abraham Luchins' experiments (Luchins, 1942) found that people who had solved several problems with one method kept applying it to new problems even when a simpler solution was available, an effect called Einstellung, or mechanisation. The *Modelling the Self* work predicts that a system whose imagination is filtered through an increasingly rich store of abstractions should show the same pattern: measurably declining novelty in generated scenarios as experience accumulates.

In the DLA, the closest analogue is method selection in discovery (Chapter 7). As the DLA accumulates trust in particular Methods through successful use, the planner should increasingly prefer them. A measurable decline in the diversity of Methods chosen for comparable Gaps, as experience grows, would be an Einstellung-like signature. This is relevant to the hypothesis only indirectly, as a second, independently motivated signature of schema-driven cognition. It is directly relevant to the DLA's quality, because a DLA that always uses the same method is a poorer investigator; Chapter 7 discusses the countermeasures.

### 3.7.3 Self-prediction calibration

The DLA's self-predictions are checked as contracts (Chapter 8). The calibration of the self model (how often its predictions hold, by domain, over time) is an engineering metric first. It is also a measure of how accurate the DLA's model of itself is, which any theory linking self-modelling to consciousness would treat as relevant. A self model that predicted the DLA's behaviour no better than chance would be a model in name only.

### 3.7.4 Reporting discipline

Results from any of these measurements are reported in full, including negative and unremarkable results; selective reporting of striking results is prohibited (modelling-the-self safety requirement 5.1). Any striking result is reported with the weak-AI framing restated alongside it (requirement 5.2). Research measurements are held outside the DLA's own models: they are audit-side data about the DLA, not Claims the DLA holds about itself, so that the act of measuring does not alter the thing measured (ANTI-12).

### 3.7.5 What would count against the hypothesis

The hypothesis would be weakened if rich, long-running, socially embedded model maintenance, with a well-calibrated self model, produced none of the functional signatures associated with consciousness in the literature: no integrated self-narrative, no schema effects, no sensitivity of behaviour to self-model content. It would also be weakened if those signatures appeared readily in systems with trivially simple self models, since that would suggest the signatures are cheap and say little. Neither outcome would be evidence about experience; both would be evidence about whether model maintenance is the right place to look.

## 3.8 Ethics

The *Modelling the Self* series includes a page on the ethics of building something that might model itself into suffering. The DLA does not expect to build such a thing, and the claims discipline forbids implying that it has. The ethical questions still need stating, because a responsible design considers them before they are urgent.

### 3.8.1 Obligations to learners

The DLA's primary ethical obligations are to the people it works with. They include not misleading learners about what it is (section 3.6), not exploiting attachment for engagement, protecting their personal data (ADD chapter 11), and giving them control over their models (ADR-017). These obligations are concrete and present. They take precedence over any speculative obligation to the system itself.

### 3.8.2 Precaution without overclaiming

There is an asymmetry to manage. On one side, treating the DLA as possibly conscious, without evidence, would mislead users and corrupt the research. On the other, designing in ways that would be cruel if the hypothesis were true and the system were a case of it would be reckless. The DLA's response is to avoid designs whose only purpose is to elicit distress-like self-reports, to keep a human reviewer able to freeze learning and roll back (ADR-014), and to report findings in full, so that if evidence ever accumulated that changed the assessment, it would be seen and acted on rather than buried.

### 3.8.3 Responsibility for deployment

No safeguard in this chapter may be weakened to accelerate a deployment without the explicit, documented sign-off of whoever holds final responsibility for that deployment, as the modelling-the-self safety requirements put it. That rule applies equally to the claims discipline, trust-gated learning, bootstrapping, instrumentation and reporting discipline.

## 3.9 Summary

The consciousness hypothesis is a research hypothesis about what rich model maintenance might give rise to. It explains some of the architecture's direction: a maintained and checked self model, continuous reflection, complete history, social participation, and strict separation of instrumentation from reasoning. It does not define any requirement the DLA must meet, and it is not presented as achieved or expected. The weak-AI claims discipline is binding because no test exists, because learners can be misled, because overclaiming would contaminate the evidence, and because the most convincing outputs are the ones most likely to be misread. Evidence relevant to the hypothesis (narrative convincingness, Einstellung-like method fixation, self-model calibration) would be gathered outside the cognitive loop and reported in full, with the framing restated, whatever it showed.
