# Chapter 5: Goals, Questions, Gaps, Methods and Investigations

This chapter defines the motivational and discovery kinds: what the DLA (and the people and communities it models) intend, what they want to know, what they recognise they do not know, the means available for finding out, and the planned activities that do the finding out. Together these kinds let the DLA pursue enquiries over long periods instead of answering only when asked (AP4, AP5, AP10).

**Figure 5.1: Motivational and discovery kinds.**

```mermaid
flowchart LR
    G[Goal] -->|motivates| Q[Question]
    G -->|makes salient| Gap
    C[Contradiction] -->|gives rise to| Gap
    LC[Low-confidence Claim] -->|gives rise to| Gap
    LG[Learner prerequisite missing] -->|gives rise to| Gap
    Q -->|expresses| Gap
    Gap -->|resolved by| I[Investigation]
    M[Method] -->|planned into| I
    I -->|produces| E[Evidence]
    E -->|updates| CL[Claim confidence]
    CL -->|may resolve| Gap
    I -->|outcomes update| MT[Method trust]
    Gap -->|resolution advances| G
```

The flow reads left to right. Goals give the DLA reasons to care about some unknowns more than others. Unknowns become Gaps from several sources: contradictions, weakly supported Claims that matter, missing prerequisites in a learner model, and Questions that people (or the DLA) articulate. A Gap is addressed by an Investigation, which is a plan of Methods. Investigations produce Evidence, Evidence updates confidence, and updated confidence may resolve the Gap and advance the Goal. Every Investigation's outcome also updates trust in the Methods it used, so the DLA gets better at choosing how to find things out.

## 5.1 Goal

A **Goal** is a persistent intent with a desired state.

| Field | Type | Meaning |
|-------|------|---------|
| `owner` | entity id | Whose goal: the DLA, a learner, a community. |
| `statement` | text | The goal in words: "Ama can design a small class hierarchy using interfaces appropriately." |
| `desired_state` | list of conditions | Conditions over model elements that define success, in planner form (section 5.1.2). |
| `success_criteria` | text + conditions | How achievement is recognised, including any human confirmation required. |
| `parent` | goal id or null | Goal hierarchy (section 5.1.3). |
| `priority` | rational in [0, 1] | Relative importance, set by the owner and adjusted by the goal-service. |
| `horizon` | duration or date | When it is meant to be achieved, if at all. Open-ended goals have none. |
| `origin` | element ids | Why it exists: a learner's request, a module specification, a Gap, a reflection outcome. |
| `adopted_by_dla` | boolean | Whether the DLA has adopted the goal as one it works towards (section 5.1.4). |
| `progress` | Opinion | Confidence that the desired state has been reached. |
| `review_at` | timestamp | Next scheduled review. |

### 5.1.1 Goals are not tasks

A task is a unit of work that is done and forgotten. A Goal persists, possibly for years, and organises many activities. "Improve understanding of trust systems" is a Goal of the DLA's owner that may motivate hundreds of reading sessions, investigations and conversations. "Read the TrustGuard paper" is an Investigation step, not a Goal. Treating goals as transient prompts (ANTI-06, goal amnesia) would leave the DLA unable to tell why it is doing anything, unable to notice that a long-term aim has stalled, and unable to connect today's conversation with last term's intentions.

### 5.1.2 Desired states

A Goal's desired state is a list of conditions in the same predicate form the planner and the logic stores use:

```
understands(person/ama, concept/interfaces) with b >= 0.7, u <= 0.2
designed(person/ama, artefact-type/class-hierarchy) with evidence_kind = observation
```

A condition with an opinion threshold is satisfied when the referenced Claim's confidence meets it. Conditions without thresholds are satisfied when an accepted Claim matching the predicate exists. Goals whose success is inherently qualitative ("become a confident contributor to the research group") have conditions referring to Claims that a person must confirm, recorded as testimony Evidence.

Expressing desired states as conditions has two consequences. The goal-service can compute progress automatically from Claim confidence, without asking anyone. And the discovery-service can hand desired states directly to the planner as planning goals (section 5.5.2).

### 5.1.3 Goal hierarchies

Goals form a hierarchy through `parent`, with `dependency` Relationships for non-hierarchical dependencies. A learner's goal "pass the OOP module" has sub-goals per learning outcome; a learning-outcome goal has sub-goals per prerequisite Concept. The DLA's own goals sit at the top of its hierarchy and are part of its self model: "support each of my learners' development", "maintain an accurate model of my own capabilities", "keep the knowledge model free of unexamined contradictions in foundational knowledge".

Progress propagates upward: a parent's progress opinion is computed from its children's, by cumulative fusion weighted by child priority, unless the parent has its own conditions, in which case both are recorded and the conditions govern.

### 5.1.4 Whose goal, and adoption

The DLA models goals it does not hold. A learner's goal is the learner's. The DLA may adopt it, which means the DLA commits to working towards it: it schedules reviews, proposes investigations, and monitors progress. Adoption is a separate, explicit decision (`GoalAdopted` with `adopted_by_dla = true`), taken when the goal is consistent with the DLA's own goals and values and within its capabilities. A learner's goal to obtain answers to assessed coursework without doing the work is modelled (it is useful to know about) and not adopted; the DLA's own goal of supporting the learner's development conflicts with it, and the conflict is recorded.

### 5.1.5 Prioritisation

The goal-service computes an effective priority for every adopted goal from the owner's stated priority, the horizon's proximity, the goal's dependency centrality (how many other goals depend on it), and recent progress (stalled goals rise, to prompt attention; goals that are progressing well do not need extra effort). The formula is policy; the computed priority and its inputs are recorded with each `GoalRevised` event. The agenda-service uses effective priority to order work (ADD chapter 8).

## 5.2 Question

A **Question** is articulated uncertainty: something an entity wants to know.

| Field | Type | Meaning |
|-------|------|---------|
| `text` | text | The question as asked. |
| `asked_by` | entity id | Who asked it. |
| `about` | element ids | The Concepts, entities or Claims it concerns. |
| `form` | enum | `what`, `whether`, `why`, `how`, `which`, `open`. |
| `target_proposition` | proposition or null | For `whether` questions, the proposition whose truth is asked about. |
| `motivated_by` | goal ids | The Goals that make it matter. |
| `gap` | gap id or null | The Gap it expresses, if one is identified. |
| `answers` | claim ids | Claims offered as answers, each with its own confidence. |
| `status` | enum | `open`, `answered`, `withdrawn`. |

A Question is answered when one of its answer Claims reaches the confidence the asker's context requires (a learner's quick check needs less than a researcher's literature question). Answering a Question does not end the Claim's life: the answer remains a Claim with evidence and can be revised, and if its confidence later falls, the Question can reopen.

Questions asked by learners are significant learner-model evidence: what someone asks reveals what they are trying to understand and often what they misunderstand. "Why does changing `b` change `a` when I only assigned `b = a`?" is evidence for a Stance about copy-on-assignment, which the identity-service records as an inferred stance with appropriate confidence.

## 5.3 Gap

A **Gap** is a recognised absence or weakness in knowledge. Gaps are the central input to discovery.

| Field | Type | Meaning |
|-------|------|---------|
| `gap_kind` | enum | Section 5.3.1. |
| `scope` | element ids | What the gap is about: Concepts, Claims, a learner, a community. |
| `owner_model` | model reference | Whose knowledge has the gap: the DLA's knowledge model, a learner model, a community model. |
| `salience` | rational in [0, 1] | How much it matters now (section 5.3.2). |
| `detected_by` | rule name or event id | How it was found. |
| `source_elements` | element ids | The Contradiction, Claim, Question or learner-model condition behind it. |
| `status` | enum | `open`, `investigating`, `resolved`, `accepted`. |
| `resolution` | element ids | The Claims, Evidence or decisions that resolved it. |

### 5.3.1 Gap kinds

| Kind | Detected when | Example |
|------|---------------|---------|
| `missing-claim` | A Goal's condition or a Question's target has no matching Claim at all. | No Claim about whether the module's assessment uses Java 17 or 21 features. |
| `low-confidence` | A Claim referenced by an adopted Goal, an active learner model or foundational knowledge has `u` above a threshold. | The spaced-practice Claim in Chapter 3, section 3.5.2. |
| `contested` | A Claim has substantial belief and disbelief mass (`b ≥ 0.3` and `d ≥ 0.3`). | Conflicting reports of whether a library is maintained. |
| `contradiction` | A Contradiction is detected (one Gap per Contradiction). | Two textbooks disagree on a definition. |
| `unexplained-observation` | A report Claim is not derivable from or consistent with accepted Claims. | A learner's program behaves in a way the DLA's model of the language does not predict. |
| `learner-prerequisite` | A learner has an adopted Goal whose prerequisite Concepts have weak competence Claims. | Ama's goal involves interfaces; their competence in polymorphism is weakly evidenced. |
| `misconception` | A learner Stance conflicts with a high-confidence Claim (stance-claim Contradiction). | Ben accepts copy-on-assignment for object variables. |
| `coverage` | A Concept in an active domain has few Claims or few sources (concept-graph sparseness). | The DLA's knowledge of `trust propagation` rests on two sources. |
| `self-knowledge` | Self-trust in a domain where the DLA acts is low or highly uncertain. | The DLA has little evidence about its accuracy in judging essay quality. |
| `stale` | Operational Claims used in active work have not been reviewed within their review period. | Last term's timetable Claims still referenced. |

### 5.3.2 Salience

Salience decides which Gaps the DLA attends to. It combines:

```
salience = importance × uncertainty_reducible × urgency
```

- `importance`: the maximum effective priority of the Goals that reference the gap's scope (directly or through dependencies), or a floor for foundational knowledge and for learner misconceptions.
- `uncertainty_reducible`: how much an investigation could reduce uncertainty, estimated from the best available Method's expected evidence weight relative to current evidence. A Gap nobody can investigate scores low, however important.
- `urgency`: the time pressure of the knowledge itself, not of the goals. It is 1 for operational and foundational knowledge. For an ephemeral Claim it is the fraction of the Claim's remaining validity that would be left when the best plan's investigation finished, and 0 if the Claim would expire first: an answer that arrives after the question has lapsed is not worth seeking.

A goal's horizon is not part of `urgency`. It already enters `importance`, through the goal's effective priority (section 5.1.5), and counting it in both would make every near deadline count twice. A gap linked to no goal takes `importance` from the knowledge-model floor and is unaffected by any horizon.

Salience is recomputed when its inputs change, and the discovery-service hands the most salient open Gaps to the agenda-service.

### 5.3.3 Accepted gaps

Not every Gap should be closed. Some are not worth the cost, some cannot be investigated with available methods, some concern a learner who has not consented to that kind of modelling. A Gap can be **accepted**: recorded as a known unknown that the DLA has decided not to pursue now, with the reason. Accepted gaps remain visible; they are part of the DLA's account of what it does not know, and are reconsidered if their salience rises. The self model reports accepted gaps in its own capabilities so that the DLA can tell people what it cannot help with.

## 5.4 Method

A **Method** is a means of acquiring knowledge. Methods are entities (they accumulate trust) and planner actions (they have preconditions, effects and costs).

| Field | Type | Meaning |
|-------|------|---------|
| `name` | string | `literature-review`, `observation`, `peer-discussion`, ... |
| `method_family` | enum | `empirical` (observation, measurement, experiment), `analytical` (logical inference, simulation), `documentary` (desk study, literature review), `social` (discussion, apprenticeship, asking an expert), `reflective` (reflection, self-review). |
| `preconditions` | list of conditions | What must hold to apply it (planner form). |
| `effects` | list of conditions | What it produces (planner form), typically Evidence of a kind on a Claim. |
| `evidence_kind` | enum | The kind of Evidence it produces (Chapter 3, Table 3.1). |
| `expected_weight` | rational | Typical raw evidence weight per application. |
| `cost` | Cost | Time, compute, money, human attention (section 5.4.2). |
| `requires_human` | entity kinds or null | Whether it needs a person (an expert, the learner, a reviewer). |
| `ethics_constraints` | claim ids | Norms that apply (consent for observing learners; no deception). |
| `binding` | action binding | The PatLang action implementation that executes it (Volume 6). |

### 5.4.1 The method catalogue

The initial catalogue:

| Method | Family | Preconditions (simplified) | Effect | Evidence kind | Requires human |
|--------|--------|---------------------------|--------|---------------|----------------|
| `desk-study` | documentary | relevant Resources available locally | evidence on target Claims | document | no |
| `literature-review` | documentary | search access; target domain known | evidence from multiple Resources | document | no |
| `observation` | empirical | an Activity in which the phenomenon occurs; consent | evidence on behaviour Claims | observation | yes (participants) |
| `measurement` | empirical | an instrument (test suite, quiz) | quantitative evidence | measurement | sometimes |
| `experiment` | empirical | controllable conditions; ethics approval where people are involved | discriminating evidence | experiment | sometimes |
| `simulation` | analytical | an executable model | predicted outcomes | simulation | no |
| `logical-inference` | analytical | premises accepted; rules available | derived Claims | inference | no |
| `peer-discussion` | social | a community with relevant participants | testimony, stance changes | conversation | yes |
| `ask-expert` | social | a trusted person in the domain reachable | testimony | testimony | yes |
| `apprenticeship` | social | a practitioner willing to be observed and guide | observation, testimony over time | observation | yes |
| `reflection` | reflective | relevant history in the log | review Claims, self-prediction checks | inference | no |
| `benchmarking` | empirical | a standard task set | comparative evidence | benchmark | no |
| `probe-learner` | empirical | learner consent; an exercise targeting the Concept | evidence on competence or stance | observation | yes (learner) |

The catalogue grows. A new Method is registered by `MethodRegistered`, with preconditions, effects and cost, and starts with assigned or uninformative trust.

### 5.4.2 Cost

Cost has several dimensions, because "cheapest" means different things in different situations:

| Dimension | Unit | Example |
|-----------|------|---------|
| `elapsed` | hours | An experiment over a term costs weeks. |
| `compute` | local model seconds | A desk study over 50 documents. |
| `money` | currency | Claude escalation tokens. |
| `attention` | person-minutes, per person | Asking an expert costs their time. |
| `intrusion` | ordinal 0–3 | Probing a learner who is preparing for an exam intrudes. |

For planning, cost is reduced to a single number by a weighting set by policy and adjusted per situation (a researcher's own investigation may value their attention cheaply; a learner's attention before an exam is expensive). The planner (PatLang's `plan`) finds the cheapest sequence under that weighting.

### 5.4.3 Method trust and its feedback loop

Methods are trusted per domain (Chapter 4, section 4.5.2). When an Investigation completes, the discovery-service compares the Evidence each Method produced with the eventual resolution of the Gap. Evidence that pointed the right way yields positive `TrustObserved` for the Method in the domain; evidence that pointed the wrong way yields negative. Over time the DLA learns that, for example, peer discussion resolves definitional disagreements in a CoP well but resolves factual questions about language semantics poorly, where desk study against the specification does better. Method selection then reflects that.

This feedback loop is the operational meaning of "the selection of method is itself a reasoning task".

## 5.5 Investigation

An **Investigation** (discovery activity) is a planned attempt to resolve a Gap or advance a Goal by applying Methods.

| Field | Type | Meaning |
|-------|------|---------|
| `targets` | gap/goal ids | What it is meant to resolve or advance. |
| `plan` | list of planned steps | Method applications in order, each with bound parameters (section 5.5.2). |
| `budget` | Cost | The maximum cost permitted, by dimension. |
| `spent` | Cost | Cost so far. |
| `status` | enum | `planned`, `running`, `paused`, `completed`, `failed`, `abandoned`. |
| `steps` | list of step records | Executed steps, each with its Activity, Evidence produced, cost and outcome. |
| `outcome` | text + element ids | What was found; Gaps resolved; Claims affected. |
| `requested_by` | entity id | Who asked for it (a person, or the DLA itself via the agenda). |
| `approvals` | event ids | Human approvals obtained where required (Methods needing people; budget over threshold; Claude escalation). |

### 5.5.1 Lifecycle

```
planned → running ⇄ paused → completed
                 ↘ failed
planned/running/paused → abandoned
```

An Investigation is **completed** when its targets are resolved or its plan is exhausted with a recorded outcome (including "no decisive evidence found", which is itself informative and reduces the Gap's `uncertainty_reducible`). It **fails** when a step cannot execute (a Resource is unavailable, a person declines). It is **abandoned** when its targets lose salience, its budget is exhausted, or a reviewer stops it. Every transition is an event, and step execution emits `InvestigationStepCompleted` with the step's evidence.

### 5.5.2 Planning with the planner

The discovery-service turns a Gap into a planning problem:

1. **Goal state**: the Gap's resolution condition. For a low-confidence Claim, "evidence of kind K with total expected weight ≥ w on Claim C"; for a contradiction, "discriminating evidence on both members"; for a learner prerequisite, "competence evidence on Concept X for learner L".
2. **Actions**: the Methods whose effects can contribute, registered as planner actions with preconditions, effects and cost (`action_add`).
3. **Facts**: the current state as the planner sees it, drawn from the claims, trust and policy rule stores: which Resources are available, which people are reachable and consenting, which instruments exist.
4. **Plan**: `plan(goal)` returns the cheapest sequence of actions reaching the goal state. The discovery-service records it as `InvestigationPlanned`.
5. **Execution**: `activate` runs the plan step by step, each step's action bound to the PatLang closure that performs the Method; a step returning `false` stops execution and records the failure.

PatLang provides exactly this machinery: `action_add(name, preconditions, effects, removed, cost)`, `plan`, `goal`, `pursue` and `activate` (Volume 6). Methods with variables (desk study *of Resource X*) are planner actions with variables, bound from the facts.

Cost in the planner is the weighted scalar cost of section 5.4.2, further adjusted by method trust: a Method's planning cost is divided by the projected probability of its trust in the domain, so a less trusted Method looks more expensive, in proportion to how likely its effort is to be wasted.

### 5.5.3 Investigations that involve people

Methods requiring people (observation, ask-expert, probe-learner, peer-discussion) never execute automatically. Their step produces a request through the interaction-service (a question to an expert, an exercise offered to a learner, a prompt to a community) that the person can decline. Requests respect consent, timing (no probing a learner during an exam week if their model says so) and attention budgets. A declined request is a failed step, and the planner may re-plan with other Methods.

### 5.5.4 Worked example (summary)

Gap: low confidence in "Spaced practice improves retention compared with massed practice" (Chapter 3, section 3.5.2), salience raised because the DLA's own goal of supporting learner revision depends on it.

Planning: goal state "evidence of kind `experiment` or `document` from a Resource with ability trust `b ≥ 0.7`, total expected weight ≥ 3". Candidate actions: `desk-study` over locally available Resources (cost low, but only the blog and one review are local), `literature-review` (cost moderate: requires retrieving primary studies), `ask-expert` (Sam; cost: Sam's attention). Plan found: `literature-review(topic=spacing-effect)` then `desk-study(resources=retrieved)`. Execution retrieves and reads primary studies, attaching five `document` items reporting independent experimental results (raw weight 3 each, as experimental findings reported in a trusted source), raising confidence to roughly `(0.79, 0.01, 0.21)`. The Gap is resolved; the DLA's Belief moves to accept; `literature-review` and `desk-study` each receive positive trust evidence in `learning-science`. Volume 8, SCN-07, gives this investigation in full, event by event.
