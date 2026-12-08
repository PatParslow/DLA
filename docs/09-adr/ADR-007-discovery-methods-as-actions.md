# ADR-007: Discovery as a core activity; methods as planner actions

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-12-07 |
| Deciders | DLA architecture group |

## Context

ADR-006 gives the DLA explicit Gaps: things it, its learners or its communities do not know, ranked by salience. Representing a Gap is only half of what the DLA needs. It must also act on it, choosing how to find out and spending effort in proportion to what the answer is worth. A researcher who wants to know whether spaced practice improves retention can read a blog post, read the primary studies, ask a colleague, run a small study with their students, or decide it is not worth the trouble. Each route costs something different (time, money, other people's attention, intrusion on learners) and produces evidence of a different kind and weight. Some routes have preconditions: observing learners requires consent; running an experiment with people requires ethics approval; asking an expert requires a reachable, trusted person.

The choice of route is itself something to get better at. Over a year the DLA should learn that peer discussion in a Community of Practice resolves disagreements about definitions well and resolves factual questions about Java semantics poorly, where reading the specification does better. A system that always uses the same route, or lets a language model pick one each time without recording why, cannot learn this.

Finding out also takes time. A literature review over a week, a probe of a learner's understanding at their next tutorial, an exercise offered to a study group: discovery is a sustained activity spanning days or weeks, with steps that can fail (a resource is unavailable, a person declines), budgets that can run out, and outcomes that must be recorded even when nothing decisive was found.

PatLang provides a goal-oriented action planner: `action_add(name, preconditions, effects, removed, cost)` declares an action, `plan(goal)` returns the cheapest sequence of actions that reaches a goal state, actions can have variables bound from facts in the rule store, and `goal`, `pursue` and `activate` run a plan by calling the closure bound to each action (`action_bind`), stopping at the first that returns `false` (PatLang TUTORIAL, section 4, "Planning").

## Problem

How does the DLA decide how to reduce a Gap, represent its means of acquiring knowledge, and carry out and learn from those efforts over time?

## Options considered

**Option A: reactive lookup.** When a Gap or question arises, the DLA searches its local Resources (or asks a language model) and records whatever it finds. There is no separate representation of methods or investigations. This is simple, fast, and covers the common case of desk research.

**Option B: language-model-driven agent loops.** A language model is given the Gap and a set of tools and decides step by step what to do, as in common agent frameworks. This is flexible, handles novel situations, and needs little up-front modelling of methods.

**Option C: discovery as a core activity with Methods as trusted entities and planner actions.** Methods are model elements with preconditions, effects, evidence kind, expected weight, multi-dimensional cost, human requirements, ethics constraints and an action binding. A Gap's resolution condition becomes a planning goal; Methods are planner actions; the planner finds the cheapest plan; an Investigation element records the plan, its budget, its steps and its outcome; and outcomes feed back into trust in each Method per domain.

## Decision

The DLA adopts **option C** ([Ontology chapter 5, sections 5.4 and 5.5](../04-ontology/05-goals-questions-gaps-methods.md); [ADD chapter 8](../02-architecture/08-goals-discovery-reflection.md)).

- **Methods** are owned by discovery-service, registered by `MethodRegistered`, revised by `MethodRevised`, and start from the catalogue in [Ontology chapter 5, section 5.4.1](../04-ontology/05-goals-questions-gaps-methods.md) (desk study, literature review, observation, measurement, experiment, simulation, logical inference, peer discussion, ask an expert, apprenticeship, reflection, benchmarking, probe learner). Each is also a trustee: method trust per domain is a Trust relation (ADR-003).
- **Planning.** The discovery-service turns a salient Gap into a planning problem: goal state from the Gap's resolution condition; actions from Methods via `action_add`; facts from the claims, trust and policy rule stores; `plan(goal)` for the cheapest sequence. Planning cost is the policy-weighted scalar of elapsed time, compute, money, attention and intrusion, divided by the projected probability of the Method's trust in the domain, so a less trusted Method looks more expensive.
- **Investigations** are model elements with targets, plan, budget, spent cost, steps and outcome, moving through `InvestigationPlanned`, `InvestigationStarted`, `InvestigationStepCompleted`, `InvestigationCompleted`, `InvestigationAbandoned`. Execution uses `activate`, with each action bound to the PatLang closure that performs the Method.
- **Methods involving people never execute automatically.** Their step produces a request through the interaction-service that the person can decline; a decline is a failed step and the planner may re-plan ([Ontology chapter 5, section 5.5.3](../04-ontology/05-goals-questions-gaps-methods.md)).
- **Feedback.** On completion, evidence each Method produced is compared with the eventual resolution, yielding positive or negative `TrustObserved` for the Method in the domain.

## Consequences

**Positive.** The spaced-practice Gap is handled as a researcher would handle it: the planner finds `literature-review` then `desk-study` cheaper than asking Sam (whose attention is costly), the investigation attaches five `document` Evidence items reporting experimental results, confidence rises to about `(0.78, 0.01, 0.21)`, the Gap is resolved, and both Methods gain trust in `learning-science` ([Ontology chapter 5, section 5.5.4](../04-ontology/05-goals-questions-gaps-methods.md)). Every choice is explainable: the plan, its costs, the trust values that adjusted them. An investigation that found nothing decisive records that outcome, which lowers the Gap's `uncertainty_reducible` so the DLA does not repeat the effort.

**Storage and events.** Investigations and their steps add events in proportion to discovery activity. Each step's Activity and Evidence are kept; a long investigation can produce hundreds of events.

**Trust.** Method trust becomes a learned quantity, which makes method selection improve with experience. It also means a run of bad luck can depress a sound Method; decay and the uncertainty term limit how far a few outcomes move it.

**Privacy and interaction.** Methods involving learners respect consent, timing (no probing during an exam week if the learner model says so) and attention budgets. Requests to people are visible actions of the DLA and must be phrased under the interaction-service's contracts.

**Reasoning.** The planner's performance depends on the number of actions and facts. With a catalogue of a dozen Methods and variables bound from a modest fact base, plans are found quickly, but plans with many variable bindings (desk study of each of fifty Resources) must be bounded or pre-filtered. This needs benchmarking at increasing fact-base sizes.

**Implementation effort.** Methods need careful modelling (preconditions, effects, costs, bindings), and the cost weighting is policy that will need tuning per deployment. Each Method's action binding is real code with failure modes.

**Negative.** Situations the catalogue does not anticipate cannot be planned for until a Method is registered; a language model may suggest a new route, but it enters only as a proposal.

**Neutral.** Not every act of finding something out is an Investigation. Answering a learner's question from Claims already held, or attaching evidence that arrives unbidden, involves no plan; the planner is engaged when the discovery-service selects a Gap for investigation and there is a choice of Methods or a sequence of steps to cost.

## Rejected alternatives

**Option A** was rejected because it has no way to choose between routes, no costs, no budgets, no record of effort, and no learning about which routes work. It also cannot pursue anything over time: a lookup that finds nothing simply ends.

**Option B** was rejected because it places method selection inside an unrecorded language-model process, contrary to ADR-009. Its choices are not explainable from model state, its costs are not budgeted, it can take actions involving people without the consent and timing checks the DLA requires, and it learns nothing durable about method reliability. Language models may still propose hypotheses and candidate Methods; the planner decides.

## Compliance

1. **Every Investigation has a recorded plan.** A replay check confirms each `InvestigationStarted` is preceded by `InvestigationPlanned` whose plan lists registered Methods.
2. **No automatic human methods.** A test confirms that every step using a Method with `requires_human` set produces an interaction request and waits for a response event before `InvestigationStepCompleted`.
3. **Method trust feedback.** A test completes an investigation and confirms `TrustObserved` events for each Method used, with the investigation as cause.
4. **Budgets enforced.** A test exhausts an investigation's budget and confirms `InvestigationAbandoned`.
5. **Planner, not language model, chooses.** Code review confirms that the discovery-service obtains plans from `plan`/`pursue` and never from a model-broker response.

## Related

- **Principles:** AP5 (discovery matters), AP4, AP8, AP11.
- **Requirements areas:** DIS, GOL, TRU, INT.
- **ADRs:** ADR-006 (the Gaps discovery acts on), ADR-003 (method trust), ADR-009, ADR-011 (PatLang's planner).
- **Anti-patterns:** ANTI-01 chatbot drift, ANTI-06 goal amnesia, ANTI-10 LM as decision-maker.

## Notes since acceptance

*2026-12-08.* The Consequences quote the spaced-practice investigation's result as roughly `(0.78, 0.01, 0.21)`. Under ADR-021 it is `(0.786, 0.005, 0.209)`, roughly `(0.79, 0.01, 0.21)` (Ontology chapter 5, section 5.5.4). The decision is unaffected.
