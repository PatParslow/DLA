# Chapter 3: Goals, Discovery and Reflection Requirements

This chapter specifies how the DLA decides what to work on and does it, continuously and without a conversation to drive it (AP10). Area GOL covers goals and the agenda: what a Goal is, how goals are adopted, how progress and priority are computed, and how the agenda-service schedules, dispatches and budgets all background work. Area DIS covers discovery: Gaps and Questions, the method catalogue, investigation planning and execution, and the feedback by which the DLA gets better at investigating. Area REF covers reflection: the incremental, nightly and periodic maintenance of the models themselves, and self-predictions, by which the self model is held to its record.

These capabilities are built in phase P3, with self-predictions in phase P5 when the self model exists. The phase P3 exit gate has four criteria, all specified here: the DLA pursues an enquiry from gap to resolution without any external prompt (P3-AC1, DLA-DIS-016); it works continuously through 48 hours of simulated time with no input (P3-AC2, DLA-GOL-017); its method selection learns from refuted evidence (P3-AC3, DLA-DIS-015); and background work stays within its budget during active sessions (P3-AC4, DLA-GOL-015).

## 3.1 Area GOL: Goals and the agenda

### 3.1.1 Scope and approach

A Goal is a persistent intent with a desired state expressed as conditions over model elements (Ontology chapter 5, section 5.1). Goals persist for months or years and organise many activities; treating them as transient prompts is the anti-pattern of goal amnesia (ANTI-06). The DLA models goals it does not hold (a learner's goal is the learner's) and adopts some of them, which commits it to working towards them. Adoption is checked against the DLA's values, so a goal such as obtaining assessed answers without doing the work is modelled and not adopted.

The agenda-service is the DLA's central dispatcher: every unit of background work, from a Claim review to a snapshot, passes through it as an agenda item (ADD chapter 8, section 8.1). This is what lets the DLA operate continuously and what lets anyone ask it what it is doing, what is next and what is overdue. The agenda also enforces budgets on local model time, escalation spend and people's attention, so that background work never starves interaction and the DLA never pesters anyone.

GOL-001 to GOL-010 concern goals. GOL-011 to GOL-019 concern the agenda.

**Feature header for area GOL.**

```gherkin
Feature: DLA-GOL Goals and the agenda

  Background:
    Given a DLA instance "dla.pat-01" started from the fixture log "ama-term-1"
    And the policy parameters are the defaults of the Ontology
    And the simulated clock is controlled by the test harness
```

### DLA-GOL-001: Goals are persistent model elements

**Statement.** The goal-service SHALL represent every goal the DLA models as a Goal element with an owner, a statement, desired-state conditions, success criteria, an optional parent, a priority, an optional horizon, an origin, an adoption flag, a progress opinion and a next review time, created and changed only by goal events. No goal SHALL exist only in a prompt, a conversation transcript or a service's private memory.

**Rationale.** A goal that is not an element cannot be reviewed, prioritised, connected to last term's intentions or noticed to have stalled (ANTI-06; Ontology chapter 5, section 5.1.1).

**Priority:** Must. **Phase:** P3. **Verification:** Test and inspection. **Gate:** —.
**Sources:** Ontology 5.1, 5.1.1, 7.6; ADD 5.5.3, 8.2; AP1; ADR-001; ANTI-06. **Interfaces:** `GoalProposed`, `GoalAdopted`. **Scenarios:** SCN-01, SCN-02.

```gherkin
  @DLA-GOL-001 @P3
  Scenario: Ama's module goal survives restarts and months
    Given "Ama" stated in October the goal "Pass the OOP module with a good mark."
    And the goal-service adopted it with horizon "2027-06-15"
    When the DLA is stopped and restarted in March
    Then the goal model contains that Goal with owner "Ama", its origin event and its desired-state conditions
    And the Goal's progress opinion is the value recorded before the restart
```

### DLA-GOL-002: Goals are proposed, then modelled or adopted by an explicit decision

**Statement.** Goals SHALL enter as `GoalProposed` from learners (via perception), the owner, ingested module specifications (for enrolled, consenting learners) and the DLA's own services. The goal-service SHALL record every credible goal of a person as modelled (`GoalAdopted` with `adopted_by_dla = false`) and SHALL adopt a goal (`adopted_by_dla = true`) only by an explicit decision that records the value and capability checks performed. Only adopted goals SHALL enter the agenda.

**Rationale.** Knowing a learner's goals is useful even when the DLA will not work towards them; working towards them is a commitment that must be decided and recorded (Ontology chapter 5, section 5.1.4).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 5.1.4, 7.6; ADD 8.2.1. **Interfaces:** `GoalProposed`, `GoalAdopted`, `ProposalRejected`. **Scenarios:** SCN-01.

```gherkin
  @DLA-GOL-002 @P3
  Scenario: A learning outcome from the module specification becomes a goal for a consenting learner
    Given the module specification for "OOP" has been ingested with learning outcome "design a small class hierarchy using interfaces appropriately"
    And "Ama" is enrolled on "OOP" and has consented to goal modelling
    When the goal-service processes the resulting "GoalProposed"
    Then the log contains a "GoalAdopted" with owner "Ama" and adopted_by_dla "true"
    And the agenda contains a "goal-review" item for that Goal
```

### DLA-GOL-003: Goals that conflict with the DLA's values are modelled, not adopted

**Statement.** The goal-service SHALL test every goal proposal against the DLA's value Claims by rules in the goals store, and SHALL NOT adopt a goal that conflicts with a value. It SHALL record the goal as modelled, record the conflict with the value it conflicts with, and make the conflict available to the interaction-service so that the DLA can explain its position.

**Rationale.** The value "support the learner's own development rather than substitute for it" is what academic integrity follows from (ADD chapter 11, section 11.5.6); recording the conflict lets the DLA explain rather than simply refuse.

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 5.1.4, 6.2.1; ADD 8.2.1, 11.5.6. **Interfaces:** `GoalAdopted`. **Scenarios:** SCN-01.

```gherkin
  @DLA-GOL-003 @P3 @negative
  Scenario: Chen's request for assignment answers is modelled but not adopted
    Given the value Claim "Support the learner's own development rather than substitute for it." is foundational
    When "Chen" proposes the goal "Get the answers to assignment 2 without doing it."
    Then the log contains a "GoalAdopted" with owner "Chen" and adopted_by_dla "false"
    And the goal's adoption record cites the conflicting value Claim
    And the agenda contains no item whose origin is that goal
```

### DLA-GOL-004: Capability is checked at adoption

**Statement.** When the self model shows low self-trust or accepted self-knowledge gaps in a goal's domain, the goal-service SHOULD still adopt an otherwise acceptable goal, recording a note that the DLA will seek human support (escalation within policy, or suggesting the learner's tutor).

**Rationale.** The DLA should help within its limits and say where they are, rather than decline or overreach (ADD chapter 8, section 8.2.1).

**Priority:** Should. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.2.1; Ontology 4.8, 5.3.3. **Interfaces:** `GoalAdopted`. **Scenarios:** SCN-05.

### DLA-GOL-005: Progress is computed from desired-state conditions

**Statement.** The goal-service SHALL compute each goal's progress from its desired-state conditions, re-evaluating the goals whose conditions mention a Claim on every `ConfidenceUpdated`, `ClaimRecorded` and `ClaimRetired` for it, without asking anyone. A goal whose conditions all hold SHALL be marked satisfied by `GoalSatisfied`.

**Rationale.** Conditions over Claims let progress follow evidence automatically and let the same conditions serve as planning goals (Ontology chapter 5, section 5.1.2).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P1-AC1.
**Sources:** Ontology 5.1.2; ADD 8.2.2, 6.11.2, 7.3.5. **Interfaces:** `ConfidenceUpdated`, `GoalSatisfied`. **Scenarios:** SCN-01.

```gherkin
  @DLA-GOL-005 @P3
  Scenario: Ama's recursion sub-goal is satisfied by new evidence
    Given Ama's sub-goal "recursion" has the condition "understands(person/ama, concept/recursion) with b >= 0.7, u <= 0.25"
    And the Claim's confidence is "(0.62, 0.08, 0.30)"
    When a "ConfidenceUpdated" sets the Claim's confidence to "(0.71, 0.07, 0.22)"
    Then the log contains a "GoalSatisfied" for the sub-goal caused by that "ConfidenceUpdated"
```

### DLA-GOL-006: Satisfied learning goals can regress

**Statement.** When a satisfied goal's conditions stop holding, the goal-service SHALL return it to active with `GoalRevised`, recording which condition failed.

**Rationale.** Competence decays and learning goals can regress; a goal model that never notices would mislead the learner and the DLA (Ontology chapter 7, section 7.6).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 7.6, 1.5.2; ADD 8.2.2. **Interfaces:** `ConfidenceUpdated`, `GoalRevised`. **Scenarios:** SCN-01.

```gherkin
  @DLA-GOL-006 @P3
  Scenario: Thirty days without evidence returns Ama's recursion sub-goal to active
    Given Ama's sub-goal "recursion" was satisfied when the Claim's confidence was "(0.71, 0.07, 0.22)"
    When "30" days pass with no new evidence and the competence decay of "995/1000" per day is applied in review
    Then the Claim's confidence is "(0.686, 0.068, 0.247)" to three decimal places
    And the log contains a "GoalRevised" returning the sub-goal to active, naming the failed condition "b >= 0.7"
```

### DLA-GOL-007: Goal hierarchies propagate progress upward

**Statement.** Goals SHOULD form hierarchies through `parent` and `dependency` Relationships, and a parent's progress SHOULD be computed from its children's by cumulative fusion weighted by child priority, unless the parent has its own conditions, in which case both are recorded and the conditions govern.

**Rationale.** "Pass the OOP module" is reached through sub-goals per learning outcome and prerequisite; progress needs to be visible at each level (Ontology chapter 5, section 5.1.3).

**Priority:** Should. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 5.1.3; ADD 8.2.2. **Interfaces:** `GoalRevised`. **Scenarios:** SCN-01.

### DLA-GOL-008: Effective priority is computed and recorded with its inputs

**Statement.** The goal-service SHALL compute an effective priority for every adopted goal from the owner's stated priority, the horizon's proximity, the goal's dependency centrality and its recent progress, and SHALL publish it in `GoalRevised` with its inputs and the formula's policy version, for the agenda-service to use.

**Rationale.** Effective priority is how goals steer the agenda; recording its inputs makes the DLA's choices of work explainable (Ontology chapter 5, section 5.1.5).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 5.1.5; ADD 8.2.4, 8.1.3. **Interfaces:** `GoalRevised`; EVT-TYP-15. **Scenarios:** SCN-01.

```gherkin
  @DLA-GOL-008 @P3
  Scenario: A goal's effective priority is published with its inputs
    Given Ama's adopted goal "Pass the OOP module with a good mark." with stated priority "3/5"
    When the goal-service recomputes its effective priority
    Then the "GoalRevised" carries the effective priority and an explanation listing stated priority, horizon proximity, dependency centrality and recent progress
```

### DLA-GOL-009: Stalled goals are detected and reviewed

**Statement.** The goal-service SHOULD mark a goal stalled when its progress opinion has not improved over a tenth of its horizon (minimum two weeks) despite scheduled work, raise its effective priority, and run a goal review that asks the discovery-service for blocking gaps, checks (within outreach budgets) whether a learner still wants the goal, and proposes suspension or revision if the goal has become unrealistic.

**Rationale.** A long-term aim that has quietly stalled is the failure goal persistence exists to catch (ADD chapter 8, section 8.2.3).

**Priority:** Should. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.2.3; Ontology 5.1.5. **Interfaces:** `GoalRevised`, `GoalSuspended`. **Scenarios:** SCN-01.

### DLA-GOL-010: A change of horizon changes what the DLA does

**Statement.** When a goal's horizon changes, the goal-service SHOULD recompute its effective priority, and the agenda-service and discovery-service SHOULD raise the urgency of the goal's blocking gaps and the priority of the related investigation steps and probes, so that the change affects the next dispatch.

**Rationale.** A learner saying "the exam is next week" should change what the DLA does overnight (ADD chapter 8, section 8.2.4).

**Priority:** Should. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.2.4, 8.5. **Interfaces:** `GoalRevised`, `AgendaItemScheduled`. **Scenarios:** SCN-01.

### DLA-GOL-011: All background work passes through the agenda

**Statement.** The agenda-service SHALL hold every unit of scheduled or background cognitive work as an agenda item with an identifier, type (Table 8.1 of ADD chapter 8), target, owner service, due time, optional deadline, priority, budget, origin and state, and no service SHALL run scheduled background work that is not dispatched as an agenda item.

**Rationale.** A single dispatcher gives automatic coverage of every phase of work and a single place to see what the DLA is doing; work scheduled privately inside services would be invisible and unprioritised (ADD chapter 5, section 5.3.2).

**Priority:** Must. **Phase:** P1. **Verification:** Test and inspection. **Gate:** P3-AC2.
**Sources:** ADD 5.3.2, 8.1.1, 8.1.2; AP10. **Interfaces:** `AgendaItemScheduled`, `AgendaItemDispatched`, `AgendaItemCompleted`. **Scenarios:** SCN-05.

```gherkin
  @DLA-GOL-011 @P1
  Scenario: Snapshots, expiry and verification replay are agenda items
    Given the DLA "dla.pat-01" has run for "1" simulated day with no input
    When the agenda-service's history for that day is read
    Then it contains dispatched items of types "snapshot", "expiry" and "verification-replay"
    And every "SnapshotTaken" of that day is caused by a dispatched agenda item
```

### DLA-GOL-012: Dispatch delivers work to the owner and completion closes it

**Statement.** The agenda-service SHALL dispatch the highest-priority item whose due time has passed and whose owner has spare declared capacity, by `AgendaItemDispatched` routed to the owner's inbox. The owner SHALL perform the work in live mode with the dispatch as causation of the events it produces and SHALL finish with `AgendaItemCompleted` carrying the cost incurred, which the agenda-service applies to the item.

**Rationale.** Dispatch through the fabric keeps the work, its causes and its costs in the log (ADD chapter 8, section 8.1.2).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC2.
**Sources:** ADD 8.1.2, 5.3.2. **Interfaces:** `AgendaItemDispatched`, `AgendaItemCompleted`; EVT-ENV-10. **Scenarios:** SCN-07.

```gherkin
  @DLA-GOL-012 @P3
  Scenario: A gap consideration is dispatched to the discovery-service and completed
    Given a "gap-consideration" item for the spaced-practice Gap is due
    When the agenda-service dispatches it
    Then the discovery-service's events for the work name the "AgendaItemDispatched" as causation
    And the discovery-service emits "AgendaItemCompleted" with the cost incurred
```

### DLA-GOL-013: The agenda never infers failure from elapsed time

**Statement.** When no completion arrives within an item's expected duration plus margin, the agenda-service SHALL query the owner's status through its instrumentation channel, extend the wait if the answer shows progress, and report the owner as unhealthy to the audit-service if no answer comes. It SHALL NOT cancel, re-dispatch or mark failed an item on elapsed time alone.

**Rationale.** A long replay or recomputation can legitimately take a long time; a wall-clock timeout proves only that the work did not finish in an arbitrary window (ADD chapter 8, section 8.1.2).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.1.2, 12.4, 11.7.1. **Interfaces:** `AgendaItemCancelled`. **Scenarios:** —.

```gherkin
  @DLA-GOL-013 @P3 @negative
  Scenario: A slow but progressing sweep is not cancelled
    Given a "reflection-sweep" item with expected duration "10" minutes has been running for "25" minutes
    And the reflection-service's status reports increasing claims-reviewed counts
    When the agenda-service checks the overdue item
    Then the item remains "dispatched"
    And the log contains no "AgendaItemCancelled" for it
```

### DLA-GOL-014: Item priority combines type, importance, urgency and freshness

**Statement.** The agenda-service SHOULD compute item priority as `base(item_type) × importance × urgency × freshness_penalty`, with importance from goal effective priority, gap salience or element centrality, urgency rising towards the deadline, and a freshness penalty below 1 for item types recently done in quantity.

**Rationale.** The formula keeps interaction-driven work ahead of housekeeping and keeps background work varied (ADD chapter 8, section 8.1.3).

**Priority:** Should. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.1.3. **Interfaces:** `AgendaItemScheduled`. **Scenarios:** —.

### DLA-GOL-015: Budgets protect interaction and are never silently enforced

**Statement.** The agenda-service SHALL enforce budgets for local model time for background work (default 30% of model time while any conversation is active, 90% when idle, over a rolling hour), escalation spend (owner-set monthly cap), outreach per learner, expert attention requests per person, and CPU for sweeps. An item that would exceed a budget SHALL be deferred with `BudgetExceeded` recording the budget and the item; work SHALL NOT be silently dropped.

**Rationale.** Continuous operation must not starve interaction or exhaust people's attention (AP10 versus AP11, ADD chapter 3).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC4.
**Sources:** ADD 8.1.4, 3 (principle interactions); AP10; AP11. **Interfaces:** `BudgetExceeded`, `AgendaItemScheduled`. **Scenarios:** SCN-01.

```gherkin
  @DLA-GOL-015 @P3
  Scenario: Background model time stays within 30 percent during a conversation
    Given "Ben" is in an active conversation for "60" minutes
    And "40" background extraction items are due
    When the hour ends
    Then local model time used by background items in that hour is at most "3/10" of total model time
    And every deferred item has a "BudgetExceeded" or a later dispatch in the log
```

### DLA-GOL-016: The agenda can always say what the DLA is doing

**Statement.** The agenda-service SHALL answer a status query at any time with the items running, queued and overdue, each with its origin (goal, gap, schedule or review rule), and this answer SHALL be available to the owner and to the reviewer.

**Rationale.** Being able to ask "what is the DLA doing now, what is next, and why?" is the observable form of continuous operation (ADD chapter 8, section 8.5).

**Priority:** Must. **Phase:** P3. **Verification:** Demonstration and test. **Gate:** P3-AC2.
**Sources:** ADD 8.1.2, 8.5, 11.7.1. **Interfaces:** — (signals status). **Scenarios:** SCN-05.

```gherkin
  @DLA-GOL-016 @P3
  Scenario: The owner asks what the DLA is doing
    Given an investigation step for the spaced-practice Gap is dispatched
    When the owner "Sam" queries the agenda status
    Then the answer lists that step as running with origin "gap: low-confidence spaced practice"
    And lists queued and overdue items each with an origin
```

### DLA-GOL-017: The DLA works continuously without input

**Statement.** With no input for 48 hours of simulated time, the DLA SHALL run its scheduled reviews, decay, sweeps, retention, snapshots and verification replay, and the agenda status SHALL report each of them.

**Rationale.** A system that thinks only when spoken to is a chatbot (AP10, ANTI-01); this is the P3 exit criterion "continuous operation".

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC2.
**Sources:** ADD 13.5, 8.1.1, 8.5; AP10; ANTI-01. **Interfaces:** `AgendaItemDispatched`, `ReviewCompleted`, `TrustReviewed`, `SnapshotTaken`. **Scenarios:** SCN-05.

```gherkin
  @DLA-GOL-017 @P3
  Scenario: Forty-eight quiet hours still produce maintenance
    Given the DLA "dla.pat-01" has replayed the fixture log "reference-term"
    When "48" hours of simulated time pass with no observation events
    Then the log contains at least "2" completed "reflection-sweep" items, "2" "SnapshotTaken" events and "TrustReviewed" events with decay applied
    And the agenda status reports each of those items as completed
```

### DLA-GOL-018: Proactive contact respects preferences and attention budgets

**Statement.** The DLA SHALL initiate contact with a learner (a notification, a suggestion, an exercise) only within that learner's outreach budget (default at most two proactive messages a week, none in declared quiet periods), and SHALL send requests for an expert's attention only within that person's own budget (default one a week). Learners and experts SHALL be able to change their budgets and quiet periods.

**Rationale.** The DLA may initiate contact when its models make that worthwhile, but people's attention is a cost and they decide how much of it to give (ADD chapter 8, section 8.1.4).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.1.4, 3 (AP10, AP11), 9.6; Ontology 5.4.2. **Interfaces:** `BudgetExceeded`, `ResponseDelivered`. **Scenarios:** SCN-01, SCN-03.

```gherkin
  @DLA-GOL-018 @P5 @negative
  Scenario: A third proactive message in a week is deferred
    Given "Dara" has the default outreach budget and has received "2" proactive messages this week
    When the discovery-service requests a probe exercise for "Dara"
    Then the log contains a "BudgetExceeded" naming the outreach budget for "Dara"
    And no message is delivered to "Dara" until the next week

  @DLA-GOL-018 @P5 @negative
  Scenario: No outreach during a declared quiet period
    Given "Eli" declared a quiet period from "2027-05-10" to "2027-05-24" for exams
    When a gap for "Eli" becomes salient on "2027-05-12"
    Then no proactive message is delivered to "Eli" before "2027-05-24"
```

### DLA-GOL-019: Services request work through the agenda

**Statement.** A service that needs work done by another service, or a request to a person, SHOULD ask for it with `AgendaItemRequested` rather than scheduling it itself, so that the agenda applies priority and budgets uniformly.

**Rationale.** For example, the identity-service asks for learner-facing self-predictions this way, and the reflection-service makes them (ADD chapter 5, section 5.6.2).

**Priority:** Should. **Phase:** P3. **Verification:** Inspection. **Gate:** —.
**Sources:** ADD 5.6.2, 5.8. **Interfaces:** `AgendaItemRequested`. **Scenarios:** —.

## 3.2 Area DIS: Questions, gaps, methods and investigations

### 3.2.1 Scope and approach

Discovery is the DLA's activity of turning uncertainty into investigation (AP4, AP5; ADR-006, ADR-007). A Gap is a recognised absence or weakness in knowledge, of one of ten kinds (Ontology chapter 5, section 5.3.1), with a salience that decides whether it is worth attending to. A Question is articulated uncertainty, asked by a person or by the DLA. A Method is a means of acquiring knowledge, modelled both as an entity that accumulates trust and as a planner action with preconditions, effects and costs. An Investigation is a planned sequence of Method applications, produced by PatLang's goal-oriented action planner, executed step by step through the agenda, and evaluated afterwards so that method trust improves.

The requirements cover the representation of gaps and questions (DIS-001 to DIS-007), the method catalogue and planning (DIS-008 to DIS-010), execution, including the rule that methods involving people never run without them (DIS-011 to DIS-013, DIS-017, DIS-019), and the feedback and end-to-end behaviours that make up the phase P3 exit gate (DIS-014 to DIS-016).

The end-to-end fixture is the spaced-practice Gap from Ontology chapter 5, section 5.5.4 and Volume 8, SCN-07: a Claim at confidence `(0.233, 0.018, 0.748)`, made salient by the DLA's own goal of supporting learner revision, is investigated by literature review and desk study and reaches about `(0.79, 0.01, 0.21)`, which resolves the Gap and moves the DLA's Belief to accept.

**Feature header for area DIS.**

```gherkin
Feature: DLA-DIS Questions, gaps, methods and investigations

  Background:
    Given a DLA instance "dla.pat-01" started from the fixture log "spaced-practice"
    And the method catalogue of the Ontology is registered
    And the simulated clock is controlled by the test harness
```

### DLA-DIS-001: Gaps are first-class elements

**Statement.** The discovery-service SHALL represent every recognised unknown as a Gap with a kind (`missing-claim`, `low-confidence`, `contested`, `contradiction`, `unexplained-observation`, `learner-prerequisite`, `misconception`, `coverage`, `self-knowledge` or `stale`), a scope, an owner model, a salience, the rule or event that detected it, its source elements, a status (`open`, `investigating`, `resolved`, `accepted`) and, when resolved, its resolution.

**Rationale.** What is not represented cannot drive curiosity, planning or an accurate account of its limits (AP4; Ontology chapter 5, section 5.3).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC1.
**Sources:** Ontology 5.3, 5.3.1; ADD 5.6.1, 8.3.1; AP4; ADR-006. **Interfaces:** `GapIdentified`, `GapResolved`, `GapAccepted`. **Scenarios:** SCN-07.

```gherkin
  @DLA-DIS-001 @P3
  Scenario: The spaced-practice Claim gives a low-confidence Gap
    Given the DLA's adopted goal "support learner revision" references the spaced-practice Claim
    When the discovery-service evaluates the Claim with confidence "(0.233, 0.018, 0.748)"
    Then the log contains a "GapIdentified" of kind "low-confidence" whose source elements include the Claim
    And the Gap has a salience and status "open"
```

### DLA-DIS-002: Gaps are detected incrementally from events

**Statement.** The discovery-service SHALL apply the incremental detection rules of ADD chapter 8, section 8.3.1 on the events named there: a contradiction Gap for every `ContradictionDetected`; a misconception Gap for a person's Stance conflicting with a Claim the DLA accepts; a low-confidence Gap when a Claim referenced by an adopted goal or foundational has uncertainty above threshold; a contested Gap when `b ≥ 0.3` and `d ≥ 0.3`; a missing-claim Gap when an adopted goal's condition has no matching Claim; a learner-prerequisite Gap when a learner's adopted goal has prerequisites with weak competence evidence; a Gap for a Question no answer meets; an unexplained-observation Gap for a report Claim that is not derivable or consistent; and a self-knowledge Gap when self-trust in an active domain is highly uncertain. Each Gap SHALL record its rule and source elements.

**Rationale.** Detection on events keeps the DLA's account of its ignorance current within seconds of new information (ADR-006).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC1.
**Sources:** ADD 8.3.1, 6.11.1; Ontology 5.3.1. **Interfaces:** `ContradictionDetected`, `StanceRecorded`, `ConfidenceUpdated`, `GoalAdopted`, `QuestionRaised`, `GapIdentified`. **Scenarios:** SCN-01, SCN-07.

```gherkin
  @DLA-DIS-002 @P3
  Scenario: Ben's accepted Stance on copy-on-assignment raises a misconception Gap
    Given the DLA accepts "holds_reference(concept/java-object-variable)" with confidence "(0.92, 0.01, 0.07)"
    When the identity-service records a Stance with holder "Ben" accepting "copies_on_assignment(concept/java-object-variable)"
    Then the log contains a "GapIdentified" of kind "misconception" with owner model "learner model of Ben"

  @DLA-DIS-002 @P3
  Scenario: Substantial evidence both ways raises a contested Gap
    When a Claim about whether a library is maintained reaches confidence "(0.40, 0.35, 0.25)"
    Then the log contains a "GapIdentified" of kind "contested" for that Claim
```

### DLA-DIS-003: Sweeps find gaps that no single event reveals

**Statement.** During the nightly reflection sweep the discovery-service SHOULD detect coverage gaps (Concepts in active domains with few Claims or few sources), stale operational Claims used in active work and not reviewed within their period, and SHOULD re-score the salience of every open Gap.

**Rationale.** Sparseness and staleness are properties of the whole model, not of any one event (ADD chapter 8, section 8.3.1).

**Priority:** Should. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.3.1, 8.4.2; Ontology 5.3.1, 6.5. **Interfaces:** `GapIdentified`. **Scenarios:** SCN-07.

### DLA-DIS-004: Salience decides what is attended to

**Statement.** The discovery-service SHALL compute each Gap's salience as `importance × uncertainty_reducible × urgency` (Ontology chapter 5, section 5.3.2), with the explanation recorded. A goal's horizon SHALL enter only through `importance` (the goal's effective priority), and `urgency` SHALL reflect only the time-sensitivity of the knowledge itself: 1 for operational and foundational Claims, and for an ephemeral Claim the fraction of validity remaining when the planned investigation would end. The discovery-service SHALL recompute it when any input changes, and SHALL have the agenda schedule a `gap-consideration` item for each open Gap whose salience exceeds the consideration threshold.

**Rationale.** Not every unknown matters; salience ties discovery to goals, to what can actually be found out, and to time (Ontology chapter 5, section 5.3.2).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC1.
**Sources:** Ontology 5.3.2; ADD 8.3.2, 8.1.3. **Interfaces:** `GapIdentified`, `AgendaItemScheduled`; EVT-TYP-15. **Scenarios:** SCN-07.

```gherkin
  @DLA-DIS-004 @P3
  Scenario: A Gap nobody can investigate scores low however important
    Given a Gap about a learner who has declined probing, linked to a goal with effective priority "9/10"
    And no available Method can reduce its uncertainty
    When its salience is computed
    Then the salience is "0"
    And no "gap-consideration" item is scheduled for it

  @DLA-DIS-004 @P3
  Scenario: A goal's horizon counts once
    Given a Gap on an operational Claim referenced by a goal with stated priority "3/5" and a horizon "18" days away
    And reducibility "1/2"
    When its salience is computed
    Then importance is the goal's effective priority "9/10", urgency is "1", and the salience is "9/20"

  @DLA-DIS-004 @P3
  Scenario: An ephemeral Claim that would expire before the investigation ends is not worth pursuing
    Given a Gap on an ephemeral Claim with "10" hours of validity left
    And the best plan takes "24" hours
    When its salience is computed
    Then urgency is "0" and the salience is "0"
```

### DLA-DIS-005: Accepted gaps stay visible as known unknowns

**Statement.** The discovery-service SHALL record a decision not to pursue a Gap by `GapAccepted` with the reason (cost exceeds value, no applicable Method, no consent), keep accepted Gaps visible in the knowledge model and, for the DLA's own capabilities, in the self model, and SHALL reopen an accepted Gap when its salience rises above the consideration threshold.

**Rationale.** Some gaps should not be closed; the DLA's account of what it does not know must still include them, and the self model uses them to tell people what it cannot help with (Ontology chapter 5, section 5.3.3).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 5.3.3, 6.2.1; ADD 8.3.2. **Interfaces:** `GapAccepted`. **Scenarios:** SCN-05, SCN-07.

```gherkin
  @DLA-DIS-005 @P3
  Scenario: Judging essay quality is an accepted self-knowledge gap
    Given self-trust in "judging-essay-quality" is "(0.05, 0.05, 0.90)"
    And no affordable Method can improve it this term
    When the gap consideration runs
    Then the log contains a "GapAccepted" with reason "cost exceeds value"
    And the self model lists the Gap among the DLA's limitations
```

### DLA-DIS-006: Questions are recorded, answered by confidence and can reopen

**Statement.** The discovery-service SHALL record each Question with its text, asker, subjects, form, target proposition (for `whether` questions), motivating goals, linked Gap, answer Claims and status; SHALL mark it answered when an answer Claim reaches the confidence the asker's context requires; and SHALL reopen it if that Claim's confidence later falls below the requirement. Questions SHALL be withdrawable by their askers.

**Rationale.** A learner's quick check needs less confidence than a researcher's literature question; an answer is never final (Ontology chapter 5, section 5.2).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 5.2, 7.7; ADD 5.6.1. **Interfaces:** `QuestionProposed`, `QuestionRaised`, `QuestionAnswered`, `QuestionWithdrawn`. **Scenarios:** SCN-02, SCN-07.

```gherkin
  @DLA-DIS-006 @P3
  Scenario: Rowan's question reopens when its answer weakens
    Given "Rowan" asked "Does trust propagation need a path-length discount?" requiring b at least "0.7" and u at most "0.2"
    And the question was answered by a Claim with confidence "(0.75, 0.05, 0.20)"
    When that Claim's confidence falls to "(0.55, 0.20, 0.25)"
    Then the Question's status returns to "open"
```

### DLA-DIS-007: A learner's questions are evidence about their understanding

**Statement.** Questions asked by a consenting learner SHOULD be passed to the identity-service as evidence for inferred Stances, so that a question such as "why does changing `b` change `a` when I only assigned `b = a`?" contributes to an inferred Stance on copy-on-assignment, under the rules of DLA-IDN-006.

**Rationale.** What someone asks reveals what they are trying to understand and often what they misunderstand (Ontology chapter 5, section 5.2).

**Priority:** Should. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 5.2, 3.3.3; ADD 6.11.1, 9.2.1. **Interfaces:** `QuestionProposed`, `StanceProposed`. **Scenarios:** SCN-01.

### DLA-DIS-008: Methods are catalogued as trusted planner actions

**Statement.** The discovery-service SHALL maintain a catalogue of Methods, each with a name, family, preconditions and effects in planner form, the evidence kind it produces, an expected weight, a multi-dimensional cost (elapsed, compute, money, attention, intrusion), whether it requires a person, its ethics constraints and its action binding. The initial catalogue SHALL contain the thirteen Methods of Ontology chapter 5, section 5.4.1. New Methods SHALL be added by `MethodRegistered` with assigned or uninformative trust, and Methods suggested by a language model SHALL be registered only after human review.

**Rationale.** Explicit methods are what make "how should this be investigated?" a reasoning task (AP5; ADR-007).

**Priority:** Must. **Phase:** P3. **Verification:** Test and inspection. **Gate:** P3-AC1.
**Sources:** Ontology 5.4, 5.4.1, 5.4.2; ADD 5.6.1, 10.3; AP5; ADR-007. **Interfaces:** `MethodRegistered`, `MethodRevised`; EVT-TYP-14. **Scenarios:** SCN-07, SCN-02.

```gherkin
  @DLA-DIS-008 @P3
  Scenario: The initial catalogue is registered with costs as vectors
    Given a fresh DLA instance after bootstrapping
    When the method catalogue is read
    Then it contains "desk-study", "literature-review", "observation", "measurement", "experiment", "simulation", "logical-inference", "peer-discussion", "ask-expert", "apprenticeship", "reflection", "benchmarking" and "probe-learner"
    And each Method's cost is a vector with elapsed, compute, money, attention and intrusion components
```

### DLA-DIS-009: Investigations are planned by the planner over trusted methods

**Statement.** For each dispatched gap consideration, the discovery-service SHALL formulate the planning goal from the Gap's kind, collect candidate Methods whose effects can contribute, build the planning state from the claims, trust and policy stores, and plan with PatLang's planner using each Method's weighted cost divided by the projected probability of its trust in the Gap's domain. The resulting plan SHALL be recorded by `InvestigationPlanned` with its steps, bindings, budget and the planning state used.

**Rationale.** A less trusted Method looks more expensive in proportion to how likely its effort is to be wasted (Ontology chapter 5, section 5.5.2).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC1, P3-AC3.
**Sources:** Ontology 5.5.2, 5.4.2; ADD 8.3.2; ADR-007, ADR-011. **Interfaces:** `InvestigationPlanned`. **Scenarios:** SCN-07, SCN-02.

```gherkin
  @DLA-DIS-009 @P3
  Scenario: The spaced-practice Gap is planned as literature review then desk study
    Given the spaced-practice Gap is dispatched for consideration
    And only the blog "R2" and review "R1" are available locally
    When the discovery-service plans an investigation
    Then the log contains an "InvestigationPlanned" with steps "literature-review(topic=spacing-effect)" then "desk-study(resources=retrieved)"
    And the plan records each step's cost adjusted by method trust in "learning-science"
```

### DLA-DIS-010: Gaps not worth investigating are accepted, not ignored

**Statement.** When no plan exists, or the best plan's cost exceeds the Gap's value (salience multiplied by the expected uncertainty reduction), the discovery-service SHALL accept the Gap with `GapAccepted` and the reason, and SHALL reconsider it if its salience rises.

**Rationale.** Explicit acceptance keeps the decision visible and revisable (ADD chapter 8, section 8.3.2).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.3.2; Ontology 5.3.3. **Interfaces:** `GapAccepted`. **Scenarios:** SCN-07.

```gherkin
  @DLA-DIS-010 @P3
  Scenario: A costly plan for a low-value Gap leads to acceptance
    Given a coverage Gap on "concept/cobol-copybooks" with salience "1/50"
    And the cheapest plan's weighted cost exceeds the Gap's value
    When the gap consideration completes
    Then the log contains a "GapAccepted" for it with reason "cost exceeds value" and no "InvestigationPlanned"
```

### DLA-DIS-011: Methods involving people never run without them

**Statement.** Steps using Methods that require people (`observation`, `ask-expert`, `probe-learner`, `peer-discussion`, `apprenticeship` and any other Method with `requires_human`) SHALL NOT execute automatically. Each SHALL produce a request through the interaction-service that the person can decline, respecting consent, declared timing and attention budgets; a decline or a timeout at the step's deadline SHALL fail the step.

**Rationale.** People are participants in the DLA's cognition, not instruments; they can say no (AP11; Ontology chapter 5, section 5.5.3).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 5.5.3, 5.4.1; ADD 8.3.3, 5.4.2; AP11. **Interfaces:** `InvestigationStepCompleted`, `InteractionOutcomeObserved`. **Scenarios:** SCN-01, SCN-02.

```gherkin
  @DLA-DIS-011 @P3 @negative
  Scenario: Eli declines a probe and the step fails
    Given an investigation step "probe-learner(eli, concept/polymorphism)" is dispatched
    When the interaction-service offers the exercise to "Eli" and "Eli" declines
    Then the log contains an "InvestigationStepCompleted" with outcome "failed" and reason "declined"
    And no Evidence about "Eli" is attached from that step
```

### DLA-DIS-012: Failed steps lead to re-planning, then to recorded failure

**Statement.** After a failed step the discovery-service SHOULD re-plan from the current state excluding the failed Method instance; if re-planning finds nothing within budget, the investigation SHALL fail (`InvestigationCompleted` with status `failed`, or the failure event Volume 5 defines) with its partial findings recorded.

**Rationale.** One unavailable Resource or one declining expert should not end an enquiry, but enquiries must also end (ADD chapter 8, section 8.3.3).

**Priority:** Should. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.3.3; Ontology 5.5.1. **Interfaces:** `InvestigationPlanned`, `InvestigationCompleted`, `InvestigationAbandoned`. **Scenarios:** SCN-07.

### DLA-DIS-013: Each step records its evidence and cost and checks resolution

**Statement.** After each step the discovery-service SHALL emit `InvestigationStepCompleted` with the step's Activity, the evidence proposed, the cost incurred and the outcome, and after the evidence is attached and confidence recomputed SHALL check the Gap's resolution condition, completing the investigation and emitting `GapResolved` when it holds.

**Rationale.** Step records make every investigation auditable and costed (Ontology chapter 5, section 5.5).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC1.
**Sources:** Ontology 5.5, 5.5.1; ADD 8.3.3, 7.3.5. **Interfaces:** `InvestigationStepCompleted`, `EvidenceProposed`, `GapResolved`, `InvestigationCompleted`. **Scenarios:** SCN-07.

```gherkin
  @DLA-DIS-013 @P3
  Scenario: A step records evidence and cost
    Given the "literature-review" step of the spaced-practice investigation is dispatched
    When it retrieves "5" primary studies
    Then the log contains an "InvestigationStepCompleted" listing "5" "EvidenceProposed" events and the step's cost vector
```

### DLA-DIS-014: Investigation outcomes feed method trust

**Statement.** On completion, the discovery-service SHALL compare each Method's evidence with the Gap's resolution and emit `TrustObserved` for the Method in the Gap's domain, positive if its evidence pointed towards the resolution and negative if away. An investigation that ends with no decisive evidence SHALL yield no method trust evidence and SHALL lower the Gap's estimated reducibility.

**Rationale.** This feedback loop is the operational meaning of "the selection of method is itself a reasoning task" (Ontology chapter 5, section 5.4.3).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC3.
**Sources:** Ontology 5.4.3, 4.5.2; ADD 8.3.4; AP5; ADR-007. **Interfaces:** `InvestigationCompleted`, `TrustObserved`. **Scenarios:** SCN-07.

```gherkin
  @DLA-DIS-014 @P3
  Scenario: An inconclusive investigation teaches nothing about methods but lowers reducibility
    Given an investigation of a contested Gap ended with outcome "no decisive evidence"
    When the discovery-service evaluates the outcome
    Then no "TrustObserved" for any Method is caused by the investigation
    And the Gap's uncertainty_reducible is lower than before the investigation
```

### DLA-DIS-015: Method selection learns from refutation

**Statement.** After a series of investigations in which one Method's evidence in a domain is repeatedly refuted, that Method's planning cost in the domain SHALL rise through its lowered trust, and the planner SHALL prefer an alternative Method whose effects can reach the same planning goal.

**Rationale.** This is the P3 exit criterion "method learning" (ADD chapter 13, section 13.5).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC3.
**Sources:** ADD 13.5, 8.3.4; Ontology 5.4.3, 5.5.2. **Interfaces:** `TrustObserved`, `InvestigationPlanned`. **Scenarios:** SCN-07, SCN-03.

```gherkin
  @DLA-DIS-015 @P3
  Scenario: Peer discussion loses out to desk study for language-semantics questions
    Given "peer-discussion" and "desk-study" both reach the planning goal for gaps in "java-semantics"
    And "peer-discussion" was initially the cheaper plan
    When "4" investigations in "java-semantics" find that peer-discussion evidence pointed the wrong way
    Then the trust in "peer-discussion" in "java-semantics" has lower projected probability than before
    And the next "InvestigationPlanned" for a "java-semantics" Gap uses "desk-study"
```

### DLA-DIS-016: The DLA pursues an enquiry to resolution without prompting

**Statement.** Given a low-confidence Claim referenced by an adopted goal, the DLA SHALL detect the Gap, plan an investigation using available Methods, execute it, attach evidence and resolve the Gap with no external prompt, every step being caused by events in the log and dispatched by the agenda.

**Rationale.** This is the P3 exit criterion "system can pursue enquiries", the core of AP5 and AP10.

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC1.
**Sources:** ADD 13.5, 8.3; Ontology 5.5.4; AP4; AP5; AP10; ADR-006; ADR-007. **Interfaces:** `GapIdentified`, `InvestigationPlanned`, `InvestigationStarted`, `InvestigationStepCompleted`, `EvidenceAttached`, `ConfidenceUpdated`, `GapResolved`, `BeliefRevised`. **Scenarios:** SCN-07.

```gherkin
  @DLA-DIS-016 @P3
  Scenario: The spaced-practice Gap is resolved from local Resources with no prompt
    Given the primary studies of the spacing effect are available as local Resources
    And no observation event is injected after the start of the scenario
    When "24" hours of simulated time pass
    Then the log contains "GapIdentified", "InvestigationPlanned", "InvestigationStepCompleted" and "GapResolved" for the spaced-practice Gap
    And the Claim's confidence has b at least "0.7" and u at most "0.25", approximately "(0.79, 0.01, 0.21)"
    And the DLA's Belief on the Claim is "accept"
    And every event of the investigation has a causation chain ending in the "GapIdentified" or an agenda dispatch
```

### DLA-DIS-017: Approvals are obtained and recorded before they are needed

**Statement.** The discovery-service SHALL obtain, before the relevant step runs, the agreement of any person a step needs, policy and (for owner-marked classes) reviewer approval for any escalation step, and the owner's approval for any investigation whose budget exceeds the owner-set threshold, and SHALL record the approving events in the investigation's `approvals`.

**Rationale.** Investigations spend people's attention and money; approvals make that spending accountable (Ontology chapter 5, section 5.5; ADD chapter 8, section 8.3.2).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 5.5; ADD 8.3.2, 10.8. **Interfaces:** `InvestigationStarted`, `ReviewerDecisionRecorded`, `EscalationApproved`. **Scenarios:** SCN-02.

```gherkin
  @DLA-DIS-017 @P3 @negative
  Scenario: An over-budget investigation waits for the owner
    Given Sam set an approval threshold of "5" pounds of escalation spend per investigation
    When the discovery-service plans a large-synthesis step estimated at "12" pounds for Rowan's enquiry
    Then the investigation does not start until an approval from "Sam" is recorded
```

### DLA-DIS-018: Resolved gaps and answered questions reopen when their basis weakens

**Statement.** The discovery-service SHOULD reopen a resolved Gap when the Claims that resolved it weaken below the resolution condition, and an answered Question when its answer falls below the asker's requirement.

**Rationale.** Knowledge is never finished; a resolution resting on Claims that later weaken no longer resolves anything (Ontology chapter 7, section 7.7).

**Priority:** Should. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 7.7, 5.2. **Interfaces:** `GapIdentified`, `QuestionRaised`. **Scenarios:** SCN-07.

### DLA-DIS-019: Investigations are tracked through their lifecycle

**Statement.** Every Investigation SHALL move through `planned`, `running`, `paused`, `completed`, `failed` and `abandoned` only by events, and SHALL be abandoned when its targets lose salience, its budget is exhausted or a reviewer stops it, with the reason recorded.

**Rationale.** A closed lifecycle makes the DLA's discovery work inspectable and stoppable (Ontology chapter 5, section 5.5.1).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 5.5.1, 7.7; ADD 8.3.3. **Interfaces:** `InvestigationStarted`, `InvestigationCompleted`, `InvestigationAbandoned`. **Scenarios:** SCN-07, SCN-02.

```gherkin
  @DLA-DIS-019 @P3
  Scenario: A reviewer stops an investigation
    Given an investigation is "running"
    When the reviewer records a decision to stop it
    Then the log contains an "InvestigationAbandoned" with reason "reviewer" caused by the "ReviewerDecisionRecorded"
```

### DLA-DIS-020: Community-level gaps can be investigated with the community

**Statement.** The DLA MAY address a community-level Gap (a misconception shared by several learners, a definitional disagreement in a Community of Practice) with the `peer-discussion` Method, whose step prompts the community through the interaction-service within the community's norms, and whose evidence is the discussion's outcome (stance changes, new Claims).

**Rationale.** Some gaps are better investigated with others (ADD chapter 8, section 8.3.5).

**Priority:** Could. **Phase:** P6. **Verification:** Demonstration. **Gate:** —.
**Sources:** ADD 8.3.5, 9.6; Ontology 5.4.1. **Interfaces:** `InvestigationStepCompleted`, `StanceRevised`. **Scenarios:** SCN-03.

## 3.3 Area REF: Reflection and model review

### 3.3.1 Scope and approach

Reflection is model maintenance applied to the DLA's own models (ADR-001; Rationale chapter 2). It works at three timescales (ADD chapter 8, section 8.4): incrementally on every relevant event (contradictions, Belief re-evaluation, self-prediction checks, coordination statistics); in a nightly sweep dispatched by the agenda; and in periodic reviews (weekly knowledge health, monthly learner identity reviews, quarterly self reviews, termly or annual foundational and policy reviews). Each owning service reviews its own elements; the reflection-service owns Contradictions, the DLA's Beliefs and self-predictions, and proposes consolidation and demotion.

Self-predictions are the mechanism that holds the self model to its record: before teaching acts, investigations, extractions and plans, the DLA predicts an observable outcome, schedules a check, and records the result as data. A failed prediction is a normal result to learn from, not a fault: PatLang contracts halt the program when they fail (exit status 3), so checks are written as data comparisons, and contracts guard only the invariants of the checking code.

REF-001 to REF-005 cover the timescales and reviews; REF-006 to REF-010 and REF-018 self-predictions, including how checks are grounded; REF-011 to REF-017 the specific reviews the reflection-service runs.

**Feature header for area REF.**

```gherkin
Feature: DLA-REF Reflection and model review

  Background:
    Given a DLA instance "dla.pat-01" started from the fixture log "reference-term"
    And the policy parameters are the defaults of the Ontology
    And the simulated clock is controlled by the test harness
```

### DLA-REF-001: Incremental reflection keeps Beliefs current

**Statement.** The reflection-service SHALL perform contradiction detection, Belief re-evaluation and self-prediction checks for which the observable has arrived while applying the event that makes them due, so that each resulting event is caused by that event. At reference load it SHOULD emit the resulting events within 5 seconds of the causing event's `recorded_at`.

**Rationale.** The DLA's Beliefs should reflect new evidence within seconds (ADD chapter 8, section 8.4.1). The 5-second figure is a target set by this specification for the reference scale.

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.4.1, 7.5; Ontology 3.3.2. **Interfaces:** `ConfidenceUpdated`, `BeliefRevised`, `ContradictionDetected`. **Scenarios:** SCN-01.

```gherkin
  @DLA-REF-001 @P2
  Scenario: A Belief revision is caused directly by the confidence change
    Given the reference load of "30000" events a week is being replayed in live mode
    When a "ConfidenceUpdated" crosses the acceptance thresholds for a Claim
    Then the "BeliefRevised" for that Claim has the "ConfidenceUpdated" as causation
    And its recorded_at is within "5000" milliseconds of the causing event's recorded_at
```

### DLA-REF-002: The nightly sweep runs as one recorded episode

**Statement.** The agenda SHALL dispatch a reflection sweep nightly during the quiet window, in which the reflection-service SHALL run a full contradiction pass over Claims changed since the last sweep, stability review of Claims due, overdue self-prediction checks, trust anomaly review, goal consistency review and concentration monitoring, and SHALL record a reflection-sweep Activity whose correlation identifier is carried by every event the sweep produces, with a summary of findings readable by the owner and reviewer.

**Rationale.** A single episode lets anyone ask "what did last night's sweep find?" and get one answer (ADD chapter 6, section 6.11.4).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** P3-AC2.
**Sources:** ADD 8.4.2, 6.11.4, 8.1.1. **Interfaces:** `ActivityStarted`, `ActivityEnded`, `ContradictionDetected`, `SelfPredictionChecked`, `ReviewCompleted`. **Scenarios:** SCN-05, SCN-07.

```gherkin
  @DLA-REF-002 @P3
  Scenario: Last night's sweep can be read as one episode
    Given the nightly sweep ran and found "2" new contradictions and checked "14" self-predictions
    When the reviewer queries the log by the sweep's correlation identifier
    Then the result contains both "ContradictionDetected" events and all "14" "SelfPredictionChecked" events
    And the sweep Activity's outcome summarises those findings
```

### DLA-REF-003: Stable Claims are recognised and reviewed less often

**Statement.** A review SHOULD mark a Claim stable when its projected probability has stayed within 0.05 across the policy number of reviews with no new contrary evidence, and stable Claims SHOULD be reviewed less often; new material evidence or a contradiction SHALL return a stable Claim to active or contested.

**Rationale.** Stability is the main control on review cost (Ontology chapter 7, section 7.2; ADD chapter 3, principle interactions).

**Priority:** Should. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 7.2; ADD 8.4.2. **Interfaces:** `ReviewCompleted`, `ClaimClassified`. **Scenarios:** —.

### DLA-REF-004: The owner receives a weekly knowledge-health report

**Statement.** The DLA SHOULD report weekly to the owner, per active domain, the coverage, mean uncertainty, open gaps and contested Claims of the knowledge model.

**Rationale.** The owner should be able to see where the DLA's knowledge is thin (ADD chapter 8, section 8.4.3; Ontology chapter 6, section 6.5).

**Priority:** Should. **Phase:** P3. **Verification:** Demonstration. **Gate:** —.
**Sources:** ADD 8.4.3; Ontology 6.5. **Interfaces:** `ReviewCompleted`. **Scenarios:** —.

### DLA-REF-005: Policy parameters are reviewed with evidence

**Statement.** The DLA SHOULD schedule a termly review in which the owner and reviewer examine trust asymmetry, decay factors and thresholds against statistics from the log (self-prediction calibration, contest rates, reviewer overrides). Any change SHALL be recorded as a revised policy Claim, applied from that event onward, with values computed earlier keeping their original policy version in their explanation records.

**Rationale.** Parameters are reasoned starting points, not measured values (ADD chapter 14, R3, OQ-02, OQ-03).

**Priority:** Should. **Phase:** P5. **Verification:** Inspection. **Gate:** —.
**Sources:** ADD 8.4.3, 12.8, 14.1 (R3); Ontology 1.5.1. **Interfaces:** `ClaimRevised`, `ReviewCompleted`. **Scenarios:** SCN-05.

### DLA-REF-006: Self-predictions are made at defined points and scheduled for checking

**Statement.** The reflection-service SHALL make self-predictions before teaching acts, before investigations, during extraction and in planning, each recorded by `SelfPredictionMade` as a Claim of modality `prediction` with claimant the DLA, a check condition and a check time, together with an agenda item for the check. The identity-service SHALL obtain predictions about learner-facing acts by `AgendaItemRequested`, not by making them itself.

**Rationale.** Predictions make the self model falsifiable (ADD chapter 8, section 8.4.4; Ontology chapter 6, section 6.2.2).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC1.
**Sources:** ADD 8.4.4, 5.6.2; Ontology 6.2.2, 3.2.2. **Interfaces:** `SelfPredictionMade`, `AgendaItemScheduled`, `AgendaItemRequested`. **Scenarios:** SCN-05, SCN-01.

```gherkin
  @DLA-REF-006 @P5
  Scenario: A prediction is made before the aliasing walkthrough
    Given the interaction-service plans an aliasing walkthrough for "Ama"
    When the reflection-service records the prediction "Ama, after the aliasing walkthrough, will correctly predict the output of exercise 3."
    Then the log contains a "SelfPredictionMade" for a Claim with modality "prediction" and claimant "dla.pat-01/dla/0000000001"
    And an agenda item "self-prediction-check" due at the end of the tutorial Activity
```

### DLA-REF-007: A failed prediction is data, not a halt

**Statement.** The reflection-service SHALL record each check result as data by `SelfPredictionChecked` carrying `ContractChecked` details, SHALL produce `self-prediction-check` Evidence for the corresponding capability Claim and a `TrustObserved` for self-trust in the prediction's domain, and SHALL NOT express the prediction as a PatLang `require` or `ensure` whose failure would halt the service.

**Rationale.** A wrong self-prediction is an expected outcome to learn from; a halting contract would turn learning into an outage (ADD chapter 8, section 8.4.4).

**Priority:** Must. **Phase:** P5. **Verification:** Test and inspection. **Gate:** P5-AC1.
**Sources:** ADD 8.4.4, 14.2; Ontology 6.2.2, 4.8. **Interfaces:** `SelfPredictionChecked`, `ContractChecked`, `EvidenceProposed`, `TrustObserved`. **Scenarios:** SCN-05.

```gherkin
  @DLA-REF-007 @P5 @negative
  Scenario: Ama answers exercise 3 wrongly and the reflection-service keeps running
    Given the prediction that "Ama" will answer exercise 3 correctly after the walkthrough
    When "Ama" answers exercise 3 incorrectly
    Then the log contains a "SelfPredictionChecked" with result "failed"
    And a negative "TrustObserved" for the DLA's self-trust in "object-reference-semantics" with weight applied by beta "2"
    And the reflection-service's status is "live" and its process has not exited
```

### DLA-REF-008: Unresolvable predictions count against the predictor

**Statement.** During the nightly sweep the reflection-service SHOULD mark overdue predictions whose outcome cannot be observed as unresolvable, and SHOULD record that as negative self-trust evidence in the prediction-making domain.

**Rationale.** Making uncheckable predictions is itself a failing the self model should register (ADD chapter 8, section 8.4.2).

**Priority:** Should. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.4.2. **Interfaces:** `SelfPredictionChecked`, `TrustObserved`. **Scenarios:** SCN-05.

### DLA-REF-009: The DLA does not burden people to check its own predictions

**Statement.** The DLA SHALL make self-predictions only where the outcome is observable without extra burden on people, and SHALL NOT send any message, exercise or question to a person whose purpose is to check a self-prediction.

**Rationale.** People's attention is not an instrument for the DLA's self-study (ADD chapter 8, section 8.4.4; AP11).

**Priority:** Must. **Phase:** P5. **Verification:** Test and inspection. **Gate:** —.
**Sources:** ADD 8.4.4; AP11. **Interfaces:** `ResponseDelivered`, `AgendaItemDispatched`. **Scenarios:** SCN-05.

```gherkin
  @DLA-REF-009 @P5 @negative
  Scenario: No quiz is sent to check a prediction
    Given a self-prediction about "Ben"'s understanding whose outcome has not been observed by its check time
    When the check is due
    Then no "ResponseDelivered" to "Ben" has the check as its causation
    And the prediction is marked "unresolvable" in the next sweep
```

### DLA-REF-010: Capability Claims follow the prediction record

**Statement.** The DLA's capability Claims (`can(self, capability, scope)`) SHALL have their confidence computed from self-prediction checks and other outcomes, so that a capability with a poor prediction record loses confidence however plausible it seems.

**Rationale.** The self model is held to its predictions; it must not be a flattering story (Ontology chapter 6, section 6.2.2). This is part of the P5 exit criterion "system performs model maintenance".

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** P5-AC1.
**Sources:** Ontology 6.2.1, 6.2.2; ADD 9.4, 13.7. **Interfaces:** `SelfPredictionChecked`, `EvidenceAttached`, `ConfidenceUpdated`. **Scenarios:** SCN-05.

```gherkin
  @DLA-REF-010 @P5
  Scenario: A correct prediction adds evidence to the explanation capability
    Given the Claim "can(self, explain, concept/object-reference-semantics)" has confidence "(0.72, 0.08, 0.20)"
    When "Ama" answers exercise 3 correctly as predicted
    Then the model-service attaches "self-prediction-check" Evidence of raw weight "1" supporting that Claim
    And the log contains a "ConfidenceUpdated" for it whose explanation cites the "SelfPredictionChecked"
```

### DLA-REF-011: Significant trust drops trigger review of dependent knowledge

**Statement.** On a `TrustRevised` with the `significant_drop` flag, the reflection-service SHALL identify the Claims that depended on the source, schedule their recomputation in order of their centrality, re-evaluate dependent Beliefs, and tell the interaction-service about affected Claims that are in active conversations.

**Rationale.** A discredited source's influence must be withdrawn promptly, most important first (ADD chapter 7, section 7.8; Volume 8, SCN-06).

**Priority:** Must. **Phase:** P2. **Verification:** Test. **Gate:** P2-AC5.
**Sources:** ADD 7.8, 8.4.2, 6.11.3; Ontology 4.7. **Interfaces:** `TrustRevised`, `AgendaItemRequested`, `ConfidenceUpdated`, `BeliefRevised`. **Scenarios:** SCN-06.

```gherkin
  @DLA-REF-011 @P2
  Scenario: A trusted source turns out wrong and its central Claims are rechecked first
    Given "resource/oop-textbook" supports "40" active Claims, "3" of which are referenced by adopted goals
    When a "TrustRevised" with the "significant_drop" flag is recorded for it in "java"
    Then the recomputations of the "3" goal-referenced Claims are dispatched before the others
    And the interaction-service is notified of any of those Claims used in an active conversation
```

### DLA-REF-012: Concentration is monitored to catch narrowing

**Statement.** The nightly sweep SHOULD measure, per active Community and domain, the concentration of vocabulary in use, of Resources cited and of the DLA's own choice of Methods per gap kind; a sustained rise SHOULD be recorded as a `ReviewCompleted` finding that raises the salience of coverage gaps in the domain and adds an exploration bonus to less-used Methods in planning costs.

**Rationale.** Suggestion-driven narrowing in a community, and habitual reuse of a familiar method, are failures no single event shows (ADD chapter 8, section 8.4.2; the folksonomological reification work).

**Priority:** Should. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.4.2, 7.6.1, 9.6. **Interfaces:** `ReviewCompleted`. **Scenarios:** SCN-03.

### DLA-REF-013: Adopted goals are checked for consistency

**Statement.** The nightly sweep SHOULD check adopted goals for conflicts with each other and with the DLA's values, and record conflicts for goal review.

**Rationale.** Goals adopted separately can come to conflict (ADD chapter 8, section 8.4.2).

**Priority:** Should. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** ADD 8.4.2, 8.2.1. **Interfaces:** `ReviewCompleted`. **Scenarios:** —.

### DLA-REF-014: Each owner reviews its own elements

**Statement.** Reviews dispatched by the agenda SHALL be performed by the service that owns the reviewed elements, which SHALL emit `ReviewCompleted` and `AgendaItemCompleted`; no service SHALL change the state of another service's elements in a review except through proposals.

**Rationale.** Ownership keeps authority clear during review as at all other times (ADD chapter 5, section 5.1).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** ADD 5.1, 5.3.2, 8.1.2. **Interfaces:** `ReviewCompleted`, `AgendaItemCompleted`; EVT-ENV-20. **Scenarios:** —.

```gherkin
  @DLA-REF-014 @P3 @negative
  Scenario: The reflection-service cannot mark a Claim stable directly
    Given the reflection-service publishes a "ClaimClassified" for a Claim
    When the event-service validates it
    Then the message is rejected with reason "producer_not_permitted"
```

### DLA-REF-015: Consolidation and demotion are proposed by reflection

**Statement.** The reflection-service SHALL propose consolidation of operational Claims meeting the foundational entry conditions, and demotion of foundational Claims after substantial contrary evidence or a scope split, by `ClaimClassificationProposed`, for the model-service to decide under DLA-EPI-020 and DLA-EPI-021.

**Rationale.** Migration between knowledge types is a reflective judgement; recording it is the model-service's (Ontology chapter 7, section 7.9.4).

**Priority:** Must. **Phase:** P3. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 7.9.4; ADD 5.6.2. **Interfaces:** `ClaimClassificationProposed`, `ClaimClassified`. **Scenarios:** SCN-05.

```gherkin
  @DLA-REF-015 @P3
  Scenario: The sweep proposes consolidation of a well-established Claim
    Given an operational Claim with confidence "(0.90, 0.01, 0.09)" from three independent sources, stable for the policy period
    When the nightly sweep reviews it
    Then the log contains a "ClaimClassificationProposed" to "foundational" from the reflection-service
```

### DLA-REF-016: A static self model is treated as a gap

**Statement.** Identity reviews SHOULD flag self-model components and identity strands not revisited within the policy period, and the reflection-service SHOULD raise a `self-knowledge` Gap for a self model that has not changed.

**Rationale.** "A self model that never changes is probably inaccurate" (Ontology chapter 6, section 6.4.2).

**Priority:** Should. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 6.4.2; ADD 9.4, 5.6.3. **Interfaces:** `GapIdentified`, `IdentityRevised`. **Scenarios:** SCN-05.

### DLA-REF-017: Parameters can be calibrated by counterfactual replay

**Statement.** The DLA MAY support replaying a range of the log in a separate workspace with alternative policy parameters and comparing the resulting opinions and decisions with recorded outcomes, without affecting live projections.

**Rationale.** The log makes calibration against what actually happened possible (ADD chapter 14, R3).

**Priority:** Could. **Phase:** P5. **Verification:** Demonstration. **Gate:** —.
**Sources:** ADD 14.1 (R3), 6.9.1. **Interfaces:** — . **Scenarios:** SCN-05.

### DLA-REF-018: Self-predictions are checked only against admissible outcomes

**Statement.** The reflection-service SHALL check a self-prediction only against an admissible outcome: an instrument's output, a person's own recorded act or statement, or a measurement in the log. It SHALL NOT check one against the DLA's own judgement in the capability being tested. It SHALL record the outcome's source in `SelfPredictionChecked` (`outcome_source`). It SHALL NOT make a prediction whose check condition names no admissible observable. The Evidence a check yields for the capability Claim SHALL take the outcome's source as its source.

**Rationale.** Checking the DLA's predictions against its own judgement would make self-trust evidence for self-trust (Ontology chapter 6, section 6.2.2).

**Priority:** Must. **Phase:** P5. **Verification:** Test. **Gate:** —.
**Sources:** Ontology 6.2.2; ADD 8.4.4. **Interfaces:** `SelfPredictionMade`, `SelfPredictionChecked`, `EvidenceProposed`. **Scenarios:** SCN-05, SCN-01.

```gherkin
  @DLA-REF-018 @P5
  Scenario: A teaching prediction is checked against the learner's marked answer
    Given the prediction "Ben, after the aliasing walkthrough, will answer exercise aliasing-2 correctly"
    When the exercise checker marks Ben's answer correct
    Then the "SelfPredictionChecked" has result "correct" and outcome source kind "person" naming Ben's answer
    And the "self-prediction-check" Evidence names that answer's source, not the DLA

  @DLA-REF-018 @P5 @negative
  Scenario: A prediction checkable only by the DLA's own judgement is not made
    Given the interaction-service plans a recursion walkthrough for "Ama"
    When the reflection-service considers the prediction "Ama will understand recursion afterwards"
    And the only observable is the DLA's own competence Claim about Ama
    Then no "SelfPredictionMade" is recorded for that proposition
    And the explanation record states that no admissible observable exists
```
