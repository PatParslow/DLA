# Chapter 11: Conceptual Regression and Final Position

## 11.1 The main risk

The main risk to the DLA is not that it will fail to be built. It is that it will be built, will work, and will gradually stop being a DLA. Over successive changes, each reasonable in isolation, the architecture can drift towards a familiar shape:

```
Chatbot
+
Memory store
```

while keeping the DLA's vocabulary. Services are still called trust-service and reflection-service; documents still talk about Claims and Gaps; but the system's behaviour is that of a language model in a chat loop with a retrieval store and some tools. This is **conceptual regression**, and it would be a failure of the design even if the regressed system were useful.

Regression is likely for the reasons given in Chapter 1, section 1.6: answer-centric systems are cheap to build and impressive on the first day, evaluation rewards answer quality, and each shortcut saves effort now while its cost appears later. Volume 9 lists fourteen anti-patterns (ANTI-01 to ANTI-14) with detection tests. This chapter explains, for each, how it would creep in and what it would destroy, so that a developer facing the shortcut can see its price.

A genuine DLA maintains trust structures, identity structures, discovery processes, self models, community models and epistemic models. These are not optional enhancements. They are the architecture.

## 11.2 How each anti-pattern creeps in, and what it destroys

### 11.2.1 ANTI-01: Chatbot drift

**How it creeps in.** The conversational interface is the part users see, so it gets the most attention. Features are added to the conversation loop because that is where requests arrive. The agenda is starved of resources, or paused "until we need it". Gradually, the DLA does nothing between conversations, and every model change happens during an exchange.

**What it destroys.** Continuous operation (AP10): the DLA stops reviewing Claims, checking self-predictions, advancing Goals and resolving Gaps on its own. Models decay between conversations. The DLA's existence becomes driven by conversation, which is the property Chapter 1 identified as defining answer-centric systems.

### 11.2.2 ANTI-02: Vector-store centrism

**How it creeps in.** A vector store of course materials gives good retrieval quickly. It is easier to add documents to it than to extract and validate Claims. Over time, more of the DLA's "knowledge" lives as embedded chunks, and model-service's Claims become a thin layer used for a few features.

**What it destroys.** Attribution, confidence, contradiction detection and revision. An embedded chunk has no claimant beyond its document, no confidence, no Stances, and no way to conflict with another chunk. Similarity is not support. The DLA can no longer say who claims something, how well it is supported, or that two sources disagree. Retrieval is a legitimate perception tool for finding candidate evidence; it must feed proposals, not replace the knowledge model.

### 11.2.3 ANTI-03: Hidden state

**How it creeps in.** It is quicker to put "the learner is confused about references" into the system prompt than to record a learner Stance. Summaries of past sessions are stuffed into the context window. Soon, much of what the DLA "knows" about a learner exists only in prompts.

**What it destroys.** Everything that depends on beliefs being model elements: audit (a prompt is not an event), replay (a prompt cannot be rebuilt reliably from the log), explanation (the DLA cannot cite a prompt fragment as evidence), contestation (the learner cannot see or challenge it), and privacy (hidden personal data escapes purpose limitation and erasure). It also hands belief to the language model, which leads directly to ANTI-10.

### 11.2.4 ANTI-04: Trust collapse

**How it creeps in.** Keyed, faceted trust relations are more work than a reliability number per source. Someone adds a `reliability` field "for ranking". Other features start reading it. The faceted relations fall out of use.

**What it destroys.** The distinctions of Chapter 6: whose trust, in what domain, on what facet, based on what history. The DLA can no longer trust Ben on data structures and not on deadlines, can no longer tell "no history" from "balanced history", and can no longer explain its trust. Trust-gated learning weakens, because a single score is easier to inflate.

### 11.2.5 ANTI-05: Static communities

**How it creeps in.** A module's tutorial groups are imported from the student records system as communities, with members. It works on day one, so community detection is postponed.

**What it destroys.** Communities as patterns (Chapter 9). The DLA cannot see that a tutorial group never meets, that a study group formed outside it, that a member has drifted away, or that someone with no formal place is central. Participation modes, trajectories, roles and consensual reality all depend on inference from behaviour, and a list provides none of it.

### 11.2.6 ANTI-06: Goal amnesia

**How it creeps in.** Goals are put in the prompt for the current session ("the learner wants to understand recursion"). Between sessions they are forgotten or re-inferred.

**What it destroys.** Persistence of intent. Goals that last months, such as a learner's aim to design a class hierarchy unaided by week 10 or the DLA's own aim to improve calibration in statistics, cannot drive the agenda, cannot be satisfied with recorded evidence, and cannot be reviewed. The DLA loses its motivational substrate and becomes reactive.

### 11.2.7 ANTI-07: Service coupling

**How it creeps in.** A service needs a value from another and calls it directly, "just this once", because publishing an event and waiting for a projection is slower. The calls multiply.

**What it destroys.** The event log as the system of record. A direct call that changes state leaves no event, so it cannot be replayed, audited or explained. Ownership blurs: two services begin to change the same element kind. The total order per DLA, on which deterministic replay depends, is bypassed.

### 11.2.8 ANTI-08: Unattributed knowledge

**How it creeps in.** An import script loads Claims from a spreadsheet with no claimant "because we know they're right". Language-model extractions are recorded with the model as claimant rather than the source text. Attribution is dropped when content passes through a tool that strips it.

**What it destroys.** Trust-weighted confidence (an unattributed Claim cannot be discounted by trust), reason maintenance (when a source is found unreliable, its contributions cannot be found), and the trust-building effect of attribution itself (Chapter 5, section 5.12). The DLA becomes Bob without attribution.

### 11.2.9 ANTI-09: Facts without revision

**How it creeps in.** Foundational Claims are marked "never review" to save effort, or the DLA's trust principles are hard-coded outside the model.

**What it destroys.** The principle that nothing is exempt (AP2). A Claim that cannot be revised is a fact by another name, and the DLA cannot correct it when it turns out wrong. Foundational status should slow review, never stop it.

### 11.2.10 ANTI-10: Language model as decision-maker

**How it creeps in.** Proposals from the language model are accepted automatically because validation "always agrees". The validation step is removed. The language model's output is written straight into state.

**What it destroys.** The boundary of AP8 and ADR-009. The DLA's beliefs become whatever the language model said, without checking, attribution to sources or trust weighting. Every guarantee of the epistemic layer is lost, and the system is, in substance, a language model with a database.

### 11.2.11 ANTI-11: Unbounded growth

**How it creeps in.** Retirement and retention are deferred because nothing seems to break. Ephemeral Claims are never expired; superseded Claims are never retired.

**What it destroys.** Coherence and performance. Reasoning slows and is polluted by stale material; contradiction detection drowns in old conflicts; personal data is held longer than consent allows. A model that only grows stops being a maintained model.

### 11.2.12 ANTI-12: Transparency and audit conflation

**How it creeps in.** Instrumentation data is useful, so someone feeds service status, or the human reviewer's notes, back into the DLA's reasoning, or uses audit-side measurements to tune the DLA's self-reports.

**What it destroys.** The separation of Chapter 3, section 3.3.6. Audit stops being an independent view of the DLA, because the DLA reacts to being audited. Research measurements become contaminated. And the self model starts to include material it did not derive from its own operation, which undermines both its accuracy and the claims discipline.

### 11.2.13 ANTI-13: Anthropomorphic claims

**How it creeps in.** Interface copy says the DLA "loves helping" or "is thinking". The expression layer is allowed to say "I feel". A demonstration presents a fluent self-narrative as if it were introspection.

**What it destroys.** The weak-AI claims discipline (ADR-013): learners are misled, trust is distorted, and any research on the hypothesis of Chapter 3 is contaminated. It also damages the DLA's integrity as a trustee, because it claims what it cannot support.

### 11.2.14 ANTI-14: Ungated learning

**How it creeps in.** The bootstrapping phase is shortened under deadline pressure. Trust weighting on learned updates is disabled "temporarily" because it slows learning from new users.

**What it destroys.** The defence against Tay-like corruption (Chapter 6, section 6.10). A coordinated flood can reshape the DLA's Claims, community vocabulary or self model. The modelling-the-self safety requirements state that no such safeguard may be weakened to accelerate a deployment without explicit, documented sign-off from whoever holds final responsibility for it.

### 11.2.15 The pattern behind the anti-patterns

The fourteen anti-patterns share a shape. Each replaces an explicit, attributed, revisable, evented model element with something implicit: a prompt, a score, a list, a direct call, an unchecked output. Each saves effort locally. Each removes a property (auditability, explainability, revisability, contestability, safety) that the architecture depends on globally. The single best defence is the test implied by AP1: for any piece of knowledge, belief, trust, goal, identity or community the DLA relies on, ask where the model element is, which events created and revised it, and who can see and contest it. If there is no answer, regression has begun.

## 11.3 Research agenda

The DLA is a research platform as well as a learning system. Its architecture leaves room for evolution, and several of its foundations are hypotheses. This section sets out the open questions in six areas. ADD chapter 14 (`02-architecture/14-risks-gaps-open-questions.md`) records the corresponding open questions formally.

### 11.3.1 Model maintenance

The central question is: **what constitutes effective model maintenance?** Chapter 2 defines learning as model improvement and understanding as coherence, which suggests measures: calibration of confidence against later evidence, density of support relations, rate of Contradiction resolution, accuracy of self-predictions. Which of these predict real benefit to learners is unknown. A related question is whether the cost of explicit maintenance (Chapter 2, section 2.7.5) is repaid, and at what scale. The phased roadmap is designed to give early evidence: by the end of phase P3, a DLA with persistent beliefs, trust, goals and discovery should be measurably more useful to learners over a term than one without. If it is not, that is an important finding and should be reported as such.

Further questions: how should review effort be allocated across a growing model? How should entrenchment (classification) be learnt from experience rather than assigned? Can the DLA detect when its own maintenance processes are failing?

### 11.3.2 Trust

**How should trust propagate through complex networks?** The DLA's version 1 uses subjective-logic discounting with path-length limits and cumulative fusion of independent paths. Open questions include how to set the asymmetric weights α and β and the decay half-lives per domain from data rather than by assumption; how far trust should transfer across the domain graph; how to detect and discount dependent paths in large networks; and when experiential embeddings (ADR-012) become worth their cost, given the calculus's own open problems of cold start, interpretability and adversarial manipulation. Federation adds questions of trust negotiation between DLAs and of the selective use of privacy techniques in proportion to the sensitivity of each trust decision.

### 11.3.3 Identity

**How should self models mature?** Chapter 8 proposes that a self model that never changes is probably inaccurate, and that self-predictions should calibrate it. Open questions include how to tell healthy stabilisation from stagnation; how identity strands should be weighted (salience, commitment) and how they interact; how the DLA's model of a learner's identity should relate to the learner's own account; and what the relationship between trust and identity is, for both learners and DLAs. Long-running deployments (SCN-05) are the only way to study these questions, which is one reason the DLA is designed to persist for years.

### 11.3.4 Community

**How do dynamic Communities of Practice emerge?** The DLA infers communities from participation, using Wenger's dimensions as evidence. Open questions include which observable signals best predict that a group will become a Community of Practice; how to detect community dissolution early; how consensual reality forms and how suggestion-driven narrowing can be measured and counteracted (Chapter 5, section 5.14); and how communities spanning several DLAs should be modelled without merging the DLAs' private models. How DLA communities should negotiate meaning among themselves is a further, largely unexplored question.

### 11.3.5 Discovery

**How can systems become genuinely inquisitive?** The DLA represents Gaps and plans investigations with Methods as planner actions. Open questions include how to prioritise Gaps so that curiosity serves learners' and communities' goals rather than wandering; how method trust should be learnt and how methodological fixation (Einstellung) can be detected and countered (Chapter 7, section 7.7.3); how the DLA can help learners become better investigators, not just better informed; and whether the DLA can find questions worth asking that no one has asked it.

### 11.3.6 Consciousness

**Under what conditions, if any, do rich patterns of model maintenance become consciousness-like?** This is a research question only, governed by ADR-013 (Chapter 3). The measurable parts are the functional signatures discussed there: the convincingness of narratives generated from instrumentation against a human baseline, Einstellung-like decline in novelty as experience accumulates, and the calibration of the self model. None would establish anything about experience. All would be gathered outside the cognitive loop and reported in full, including negative and unremarkable results, with the weak-AI framing restated alongside any striking result. Nothing in the DLA's design or deployment is expected to produce consciousness, and no user should be led to believe it has.

## 11.4 Final position

The Digital Learning Assistant should not be understood as a chatbot, a teaching assistant, a recommendation engine or a personal knowledge manager, although it may perform all of these functions.

The DLA is:

> A persistent participant in a distributed socio-cognitive ecology whose primary activity is the maintenance, revision and extension of interconnected models of knowledge, trust, identity, goals, relationships, communities and discovery processes.

Its architecture is model-centric, not agent-centric. Models are its primary computational substrate. Events are its primary communication substrate. Trust is its primary epistemic substrate. Goals are its primary motivational substrate. Relationships are its primary social substrate. Identity emerges from the interaction of these. Language models, services and agents are specialised participants in a larger ecology of model maintenance, not its centre.

Everything else in the suite follows from that position:

- Because models are primary, the DLA stores Claims with attribution, evidence and confidence, and keeps Stances separate, so that it can represent what different holders believe and why (Chapter 7).
- Because trust is primary, it maintains directed, domain-scoped, faceted trust with explicit uncertainty and explanation, separate from confidence, and gates its learning by trust (Chapter 6).
- Because learning is change, it records every change as an event and derives every model from the log (Chapter 10).
- Because knowledge is social, it models people, roles, communities and consensual reality as patterns inferred from participation, and treats human participation as central (Chapters 4, 5 and 9).
- Because ignorance is information, it represents Gaps and treats discovery, with methods that have their own trust, as a core activity (Chapter 7).
- Because identity is a model, it maintains a self model checked by self-predictions, and open learner models that learners can contest (Chapter 8).
- Because some of its foundations are hypotheses, it is built to test them, and it holds the most speculative of them, about consciousness, under a binding discipline (Chapters 2 and 3).

The DLA's measure of success is that it can maintain beliefs, trust, goals and identities; represent uncertainty; discover knowledge; identify gaps; explain its reasoning; participate in communities; and evolve over time, without relying on a conversation to drive its existence. If future developers keep to the position above, and test each change against it, the architecture can grow in every direction while keeping its character.
