# Glossary

This glossary is canonical. Every volume uses these terms with these meanings. A term in **bold** within a definition has its own entry. Where a term has a defined ontology kind, the entry names the Ontology section that specifies it in full.

---

**Activity.** A bounded episode of doing something, recorded as a model element: a tutorial conversation, a reading session, an experiment run, a community discussion. Its structure follows activity theory (Engeström): a subject, an object (what the activity is directed at), tools, a community, rules and a division of labour. Activities are where evidence comes from. Ontology chapter 2.

**Agenda.** The DLA's ordered set of pending cognitive work: reviews due, gaps to consider, goals to advance, investigations to step, retention jobs to run. Maintained by the **agenda-service**. The agenda is what lets the DLA work without a conversation to drive it. ADD chapter 8.

**Anti-pattern.** A design that looks reasonable but defeats the DLA's purpose, such as storing beliefs only in prompts. Anti-patterns are forbidden; Volume 9 lists them with detection tests.

**Architectural principle (AP).** One of the binding design constraints in ADD chapter 3, numbered `AP1` onward.

**Attribution.** The link between a **Claim** and its **claimant**, and more generally between any contribution and the party it came from. Attribution is never discarded: an unattributed claim cannot be weighed by trust. The folksonomological reification work showed attribution is itself a trust-building act: when Bob credits Amanda for a find, everyone who sees the re-share learns about the relationship as well as the resource. Ontology chapter 3.

**Audit.** External, out-of-band inspection of the DLA's state and history by a designated human reviewer or audit tool. Audit access never feeds back into the DLA's own reasoning (see **instrumentation**, **transparency**). ADD chapter 11.

**Base rate (a).** In a subjective-logic **opinion**, the prior probability used when there is no evidence. Default `0.5` unless a domain sets another value.

**Belief.** A **Stance** whose holder is the DLA itself. "The DLA believes P" means the DLA holds an accepting stance towards a Claim that P. The event types `BeliefCreated` and `BeliefRevised` are stance events with holder = self. Ontology chapter 3.

**Bootstrapping phase.** A period of curated, vetted interaction that establishes a baseline of knowledge, trust and self-model content before a DLA is exposed to open or unvetted input. Mandatory (ADR-014).

**Claim.** A reified proposition, always attributed to a claimant, with evidence, provenance, confidence, classification and revision history. The DLA stores Claims, never bare facts. "Java supports single inheritance of classes" is a Claim; so is "Ama understands recursion". Ontology chapter 3.

**Claimant.** The entity that asserted a Claim: a person, a DLA, a resource (a textbook asserts things), a community, or the DLA itself.

**Classification.** The knowledge type of a Claim: **foundational**, **operational** or **ephemeral**. Classification governs review frequency, retention and how much a Claim may support. Ontology chapter 7.

**Community.** An emergent, inferred pattern of participation among people and DLAs around shared practices, language and goals. A Community is detected, not declared; membership is graded **participation**, not a list. Ontology chapter 6; Volume 7.

**Community of Practice (CoP).** A Community whose members share a domain of interest, engage with each other in it, and develop a shared repertoire of practice (Wenger). The DLA models movement through participation modes from observer to recognised expert. Volume 7.

**Confidence.** The DLA's assessment of how well a Claim is supported by its evidence, expressed as an **opinion**. Confidence is about evidence; **trust** is about sources and relationships. They are computed separately and kept separately (ADR-003).

**Consensual reality.** The shared meaning a group reaches by negotiating individual, subjective meanings. In the folksonomological reification work, it is the often implicit ontology a group produces through collaboration, which is the folksonomy itself. In the DLA, a community's consensual reality is represented by the Claims, Concepts and vocabulary its members converge on, each attributed and weighted. Rationale, folksonomological reification chapter.

**Contract.** A precondition (`require`), postcondition (`ensure`) or assertion (`assert`) in PatLang code. The DLA uses contracts to guard invariants at service boundaries and in checking code. A failing contract halts the program, so contracts are not used to state expectations that may legitimately fail: a **self-prediction** is recorded as data and its check records the comparison result (`SelfPredictionChecked`, with `ContractChecked` details). PatLang records a contract that holds as a `contract_holds` fact. Volume 6, chapter 7.

**Contradiction.** A recorded conflict between Claims or Stances that cannot all be accepted together, for example two Claims with incompatible propositions, or a learner's Stance that conflicts with a well-supported Claim. A Contradiction is a model element and always gives rise to a **Gap**. Ontology chapter 3.

**Correlation and causation identifiers.** Fields on every **event envelope**. The causation identifier names the event that directly caused this one; the correlation identifier names the episode (a conversation, an investigation) the event belongs to. Together they let any model state be traced back to its origins. Volume 5.

**Discovery.** The activity of reducing uncertainty: detecting a Gap, choosing a **Method**, planning and running an **Investigation**, generating evidence and updating models. The objective of discovery is less uncertainty, not merely an answer. ADD chapter 8.

**DLA.** Digital Learning Assistant. Also a model element kind: another DLA instance the DLA knows about, trusts to some degree, and may federate with.

**DLA identifier.** The stable name of a DLA instance, for example `dla.pat-01`. Prefix of every identifier the instance creates.

**Domain.** The context within which trust or competence applies: a **Concept** (software architecture, recursion, legal matters) or a **Role** (explorer, reviewer). Trust is always scoped to a domain; there is no global trust value (ADR-003). Domains form a graph, and trust may transfer between related domains with a discount. Ontology chapter 4.

**Ephemeral knowledge.** Short-lived, context-bound Claims: what is on the current page, what was said a minute ago. Ephemeral Claims expire unless promoted. Ontology chapter 7.

**Event.** An immutable, timestamped, attributable record that something happened, appended to the **event log**. Events are the only way model state changes. Volume 5.

**Event envelope.** The fixed outer structure every event carries: identifier, sequence number, type, type version, timestamps, producer, actor, causation and correlation identifiers, subjects, payload, provenance and optional signature. Volume 5.

**Event log.** The append-only, totally ordered record of every event a DLA has accepted. The log is the DLA's system of record; every model is a **projection** of it. ADD chapter 6.

**Evidence.** Something that bears on a Claim: an observation, a document passage, an experiment result, a conversation turn, a benchmark, a measurement, an inference, or testimony. Evidence supports, refutes or qualifies a Claim, has its own source and method, and can be rejected with a recorded reason. Ontology chapter 3.

**Experiential embedding.** A learned vector representing the history and context of one directed relationship between two entities, as defined in the distributed embedding calculus of trust. Version 1 of the DLA uses evidence counts and opinions instead; experiential embeddings are a later extension (ADR-012).

**Explanation record.** The stored derivation of a computed value (a confidence, a trust opinion, a community detection): the inputs used, the rule or operator applied, and the events those inputs came from. Every trust decision has one (AP3). ADD chapter 7.

**Facet (of trust).** The aspect of trustworthiness a trust relation measures: **ability** (competence in the domain), **integrity** (honesty, keeping commitments, giving attribution) or **benevolence** (acting in the trustor's interest). After Mayer, Davis and Schoorman. Ontology chapter 4.

**Federation.** Interaction between separately owned DLAs (and through them, their people and communities) under negotiated trust and **selective disclosure**. Volume 7.

**Folksonomology.** The study of emergent ontological properties arising from collaborative knowledge bases. **Folksonomological reification** makes that study itself an explicit, shared activity: the relationships from which meaning emerges are represented as first-class elements that people and DLAs can inspect, discuss and revise. Rationale, folksonomological reification chapter.

**Foundational knowledge.** Claims that support extensive reasoning and change rarely: mathematical principles, well-established scientific principles, the DLA's own trust principles. Foundational Claims are still Claims, still attributed and still revisable (AP2). Ontology chapter 7.

**Gap.** A recognised absence or weakness in knowledge: a missing Claim, a low-confidence Claim that matters, a Contradiction, an unexplained observation, a learner's missing prerequisite. Gaps are first-class model elements and the main input to discovery. Ontology chapter 5.

**Goal.** A persistent intent, owned by the DLA, a learner or a community, with a desired state, success criteria, priority and a lifecycle that can last months or years. A Goal is not a task or a prompt. Ontology chapter 5.

**Human reviewer.** A designated person with authority to inspect any model state, freeze learning, roll back to a checkpoint and approve escalations. Required for any deployment that involves real learners (DLA-SAF requirements).

**Identity.** The persistent, revisable structure in a self or learner model describing *who* the holder is: the **identity strands** (roles enacted in particular communities) that together make up a digital persona, after identity theory (Stryker and Burke) and the folksonomological reification work. Identity is a model, never a fixed record. Ontology chapter 6.

**Identity strand.** One role an entity enacts in one context ("Ama as peer explainer in the first-year programming group"). Strands coexist; together they form the entity's identity as others experience it.

**Instrumentation.** The signals-based status interface every component exposes, reporting current state, current output and uncertainty to an external process. Instrumentation is for audit and operations. It is a separate property from **transparency** and never feeds back into the cognitive loop (DLA-AUD requirements).

**Investigation.** A planned, executed attempt to resolve a Gap or advance a Goal by applying one or more Methods. Investigations have budgets, produce Evidence and end with a recorded outcome. Also called a discovery activity. Ontology chapter 5.

**Learner model.** The DLA's model of one learner: competence estimates per Concept (as attributed Claims with evidence), the learner's own Stances (including misconceptions), goals, interests, participation, identity strands and consent settings. Learner models are **open**: the learner can inspect and contest them (ADR-017). Ontology chapter 6.

**Method.** A means of acquiring knowledge, modelled explicitly with preconditions, effects, cost, the kind of evidence it produces and how far that evidence is trusted: desk study, observation, measurement, experiment, simulation, logical inference, literature review, peer discussion, apprenticeship, reflection, benchmarking. Methods are planner actions (ADR-007). Ontology chapter 5.

**Model.** A coherent, maintained structure of model elements that represents something: the self, a learner, a community, a body of knowledge, a trust network, a set of goals. In the implementation every model is a **projection** of the event log. "Model" never means "language model" in this suite unless it says **language model**.

**Model element.** The primary unit of computation (AP1): any instance of an ontology kind. Every model element has an identifier, a kind, a revision, a classification where applicable, provenance and a lifecycle state.

**Model maintenance.** Creating, updating, connecting, challenging, revising and retiring models. The central hypothesis of the DLA is that cognition consists mainly of model maintenance (ADR-001).

**Language model.** A statistical language model such as Qwen or Llama run locally under Ollama, or Claude reached by escalation. Language models work at the DLA's boundary: extracting candidate structure from text and phrasing output. Their output enters the DLA only as **proposals** (ADR-009).

**Model broker.** The **model-broker-service**: the only component that calls language models. It applies prompt contracts, budgets and logging, and routes to local models or escalates to Claude. ADD chapter 10.

**Open learner model.** A learner model the learner can inspect, question and contest, after Bull and Kay. A learner's challenge is recorded as testimony Evidence and can change the model. ADR-017.

**Operational knowledge.** Claims that support current activities and change as those activities progress: module specifications, project status, a learner's current assignment. Ontology chapter 7.

**Opinion.** A subjective-logic value `(b, d, u; a)` with belief, disbelief and uncertainty summing to one, plus a base rate. Used for both confidence and trust. Its projected probability is `b + a·u`. Uncertainty is kept as its own term because "no evidence yet" and "evenly balanced evidence" need different handling. Ontology chapter 1.

**Participation.** A graded, inferred relationship between an entity and a Community, with a mode (observer, peripheral participant, contributor, practitioner, recognised expert), an opinion expressing how strongly it is supported, and the evidence it was inferred from. Ontology chapter 6.

**Projection.** A model state computed by applying events from the log in order. Projections can be discarded and rebuilt by replay at any time; they are caches of the log, never the system of record. ADD chapter 6.

**Proposal.** An event that records a suggested change without making it, such as `ClaimProposed` from language-model extraction. The owning service validates a proposal and either accepts it (emitting the corresponding state-change event) or rejects it with a reason. ADD chapter 6.

**Provenance.** Where a model element came from: the events that created and revised it, the sources and methods behind its evidence, the language-model calls involved, and the actor on whose behalf it was recorded.

**Question.** A model element representing active, articulated uncertainty: something someone (the DLA, a learner, a community) wants to know. A Question may be linked to the Gap it expresses and to the Claims that answer it. Ontology chapter 5.

**Reflection.** Model maintenance applied to models: detecting contradictions, reviewing confidence and trust, checking self-predictions, revising identity. Run as scheduled and event-triggered cycles by the **reflection-service**. ADD chapter 8.

**Relationship.** A typed, directed, attributed connection between two model elements, with its own evidence and history. Relationships carry as much meaning as the entities they connect (AP1, Rationale). Ontology chapter 2.

**Retirement.** The end of a Claim's or Goal's active life. A retired element stays in the log and remains explainable; it no longer takes part in reasoning except as history.

**Role.** A pattern of behaviour an entity enacts in a community: explorer, writer, reviewer, classifier, editor, translator, ambassador, socialite, reader, technology steward, mentor, ethnographer. Roles are inferred from behaviour and can be trust domains. Ontology chapter 6.

**Selective disclosure.** Sharing a chosen subset of model elements, at a chosen granularity, with a chosen party, under a recorded grant. Trust never implies unrestricted access (AP7, DLA-PRV requirements). Volume 7.

**Self model.** The DLA's model of itself: capabilities, limitations, interests, values, goals, relationships, self-trust per domain, identity strands and self-predictions. It is maintained like any other model. It is not evidence of, or a claim to, subjective experience (ADR-013). Ontology chapter 6.

**Self-prediction.** A statement by the self model of what the DLA will do or achieve ("an explanation of recursion at level 2 will be followed by a correct attempt within two exchanges"), checked as a contract against what happens. Checked self-predictions are evidence about the DLA's own capabilities.

**Sequencer.** The part of the **event-service** that assigns global sequence numbers and appends accepted events to the log. There is exactly one sequencer per DLA (ADR-005).

**Service.** A long-running PatLang program that maintains one or more models by consuming and producing events. Services are named for the models they maintain. ADD chapter 5.

**Stakeholder panel.** The group the owner convenes to answer, at every exit gate, whether the next phase should go ahead: at least a learner or learner representative, a member of teaching staff, the institution's data protection lead in institutional deployments, the owner and the **human reviewer**. Its decisions are **values reviews** (Volume 1, DLA-VAL-002; Volume 10, chapter 6).

**Stance.** A holder's position on a Claim: accept, reject or suspend, with an opinion and a rationale. Stances let the DLA represent that a learner believes something it does not, or that two communities disagree. A Stance held by the DLA itself is a **Belief**. Ontology chapter 3.

**Test double.** A component that replaces a real one for a test: a fake fabric, a stub query responder, a scripted language model, a synthetic learner population. The DLA's doubles are catalogued as `TD-01` onward and are themselves tested against the contracts they play (Volume 10, chapter 4).

**Transparency.** Used in Metzinger's sense. A component's output is *transparent* when downstream processing uses it without it being available as a labelled, inspectable representation (the system looks through it, not at it); it is *opaque* when it is available to the DLA's reasoning as labelled model state that can be examined as a model. Each component's setting is recorded in the self model as `reasoning_access: transparent | opaque`; the self model itself is opaque by default. Distinct from **instrumentation**: a component can be fully instrumented for external audit whatever its reasoning access.

**Trust.** A directed, domain-scoped, faceted opinion one entity holds about another: trustor, trustee, domain, facet, opinion, evidence counts, derivation and explanation record. Trustees can be people, DLAs, resources, methods, communities and organisations, and the DLA itself (self-trust). Trust is never a single global number. Ontology chapter 4.

**Trust discounting.** The subjective-logic operator that weakens an opinion received via a source according to the trustor's trust in that source. Used when evidence from a source contributes to confidence, and along each hop of trust propagation. ADD chapter 7.

**Trust-gated learning.** The rule that any update learned from repeated exposure (new Claims accepted from interaction, compiled rules, community vocabulary) is weighted by the current trust in its sources, so a coordinated flood from low-trust or unknown sources cannot reshape the DLA. ADR-014.

**V3 model.** The V model of development with a third stroke for values: each level of decision has an engineering check and a values question with its own check, designed when the decision is made, and the top of the values stroke is decided by people, on the record (Volume 10, chapter 1).

**Values review.** The **stakeholder panel's** recorded decision, at an exit gate, on whether the next phase should go ahead, made from the phase's values checks and their stated limits; also the reviewer's recorded answer to a values concern. Recorded as `ReviewerDecisionRecorded` with `decision_kind` `values-review` (Volume 1, DLA-VAL-001, DLA-VAL-012).

**Weak-AI framing.** The position, following Searle's distinction, that the DLA models and simulates cognitive processes for research and engineering purposes and does not claim to instantiate them. Every public description of the DLA states this framing (ADR-013).
