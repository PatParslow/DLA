# Chapter 6: Goals, Planning and Investigations

Goals give the DLA reasons to care about some unknowns more than others; Gaps name the unknowns; Methods are the means of finding out; Investigations are plans of Methods (Ontology chapter 5). The goal-service and discovery-service carry these out at run time (ADD chapter 8). This chapter maps each onto PatLang: goals as persistent elements whose desired states are planner conditions, Methods as planner actions with costs divided by method trust, investigations as plans found with `plan_numeric` in a world of their own, execution with re-planning after a failed step, and method trust feedback from outcomes. It reproduces the investigation of Ontology chapter 5, section 5.5.4 in miniature.

## 6.1 Two kinds of goal

The word "goal" means two different things in this volume, and keeping them apart avoids a design error.

A **Goal element** (Ontology chapter 5, section 5.1) is a persistent intent with an owner, a desired state, a priority, a horizon and a progress opinion. It is created by `GoalAdopted`, changed by `GoalRevised`, `GoalSuspended`, `GoalSatisfied` and `GoalAbandoned`, and lives in the goal-service's projection for as long as the log does, possibly years. "Ama can design a small class hierarchy using interfaces appropriately" is a Goal element.

A **PatLang goal** (`goal NAME { ... }`, `pursue`, `activate`) is a declaration inside one program run: a set of conditions for the planner to reach. It has no identity outside the process and vanishes when the process ends.

The DLA never stores its Goals as PatLang goals. Doing so would put the DLA's intentions in process memory, where a restart loses them, which is goal amnesia (ANTI-06) in its most literal form. The goal-service holds Goal elements as facts (`goal(G)`, `cond(G, Claim, Bmin, Umax)`; chapter 5, section 5.7) rebuilt from the log. When the discovery-service needs to plan, it *derives* a planning goal from a Gap's resolution condition or a Goal's desired state, plans for it in a world created for that purpose, records the plan as an event (`InvestigationPlanned`), and discards the world. The plan persists because it is in the log; the PatLang goal was scaffolding.

## 6.2 Goals at run time

### 6.2.1 Desired states as conditions

A Goal's desired state is a list of conditions in predicate form (Ontology chapter 5, section 5.1.2), such as `understands(person/ama, concept/interfaces) with b >= 0.7, u <= 0.2`. The goal-service stores each as `cond(Goal, Claim, Bmin, Umax)` once the Claim exists, and evaluates satisfaction with the `satisfied` rule of chapter 5, section 5.7, which was run there: `support-revision` was unsatisfied with the spaced-practice Claim at `b ≈ 0.253` and satisfied after the investigation raised it to `0.785`.

A condition that names a Claim that does not exist yet is a `missing-claim` Gap (Ontology chapter 5, section 5.3.1). The goal-service keeps it as `cond_unbound(Goal, Predicate, Args, Bmin, Umax)` and binds it when a matching Claim is recorded; the goal's condition index (ADD chapter 8, section 8.2.2), keyed by predicate, is a store whose first argument is the predicate, so finding the goals affected by a new Claim is a first-argument lookup.

### 6.2.2 Progress, priority and stall

Progress is an opinion (Ontology chapter 5, section 5.1), computed in PatLang code, not by rules: for a goal with conditions on Claims `C1 ... Cn`, the goal-service fuses, with `sl_cumulative_all` (chapter 4, section 4.2), opinions expressing how far each condition is met, and for a parent goal it fuses its children's progress weighted by priority. Effective priority is a rational computed from the owner's stated priority, the horizon, dependency centrality and recent progress (Ontology chapter 5, section 5.1.5); the formula is policy, read from the policy projection, and every input is recorded in the `GoalRevised` payload's explanation record (Volume 5, EVT-TYP-15). Stall detection compares the progress opinion at the start and end of the policy period (default a tenth of the horizon, at least two weeks; ADD chapter 8, section 8.2.3), using event timestamps, never the wall clock, so that replay reaches the same verdict.

### 6.2.3 Adoption against values

A proposed goal is checked against the DLA's values before adoption (ADD chapter 8, section 8.2.1). The values are norm-modality Claims in the `claims` store, and the conflicts are rules in the `goals` store: for example `conflicts(G, substitute_for_learning) :- goal_kind(G, obtain_assessed_answers)`. A goal that conflicts is recorded with `GoalAdopted` and `adopted_by_dla = false`, and the conflict is in the explanation record, so the interaction-service can say why the DLA will not work towards it.

## 6.3 Methods as planner actions

### 6.3.1 The mapping

A Method (Ontology chapter 5, section 5.4) has preconditions, effects, an evidence kind, an expected weight and a multi-dimensional cost. Each becomes part of a PatLang planner action:

| Method field | PatLang |
|---|---|
| `name` | the action name |
| `preconditions` | the action's precondition facts, with variables for the things the Method acts on (`available(R)`) |
| `effects` | added facts (`studied(R)`, `available(primary-studies)`) |
| consumed resources | removed facts (`available(R)` after it has been studied, so a plan does not study the same Resource twice) |
| `expected_weight` | a numeric effect on the fluent `evidence` (`["evidence", "+=", W]`), with `W` bound from a fact |
| `cost` | the weighted scalar cost, divided by the projected probability of method trust in the gap's domain |
| `binding` | a closure bound with `action_bind`, or a step executor in the discovery-service |

The numeric effect is what lets the planner express the Ontology's resolution conditions of the form "evidence of kind K with total expected weight at least w" directly: `plan_numeric([], [["evidence", ">=", 3]])` asks for the cheapest sequence of actions after which the `evidence` fluent is at least 3. Without numeric fluents the condition would have to be approximated with facts.

### 6.3.2 Cost adjusted by method trust

Ontology chapter 5, section 5.5.2 divides a Method's planning cost by the projected probability of its trust in the domain, "so a less trusted Method looks more expensive, in proportion to how likely its effort is to be wasted". PatLang's planner accepts rational costs and compares them exactly, so the division needs no rounding. The scalar base cost comes from the cost dimensions of section 5.4.2 under the policy weighting for the situation; in the example below it is given directly.

### 6.3.3 One world per planning problem

Actions, goals and fluents belong to a PatLang world, not to a rule store: `action_add` adds to the world's single action table, and the only way to remove actions is `action_clear`, which removes all of them. `plan_numeric` plans from the facts of the default and contracts stores, and has no form taking a store list. A long-running discovery-service that planned several investigations in its own world would therefore see every investigation's actions and facts at once, and one investigation's `available(R)` facts would make another's plans look feasible.

The discovery-service instead plans each problem inside a fresh world: `world_new()`, then `world_call(w, closure)` with a closure that adds the facts, the actions with their adjusted costs and the initial fluents for this problem alone, and returns the plan. The world is freed afterwards. The closure captures by value what it reads (the method catalogue, the list of excluded method instances), and functions of the discovery-service reached by name are visible in the new world, so the closure can call them. This is GAP-24's workaround, and it has a second benefit: a defect that makes planning fail with a contract violation stops the world, not the service.

## 6.4 The investigation of Ontology chapter 5, section 5.5.4

The Gap is low confidence in "Spaced practice improves retention compared with massed practice" (Claim 1790 in chapter 5), with salience raised because the DLA's goal of supporting learners' revision depends on it. The resolution condition is document or experimental evidence from a Resource with ability trust `b ≥ 0.7`, total expected weight at least 3.

Locally available are the review R1 (trusted, weight 1) and the blog R2 (not trusted enough to count; it has no `doc_weight` fact). The Methods are:

- `desk_study(R)`: read an available Resource; adds its weight; base cost 1; method trust `(0.70, 0.10, 0.20)`;
- `literature_review`: needs search access; makes the primary studies available; base cost 4; method trust `(0.80, 0.05, 0.15)`;
- `ask_expert(R)`: needs a reachable expert (Sam); in this example Sam can supply the primary studies; base cost 6, mostly Sam's attention; method trust `(0.60, 0.10, 0.30)`.

Reading the five primary studies is worth 15 units of expected weight (five experiments at raw weight 3 each, as in Ontology chapter 5, section 5.5.4 and chapter 4, section 4.4 of this volume).

To exercise re-planning, the library is unreachable on the day: the `literature_review` step fails.

```patlang
# invest.patlang: Ontology 5.5.4 in miniature. Methods are planner actions,
# costs are divided by the projected probability of method trust, a failed
# step leads to re-planning, and outcomes become method trust evidence.
include "sl.patlang"

# A Method as the discovery-service holds it in its projection.
# [name, base cost, method trust opinion in learning-science]
make a function called catalogue returns ms
  return [
    ["desk_study", 1, sl_opinion(70/100, 10/100, 20/100, 1/2)],
    ["literature_review", 4, sl_opinion(80/100, 5/100, 15/100, 1/2)],
    ["ask_expert", 6, sl_opinion(60/100, 10/100, 30/100, 1/2)]]
end

make a function called planning_cost takes m returns c
  return m[1] / sl_projected(m[2])
end

make a function called method_named takes ms, name returns m
  let i = 0
  while i < list_len(ms) do
    if ms[i][0] == name then
      return ms[i]
    end
    let i = i + 1
  end
  return []
end

# Plan in a fresh world, so that actions, facts and fluents of one planning
# problem never meet another's. `excluded` lists failed method instances.
make a function called plan_investigation takes ms, excluded returns result
  let w = world_new()
  let r = world_call(w, || do
    let R = logic_var("R")
    let W = logic_var("W")
    rule_add("available", ["review-r1"], [])
    rule_add("available", ["blog-r2"], [])
    rule_add("doc_weight", ["review-r1", 1], [])
    rule_add("doc_weight", ["primary-studies", 15], [])
    rule_add("search_access", [], [])
    rule_add("reachable", ["sam"], [])
    let ds = method_named(ms, "desk_study")
    let lr = method_named(ms, "literature_review")
    let ae = method_named(ms, "ask_expert")
    action_add_numeric("desk_study", [["available", [R]], ["doc_weight", [R, W]]], [], [["studied", [R]]], [["available", [R]]], [["evidence", "+=", W]], planning_cost(ds))
    if not list_has(excluded, "literature_review") then
      action_add_numeric("literature_review", [["search_access", []]], [], [["available", ["primary-studies"]]], [], [], planning_cost(lr))
    end
    action_add_numeric("ask_expert", [["reachable", [R]]], [], [["available", ["primary-studies"]], ["asked", [R]]], [["reachable", [R]]], [], planning_cost(ae))
    fluent_set("evidence", 0)
    return plan_numeric([], [["evidence", ">=", 3]])
  end)
  world_free(w)
  return r[1]
end

make a function called list_has takes xs, x returns yes
  let i = 0
  while i < list_len(xs) do
    if xs[i] == x then
      return true
    end
    let i = i + 1
  end
  return false
end

make a function called show_plan takes p returns s
  let parts = []
  let i = 0
  while i < list_len(p) do
    let parts = list_push(parts, step_label(p[i]))
    let i = i + 1
  end
  return str_join(parts, ", ")
end

# Execute a plan: each step's binding is a closure; a step returning false stops it.
# The library is unreachable today, so literature_review fails.
make a function called execute takes p, log returns failed
  let i = 0
  while i < list_len(p) do
    let name = step_name(p[i])
    let ok = true
    if name == "literature_review" then
      let ok = false
    end
    if ok then
      vec_push(log, "InvestigationStepCompleted " + step_label(p[i]) + " outcome=succeeded next=continue")
    else
      vec_push(log, "InvestigationStepCompleted " + step_label(p[i]) + " outcome=failed next=replan")
      return name
    end
    let i = i + 1
  end
  return ""
end

let ms = catalogue()
let i = 0
while i < list_len(ms) do
  print(ms[i][0] + ": base " + ms[i][1] + ", trust " + sl_show(ms[i][2]) + ", P = " + sl_projected(ms[i][2]) + ", planning cost " + planning_cost(ms[i]) + " = " + sl_fmt(planning_cost(ms[i]), 3))
  let i = i + 1
end

let log = vec_new()
let p1 = plan_investigation(ms, [])
vec_push(log, "InvestigationPlanned [" + show_plan(p1) + "]")
let failed = execute(p1, log)
let excluded = []
if failed != "" then
  let excluded = list_push(excluded, failed)
  let p2 = plan_investigation(ms, excluded)
  vec_push(log, "InvestigationPlanned replan_of=1 (without " + failed + ") [" + show_plan(p2) + "]")
  execute(p2, log)
end
vec_push(log, "InvestigationCompleted")
let j = 0
while j < vec_len(log) do
  print(vec_get(log, j))
  let j = j + 1
end

# Method trust feedback (Ontology 5.4.3): positive evidence, alpha = 1, for the
# methods whose evidence pointed toward the resolution.
make a function called revise takes m, outcome_weight returns o
  let ev = sl_to_evidence(m[2], 2)
  return sl_from_evidence(ev[0] + outcome_weight, ev[1], 2, 1/2)
end
print("ask_expert trust after a positive outcome:  " + sl_show(revise(method_named(ms, "ask_expert"), 1)))
print("desk_study trust after a positive outcome:  " + sl_show(revise(method_named(ms, "desk_study"), 1)))
```

Output:

```
desk_study: base 1, trust (0.700, 0.100, 0.200; 0.500), P = 4/5, planning cost 5/4 = 1.250
literature_review: base 4, trust (0.800, 0.050, 0.150; 0.500), P = 7/8, planning cost 32/7 = 4.571
ask_expert: base 6, trust (0.600, 0.100, 0.300; 0.500), P = 3/4, planning cost 8 = 8.000
InvestigationPlanned [literature_review, desk_study(R=primary-studies,W=15)]
InvestigationStepCompleted literature_review outcome=failed next=replan
InvestigationPlanned replan_of=1 (without literature_review) [ask_expert(R=sam), desk_study(R=primary-studies,W=15)]
InvestigationStepCompleted ask_expert(R=sam) outcome=succeeded next=continue
InvestigationStepCompleted desk_study(R=primary-studies,W=15) outcome=succeeded next=continue
InvestigationCompleted
ask_expert trust after a positive outcome:  (0.652, 0.087, 0.261; 0.500)
desk_study trust after a positive outcome:  (0.727, 0.091, 0.182; 0.500)
```

### 6.4.1 The costs

The projected probabilities of the three method trust opinions are exactly `4/5`, `7/8` and `3/4`, so the planning costs are `1 ÷ 4/5 = 5/4`, `4 ÷ 7/8 = 32/7` and `6 ÷ 3/4 = 8`. The least trusted Method, asking Sam, is penalised most: its base cost is 1.5 times that of a literature review, its planning cost 1.75 times. A Method with trust `(0, 0, 1)` (never tried, uninformative) has projected probability `1/2` and so costs double its base: an untried Method is neither preferred nor excluded, which is what the Ontology's "starts with assigned or uninformative trust" (section 5.4.1) intends.

### 6.4.2 The first plan

The planner finds `literature_review, desk_study(R=primary-studies, W=15)` at a cost of `32/7 + 5/4 = 163/28 ≈ 5.82`. This is the plan of Ontology chapter 5, section 5.5.4. Three alternatives were rejected without being listed: studying R1 alone reaches only 1 unit of evidence and cannot meet the condition; studying R1 and then the primary studies costs more for no benefit (the condition is already met by the primary studies); asking Sam costs `8 + 5/4`. The blog R2 was never a candidate, because no `doc_weight` fact admits it: the resolution condition's "from a Resource with ability trust `b ≥ 0.7`" is enforced by which `doc_weight` facts the discovery-service asserts into the planning world, computed from the trust projection before planning.

The step's bound values carry their types (`W=15` is an int), because a plan step is `[name, values, variable names]` (values-and-memory specification, section 1.13). `InvestigationPlanned` records the steps in its payload in that structure, so the plan can be executed and audited without re-planning.

### 6.4.3 Failure and re-planning

The `literature_review` step fails (`InvestigationStepCompleted` with `outcome = failed`, `next = replan`). The discovery-service re-plans from the current state with the failed Method instance excluded, recorded as a further `InvestigationPlanned` for the same Investigation with `replan_of` (Volume 5, chapter 5, section 5.6.1). The new plan, `ask_expert(R=sam), desk_study(R=primary-studies, W=15)`, costs `8 + 5/4 = 37/4 = 9.25`: more expensive, as it should be, but within the investigation's budget. Excluding the failed instance rather than the Method as a whole matters: `literature_review` fails today because the library is down, which says nothing about its reliability as a Method, so it receives no negative trust evidence (ADD chapter 8, section 8.3.4 gives method trust evidence only from outcomes compared with the resolution), and it remains available to other investigations.

If re-planning had found no plan within budget, the Investigation would fail with its partial findings recorded (`InvestigationAbandoned` or completion with "no decisive evidence"), and the Gap's estimated reducibility would fall.

### 6.4.4 Execution and human steps

The example's `execute` stands for the discovery-service's step executor. In the service, each step becomes an `investigation-step` agenda item, dispatched by the agenda-service (`AgendaItemDispatched`), performed by the discovery-service in live mode, and completed with `InvestigationStepCompleted` and `AgendaItemCompleted` (ADD chapter 8, section 8.3.3). Steps are not executed by a single `activate` call, for three reasons:

1. a step involving a person (`ask_expert`, `probe-learner`, `peer-discussion`) never runs automatically (Ontology chapter 5, section 5.5.3): it produces a request through the interaction-service and waits, possibly for days, for an answer that arrives as an event. A closure bound with `action_bind` and called by `activate` runs to completion within one process call and cannot wait for an event;
2. each step must be journalled as an effect (chapter 2, section 2.4.2), so that a restart does not repeat a request to Sam;
3. budgets are checked between steps by the agenda.

`activate` remains useful for automatic Methods whose steps are all within the DLA (logical inference, simulation, desk study over local Resources): a plan of such steps can be activated in a world in one agenda item, with each closure returning `false` on failure. Chapter 1, section 1.4 shows `activate` calling bound closures in order, and a closure that returns `false` stops it, which `activate` reports as `false`.

### 6.4.5 Evidence and the Gap's resolution

Each `desk_study` of the primary studies yields `EvidenceProposed` events, one per study, which the model-service attaches and from which it recomputes confidence. Chapter 4, section 4.4 computed the result under the stated trust assumptions: `(0.786, 0.005, 0.209)`, which crosses the belief policy's thresholds, so the reflection-service's Belief moves to `accept`. The `low-confidence` gap rule of chapter 5, section 5.6 then no longer holds for Claim 1790, and the discovery-service emits `GapResolved`; the goal's condition is met, and the goal-service emits `GoalSatisfied` (chapter 5, sections 5.6 and 5.7 ran both).

### 6.4.6 Method trust feedback

On completion, each Method whose evidence pointed towards the resolution receives positive trust evidence in the domain (`TrustObserved`, with `α = 1`; Ontology chapter 5, section 5.4.3). In evidence space, `ask_expert`'s trust `(0.60, 0.10, 0.30)` corresponds to `r = 4`, `s = 2/3`; one positive outcome makes `r = 5`, giving `(0.652, 0.087, 0.261)`. `desk_study`'s `(0.70, 0.10, 0.20)` corresponds to `r = 7`, `s = 1`, and becomes `(0.727, 0.091, 0.182)`. The trust-service performs this update, with decay and quantisation, as chapter 4, section 4.5.1 describes; the code above shows only the arithmetic. `literature_review` gets nothing: its instance failed for a reason unrelated to its reliability, and it contributed no evidence.

Over many investigations, this feedback is what lets the DLA learn which Methods work in which domains, and the planner's cost adjustment is what turns that learning into different choices. The nightly sweep's concentration monitoring (ADD chapter 8, section 8.4.2) watches for the opposite failure, habitual reuse of one Method, and adds an exploration bonus to less-used Methods' planning costs; the bonus is another rational factor on the same cost, applied when the actions are added to the planning world.

## 6.5 Planner performance

The planner's cost depends on the number of goals and actions. The values-and-memory specification (section 1.13) reports measurements of the compiled planner: for `n` goals met by independent steps, time grows about as `n²` (40 goals in about 70 ms, 160 in about 1.1 s, 511 in about 12 s), and a count-down with numeric fluents grows linearly. Numeric fluents that can grow without bound can make the state space infinite, and a goal none of them meets is then searched for without end.

Investigation planning problems are small (a handful of Methods, a few dozen facts, one numeric goal), so neither limit is close. Two design rules keep them so. First, the discovery-service asserts into the planning world only the facts relevant to the gap (Resources in the gap's domain, people reachable and consenting for the Methods considered), not the whole claims store. Second, every numeric effect that adds evidence is paired with a removed fact that makes the action non-repeatable on the same object (`desk_study` removes `available(R)`), so the evidence fluent is bounded by the finite set of Resources and an unreachable goal is detected as "no plan" after a finite search. The investigation above found its first plan, re-planned and finished in well under a second in the interpreter.

## 6.6 The agenda's part

The agenda-service is the tick manager (ADD chapter 5, section 5.3.2): every gap consideration and every investigation step passes through it. Its priority (`base × importance × urgency × freshness_penalty`, ADD chapter 8, section 8.1.3) is a product of rationals computed in code, and its dispatch loop is a priority queue over agenda items held in its projection. Two PatLang specifics matter.

First, the agenda never infers failure from elapsed time (ADD chapter 8, section 8.1.2; Volume 5, SVC-AGD-02). When a completion is overdue it sends `status` through the performer's signals port. A live reply showing progress extends the wait; no reply is reported to the audit-service as an unresponsive service. The query is the same `signal_query` the console thread used in chapter 2.

Second, the agenda's own status reply (`agenda_status`: running, next, overdue, deferred) is the answer to "what is the DLA doing now?" for the owner and the reviewer. It is assembled from the agenda projection on each query, not cached, so it cannot be stale.

## 6.7 Summary

| Ontology or ADD concept | PatLang realisation | Section |
|---|---|---|
| Goal element | facts in the `goals` store, rebuilt from the log; never a PatLang `goal` | 6.1, 6.2 |
| Desired state | `cond` facts; `satisfied` by double negation | 6.2.1; chapter 5, 5.7 |
| Progress, priority | rationals computed in code; recorded in explanation records | 6.2.2 |
| Method | `action_add_numeric` with preconditions, effects, removed facts and a numeric evidence effect | 6.3.1 |
| Method trust in cost | base cost ÷ projected probability, exact | 6.3.2, 6.4.1 |
| Planning problem | a fresh world per problem; `plan_numeric` | 6.3.3 |
| Investigation plan | plan steps `[name, values, names]` recorded in `InvestigationPlanned` | 6.4.2 |
| Failed step | exclusion of the instance; re-plan recorded with `replan_of` | 6.4.3 |
| Human steps | agenda items and events, not `activate` closures | 6.4.4 |
| Method trust feedback | `TrustObserved` per Method from compared outcomes | 6.4.6 |
