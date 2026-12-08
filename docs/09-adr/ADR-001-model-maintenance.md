# ADR-001: Model maintenance as the primary activity

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

Every software system has a centre of gravity: the activity around which its data structures, its services and its measures of success are organised. For most AI systems built on language models that centre is the exchange of a question for an answer. A request arrives, context is retrieved, a language model produces a reply, and the exchange is judged by whether the reply was useful. Memory, tools and retrieval are added to make the next reply better. The design pressure towards this shape is strong: language models make fluent answers cheap, conversation is easy to demonstrate, and per-turn satisfaction is easy to measure (Rationale chapter 1, section 1.6).

The DLA's domain is learning, and learning does not have that shape. Consider a single turn from the first-year programming module. Ama writes: "Why does changing `b` change `a` when I only assigned `b = a`?" An answer-centric system explains reference semantics and the exchange is over. A good teacher does more. They notice that the question shows Ama holding a particular model of assignment (that it copies objects), they remember that Ama answered three aliasing exercises correctly last week, which suggests the misconception is shallower than it looks, they decide whether to explain now or to set an exercise that lets Ama find the problem themselves, and they check later whether Ama's model changed. The answer is the smallest part of what happened. The larger part is that the teacher's model of Ama was revised, and that revision decides what the teacher does next week.

The DLA is also meant to persist for years (ADD chapter 1, section 1.3). It must be able to say, in the second year, why it thinks Ama understands recursion, what it thought in October, and what changed its mind. It must work when nobody is talking to it: reviewing evidence that has aged, noticing that a learner's goal has stalled, following up an investigation it started last week (AP10). It must model people who never talk to it at all, such as the authors of the textbooks it reads and the members of a study group it observes. None of these requirements is about producing an answer. All of them are about keeping a set of interconnected models accurate over time.

Finally, the DLA is a research instrument as well as a tool. It rests on the hypothesis that cognition consists mainly of model maintenance: creating, revising, connecting, evaluating and retiring models (Rationale chapter 2, sections 2.1 and 2.2). If the architecture were organised around answering, with model maintenance as a side effect, the hypothesis could not be tested by running the system, because the system's behaviour would be explained by something else.

## Problem

What is the DLA's primary activity, the one around which its services, data, scheduling and measures of success are organised: answering requests, executing tasks, or maintaining models?

## Options considered

**Option A: a question-answering pipeline with memory.** The conversation is the unit of work. Each turn retrieves relevant material (documents, past conversation, notes about the user), conditions a language model on it, and returns a reply. Memory is added as a store of conversation summaries and extracted notes. This is the shape of most retrieval-augmented assistants. Its advantages are real: it can be built in weeks, it is immediately useful, its quality improves directly as language models improve, and it is easy to evaluate with per-turn ratings. It handles open-ended questions in any domain without the DLA needing to know anything in advance.

**Option B: a task-oriented agent framework.** The unit of work is a task. The system receives a goal ("help Ama prepare for the OOP exam"), plans a sequence of tool calls and language-model steps, executes them, and reports. Long-term memory and goals are supported as task context. This shape handles multi-step work well, uses existing agent toolkits, and gives a clear account of what the system is doing at any moment (it is executing a plan). It supports autonomy in a way that pure question answering does not.

**Option C: model maintenance as the primary activity.** The unit of work is an operation on a model: recording a Claim, attaching Evidence, revising a Trust relation, detecting a Contradiction, reviewing a learner model, retiring an expired Claim. Conversations, documents and investigation results are occasions for model maintenance; responses and actions are consequences of what the models then say. This shape matches the domain, supports explanation and persistence directly, and makes the research hypothesis testable. It is the most expensive to build.

**Option D: an answering front end with an opportunistic background knowledge base.** Conversation is primary, as in option A, but a background process mines conversations into a structured knowledge store which the answering path can consult. This promises the speed of option A with some of the structure of option C, and it is a common migration path for systems that start as chatbots and later want memory.

## Decision

The DLA adopts **option C**. Model maintenance is the primary activity, and the architecture is organised around it in five specific ways.

1. **Services are model owners.** Every service in the canonical catalogue is named for the models it maintains and owns specific element kinds ([ADD chapter 5](../02-architecture/05-logical-architecture.md); [Ontology chapter 6, Table 6.1](../04-ontology/06-models-identity-community.md)). There is no "answer service" or "chat service". The interaction-service owns conversations and views, and it reads models; it does not decide what the DLA knows.
2. **The agenda is a queue of model-maintenance work.** Every item the agenda-service dispatches names a maintenance operation on named elements: a confidence review, a trust decay, a contradiction sweep, a gap to plan for, a self-prediction to check, a retention job ([ADD chapter 8](../02-architecture/08-goals-discovery-reflection.md)). Responding to a person is one kind of work among these, triggered by an observation event.
3. **Every input is an observation that may change models.** An utterance is recorded as `UtteranceReceived`; perception produces proposals (`ClaimProposed`, `StanceProposed`, `QuestionProposed`, `EvidenceProposed`) which the owning services accept or reject ([ADD chapter 6](../02-architecture/06-event-architecture.md)). The response is produced from the models as they stand, and its delivery is itself an observation (`ResponseDelivered`) whose outcome later becomes evidence (`InteractionOutcomeObserved`).
4. **Models are the only home of what the DLA knows.** All persistent knowledge, intent and judgement lives in model elements defined by the Ontology ([Ontology chapter 1, section 1.2](../04-ontology/01-foundations.md)), and every model is a projection of the event log (ADR-004).
5. **Success is measured on models.** The DLA's quality measures concern model accuracy and usefulness: calibration of learner competence Claims against later assessment, the rate at which misconception Gaps close, self-trust earned through checked self-predictions, contradiction resolution times. Per-turn satisfaction is recorded but is not the primary measure.

Principle AP1 ("models are fundamental") states the constraint normatively ([ADD chapter 3](../02-architecture/03-architectural-principles.md)); this ADR records why it was chosen.

## Consequences

**Positive.** The Ama example becomes representable in full. Ama's question yields an inferred Stance (copy-on-assignment, `inferred = true`) attributed to Ama with the question as evidence; the identity-service notes the conflict with the DLA's accepted Claim that Java object variables hold references, which the reflection-service records as a stance-claim Contradiction; that gives rise to a `misconception` Gap; the discovery-service may plan a `probe-learner` investigation; the DLA may record a self-prediction about whether its explanation will work. Six months later, each of those elements can be explained and replayed. Explanation, persistence, continuous operation and the open learner model all follow from the same structure rather than being separate features.

**Storage.** One conversational turn produces many events, not two. A typical tutorial exchange yields an observation, two to six proposals, the corresponding acceptances or rejections, a confidence update and an explanation record. The log grows several times faster than a conversation transcript would, which is why retention and compaction ([Ontology chapter 7, sections 7.10 and 7.11](../04-ontology/07-lifecycles-and-knowledge-types.md)) are part of the core design rather than an optimisation.

**Events.** The event catalogue is large (around ninety types) because each maintenance operation needs its own past-tense event. Schema versioning (`SchemaVersionRegistered`) becomes a permanent concern.

**Trust.** Because models are what the DLA acts on, the trust that weighs each input into them matters for every decision. Trust cannot be bolted on later; it is consulted on every proposal (ADR-003, ADR-014).

**Privacy.** Maintaining a model of a learner is processing personal data in a far richer way than answering their questions. Consent must exist before any learner model is built (`consent_ref` on Person, [Ontology chapter 2, section 2.1.1](../04-ontology/02-entities-and-relationships.md)), and every element in the model must be findable for access and erasure ([ADD chapter 11](../02-architecture/11-security-privacy-safety-audit.md)).

**Interaction.** Responses are phrased from projections that may lag the latest proposals by a few events. The interaction-service must not wait for every proposal from the current turn to be decided before replying; it replies from the current state and the next turn sees the updated models. This is a deliberate trade of a small staleness window for responsiveness.

**Reasoning.** Rule stores, the planner and the opinion operators all work over model elements, which keeps reasoning inspectable. Reasoning that cannot be expressed over model elements (for example, a language model's unrecorded chain of thought) has no standing.

**Performance.** Reviews, decay and contradiction sweeps consume compute continuously, even when nobody is using the DLA. On a single workstation this is bounded by the agenda's budgets, but it is a standing cost that a chatbot does not pay (Rationale chapter 2, section 2.7.5).

**Implementation effort.** Substantially higher than options A or B: an ontology of some twenty element kinds, fifteen services, a log with replay, and a test harness that checks projections. The roadmap ([ADD chapter 13](../02-architecture/13-roadmap.md)) spreads this over phases P0 to P7, and the first visibly useful conversational behaviour arrives later than it would under option A.

**Negative.** The architecture is larger, slower to first value and harder to explain than a conversational assistant. A team that judges progress by demonstrations will see little in phases P0 to P3, which build the substrate, trust, goals and discovery before any language model is connected in P4. Continuous maintenance consumes compute when nobody is using the DLA, and a mistake in a maintenance rule (an over-eager decay rate, a mis-specified contradiction pattern) spreads through every model it touches instead of spoiling a single reply. None of these costs is removed by the decision; they are accepted because the alternatives cannot represent the Ama example at all.

**Neutral.** Language models remain essential, at the boundary (ADR-009). The DLA can still answer questions well; answering is simply not what the architecture is organised around.

## Rejected alternatives

**Option A** was rejected because it has no place for most of what the DLA must do. Its memory stores what was said, not what the system concluded, on what evidence, with what confidence. It cannot explain why it believes anything, because it does not hold beliefs as inspectable state (ANTI-03). It does nothing between conversations (ANTI-01). It treats every source alike unless trust is added, and when trust is added to a retrieval pipeline it typically becomes a single relevance or reputation score (ANTI-04). Its improvement with better language models is improvement in answering, which is not the improvement the DLA is for.

**Option B** was rejected because tasks are the wrong unit for learning. A task ends; a learner's development, a community's formation and the DLA's model of itself do not. Agent frameworks treat goals as task context that disappears when the task completes (ANTI-06), and they measure success by task completion rather than by whether anyone's model improved. Option B's planning machinery is valuable and is retained, but subordinated: the planner builds investigations to reduce uncertainty in models (ADR-007).

**Option D** was rejected because the background knowledge base becomes a second-class store that the answering path consults when convenient. In practice the language model's context, not the knowledge base, decides what the system says, and the knowledge base drifts out of step with behaviour. The authority question ("what does the system actually believe?") has two answers, and the one that governs behaviour is the uninspectable one. Option D is the path by which systems that intend option C usually end up at option A.

## Compliance

A reviewer or test suite can check that an implementation follows this decision as follows.

1. **Service naming and ownership.** Every deployed service appears in the canonical catalogue and owns at least one element kind or model; no service is named for an action (conventions, section 3).
2. **Agenda coverage.** Every agenda item type maps to a maintenance operation on named element kinds. A test enumerates the item types registered with the agenda-service and fails on any that does not reference an element kind.
3. **Turns change models.** A scripted tutorial conversation containing a known misconception, run against a test instance, must produce at least one `StanceProposed` (or `StanceRecorded`) for the learner and one `GapIdentified` of kind `misconception`, in addition to `UtteranceReceived` and `ResponseDelivered`.
4. **Work without conversation.** A test instance left for a simulated week with no input must emit maintenance events (`TrustReviewed`, `ReviewCompleted`, `RetentionApplied`) dispatched by the agenda.
5. **Responses read models.** Code review checks that the interaction-service reads projections and proposal outcomes only, and never stores knowledge in its own state between turns.
6. **Model-based measures exist.** The audit-service reports at least calibration of competence Claims and self-prediction hit rates, not only per-turn ratings.

## Related

- **Principles:** AP1, AP4, AP5, AP10, AP11.
- **Requirements areas:** EPI, REF, IDN, GOL, INT.
- **ADRs:** ADR-002 (what models are made of), ADR-004 (how they persist), ADR-006 and ADR-007 (what maintenance works on), ADR-009 (where language models fit).
- **Anti-patterns:** ANTI-01 chatbot drift, ANTI-03 hidden state, ANTI-06 goal amnesia.
