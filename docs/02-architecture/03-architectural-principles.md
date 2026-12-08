# Chapter 3: Architectural Principles

The principles in this chapter are binding constraints on every design and implementation decision. A proposed change that violates a principle is rejected unless an ADR explicitly amends the principle. Each principle is given with its definition, rationale, implementation consequences, an example, and the violations reviewers should look for. The anti-patterns in Volume 9 are, for the most part, the concrete ways these principles get violated.

## AP1: Models are fundamental

**Definition.** The primary unit of computation is the model element (Ontology chapter 1). Every component reads and writes model elements, and every significant piece of information the DLA holds is a model element. Documents, embeddings, prompts and agents are not primary units: documents are Resources about which Claims are made; prompts are transient instruments of the model broker; agents and services are maintainers of models.

**Rationale.** The DLA's central hypothesis is that cognition is model maintenance (ADR-001). If information lives anywhere other than in models (in a prompt history, a vector index, a service's private memory) it cannot be attributed, weighed, contradicted, explained, replayed or shared selectively, and the DLA cannot maintain it. Relationships are included in "models": they are often more important than the entities they connect, because meaning, trust and community arise in them (Rationale chapter 5).

**Consequences.**

- Every service's state is a projection of events about model elements. A service that needs to remember something records an event that creates or changes an element.
- Language-model context windows are assembled from model elements for a single call and discarded afterwards. Nothing learned in a call survives unless it is proposed back as an element and accepted (AP8).
- Search indexes, including any embedding index added for retrieval, are derived caches over model elements, rebuildable from the log. They never hold information that the models do not.
- Relationships are full elements with attribution, evidence and lifecycle (Ontology chapter 2, section 2.2).

**Example.** A learner tells the DLA in conversation that they find recursion confusing. The conversation turn is an observation (`UtteranceReceived`). The perception-gateway proposes a Claim `finds_difficult(person/ama, concept/recursion)` with Ama as claimant and an evidence link to the turn. The model-service accepts it. A week later the identity-service, reviewing Ama's learner model, finds that Claim together with weak competence evidence, and the discovery-service raises a learner-prerequisite Gap. None of this would happen if the statement had only ever existed in a chat transcript fed back into a prompt.

**Violations to look for.** Information that exists only in prompt templates or chat histories (ANTI-03); a vector store used as the knowledge base (ANTI-02); services keeping durable private state not derived from events; relationships stored as bare foreign keys without attribution.

## AP2: Claims, not facts

**Definition.** The DLA does not store facts. It stores Claims: reified propositions attributed to a claimant, with evidence, provenance, confidence, classification and revision history (Ontology chapter 3). Positions on Claims are Stances; the DLA's own positions are Beliefs. No Claim is exempt, including foundational knowledge and the DLA's own policies.

**Rationale.** Facts imply certainty and hide their source. Claims make uncertainty and attribution explicit, which is what lets the DLA weigh sources by trust, represent disagreement, track misconceptions, revise its knowledge without overwriting history, and share knowledge with other DLAs without exporting its conclusions as truths (ADR-002).

**Consequences.**

- Every Claim has a claimant; Claims without one are rejected at validation.
- Every opinion has non-zero uncertainty (Ontology chapter 1, section 1.4.3).
- Changes in knowledge are recorded as new Claims, revised confidence or changed Stances; the old state remains in the log.
- Interaction-service output distinguishes the DLA's Beliefs from others' Claims, and conveys confidence ("the specification says...", "I think, fairly confidently, that...").
- Foundational Claims are reviewed and can be demoted (Ontology chapter 7, section 7.9).

**Example.** A textbook says "Java interfaces cannot contain method implementations". The DLA records it as a Claim with the textbook as claimant. Later the Java Language Specification is ingested, yielding a Claim about default methods since Java 8. The reflection-service detects a contradiction and resolves it by scope split: the textbook's Claim is revised to apply before Java 8. Nothing was overwritten; the DLA can explain to a learner why their older textbook seems to disagree with current Java.

**Violations to look for.** "Fact" tables or ground-truth stores; flags exempting records from review; confidence stored as a bare probability without uncertainty; output that presents Claims as settled truth without attribution (ANTI-08, ANTI-09).

## AP3: Trust is first-class

**Definition.** Trust is always represented explicitly, as directed Trust relations scoped by domain and facet, with an opinion, evidence, derivation and explanation record (Ontology chapter 4). Trust applies to people, resources, methods, communities, organisations, other DLAs and the DLA itself. Trust is never implicit and never a single global number. Trust decisions are always explainable.

**Rationale.** What the DLA accepts depends on whom it believes, and believing is always about someone, in some domain, in some respect. A global score discards the information that makes trust useful: whose trust, in what context, on what history. Explicit, explainable trust is also what makes the DLA accountable: a learner or reviewer can ask why a source was believed (ADR-003; the distributed embedding calculus of trust).

**Consequences.**

- Evidence weighting, trust-gated learning, disclosure, method selection and federation decisions all consult explicit Trust relations, never ad hoc weights in code.
- Every computed trust value has an explanation record that can be traced to observed events.
- Trust and confidence are separate values, computed separately (Ontology chapter 3, section 3.5.3).
- Trust policy parameters (asymmetry, decay, propagation limits) are Claims in the policy store, versioned and cited in explanations.

**Example.** The DLA trusts Sam highly on Java and has no trust relation for Sam on employment law. When Sam mentions a point about student employment rights in passing, the resulting Claim is weighed by domain transfer from `general` integrity only, which leaves it highly uncertain. The DLA does not repeat it to learners as reliable.

**Violations to look for.** A `reputation` or `trust_score` field on a person; hard-coded source weights; trust used without a domain; trust values without explanations; trust inferred from popularity alone (ANTI-04).

## AP4: Unknowns matter

**Definition.** The DLA represents what it does not know as explicitly as what it knows: Gaps, Questions, Contradictions and uncertainty are first-class model elements (Ontology chapters 3 and 5).

**Rationale.** A system that represents only knowledge cannot be curious, cannot plan to learn, cannot tell people the limits of its help, and cannot exhibit the metacognition that distinguishes sophisticated learners. Represented ignorance is the input to discovery (AP5) and to accurate self-description in the self model (ADR-006).

**Consequences.**

- Gap detection rules run continuously (chapter 8); Gaps have salience and lifecycles.
- Uncertainty is kept as a separate component of every opinion, so "no evidence" and "conflicting evidence" lead to different actions.
- The self model includes accepted Gaps in the DLA's capabilities, and the interaction-service uses them when declining or qualifying help.
- Contradictions are never silently resolved or deleted.

**Example.** The DLA is asked whether a module's assessment allows Java 21 features. It has no Claim either way. Rather than guessing, it records a missing-claim Gap linked to the learner's goal, tells the learner it does not know, and plans an investigation: check the module specification, then ask the module convenor if the specification is silent.

**Violations to look for.** Defaulting unknowns to false; collapsing opinions to probabilities; resolving contradictions by last-write-wins; output that never says "I don't know".

## AP5: Discovery matters

**Definition.** The process by which knowledge is acquired is as important as the knowledge. Methods are modelled explicitly, with preconditions, effects, costs and their own trust; investigations are planned, executed and evaluated as first-class activities (Ontology chapter 5).

**Rationale.** The objective of discovery is reducing uncertainty, not producing an answer. Choosing how to investigate is itself a reasoning task, and the DLA should improve at it. A learning-oriented system asks "how should this be investigated?" before "what is the answer?" (ADR-007).

**Consequences.**

- Methods are planner actions; investigation plans are produced by PatLang's planner over the method catalogue (chapter 8).
- Every investigation's outcome updates trust in the methods used.
- Evidence records the method that produced it, and confidence computation discounts by method trust.
- The DLA can model and teach methods, helping learners learn how to find out as well as what is true.

**Example.** For a contested Claim about a library's thread safety, the discovery-service compares `desk-study` of the documentation (cheap, moderately trusted for this kind of question) with `experiment` (running a concurrency test in the isolated runner: more expensive, highly trusted). Given the Claim's importance to an active learner project, it plans both: desk study first, experiment if the documentation is inconclusive.

**Violations to look for.** Answer generation without recorded method; investigations hard-coded as procedures; no feedback from outcomes to method selection.

## AP6: Event-driven cognition

**Definition.** All components communicate through events. Every change to any model is an immutable, timestamped, attributable event in a single, totally ordered, per-DLA log, which is the system of record. Direct service invocation is the exception, limited to read-only queries of projections, and never used to change state.

**Rationale.** Learning is change, trust revision is change, identity development is change, community formation is change. An architecture built on events reflects the theory it implements and delivers replay, audit, explanation and loose coupling as direct properties rather than added features (ADR-004, ADR-005; Rationale chapter 10).

**Consequences.**

- Services publish to their own outbox; the event-service sequences and fans out (chapter 6).
- Every projection is rebuildable by replay; any past state is recoverable.
- Services are independently restartable; a service that was down catches up from its inbox.
- Queries between services are allowed only as reads of another service's published projection, and the reading service must not treat the result as authoritative beyond the sequence number it was read at.

**Example.** When Ama's competence Claim for recursion crosses the goal threshold, the model-service emits `ConfidenceUpdated`. The goal-service, subscribed, recomputes progress and emits `GoalSatisfied`. The identity-service updates Ama's learner model view. The agenda-service removes pending recursion probes. The model-service did not call any of them and does not know they exist.

**Violations to look for.** Services calling each other to make changes; state changed without an event; events emitted after the fact to "log" a change already made directly; more than one writer to the log (ANTI-07).

## AP7: Federation-ready and privacy-preserving

**Definition.** The architecture supports single-machine, multi-machine and multi-DLA operation without redesign. Trust never implies access: every disclosure of a model element to any party is decided by explicit policy over the element's disclosure class, recorded grants and the recipient's trust, and is itself recorded.

**Rationale.** The DLA's long-term vision is an ecology of DLAs, people and communities (chapter 2, section 2.7). Designing for that from the start avoids identifiers, schemas and assumptions that only work for one instance. Privacy must be designed in at the element level, because the single shared concept graph (Ontology chapter 1, section 1.1.1) puts everyone's Claims side by side (ADR-016 keeps actual federation until later).

**Consequences.**

- Identifiers are globally unique once qualified by DLA identifier; elements received from peers keep their origin identifiers.
- Every element carries a disclosure class; the policy-service evaluates disclosure as rules.
- Events carry optional signatures; federated messages are signed (Volume 7).
- Services communicate only through the fabric, so they can later be placed on different machines once the fabric has a networked driver (chapter 12; GAP-03 in Volume 6).

**Example.** A peer DLA serving a programming community that Ama also belongs to asks for trust information about Ama as a peer explainer. The DLA holds strong evidence. It shares nothing without Ama's disclosure grant. With a grant scoped to "my peer-explainer standing in programming communities", it shares an attestation of that one strand, with the opinion, and nothing else.

**Violations to look for.** Local-only identifiers; personal data in shared indexes; disclosure decided in UI code; "trusted" peers given blanket read access.

## AP8: Language models at the boundary

**Definition.** Language models are used only at the DLA's boundary with the world: extracting candidate structure from text (perception), phrasing output (expression), and generating candidate hypotheses. Their output enters the DLA only as proposals or observations, which symbolic services validate before anything is recorded. Only the model-broker-service calls language models. Every call is logged.

**Rationale.** Language models are good at what the boundary needs (matching the patterns of human language) and unreliable at what the core needs (attributed, weighed, consistent, explainable maintenance of knowledge). Treating their output as unverified input, exactly as the modelling-the-self work requires, keeps the DLA's models answerable to evidence and keeps the architecture from degenerating into a language-model wrapper (ADR-009, R1).

**Consequences.**

- The model broker applies prompt contracts with structured output schemas (chapter 10); malformed output is rejected.
- Proposals from language models carry their model call in provenance and enter at hypothesis strength until validated by evidence.
- No service other than the model broker holds language-model credentials or endpoints.
- The DLA must remain functional (degraded, not broken) with language models unavailable: events can still be processed, models maintained and structured interaction offered.

**Example.** A learner pastes an essay paragraph. The model broker extracts three candidate Claims. One misattributes a quotation. The model-service, validating, checks the excerpt against the learner's cited source (a Resource it holds), finds no match, and rejects that proposal with a reason, recording negative evidence for the extraction prompt contract's reliability on quotations.

**Violations to look for.** Language-model output written directly into Claims, trust or goals (ANTI-10); services calling Ollama directly; decisions made by asking a language model "should I trust X?"; unlogged calls.

## AP9: Local-first and auditable

**Definition.** The DLA runs entirely on its owner's hardware with local language models, works without external network access, and is auditable throughout: every component is instrumented for external inspection, every computed value is explainable, and every external call is logged.

**Rationale.** A system that holds learners' personal data and models of their understanding should not depend on, or leak into, external services by default. Local operation also gives the owner control and makes behaviour reproducible. Auditability is what makes a persistent, self-revising system governable (ADR-010).

**Consequences.**

- Ollama with local models is the default for all language-model work; Claude escalation is optional, consented, budgeted and logged (chapter 10).
- Every service exposes a signals-based status interface (chapter 11).
- Audit access is out-of-band: instrumentation never feeds into the DLA's reasoning (ANTI-12).
- Backups are local and the log is portable.

**Violations to look for.** External APIs in the critical path; telemetry sent off-host; components without instrumentation; audit data consumed by cognitive services.

## AP10: Continuous operation

**Definition.** The DLA's existence is not driven by conversation. It maintains its models continuously, according to an agenda of reviews, gaps, goals and investigations, whether or not anyone is interacting with it.

**Rationale.** Model maintenance is the DLA's primary activity, and much of it (decay, review, contradiction sweeps, goal monitoring, community detection) has nothing to do with any particular conversation. A system that only thinks when spoken to is a chatbot, however sophisticated (ANTI-01).

**Consequences.**

- The agenda-service schedules and dispatches cognitive work continuously, with priorities from goals and gaps (chapter 8).
- Resource use is governed by budgets so that background work does not starve interaction.
- The DLA can initiate contact (a notification, a suggestion) when its models make that worthwhile, within the learner's stated preferences and consent.

**Example.** Overnight, the reflection-service's sweep finds that three learners share a newly detected misconception about `equals` versus `==`. The discovery-service raises a community-level gap; the next morning, the DLA suggests to the module lecturer that a short class discussion might help, with the evidence.

**Violations to look for.** All processing triggered by incoming messages; no scheduler; reviews only on request.

## AP11: Human participation is central

**Definition.** People are participants in the DLA's cognition, not users of an interface. They are modelled as entities, their testimony is evidence, their goals can be adopted, their models are open to them, methods involving them depend on their agreement, and a human reviewer can always intervene.

**Rationale.** Human interaction is not required for model maintenance, but it is likely required for rich model maintenance (chapter 2, section 2.6). People provide novelty, context, purpose, values and social grounding. Treating participation as a UI concern would push all of that out of the models (Rationale chapter 4).

**Consequences.**

- Learner models are open and contestable (ADR-017).
- People's self-reports are first-class evidence, weighted by domain.
- Investigations that need people ask them; they can decline.
- Human reviewers have inspection, freeze and rollback powers (ADR-014).
- Interaction design is driven by model needs (what evidence would reduce which uncertainty) as well as by requests.

**Violations to look for.** Learner data hidden from learners; feedback channels that do not create evidence; automated probing without consent; no reviewer role.

## Principle interactions

The principles reinforce one another, and some tensions between them are resolved by explicit decisions:

| Tension | Resolution |
|---------|-----------|
| AP6 (events for everything) vs interactive latency | Reads of projections are allowed; only writes must be events. Interaction latency is dominated by language-model calls, not event sequencing (chapter 4, quality attributes). |
| AP2 (every Claim reviewable) vs cost of review | Classification and stability (Ontology chapter 7) set review frequency; stable and foundational Claims are reviewed rarely. |
| AP7 (federation-ready) vs AP9 (local-first) | Federation is opt-in, phase 7, and always passes through the policy-service. |
| AP10 (continuous operation) vs AP11 (people's attention) | Attention cost is part of method cost; proactive contact respects stated preferences and is budgeted. |
| AP8 (language models only at the boundary) vs capability | Hypothesis generation by language models is allowed, as proposals at hypothesis modality; the core decides. |
