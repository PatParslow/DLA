# Chapter 7: Contracts, Self-Predictions and Instrumentation

This chapter covers three things that are easy to confuse because PatLang offers one mechanism that seems to serve all of them. **Contracts** (`require`, `ensure`, `assert`) guard invariants at the boundaries of the DLA's code. **Self-predictions** are the DLA's statements about its own future behaviour, checked against what happens and recorded as data. **Instrumentation** is what each service reports about its own state, read by the audit-service out of band. The design keeps the three apart: a contract never encodes a prediction, a prediction's result is never a contract failure, and instrumentation never becomes an input to reasoning.

The binding decisions are ADD chapter 8, section 8.4.4 (self-predictions are recorded as data, `SelfPredictionChecked` with `ContractChecked` details, and contracts guard only the invariants of the checking code) and ADD chapter 11, section 11.7 (audit is not cognition; reasoning access is configured per component, in Metzinger's sense of transparent and opaque).

## 7.1 Contracts at the boundaries

### 7.1.1 What a PatLang contract does

A `require` is checked when a function is entered, an `ensure` before it returns, an `assert` where it stands. A clause that holds is recorded as a `contract_holds(function, "kind:text")` fact in the store named `contracts`; a clause that fails stops the program with exit code 3 and a message naming the function and the clause (chapter 1, section 1.5). There is no exception handling, so nothing in the same world can intercept the stop. A program's own clauses are checked in every build, interpreted or compiled; only the runtime's own `ensure` clauses are optional (values-and-memory specification, section 2.4).

### 7.1.2 Where the DLA uses them

A contract is the right tool when its failure means the code is wrong. The DLA puts contracts in four places.

**The opinion library** (chapter 4, section 4.2). Every operator ends with `ensure (res[0] + res[1] + res[2]) == 1`, the executable form of Ontology chapter 1, section 1.11, invariant 3. With exact rationals the check is exact.

**Apply functions.** An apply function receives only committed events, which the sequencer has validated (Volume 5, EVT-ENV-03). Its `require` clauses state what validation guarantees: the event's type is the one the function handles, its sequence number is above the watermark, the element it changes exists in the projection. A failure means the sequencer's validation or the routing is defective, or the projection has diverged. The service must not continue: Volume 5, EVT-SUB-18 requires it to halt on a poison event, and a contract failure is exactly such a halt. The supervisor then sees the process exit with code 3 and reports the service as halted with the failing sequence number.

**Serialisation.** The canonical writer refuses a duplicate key and a non-integer JSON number with `require` (chapter 3, section 3.3.3). The DLA never builds such a value itself, so a failure is a defect in the code that built it.

**Counters and sequences.** The producer counter never decreases; the sequencer's `head` advances by exactly one per commit; `recorded_at` never decreases. Each is an `ensure` at the point of change.

### 7.1.3 Where the DLA does not use them

A contract is the wrong tool when its failure is a fact about the world. Three cases recur.

**Validation of input.** An outbox message may be malformed, a proposal may name an element that does not exist, a language model may return text that is not JSON. These are expected and are handled as data: the sequencer publishes a rejection report (Volume 5, EVT-SUB-15), the owner publishes `ProposalRejected`, the broker records a failed validation (chapter 8). Validation runs first and decides; contracted code runs only on inputs that passed validation, so its contracts hold by construction.

**Predictions.** Section 7.2.

**Checks on external parties.** Whether a peer's signature verifies, whether a learner answered correctly, whether Ollama replied: all are outcomes recorded in events.

The test for a proposed contract is: "if this fails in production, is the right response to stop the service and have a person look at the code?" If yes, it is a contract; if the right response is to record something and carry on, it is a validation step or a check whose result is data.

### 7.1.4 The `contract_holds` facts

The facts the runtime records are evidence that a checker ran and its own invariants held. They are recorded once per distinct clause (a store holds each ground fact once), so they say "this clause has held at least once in this process", not how many times. The DLA uses them in two narrow ways: the start-up self-test of each service queries them after running its fixture events, to confirm that every contracted function on the hot path was exercised; and the reflection-service's self-prediction checker reports them alongside its result (section 7.2.3) as evidence that the comparison was made by code whose preconditions held. They are not published as events and not used as evidence about the world.

## 7.2 Self-predictions

### 7.2.1 The lifecycle

A self-prediction is a Claim with modality `prediction`, claimant the DLA, about an observable outcome of its own action, with a check condition and a check time (Ontology chapter 6, section 6.2.2). The reflection-service owns them (ADD chapter 5, section 5.6.2):

1. **Made.** Before the act (an explanation, an investigation, an extraction), the reflection-service records `SelfPredictionMade`, which creates the prediction Claim, and requests a `self-prediction-check` agenda item at the check time. The identity-service asks for predictions about learner-facing acts through `AgendaItemRequested`.
2. **Observed.** The outcome arrives as ordinary events: the learner's answer (`InteractionOutcomeObserved`), the investigation's completion, the extraction's acceptance or rejection.
3. **Checked.** When the check item is dispatched (or the observation arrives), the reflection-service compares outcome with prediction and records `SelfPredictionChecked` carrying the comparison, with `ContractChecked` details describing which conditions were evaluated and how.
4. **Learned from.** The result is evidence (`self-prediction-check` kind) for the corresponding capability Claim, and a `TrustObserved` for self-trust in the domain, with the asymmetric weights of trust update (α = 1 for a prediction that held, β = 2 for one that failed).

A prediction whose observable never arrives is checked as unresolvable at the end of its window; an unresolvable prediction is itself negative evidence about the DLA's ability to make checkable predictions (ADD chapter 8, section 8.4.2).

### 7.2.2 Why not a contract

The modelling-the-self requirements ask for self-model predictions "stated as Design by Contract conditions and checked against what actually happens" (Ontology chapter 6, section 6.2.2). Writing the prediction as an `ensure` would satisfy the wording and defeat the purpose: a failed prediction would stop the reflection-service, the DLA would lose its record of the failure, and a self model whose failures halt the system cannot learn from them. The prediction is therefore stated in the form of a contract (a precondition, a condition to check, a time) and evaluated by ordinary code that returns the result as a value. Contracts guard the *checker*: its inputs match the prediction, the result is one of the two allowed values, and the result agrees with the conditions computed. A failure of those means the checker is wrong.

### 7.2.3 A runnable check

The program below checks two predictions made before a tutorial on aliasing (the example of Ontology chapter 6, section 6.2.2): that Ama, and then Ben, will answer exercise 3 correctly within two exchanges. Ama answers correctly at the first attempt; Ben gives the wrong output after four exchanges. It then computes self-trust in `explain` for `object-reference-semantics` from prior evidence `r = 6, s = 1` and these two results, and shows what happens when a defective caller passes an observation about the wrong learner.

The second half of the program is the instrumentation example of section 7.3; both are in one listing because they are run together.

```patlang
# selfpred.patlang: self-predictions as data, contracts on the checker only,
# instrumentation through signals kept apart from reasoning.
include "D:/PatLang/packages/signals/signals.patlang"
include "sl.patlang"

# ---- the checker: its own invariants are contracts; the comparison is data ----
# prediction: [id, learner, exercise, expected answer, max exchanges]
# observation: [learner, exercise, answer given, exchanges used]
make a function called check_prediction takes prediction, observation returns result
  require prediction[1] == observation[0]
  require prediction[2] == observation[1]
  require observation[3] >= 1
  let answer_ok = observation[2] == prediction[3]
  let within = observation[3] <= prediction[4]
  let held = answer_ok and within
  let outcome = "failed"
  if held then
    let outcome = "held"
  end
  let result = [prediction[0], outcome, answer_ok, within]
  ensure (result[1] == "held") or (result[1] == "failed")
  ensure (result[1] == "held") == (answer_ok and within)
  return result
end

let p1 = ["dla.pat-01/claim/0000030881", "ama", "aliasing-ex3", "[Rex, Rex]", 2]
let p2 = ["dla.pat-01/claim/0000030902", "ben", "aliasing-ex3", "[Rex, Rex]", 2]
let r1 = check_prediction(p1, ["ama", "aliasing-ex3", "[Rex, Rex]", 1])
let r2 = check_prediction(p2, ["ben", "aliasing-ex3", "[Fido, Rex]", 4])
print("SelfPredictionChecked " + r1)
print("SelfPredictionChecked " + r2)

# Each result is evidence for can(self, explain, object-reference-semantics)
# and a TrustObserved for self-trust: alpha = 1 for held, beta = 2 for failed.
let r = 6
let s = 1
let results = [r1, r2]
let i = 0
while i < list_len(results) do
  if results[i][1] == "held" then
    let r = r + 1
  else
    let s = s + 2
  end
  let i = i + 1
end
print("self-trust (explain, object-reference-semantics): " + sl_show(sl_from_evidence(r, s, 2, 1/2)) + " from r=" + r + " s=" + s)
print("the checker's own contracts held: " + list_len(solve("contract_holds", ["check_prediction", logic_var("K")])))

# A defective checker (a precondition the data can violate) run in a world:
# the stop is contained and recorded as a ContractChecked failure, not a halt.
let w = world_new()
let bad = world_call(w, || do
  return check_prediction(p1, ["dara", "aliasing-ex3", "[Rex, Rex]", 1])
end)
print("ContractChecked " + bad + ": " + world_output(w))

# ---- instrumentation: status always complete; reasoning access is separate ----
class Component {
  field name = ""
  field reasoning_access = "opaque"
  field state = ""
}
let comps = [new("Component"), new("Component"), new("Component")]
comps[0].name = "perception-gateway"
comps[0].state = "live, 3 extractions pending"
comps[1].name = "trust-service"
comps[1].state = "live, applied 31400"
comps[2].name = "audit-instrumentation"
comps[2].state = "collecting"
comps[2].reasoning_access = "transparent"

# What the self model offers reasoning: opaque components only, as labelled state.
make a function called reasoning_view takes comps returns view
  let out = []
  let i = 0
  while i < list_len(comps) do
    if comps[i].reasoning_access == "opaque" then
      let out = list_push(out, comps[i].name + ": " + comps[i].state)
    end
    let i = i + 1
  end
  return out
end

# What the audit-service receives through signals: everything, with the setting.
make a function called status_view takes comps returns text
  let parts = []
  let i = 0
  while i < list_len(comps) do
    let parts = list_push(parts, comps[i].name + " [" + comps[i].reasoning_access + "] " + comps[i].state)
    let i = i + 1
  end
  return str_join(parts, "; ")
end

when status do
  signal_reply(status_view(comps))
end
let port_id = signal_claim(0)
signal_allow(["status"])
let auditor = thread_spawn(|p| do
  return signal_query(p, "status", "")
end, port_id)
let k = 0
while k < 25 do
  signal_poll(port_id, 20)
  let k = k + 1
end
print("audit status:   " + thread_result(auditor))
print("reasoning view: " + reasoning_view(comps))
comps[1].reasoning_access = "transparent"
print("after trust-service set transparent, reasoning view: " + reasoning_view(comps))
print("status still complete: " + (str_contains(status_view(comps), "trust-service [transparent] live")))
signal_release(port_id)
```

Output:

```
SelfPredictionChecked [dla.pat-01/claim/0000030881, held, true, true]
SelfPredictionChecked [dla.pat-01/claim/0000030902, failed, false, false]
self-trust (explain, object-reference-semantics): (0.583, 0.250, 0.167; 0.500) from r=7 s=3
the checker's own contracts held: 5
ContractChecked [stopped, 3]: contract violation: precondition failed in check_prediction(): prediction[1] == observation[0]

audit status:   perception-gateway [opaque] live, 3 extractions pending; trust-service [opaque] live, applied 31400; audit-instrumentation [transparent] collecting
reasoning view: [perception-gateway: live, 3 extractions pending, trust-service: live, applied 31400]
after trust-service set transparent, reasoning view: [perception-gateway: live, 3 extractions pending]
status still complete: true
```

### 7.2.4 Reading the result

**Two outcomes, both data.** (In the `ContractChecked` details, `held` is written `pass` and `failed` is written `fail`, Volume 5, chapter 3.) Ama's prediction held: the answer matched and one exchange was within the limit of two. Ben's failed on both counts. Neither stopped anything. The result records not just held or failed but which condition failed (`answer_ok`, `within`), because the reflection-service's follow-up differs: a wrong answer within the limit points at the explanation or the learner model; a right answer after many exchanges points at the prediction's limit being too tight (ADD chapter 8, section 8.4.4, "whether the walkthrough, the prediction, or the learner model of Ama was at fault").

**Self-trust.** With prior evidence `r = 6, s = 1`, the held prediction adds 1 to `r` and the failed one adds `β = 2` to `s`, giving `r = 7, s = 3` and self-trust `(7/12, 1/4, 1/6) ≈ (0.583, 0.250, 0.167)`. Before these checks it was `(6/9, 1/9, 2/9) ≈ (0.667, 0.111, 0.222)`: one success and one failure lower belief and raise disbelief, because failures count double. The self model's capability Claim `can(self, explain, concept/object-reference-semantics)` receives the same evidence through its own confidence computation.

**The checker's invariants.** Five clauses of `check_prediction` (three `require`, two `ensure`) held and were recorded as `contract_holds` facts. They show that both checks were made by code whose preconditions held: the observation was about the predicted learner and exercise, and the result was consistent with the conditions computed.

**A defective call, contained.** The last check passes an observation about Dara for a prediction about Ama. That is a defect in the caller (the reflection-service matched the wrong observation to the prediction), and the precondition catches it. Run in the service's own world it would stop the reflection-service, which is what EVT-SUB-18 asks for an apply function that cannot apply an event. The program runs it inside `world_call` to show the alternative the reflection-service uses for *pluggable* checks, those whose condition code comes from a prediction template rather than from the service's own build: the stop ends the call, which returns `["stopped", 3]` with the message in the world's output, and the service records a `ContractChecked` observation with `result` `uncheckable` and the stop message as `detail`, raises an alert to the audit-service, and continues with other work. The prediction is then checked as unresolvable. A world isolates state, not authority, so this containment is for defects in trusted code, never for running untrusted code (GAP-16).

## 7.3 Instrumentation

### 7.3.1 What every service reports

Every service implements the signals lifecycle and answers `status` with at least the fields of Volume 5, SVC-ALL-07: service, instance, build, mode, watermark, head seen, inbox depth, unacknowledged outbox messages, pending set size, current work, recent errors, halt position, and its own service-specific fields. Chapter 2 builds the lifecycle; the status reply is canonical JSON so that the audit-service reads every service's reply with one parser. A service without a working status interface is not deployable (ADD chapter 11, section 11.7.1).

The reply is built from the service's state when the query arrives, inside the `when status` handler, during `signal_poll`. Two properties follow. The reply is never stale, because it is computed on demand. And a service busy with long work must poll between slices of it (chapter 1, section 1.6; chapter 2, section 2.7), or it cannot answer; the agenda-service and supervisor treat no answer as "unresponsive", never as "failed", and a person decides (ADD chapter 12, section 12.4).

### 7.3.2 Audit is not cognition

The audit-service reads status through signals, out of band, and never publishes what it reads onto the fabric (Volume 5, SVC-AUD-02). No cognitive service consumes instrumentation (ANTI-12). The architectural reason is that the DLA's reasoning must be explainable from the log: if a service's decisions depended on another service's status (its queue depth, its error count), those decisions would depend on something not in the log, and replay would diverge (R11). The design reason is the one Ontology chapter 6, section 6.2.3 gives: the DLA can be fully inspectable by its reviewers without that inspection becoming a channel through which its reasoning is altered.

In PatLang the separation is enforced by where code lives. The status handler reads the service's state and replies; it does not write to the outbox, and nothing in the `react` functions reads status replies. The audit-service's code calls `signal_query` and renders the result for the reviewer console; it publishes only reviewer commands (`LearningFrozen`, `RollbackRequested`, `ReviewerDecisionRecorded`, ...), which are signed events with their own provenance (Volume 5, EVT-ENV-24). A static check in the build flags any `signal_query` call in a service other than the audit-service, the agenda-service (liveness checks only) and the supervisor.

### 7.3.3 Reasoning access

Auditability and reasoning access are independent settings (ADD chapter 11, section 11.7.2). **Auditability**, whether a reviewer can inspect a component's state, is always on. **Reasoning access** is per component: `opaque` means the component's outputs are available to the DLA's own downstream reasoning as labelled model state, which the self model can examine and the phrasing contract may refer to; `transparent` means downstream processing uses the outputs without their being available as a labelled representation, so the DLA "looks through" them rather than at them, in Metzinger's sense. The setting is recorded in the self model's operating state, as a fact an auditor can see.

The program's second half shows the two views. The audit status lists all three components with their settings and states. The reasoning view, which is what the self model offers to the DLA's reasoning and to the phrasing contract (ADD chapter 11, section 11.6, point 2), lists only the opaque components. The audit instrumentation component itself is transparent, which is the default for anything whose only purpose is audit. When the trust-service is reconfigured as transparent, it disappears from the reasoning view and remains in the status reply: the configuration test of ANTI-12 ("a test sets a component to transparent and confirms its `status` reply is still complete", Volume 9, anti-patterns), passed in miniature.

What changes when a component is transparent is what the DLA can say about itself. With the trust-service opaque, a response may say "my trust in this source is low because it was refuted twice this term", since that is labelled model state the DLA can examine. With it transparent, the DLA still uses trust in every decision, but the phrasing contract receives no trust-service state as available for self-reference, so the response cannot claim to have inspected it. The output validator rejects sentences that refer to components not in the reasoning view (ADD chapter 11, section 11.6).

### 7.3.4 Instrumentation from the tick manager

PatLang's guidance for long-running programs is that live progress should come from a central dispatcher that hands out each unit of work, so every phase is covered, rather than from status calls scattered through the code (PatLang `CLAUDE.md`, section 6). The DLA applies it twice. Inside a service, the main loop (chapter 2, section 2.5) is the only place that takes work, so `current_work` is set and cleared there and is always accurate. Across the DLA, the agenda-service hands out every unit of background work, so its `agenda_status` is a complete answer to "what is the DLA doing" (chapter 6, section 6.6). A phase of work that does not pass through either would be invisible to monitoring, which is why every background job, including retention, compaction and snapshots, is an agenda item.

## 7.4 Summary

| Mechanism | Purpose | On failure | Recorded as |
|---|---|---|---|
| `require`/`ensure`/`assert` in DLA code | invariants of correct code | the service halts (exit code 3); supervisor and audit alerted | process exit; `ServiceStopped` with `poison-event` when applicable |
| `contract_holds` facts | evidence that checks ran | not applicable | in-process facts; used by self-tests and reported with checks |
| Validation | decide on input | rejection as data | rejection report or `ProposalRejected` |
| Self-prediction check | learn about the DLA's own behaviour | a failed prediction is a normal result | `SelfPredictionChecked` with `ContractChecked` details; evidence; `TrustObserved` |
| Pluggable check in a world | contain a defect in check code | `["stopped", 3]`; the service continues | `ContractChecked` with `result` `uncheckable` and the message in `detail`; alert |
| Status through signals | out-of-band audit | no answer means unresponsive, not failed | never on the fabric |
| `reasoning_access` | what the DLA can refer to about itself | not applicable | self model operating state |
