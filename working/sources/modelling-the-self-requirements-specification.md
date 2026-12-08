# Requirements Specification: Modelling-the-Self Reference Implementation

Audience: a planning agent producing an implementation architecture. This document specifies what the system must do and what interfaces its components must expose. It does not specify how to build it internally. Companion document: Safety and Ethics Requirements, which is non-negotiable and takes precedence over any architectural convenience described here.

## 1. Scope statement

The system is a weak-AI analogue, per Searle's distinction: components model or simulate cognitive processes for study and engineering purposes. No component or combination of components in this specification is to be described, documented, or marketed as instantiating consciousness, sentience, or subjective experience. This constraint governs documentation and external communication, not just internal design.

## 2. PEAS specification

- **Performance measure**: correct classification and behavioural prediction for identified objects; successful task completion in Reason/Plan; narrative-convincingness and imagination-novelty scores per the evaluation protocol (Section 7); trust-calculus stability under adversarial input.
- **Environment**: text — web content and conversational input from one or more users. Partially observable (no access to a user's actual internal state), stochastic (input timing and content unpredictable), sequential (prior interactions affect current interpretation via Episodic Memory and trust state), dynamic (users and content change independent of system action), multi-agent (multiple concurrent users and, potentially, multiple system instances).
- **Actuators**: conversational text output; internal signal emission (state updates, published queue content).
- **Sensors**: incoming text (web content, conversation turns); internal signal consumption (queue subscription).

## 3. Component inventory and required interfaces

Each component below is a specification of function and interface, not implementation. Each MUST be independently instrumented per Section 6 regardless of internal design.

| Component | Function | Required inputs | Required outputs |
|---|---|---|---|
| Perception | Parse raw text into candidate objects, entities, intents | Raw text (Environment) | Structured percept, published to shared queue |
| Short Term | Hold current, specific percept content | Perception output | Feeds Abstraction, Episodic Memory, Representation |
| Abstraction | Induce general categories from repeated Short Term content | Short Term (repeated, trust-gated — see Section 5) | General category/schema; feeds Representation; feeds back into Perception as schema-driven expectation |
| Episodic Memory | Store specific past interaction instances | Short Term | Feeds Imagination (recombination); feeds Reason/Plan (causal precedent) |
| Procedural Memory | Compiled fast-response rules | Short Term (repeated, trust-gated), Perception | Direct response candidate, published to shared queue |
| Representation | Current situational model, including self-model entry | Short Term, Abstraction | Feeds Imagination, Reason/Plan |
| Self-Model | Predicts consequences of the system's own candidate actions | Representation, Episodic Memory | MUST support both transparent mode (output feeds Perception directly, per Requirement 4.3) and opaque mode (output is a labelled Representation entry, per Requirement 4.2). Mode MUST be a run-time-inspectable configuration value, not hard-coded. |
| Imagination | Recombine Episodic Memory into hypothetical scenarios | Episodic Memory, Abstraction (schema-filtered, per Requirement 4.4) | Feeds Reason/Plan, Representation |
| Reason/Plan | Evaluate candidates from multiple parallel drafts, select action | Representation, Episodic Memory, Imagination, multiple competing Reason/Plan instances via shared queue | Selected action, published to shared queue |
| Action | Realise selected action as conversational output or other actuation | Reason/Plan or Procedural Memory selection | Text output (Environment); signal emission |

## 4. Architectural requirements

**4.1 Parallel drafts, not single-pass verification.** Perception and Reason/Plan MUST run as multiple independently-computed instances competing for uptake on the shared queue, per Dennett's Multiple Drafts model. This is not a redundancy-for-correctness mechanism (contrast: PatLang's three-execution-path parity, which checks agreement on a single correct answer). Disagreement between drafts is expected and informative, not an error condition.

**4.2 Self-model, opaque mode.** The self-model's predictions, when in opaque mode, MUST be an explicit, labelled Representation entry, consultable by Reason/Plan the way any other object's expected behaviour is consulted.

**4.3 Self-model, transparent mode.** The self-model's predictions, when in transparent mode, MUST feed directly into Perception via the same mechanism as Abstraction's schema-driven expectation, with no path by which Reason/Plan can access the prediction as a labelled model-state.

**4.4 Imagination filtered by Abstraction.** Imagination's recombination of Episodic Memory MUST be filtered through the current state of Abstraction, predicting measurable decline in imagined-scenario novelty as Abstraction accumulates more experience (Einstellung effect).

**4.5 Global Workspace as shared queue.** The shared coordination mechanism for competing drafts MUST use PatLang's existing message queue module (publish/consume/acknowledge), not a bespoke mechanism.

**4.6 Perception/Action language boundary.** Perception (parsing incoming text) and Action (generating outgoing text) MUST be implemented via Ollama-backed language model calls. All other components MUST be PatLang's own symbolic machinery. Language-model output at either boundary MUST be treated as unverified input to the symbolic core, subject to the same checking discipline as any other unverified input — never trusted directly.

**4.7 Compilation mechanism.** Abstraction (classification) and Procedural Memory (compiled response) MUST both be implemented via PatLang's inductive synthesis engine, operating on accumulated Short Term examples.

**4.8 Self-prediction verification.** Self-model predictions MUST be stated as Design by Contract preconditions/postconditions and checked against actual subsequent state, per this site's existing require-in-Given/ensure-in-Then mechanism.

## 5. Trust-gated learning

**5.1** Abstraction and Procedural Memory updates from Short Term MUST be weighted by the interlocutor's current trust score, computed via this site's distributed embedding calculus of trust. Updates from low-trust or zero-history interlocutors MUST be weighted down relative to updates from established, high-trust interlocutors.

**5.2** The system MUST support a bootstrapping phase using vetted, curated interaction (pre-coded or early-supervised) to establish baseline Abstraction and self-model content before exposure to open, unvetted input.

**5.3** This requirement mitigates, and does not eliminate, the risk demonstrated by Microsoft's Tay (2016): unweighted compilation from repeated exposure is exploitable by coordinated adversarial input regardless of the sophistication of the underlying model.

## 6. Instrumentation

**6.1** Every component listed in Section 3, without exception, MUST expose a signals-based status interface (`signal_claim`/`signal_poll`/`signal_reply` or equivalent) reporting current state, current output, and confidence/uncertainty where applicable.

**6.2** Instrumentation signals consumed by an external, out-of-band auditing process MUST NOT be fed back into any in-loop component's input. Auditability (external access) and transparency (in-loop access) are separate properties and MUST be independently configurable — a transparent self-model MUST still be fully instrumented for external audit.

**6.3** The self-model's instrumentation MUST report sufficient detail for an external auditor to determine current operating mode (transparent/opaque) and current prediction content, regardless of mode.

## 7. Evaluation protocol

**7.1 Narrative convincingness.** A stated, repeatable method for measuring how convincing a language-model-generated narrative of the system's own instrumented internal state is, against a defined human baseline. This is a first-class deliverable, not an incidental output. Results MUST be reported honestly regardless of outcome — neither overclaimed if striking nor understated if unremarkable.

**7.2 Imagination-novelty decline.** A stated, repeatable method for measuring imagined-scenario novelty as a function of accumulated Abstraction content, testing the Einstellung-effect prediction in Requirement 4.4.

**7.3** Both measures are data relevant to the illusionism/phenomenal-realism question raised in the theory page, not risk indicators to be minimised. Neither measure resolves that question; both provide evidence a subsequent analysis can draw on.

## 8. Non-requirements

The following are explicitly out of scope for this specification and MUST NOT be assumed as design goals:

- Resolving whether the system has subjective experience.
- Preventing a bad-faith actor from building a harmful system using the same architecture. Section 5's trust-gating mitigates accidental corruption of a good-faith instance; it does not constrain what a deliberately malicious implementer builds.
- Achieving strong-AI status per Searle's distinction, under any framing.
