# Chapter 8: Goals, Discovery and Reflection Runtime

This chapter describes how the DLA decides what to work on and does it, continuously and without a conversation to drive it (AP10). Four services cooperate: the agenda-service schedules and dispatches work; the goal-service maintains goals and their priorities; the discovery-service turns gaps into investigations; the reflection-service maintains the models themselves. The Ontology (chapter 5) defines goals, questions, gaps, methods and investigations; this chapter defines their runtime.

## 8.1 The agenda

### 8.1.1 Agenda items

The agenda is the ordered set of pending cognitive work. Each item has:

| Field | Meaning |
|-------|---------|
| `item_id` | Identifier (from the `AgendaItemScheduled` event's sequence number). |
| `item_type` | Table 8.1. |
| `target` | The element or scope the work concerns. |
| `owner_service` | The service that performs it. |
| `due_at` | Earliest time it may run. |
| `deadline` | Latest useful time, if any. |
| `priority` | Computed (section 8.1.3). |
| `budget` | Expected cost by dimension. |
| `origin` | Why it exists: a goal, a gap, a schedule, a review rule. |
| `state` | `scheduled`, `dispatched`, `completed`, `cancelled`, `overdue`. |

**Table 8.1: Agenda item types.**

| Item type | Owner | Typical origin | Typical frequency |
|-----------|-------|----------------|-------------------|
| `claim-review` | model-service | review schedule by classification and stability | per Claim: weekly to annually |
| `trust-review` | trust-service | Ontology chapter 4, section 4.7 | weekly / monthly |
| `goal-review` | goal-service | goal `review_at` | per goal |
| `gap-consideration` | discovery-service | new or re-scored Gap | on salience change |
| `investigation-step` | discovery-service | planned investigation | per step |
| `self-prediction-check` | reflection-service | `SelfPredictionMade` | at check time |
| `reflection-sweep` | reflection-service | schedule | nightly |
| `identity-review` | identity-service | schedule | monthly per learner; quarterly for self |
| `community-window` | community-service | schedule | weekly |
| `expiry` | model-service | ephemeral Claim expiry times | continuous |
| `retention` | policy-service | retention rules | daily |
| `snapshot` | event-service | schedule | daily |
| `verification-replay` | event-service | schedule | nightly |
| `outreach` | interaction-service | goals, gaps, community support | as planned, within preferences |
| `values-review` | audit-service | a values concern raised by a person (Volume 1, DLA-VAL-012) | on demand |

### 8.1.2 Dispatch

The agenda-service runs a dispatch loop:

1. Select the highest-priority item whose `due_at` has passed and whose owner has capacity (each service declares a concurrency limit; most are 1).
2. Check budgets (section 8.1.4). If the item would exceed a budget, defer it and record why.
3. Emit `AgendaItemDispatched` (delivered to the owner's inbox).
4. The owner performs the work in live mode, emitting whatever events the work produces with the dispatch event as causation, and finally `AgendaItemCompleted` with the cost incurred.
5. If no completion arrives within the item's expected duration plus a margin, the agenda-service queries the owner's status through its instrumentation channel. A live answer showing progress extends the wait; no answer marks the owner unhealthy for the audit-service. The agenda-service never infers failure from elapsed time alone.

Because every unit of background work passes through the agenda, the agenda-service can always answer "what is the DLA doing now, what is next, and what is overdue?". This is the central "tick manager" pattern: coverage of every phase comes from the dispatcher, not from status calls scattered through each service.

### 8.1.3 Priority

An item's priority is:

```
priority = base(item_type) × importance × urgency × freshness_penalty
```

- `base(item_type)`: policy constants. Interaction-driven items (an investigation step a learner is waiting for) have a high base; housekeeping (compaction) a low one.
- `importance`: for items tied to goals, the goal's effective priority (Ontology chapter 5, section 5.1.5); for gap items, the gap's salience; for reviews, the centrality of the element (how many active goals, models and investigations reference it).
- `urgency`: rises as `deadline` approaches; 1 when there is no deadline.
- `freshness_penalty`: below 1 for items of a type the DLA has just done a lot of, to keep background work varied and prevent one kind of work monopolising capacity.

### 8.1.4 Budgets

Budgets protect interaction from background work and protect people's attention.

| Budget | Default | Scope |
|--------|---------|-------|
| Local model time for background work | 30% of model time while any conversation is active; 90% when idle | rolling hour |
| Escalation spend | owner-set monthly cap | month |
| Outreach to each learner | owner- and learner-set (default: at most 2 proactive messages a week, none in declared quiet periods) | per learner per week |
| Expert attention requests | per person, set by them (default: 1 a week) | per person |
| CPU for sweeps | nightly window, yielding to interaction | night |

A budget exceeded produces `BudgetExceeded` and deferral, never silent dropping of work.

## 8.2 The goal engine

### 8.2.1 Proposal and adoption

Goals arrive as proposals: from learners in conversation (via perception), from the owner, from module specifications (ingested Resources whose learning outcomes become proposed goals for enrolled, consenting learners), and from the DLA itself (the discovery- and reflection-services propose goals, for example "resolve the contradiction in foundational Java semantics").

The goal-service validates a proposal and decides adoption:

1. **Record** the goal as modelled (`GoalAdopted` with `adopted_by_dla = false`) if the owner is a person and the goal is credible.
2. **Check values**: the goal is tested against the DLA's value Claims (Ontology chapter 6, section 6.2.1) by rules in the goals store. A goal that conflicts with a value (obtaining coursework answers without doing the work conflicts with "support the learner's own development rather than substitute for it") is not adopted; the conflict is recorded and the interaction-service can explain the DLA's position to the learner.
3. **Check capability**: if the self model shows low self-trust or accepted gaps in the domain, the goal may still be adopted with a note that the DLA will seek human support (escalation, or suggesting the learner's tutor).
4. **Adopt** (`GoalAdopted` with `adopted_by_dla = true`), set initial priority, schedule a goal review.

### 8.2.2 Progress

Progress is computed from desired-state conditions (Ontology chapter 5, section 5.1.2). The goal-service maintains a condition index (Claim predicate → goals whose conditions mention it) and re-evaluates affected goals on each `ConfidenceUpdated`, `ClaimRecorded` or `ClaimRetired`. Conditions are evaluated in the goals rule store, where Claims above the relevance threshold are facts with their opinions attached. A goal whose conditions are all met emits `GoalSatisfied`; a satisfied goal whose conditions stop holding (competence decayed) returns to active with `GoalRevised`.

### 8.2.3 Stall detection

A goal is stalled when its progress opinion has not improved over a policy period proportional to its horizon (default: a tenth of the horizon, minimum two weeks) despite scheduled work. Stall raises the goal's effective priority and triggers a goal review in which the goal-service:

- asks the discovery-service for the gaps blocking the goal (prerequisites with weak evidence, unresolved contradictions);
- checks whether the goal is still wanted (for learner goals, a gentle check-in through the interaction-service, within outreach budgets);
- proposes suspension or revision if the goal has become unrealistic.

### 8.2.4 Effective priority and the agenda

The goal-service publishes effective priorities in `GoalRevised` events. The agenda-service consumes them to compute item importance. This is the path by which a learner saying "the exam is next week" changes what the DLA does overnight: the goal's horizon shortens, its urgency rises, the gaps blocking it gain salience, and investigation steps and probes for that learner move up the agenda.

## 8.3 Discovery

### 8.3.1 Gap detection

The discovery-service detects gaps in two ways.

**Incrementally**, on events:

| Event | Rule | Gap kind |
|-------|------|----------|
| `ContradictionDetected` | always | contradiction |
| `StanceRecorded` (person) conflicting with a Claim the DLA accepts | stance-claim contradiction | misconception |
| `ConfidenceUpdated` | Claim referenced by an adopted goal or foundational, and `u` above threshold | low-confidence |
| `ConfidenceUpdated` | `b ≥ 0.3` and `d ≥ 0.3` | contested |
| `GoalAdopted` | a desired-state condition has no matching Claim | missing-claim |
| `GoalAdopted` (learner) | prerequisites with weak competence evidence | learner-prerequisite |
| `QuestionRaised` | no answer Claim meets the asker's required confidence | per the question's target |
| `ClaimRecorded` (report) | not derivable or consistent | unexplained-observation |
| `TrustReviewed` | self-trust in an active domain highly uncertain | self-knowledge |

**In sweeps**, during the nightly reflection sweep: coverage gaps (sparse concepts in active domains), stale operational Claims, and re-scoring of all open gaps' salience.

Detection rules live in the discovery rule store. Each gap records its rule and source elements.

### 8.3.2 From gap to investigation

For each gap whose salience exceeds the consideration threshold, the agenda schedules a `gap-consideration` item. When dispatched, the discovery-service:

1. **Formulates the planning goal** from the gap kind (Ontology chapter 5, section 5.5.2).
2. **Collects candidate methods** whose effects can contribute, and their current trust in the gap's domain.
3. **Builds the planning state** from the claims, trust and policy stores: available Resources, reachable and consenting people, instruments, budgets.
4. **Plans** with PatLang's planner, using method costs adjusted by method trust.
5. **Decides**: if no plan exists, or the best plan's cost exceeds the gap's value (salience × the uncertainty reduction expected), the gap is accepted (`GapAccepted`) with the reason, and reconsidered if salience rises. Otherwise the investigation is planned (`InvestigationPlanned`).
6. **Seeks approvals** where needed: methods requiring people need their agreement (requested through the interaction-service when the step comes up); escalation steps need policy checks and possibly reviewer approval; budgets above thresholds need the owner's approval.

### 8.3.3 Executing investigations

Each step of a planned investigation becomes an `investigation-step` agenda item. When dispatched, the discovery-service executes the step's method binding:

- **Automatic methods** (desk study, logical inference, simulation, benchmarking, reflection) run within the DLA: they request model calls, read Resources, run inference in rule stores, or run code in the isolated runner. Their results come back as evidence proposals.
- **Methods involving people** produce a request through the interaction-service (an exercise for a learner, a question for an expert, a prompt to a community). The step waits for a response, up to the step's deadline. A response becomes evidence; a decline or timeout fails the step.

After each step, `InvestigationStepCompleted` records the evidence produced and the cost. The discovery-service checks whether the gap is resolved (its resolution condition holds after the evidence is attached and confidence recomputed). If it is, the investigation completes. If a step fails, the discovery-service re-plans from the current state, excluding the failed method instance; if re-planning finds nothing within budget, the investigation fails with its partial findings recorded.

### 8.3.4 Method trust feedback

On completion, the discovery-service compares each method's evidence with the gap's resolution and emits `TrustObserved` for each method in the gap's domain (positive if its evidence pointed towards the resolution, negative if away). An investigation that ended with "no decisive evidence" yields no method trust evidence but lowers the gap's estimated reducibility, so the gap is less likely to be re-investigated the same way.

### 8.3.5 Collaborative discovery

Some gaps are better investigated with others: a community, or (in phase 7) peer DLAs. Community-level gaps (a misconception shared by several learners in a study group; a definitional disagreement within a CoP) can be addressed by `peer-discussion`, whose step produces a prompt to the community through the interaction-service, under the community's norms, and whose evidence is the discussion's outcome (stance changes, new Claims). Distributed discovery with peer DLAs is specified in Volume 7.

## 8.4 Reflection

The reflection-service applies model maintenance to models. It works at three timescales.

### 8.4.1 Incremental reflection

On every relevant event: contradiction detection for changed Claims and Stances; belief re-evaluation on confidence changes; checking self-predictions whose observable has arrived; watching coordination statistics (chapter 7, section 7.7). Incremental reflection keeps the DLA's Beliefs current within seconds of new evidence.

### 8.4.2 Nightly sweep

Dispatched by the agenda during the quiet window:

1. **Full contradiction pass** over Claims changed since the last sweep, against all active Claims sharing subjects or predicates.
2. **Stability review** for Claims due: identify Claims that meet the stability criteria or have gone stale, and propose consolidation or demotion. The model-service, which owns Claims, records the resulting transitions (`ReviewCompleted` for `active → stable`, `ClaimRevised` otherwise).
3. **Overdue self-prediction checks**, marking unresolvable predictions as such: the admissible observable never arrived. This is evidence that the DLA made a prediction it could not check, which is negative self-trust evidence in the prediction-making domain.
4. **Trust anomaly review**: significant trust drops in the day, and the Claims that depended on the sources.
5. **Goal consistency**: adopted goals that conflict with each other or with values.
6. **Concentration monitoring**: for each active Community and domain, the sweep measures how concentrated the vocabulary in use has become (the share of labels drawn from the most frequent few), how concentrated the Resources cited are, and how concentrated the DLA's own choice of Methods per gap kind has become. A sustained rise, particularly one that follows the DLA's own suggestions, is recorded as a `ReviewCompleted` finding. It is a warning of suggestion-driven narrowing in a community, or of Einstellung (habitual reuse of a familiar method when better ones exist) in the DLA. Findings raise the salience of coverage gaps in the affected domain and add an exploration bonus to less-used Methods in planning costs.
7. **Summary**: a reflection-sweep Activity with its findings, which the owner and reviewer can read.

### 8.4.3 Periodic reviews

- **Weekly**: knowledge model health per domain (coverage, mean uncertainty, open gaps, contested Claims), reported to the owner.
- **Monthly per learner, quarterly for self**: identity reviews (chapter 9).
- **Termly / annually**: foundational knowledge review; policy parameter review (the owner and reviewer examine whether trust asymmetry, decay and thresholds are serving well, with statistics); self model narrative review.

### 8.4.4 Self-predictions

Self-predictions are how the DLA learns about itself. The reflection-service owns them: it makes and checks every prediction, including those the identity-service asks for about learner-facing acts. Predictions are made at defined points:

- **Before teaching acts**: "after this explanation, the learner will answer the follow-up correctly" (check: the learner's answer).
- **Before investigations**: "this investigation will resolve the gap within budget" (check: the outcome).
- **In extraction**: "this extracted Claim will be accepted on validation" (check: validation outcome), tracking the reliability of the DLA's perception.
- **In planning**: "the learner will reach this goal by the horizon" (check: an external assessment at the horizon, such as the exam result or an instrument-marked probe, never the goal state the DLA computes from its own competence Claims).

Each is recorded (`SelfPredictionMade`) as a prediction-modality Claim with a check condition and time, and an agenda item for the check. The check compares the observed outcome with the prediction and records the result as data (`SelfPredictionChecked`, with `ContractChecked` details). It is not written as a PatLang `require` or `ensure` around the prediction itself, because a failing contract halts the program, and a wrong self-prediction is an expected outcome to learn from, not a fault; contracts guard only the invariants of the checking code. The recorded result produces evidence for the relevant capability Claim and a `TrustObserved` event for self-trust. Every check is grounded in an admissible outcome (Ontology chapter 6, section 6.2.2): an instrument, a person's own act or statement, or a measurement in the log, never the DLA's own judgement in the capability being tested. A prediction whose condition names no admissible observable is reformulated or not made, and the check records the outcome's source, which is the source of the resulting Evidence. Predictions are made only where the outcome is observable without extra burden on people; the DLA does not quiz learners to check its own predictions.

The value of self-predictions is that they make the self model falsifiable. The DLA's description of its own capabilities is held to its record, and a capability Claim with a poor prediction record loses confidence however plausible it seems. Self-trust then affects how the DLA weighs its own conclusions (Ontology chapter 4, section 4.8) and when it escalates (chapter 10).

## 8.5 Continuous operation in practice

**A day in the life of `dla.pat-01` (reference scale, term time).**

- **Overnight**: reflection sweep (finds two new contradictions, one from a newly ingested textbook chapter; checks 14 self-predictions, 11 correct); community window for the first-year study group (participation modes updated for 30 people; one new contributor); trust reviews for 300 relations (decay applied); retention and compaction; snapshot; verification replay (no divergence).
- **Morning**: gap considerations ordered by salience. Highest: a misconception about `equals` versus `==` now held by four learners (community-level gap; plan: suggest a short discussion to the lecturer, and probe exercises for the four learners, within their outreach budgets). Next: a low-confidence Claim about the assessment's permitted Java version (plan: desk study of the module handbook, then ask the convenor).
- **During the day**: conversations with learners take priority on model time; background investigation steps run in gaps between them; extraction from a lecture's slides runs at low priority.
- **Evening**: a learner tells the DLA their exam has been moved earlier; their goal's horizon is revised; probes for their weak prerequisites move up tomorrow's agenda.

Throughout, the owner can ask the agenda-service what the DLA is doing and why, and the reviewer can see the same from the audit console.
