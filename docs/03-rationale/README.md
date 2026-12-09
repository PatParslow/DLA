# Volume 3: Cognitive Foundations and Architecture Rationale

## Purpose

This volume explains why the Digital Learning Assistant (DLA) is designed as it is.

The Architecture Definition Document (Volume 2, `../02-architecture/`) says **what** the DLA is and **how** it is constructed: its layers, services, events, runtime mechanisms, deployment and roadmap. The Ontology (Volume 4, `../04-ontology/`) defines its element kinds. This volume supplies the reasons. It sets out the theories the design rests on (model maintenance, social and distributed cognition, folksonomological reification, the calculus of trust, self-model theory, Communities of Practice, connectivism), the hypotheses it is built to test, and the consequences each has for storage, events, trust, privacy, interaction, federation and reasoning.

Its practical purpose is to prevent a specific failure. A system like the DLA is under constant pressure to simplify into a familiar pattern:

```
Large language model + vector database + tool calls + chat interface
```

Such systems are useful, but they do not maintain attributed claims, contextual trust, persistent goals, explicit gaps, open learner models or inferred communities, and they cannot explain, replay or revise what they know. Each simplification looks reasonable on its own. This volume exists so that a developer or coding agent facing one can see what it would cost, and why the design is the way it is.

## How this volume relates to the rest of the suite

- **ADD (Volume 2)**: what and how. This volume cites ADD chapters by file name (for example `02-architecture/07-epistemic-and-trust-runtime.md`) wherever a mechanism it justifies is specified there.
- **Ontology (Volume 4)**: the element kinds this volume discusses (Claim, Stance, Trust, Gap, Method, Community and the rest) are defined there.
- **ADRs and anti-patterns (Volume 9)**: each major decision justified here is recorded as an ADR; each failure mode described here is an anti-pattern with a detection test.
- **Scenarios (Volume 8)**: the worked examples in this volume are compressed versions of scenarios SCN-01 to SCN-07.
- **PatLang mapping (Volume 6)**: every PatLang statement in this volume describes the current v2 toolchain; capability gaps are catalogued there.

Normative statements (MUST, SHALL) belong to Volume 1, Volume 5, ADD chapter 3 and Volume 9. This volume explains and justifies; where it says something must happen, it cites the requirement, principle or ADR that makes it so.

## Chapters

### 1. The central problem (`01-the-central-problem.md`)

Contrasts two descriptions of educational technology: information delivery and support for model development. Explains the question-to-answer paradigm that modern AI systems have inherited, and why it misses learning: misconceptions are structured, understanding is coherence, and learning is social and extended in time. Works through six concrete failures of answer-centric systems in education (the correct answer that confirms a wrong model, the fluent explanation that replaces the struggle, confidence without calibration, answers without sources, the community the system cannot see, and the system that exists only when spoken to), and states the question the DLA asks instead. Concludes that model maintenance takes priority over response generation (ADR-001) and explains why the pressure back towards answer-centric design is strong and recurring.

### 2. Model maintenance theory (`02-model-maintenance-theory.md`)

States the central hypothesis that cognition consists principally of model maintenance, and breaks it into five operations (create, revise, connect, evaluate, retire), each mapped to the DLA's events. Grounds the hypothesis in mental-model theory (Craik; Johnson-Laird; Lake and colleagues) and in belief revision (AGM) and reason maintenance (Doyle), noting where the DLA departs from each. Derives working definitions of learning, understanding, reflection and identity. Sets out competing viewpoints (competence without explicit models, embodied and situated views, tacit knowledge, post-hoc rationalisation, the cost of maintenance) and where the hypothesis may be wrong. Traces the architectural consequences to ADD chapters and ADRs, and works through two examples in event terms: a learner's model of Java object references, and the DLA's own model of a learner.

### 3. The consciousness hypothesis (`03-consciousness-hypothesis.md`)

States, strictly as a research hypothesis, the idea that consciousness may be what sufficiently rich model maintenance looks like from within, and makes clear that it is not a design goal, not a claim about the DLA and not an expectation for any deployment. Summarises the relevant theories (Searle's weak and strong AI, Dennett's Multiple Drafts and narrative self, Baars' Global Workspace, Metzinger's self-model theory and its transparency–opacity distinction) and the separation of instrumentation from transparency. Lists what the architecture does and deliberately does not do about the hypothesis. Explains why the weak-AI claims discipline (ADR-013) is binding, what evidence could bear on the hypothesis (narrative convincingness, the Einstellung prediction, self-model calibration), how such evidence would be reported, and the ethical obligations that follow.

### 4. Social cognition and human relationships (`04-social-cognition-and-human-relationships.md`)

Explains why relationships matter to learning, drawing on symbolic interactionism, situated learning and positioning theory. Examines five forms of social learning (dialogue, collaboration, challenge, apprenticeship, participation) and what each demands of the DLA's models, and five things humans provide that other sources do not (novelty, context, purpose, values, social grounding). Develops the foundational assumption that human interaction is not required for model maintenance but is likely required for rich model maintenance. Treats human–DLA co-evolution in depth: mutual learning, developmental relationships, trust formation in both directions, and model coupling with its risks (feedback loops, over-reliance, sycophancy). Traces the consequences under AP11 and follows a learner and a DLA through a term.

### 5. Folksonomological reification revisited (`05-folksonomological-reification-revisited.md`)

Sets out the argument of Parslow and colleagues in full: the Ontology–Folksonomy Divide, the case for one crisp ontology with a reified folksonomic layer, folksonomology and its reification, the modified activity-theory model, the conditions of crowd wisdom, the taxonomy of community roles, identity strands and the digital persona, the Amanda and Bob attribution example, and consensual reality. Then extends it: meaning as a property of relationships; the reified layer as attributed Claims and Stances over a shared Concept graph; roles as trust domains; the Amanda and Bob example replayed as DLA events with and without attribution; consensual reality as community-converged Stances; and the lesson of the Editor role for a DLA that makes suggestions.

### 6. Trust and confidence (`06-trust-and-confidence.md`)

Distinguishes "Is this supported?" (confidence) from "Why should I trust it?" (trust) and explains why they are kept separate and why global trust scores are rejected. Describes the properties trust must have: domain specificity, facets (ability, integrity, benevolence), asymmetry, dynamics and explainability. Summarises Parslow's calculus of trust (the trust vector, transitive degradation, weighted aggregation, asymmetric update, experiential embeddings, the decentralised architecture, selective privacy, and its open problems) and explains why version 1 uses subjective-logic opinions with evidence counts (ADR-012). Works through the numbers with a PatLang program: opinions from evidence counts with W = 2, why "no history" and "balanced history" call for different actions, two-hop discounting, fusion, asymmetric update, decay and confidence computation. Ends with trust failure and recovery, and trust-gated learning in light of Tay.

### 7. Claims, gaps and discovery (`07-claims-gaps-and-discovery.md`)

Explains why the DLA stores Claims rather than facts, with the implications for storage, trust, interface, versioning, federation, reasoning and discovery each worked out. Explains Stances, why learner misconceptions are first-class learner Stances, and classification. Treats Gaps as knowledge and as the basis of curiosity and metacognition. Presents discovery as a first-class activity organised around "How should this be investigated?" rather than "What is the answer?", shows the PatLang planner choosing Methods for a real Gap, and explains why Methods carry their own trust and how methodological fixation is guarded against. Follows a Gap from uncertainty to resolution.

### 8. Identity and the self model (`08-identity-and-the-self-model.md`)

Treats identity as an evolving model rather than a record. Sets out the contents of the DLA's self model and why each is a model element. Explains self-predictions checked as contracts, with a PatLang example showing how a failed prediction is recorded as data rather than stopping a service. Develops the principle that a self model which never changes is probably inaccurate, and how change is kept accountable. Covers identity strands (after identity theory and the folksonomological reification work), the difference between seen and held identities, learner identity and the open learner model, positioning, and distributed identity across DLAs and communities. Follows a self model over several years.

### 9. Communities, connectivism and distributed cognition (`09-communities-connectivism-distributed-cognition.md`)

Explains why communities are dynamic gestalts rather than containers and what follows for detection, membership, lifecycle and community models. Draws on Wenger's Communities of Practice (mutual engagement, joint enterprise, shared repertoire, participation and reification, brokering, technology stewardship) and Lave and Wenger's legitimate peripheral participation, and sets out the five participation modes and how they are inferred. Covers connectivism (Siemens), distributed cognition (Hutchins) and the extended mind (Clark and Chalmers), and what each means for a DLA that may become part of a learner's or group's cognitive system. Explains soft system boundaries, follows a Community of Practice emerging, and draws out the implications for federation, including present platform limits.

### 10. Why events, and why PatLang (`10-why-events-and-why-patlang.md`)

Argues that because learning is change, the architecture is built on change: event sourcing as the expression of the theory rather than an implementation detail. Explains the three event categories, the mapping from model-maintenance operations to events, and the value of replay, audit and explanation, along with the costs of the event architecture and how they are handled. Explains why PatLang fits (goals and planning, backward-chaining logic in named stores, `when`/`emit` events, contracts with `contract_holds` facts, the message queue's one-writer-per-topic design, signals, exact rationals, self-hosting) with a runnable demonstration, and states what PatLang does not yet provide or provides only slowly: no sandbox and no embeddings call in the Ollama client; listening beyond `127.0.0.1` only by declaration; TLS handshakes and authenticated encryption too slow for some uses.

### 11. Conceptual regression and final position (`11-conceptual-regression-and-final-position.md`)

Identifies conceptual regression, a chatbot plus memory store wearing DLA vocabulary, as the main risk. For each anti-pattern ANTI-01 to ANTI-14, explains how it would creep in and what it would destroy, and identifies the shared pattern behind them. Sets out the research agenda in six areas (model maintenance, trust, identity, community, discovery, consciousness) and closes with the final position statement from which the rest of the suite follows.

## Reading paths

- **Developers and coding agents** new to the project: chapters 1, 2, 7, 6, 10 and 11, in that order, then the ADD.
- **Researchers**: chapters 2, 3, 5, 6, 8 and 9.
- **Educators and learning designers**: chapters 1, 4, 7, 8 and 9.
- **Anyone proposing a simplification**: chapter 11 first, then the chapter covering the part of the design concerned.

## Additions

This volume uses only the event types, services, element kinds, principles, ADRs, anti-patterns and scenarios defined for the suite. It proposes no new event types or fields. It proposes two rules for integration into the ADD:

1. **Discount for suggestion-following evidence** (for ADD chapter 7). Evidence whose causation chain leads back to a `ResponseDelivered` event in which the DLA suggested the thing the evidence endorses (a resource, explanation, method or peer) should be discounted relative to independently arrived-at endorsements when it contributes to trust and confidence. Justification: without it, the DLA's suggestions are taken up and then counted as evidence for what it suggested, producing the self-reinforcing narrowing described in Chapter 5, section 5.14. The rule needs no new field, because causation identifiers already record the chain.
2. **Concentration and diversity monitoring** (for ADD chapter 8). Reflection-service should periodically review how concentrated a community's vocabulary and resource use, and the DLA's own choice of Methods for comparable Gaps, have become over time, and how much of that concentration follows DLA suggestions, recording the result as `ReviewCompleted` and raising a Gap when narrowing is sharp. Justification: it is the countermeasure to suggestion-driven narrowing (Chapter 5, section 5.14) and to methodological fixation (Chapter 7, section 7.7.3), and it supplies the Einstellung measure discussed in Chapter 3, section 3.7.2.
