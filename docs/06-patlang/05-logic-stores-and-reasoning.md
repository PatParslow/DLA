# Chapter 5: Logic Stores and Reasoning

The DLA's symbolic reasoning lives in PatLang rule stores, one per projection domain (ADD chapter 5, section 5.9; ADR-011). This chapter gives the PatLang form of the rules each store holds, shows how apply functions turn committed events into facts and retract them again, runs contradiction detection, gap detection, goal satisfaction, disclosure policy and participation-mode rules over a small log, rebuilds every store from the log and checks that the answers are unchanged, and measures how the layout of facts decides the cost of an incremental check. It also shows why trust propagation is written as PatLang code over a store rather than as recursive rules.

Chapter 1, section 1.3 gives the mechanics of the solver as the v2 interpreter implements them; the two facts to keep in mind here are that variables are made with `logic_var(name)` (every string in a call is a constant), and that a search deeper than 2,000 rules stops the program.

## 5.1 Stores, owners and contents

| Store | Owner | Facts (from events) | Rules (from code and policy) |
|---|---|---|---|
| `claims` | model-service | `sclaim(Id, Pred, Arg1, Arg2, Polarity)`, `conf(Id, B, D, U)`, `stance(Holder, Claim, Position)`, `exclusive(Pred)` | predicate catalogue; inference rules |
| `contradiction` | reflection-service | (reads `claims`) | `relevant`, `direct`, `exclusive`, `stance_claim`, and the other conflict types of Ontology chapter 3, section 3.6.1 |
| `trust` | trust-service | `rec(Trustor, Trustee, Domain, B, D, U)`, domain relations | domain transfer; no recursive path rules (section 5.5) |
| `goals` | goal-service | `goal(G)`, `cond(G, Claim, Bmin, Umax)` | `met`, `unmet`, `satisfied`, `referenced_by_goal` |
| `discovery` | discovery-service | (reads `claims`, `goals`, `contradiction`) | `gap(Kind, Element)` per gap kind of Ontology chapter 5, section 5.3.1; method preconditions for planning (chapter 6) |
| `community` | community-service | windowed counts: `contributions(P, N)`, `replies_received(P, N)` | participation-mode rules; role signatures |
| `policy` | policy-service | consent, grants, element classes, policy parameters | belief policy, stance inference policy, disclosure rules |

Each store belongs to one service's projection. A store's facts come only from that service's apply functions; its rules come from the service's code (versioned with the build) and, for policy, from policy Claims (versioned in the log). Nothing outside the owning service writes to a store.

Several rules in this chapter range over facts from more than one domain: the discovery-service's gap rules read Claims, goals and contradictions. In a deployment those facts belong to different services. The discovery-service obtains them in one of two ways: by subscribing to the events that create them and keeping its own copy of the facts it needs (which is ordinary projection, since every service may build any projection from events it receives), or by a read-only query whose result it records in the provenance of the decision it bases on it (ADD chapter 6, section 6.6). The demonstration below keeps everything in one process for readability; the rules are the same either way, because `solve_in` takes a list of stores and does not care which service filled each.

## 5.2 From events to facts

### 5.2.1 Representation of a structured Claim

A structured proposition (Ontology chapter 3, section 3.2.1) is a predicate with arguments and a polarity. The `claims` store holds it as a fact `sclaim(Id, Pred, Arg1, Arg2, Polarity)` with a fixed arity of two arguments; unary predicates use `"-"` as the second argument, and predicates of higher arity are held as several facts or as a list-valued argument. A fixed arity keeps every rule that ranges over Claims generic: one `direct` rule detects opposite polarity for every predicate.

`Id` is the Claim's sequence number (an int), not its full identifier string. Sequence numbers are unique within the DLA, compare with `lt` (which the `exclusive` rule uses to report each pair once), and are shorter in memory; the identifier is rebuilt as `<dla-id>/claim/<seq10>` when an answer leaves the store.

Confidence is a separate fact `conf(Id, B, D, U)` with exact rationals, replaced on each `ConfidenceUpdated`. Keeping it separate means a confidence change retracts and adds one small fact rather than rewriting the Claim.

### 5.2.2 Apply functions

The listing below is `stores.patlang`. `add_rules` adds every rule once at start-up, before replay; `apply` is the apply function for the event types the stores react to, written here for compact event tuples `[type, seq, fields...]` rather than full envelopes so that the rules stay in view. In a service, the same function receives the tagged envelope and reads its payload with `cj_get` (chapter 3, section 3.2).

```patlang
# stores.patlang: the DLA's rule stores, filled from events and queried.
include "sl.patlang"

make a function called v takes name returns x
  return logic_var(name)
end

# ---- rules: added once at start, before replay (they are code, versioned) ----
make a function called add_rules returns done
  let con = logic_store_named("contradiction")
  let C1 = v("C1")
  let C2 = v("C2")
  let P = v("P")
  let A = v("A")
  let B = v("B")
  let X = v("X")
  let Y = v("Y")
  let H = v("H")
  let B1 = v("B1")
  let B2 = v("B2")
  let U1 = v("U1")
  let U2 = v("U2")
  # relevance: only Claims with b >= 1/5 take part (Ontology 3.6.2)
  rule_add_to(con, "relevant", [C1], [["conf", [C1, B1, v("D"), U1]], ["ge", [B1, 1/5]]])
  rule_add_to(con, "direct", [C1, C2], [["sclaim", [C1, P, A, B, true]], ["sclaim", [C2, P, A, B, false]], ["relevant", [C1]], ["relevant", [C2]]])
  rule_add_to(con, "exclusive", [C1, C2], [["exclusive", [P]], ["sclaim", [C1, P, A, X, true]], ["sclaim", [C2, P, A, Y, true]], ["lt", [C1, C2]], ["neq", [X, Y]], ["relevant", [C1]], ["relevant", [C2]]])
  rule_add_to(con, "stance_claim", [H, C1, C2], [["stance", [H, C1, "accept"]], ["neq", [H, "self"]], ["sclaim", [C1, P, A, B, true]], ["sclaim", [C2, P, A, B, false]], ["stance", ["self", C2, "accept"]]])

  # discovery: gap detection
  let dis = logic_store_named("discovery")
  let G = v("G")
  let D = v("D")
  let U = v("U")
  rule_add_to(dis, "gap", ["low-confidence", C1], [["referenced_by_goal", [C1, G]], ["conf", [C1, B, D, U]], ["gt", [U, 1/4]]])
  rule_add_to(dis, "gap", ["contested", C1], [["conf", [C1, B, D, U]], ["ge", [B, 3/10]], ["ge", [D, 3/10]]])
  rule_add_to(dis, "gap", ["misconception", C1], [["stance_claim", [H, C1, C2]]])

  # goals: a goal is satisfied when no condition is unmet (negation as failure)
  let gls = logic_store_named("goals")
  let Bmin = v("Bmin")
  let Umax = v("Umax")
  rule_add_to(gls, "met", [C1, Bmin, Umax], [["conf", [C1, B, D, U]], ["ge", [B, Bmin]], ["le", [U, Umax]]])
  rule_add_to(gls, "unmet", [G], [["cond", [G, C1, Bmin, Umax]], ["not", ["met", C1, Bmin, Umax]]])
  rule_add_to(gls, "satisfied", [G], [["goal", [G]], ["not", ["unmet", G]]])
  rule_add_to(gls, "referenced_by_goal", [C1, G], [["cond", [G, C1, Bmin, Umax]]])

  # policy: belief policy, stance inference, disclosure
  let pol = logic_store_named("policy")
  rule_add_to(pol, "belief_threshold", ["accept_b", 7/10], [])
  rule_add_to(pol, "belief_threshold", ["max_u", 1/4], [])
  rule_add_to(pol, "stance_evidence", ["clear_statement", 3, 0], [])
  rule_add_to(pol, "stance_evidence", ["hedged_statement", 1, 0], [])
  let E = v("E")
  let R = v("R")
  let S = v("S")
  let K = v("K")
  rule_add_to(pol, "may_disclose", [E, R], [["class", [E, "public"]], ["peer", [R]], ["kind_of", [E, K]], ["agreement_covers", [R, K]], ["not", ["ephemeral", E]]])
  rule_add_to(pol, "may_disclose", [E, R], [["class", [E, "personal"]], ["data_subject", [E, S]], ["grant", [S, R, K]], ["kind_of", [E, K]], ["not", ["ephemeral", E]], ["peer_trust_ok", [R]]])
  rule_add_to(pol, "peer_trust_ok", [R], [["trust", ["self", R, "integrity", B, D, U]], ["ge", [B, 3/5]], ["le", [U, 3/10]]])
  rule_add_to(pol, "never_disclose", [E, R], [["class", [E, "internal"]], ["peer", [R]]])
  rule_add_to(pol, "never_disclose", [E, R], [["class", [E, "personal"]], ["trust", ["self", R, "integrity", B, D, U]], ["ge", [D, 3/10]]])
  rule_add_to(pol, "disclose", [E, R], [["may_disclose", [E, R]], ["not", ["never_disclose", E, R]]])

  # community: participation mode from counts in a window
  let com = logic_store_named("community")
  let N = v("N")
  let M = v("M")
  rule_add_to(com, "mode", [X, "core"], [["contributions", [X, N]], ["ge", [N, 10]], ["replies_received", [X, M]], ["ge", [M, 5]]])
  rule_add_to(com, "mode", [X, "peripheral"], [["contributions", [X, N]], ["lt", [N, 10]], ["ge", [N, 1]]])
  rule_add_to(com, "mode", [X, "lurking"], [["contributions", [X, 0]]])
  return true
end

# ---- apply functions: one event, as [type, seq, fields...], into the stores ----
make a function called apply takes ev returns done
  let t = ev[0]
  let cl = logic_store_named("claims")
  if t == "ClaimRecorded" then
    # [type, seq, predicate, arg1, arg2, polarity]
    rule_add_to(cl, "sclaim", [ev[1], ev[2], ev[3], ev[4], ev[5]], [])
  elif t == "ConfidenceUpdated" then
    # [type, seq, claim, b, d, u]: the newest opinion replaces the old
    let old = solve_in(cl, "conf", [ev[2], v("B"), v("D"), v("U")])
    let i = 0
    while i < list_len(old) do
      fact_remove_in(cl, "conf", old[i])
      let i = i + 1
    end
    rule_add_to(cl, "conf", [ev[2], ev[3], ev[4], ev[5]], [])
  elif t == "ClaimRetired" then
    let gone = solve_in(cl, "sclaim", [ev[2], v("P"), v("A"), v("B"), v("Q")])
    let k = 0
    while k < list_len(gone) do
      fact_remove_in(cl, "sclaim", gone[k])
      let k = k + 1
    end
  elif (t == "StanceRecorded") or (t == "BeliefCreated") or (t == "BeliefRevised") then
    # [type, seq, holder, claim, position]
    let prior = solve_in(cl, "stance", [ev[2], ev[3], v("Pos")])
    let j = 0
    while j < list_len(prior) do
      fact_remove_in(cl, "stance", prior[j])
      let j = j + 1
    end
    rule_add_to(cl, "stance", [ev[2], ev[3], ev[4]], [])
  elif t == "GoalAdopted" then
    # [type, seq, goal, [[claim, bmin, umax], ...]]
    let gs = logic_store_named("goals")
    rule_add_to(gs, "goal", [ev[2]], [])
    let c = 0
    while c < list_len(ev[3]) do
      rule_add_to(gs, "cond", [ev[2], ev[3][c][0], ev[3][c][1], ev[3][c][2]], [])
      let c = c + 1
    end
  elif t == "SchemaVersionRegistered" then
    rule_add_to(cl, "exclusive", [ev[2]], [])
  end
  return true
end

make a function called all_stores returns stores
  return [logic_store_named("claims"), logic_store_named("contradiction"), logic_store_named("discovery"), logic_store_named("goals")]
end
```

### 5.2.3 Retraction and replacement

Facts are retracted with `fact_remove_in(store, pred, args)`, which takes a ground fact out and reports whether it was there. Each apply function that replaces a value (`ConfidenceUpdated`, a stance revision) first finds the old facts with `solve_in`, removes each, and then adds the new one. `ClaimRetired` removes the Claim's `sclaim` fact; its confidence and stances may stay, because they are harmless without the Claim (every rule that uses them also requires the `sclaim` fact) and because the reviewer's history view needs the retired Claim's last confidence.

A store holds each ground fact once, so applying the same `ClaimRecorded` twice leaves one fact. That property is not relied on for idempotency (the watermark is, chapter 2, section 2.4.3), but it means a defect that applied an event twice would not double-count in the rule layer.

### 5.2.4 Why `SchemaVersionRegistered` adds a catalogue fact

The predicate catalogue (Ontology chapter 3, section 3.2.1) declares, for each predicate, its arity, its argument types and its contradiction specification. Adding a predicate is recorded by `SchemaVersionRegistered` (ADD chapter 5, section 5.9), and the apply function turns the relevant part of the catalogue entry into facts: here, `exclusive(supports_inheritance)` says that a subject has only one value of the second argument. Because the catalogue is in the log, a replay to any past point uses the catalogue in force at that point, and the contradiction rules need never be edited when a predicate is added.

## 5.3 Contradictions, gaps, goals and policy: a run

The demonstration applies sixteen events: a catalogue entry; two exclusive Claims about Java inheritance from the Java Language Specification and from a blog; Ben's misconception and the DLA's accepted correction, with the DLA's Belief and Ben's inferred Stance; the spaced-practice Claim of Ontology chapter 3, section 3.5.2 with the confidence computed in chapter 4, section 4.4 (`242862/959887, 28800/959887, 688225/959887`); a goal that depends on it; and a contested Claim. It then queries every store, applies the investigation's result, applies disclosure and participation rules, rebuilds everything from the log, and retires a Claim.

```patlang
include "stores.patlang"

let log = [
  ["SchemaVersionRegistered", 900, "supports_inheritance"],
  ["ClaimRecorded", 2001, "supports_inheritance", "java-class", "single", true],
  ["ConfidenceUpdated", 2005, 2001, 22/25, 1/50, 1/10],
  ["ClaimRecorded", 2002, "supports_inheritance", "java-class", "multiple", true],
  ["ConfidenceUpdated", 2006, 2002, 3/10, 1/10, 3/5],
  ["ClaimRecorded", 14630, "copies_on_assignment", "java-object-variable", "-", true],
  ["ConfidenceUpdated", 14631, 14630, 1/50, 4/5, 9/50],
  ["ClaimRecorded", 14700, "copies_on_assignment", "java-object-variable", "-", false],
  ["ConfidenceUpdated", 14701, 14700, 9/10, 1/50, 2/25],
  ["BeliefCreated", 14702, "self", 14700, "accept"],
  ["StanceRecorded", 20523, "ben", 14630, "accept"],
  ["ClaimRecorded", 1790, "improves", "spaced-practice", "retention", true],
  ["ConfidenceUpdated", 1834, 1790, 11560537/49579537, 912456/49579537, 37106544/49579537],
  ["GoalAdopted", 1900, "support-revision", [[1790, 7/10, 1/4]]],
  ["ClaimRecorded", 3001, "maintained", "library-x", "-", true],
  ["ConfidenceUpdated", 3002, 3001, 2/5, 7/20, 1/4]
]

make a function called replay_all takes events returns n
  let i = 0
  while i < list_len(events) do
    apply(events[i])
    let i = i + 1
  end
  return i
end

add_rules()
print("applied " + replay_all(log) + " events")
let st = all_stores()
print("direct:       " + solve_in(st, "direct", [v("X"), v("Y")]))
print("exclusive:    " + solve_in(st, "exclusive", [v("X"), v("Y")]))
print("stance-claim: " + solve_in(st, "stance_claim", [v("H"), v("X"), v("Y")]))
print("gaps:         " + solve_in(st, "gap", [v("K"), v("C")]))
print("satisfied:    " + solve_in(st, "satisfied", [v("G")]))

# severity = min(P(member1), P(member2)) x centrality (Ontology 3.6.3)
make a function called projected_of takes claim returns p
  let o = solve_in(logic_store_named("claims"), "conf", [claim, logic_var("B"), logic_var("D"), logic_var("U")])[0]
  return o[1] + (1/2) * o[3]
end
let pair = solve_in(st, "exclusive", [v("X"), v("Y")])[0]
let p1 = projected_of(pair[0])
let p2 = projected_of(pair[1])
let m = p1
if p2 < p1 then
  let m = p2
end
print("severity of " + pair + " with centrality 3/10: " + (m * (3/10)) + " = " + sl_fmt(m * 3/10, 3))

# Evidence arrives: the investigation of Ontology 5.5.4 raises confidence.
apply(["ConfidenceUpdated", 31400, 1790, 786/1000, 5/1000, 209/1000])
print("after ConfidenceUpdated 31400")
print("  gaps:      " + solve_in(st, "gap", [v("K"), v("C")]))
print("  satisfied: " + solve_in(st, "satisfied", [v("G")]))

# Policy: the inferred-stance opinion for one clear statement (Volume 5, 1.12.2)
let ev = solve_in(logic_store_named("policy"), "stance_evidence", ["clear_statement", v("R"), v("S")])[0]
let o = sl_from_evidence(ev[1], ev[2], 2, 1/2)
print("inferred stance from one clear statement: " + o)

# Disclosure (Volume 7, 3.4), default deny
let pol = logic_store_named("policy")
rule_add_to(pol, "peer", ["dla.ben-01"], [])
rule_add_to(pol, "peer", ["dla.reading-cop-01"], [])
rule_add_to(pol, "agreement_covers", ["dla.ben-01", "claim"], [])
rule_add_to(pol, "agreement_covers", ["dla.reading-cop-01", "claim"], [])
rule_add_to(pol, "class", ["claim/2001", "public"], [])
rule_add_to(pol, "kind_of", ["claim/2001", "claim"], [])
rule_add_to(pol, "class", ["claim/40211", "personal"], [])
rule_add_to(pol, "kind_of", ["claim/40211", "claim"], [])
rule_add_to(pol, "data_subject", ["claim/40211", "ama"], [])
rule_add_to(pol, "grant", ["ama", "dla.ben-01", "claim"], [])
rule_add_to(pol, "grant", ["ama", "dla.reading-cop-01", "claim"], [])
rule_add_to(pol, "class", ["claim/40300", "internal"], [])
rule_add_to(pol, "trust", ["self", "dla.ben-01", "integrity", 2/3, 1/6, 1/6], [])
rule_add_to(pol, "trust", ["self", "dla.reading-cop-01", "integrity", 1/2, 7/20, 3/20], [])
print("disclose:     " + solve_in(pol, "disclose", [v("E"), v("R")]))
print("never:        " + solve_in(pol, "never_disclose", [v("E"), v("R")]))

# Community participation modes
let com = logic_store_named("community")
rule_add_to(com, "contributions", ["ama", 14], [])
rule_add_to(com, "replies_received", ["ama", 9], [])
rule_add_to(com, "contributions", ["ben", 3], [])
rule_add_to(com, "contributions", ["dara", 0], [])
print("modes:        " + solve_in(com, "mode", [v("X"), v("M")]))

# Rebuild from the log: drop every store, replay, ask again.
let before = "" + solve_in(st, "gap", [v("K"), v("C")]) + solve_in(st, "exclusive", [v("X"), v("Y")])
store_delete("claims")
store_delete("goals")
store_delete("contradiction")
store_delete("discovery")
store_delete("policy")
store_delete("community")
add_rules()
replay_all(list_push(log, ["ConfidenceUpdated", 31400, 1790, 786/1000, 5/1000, 209/1000]))
let st2 = all_stores()
let after = "" + solve_in(st2, "gap", [v("K"), v("C")]) + solve_in(st2, "exclusive", [v("X"), v("Y")])
print("rebuilt answers identical: " + (before == after))

# Retirement removes the fact; the contradiction goes with it
apply(["ClaimRetired", 40001, 2002])
print("exclusive after retiring 2002: " + solve_in(st2, "exclusive", [v("X"), v("Y")]))
```

Output:

```
applied 16 events
direct:       []
exclusive:    [[2001, 2002]]
stance-claim: [[ben, 14630, 14700]]
gaps:         [[low-confidence, 1790], [contested, 3001], [misconception, 14630]]
satisfied:    []
severity of [2001, 2002] with centrality 3/10: 9/50 = 0.180
after ConfidenceUpdated 31400
  gaps:      [[contested, 3001], [misconception, 14630]]
  satisfied: [[support-revision]]
inferred stance from one clear statement: [3/5, 0, 2/5, 1/2]
disclose:     [[claim/2001, dla.ben-01], [claim/2001, dla.reading-cop-01], [claim/40211, dla.ben-01]]
never:        [[claim/40300, dla.ben-01], [claim/40300, dla.reading-cop-01], [claim/40211, dla.reading-cop-01]]
modes:        [[ama, core], [ben, peripheral], [dara, lurking]]
rebuilt answers identical: true
exclusive after retiring 2002: []
```

The following sections read the output store by store.

## 5.4 Contradiction rules

### 5.4.1 Relevance

Ontology chapter 3, section 3.6.2 restricts detection to Claims with confidence above a minimum relevance threshold (`b ≥ 0.2`). The `relevant` rule encodes it, and `direct` and `exclusive` require both members to be relevant. That is why `direct` is empty: Ben's Claim 14630 ("assigning one object variable to another copies the object", polarity true) and the specification's Claim 14700 (the same proposition, polarity false) are opposite, but 14630 has `b = 1/50`. The DLA has recorded that Ben asserted it and has evidence against it; a contradiction between a Claim the DLA has every reason to reject and one it accepts is not a conflict in its knowledge model. It is, however, a conflict in Ben's learner model, which the next rule catches.

### 5.4.2 Exclusive values

`exclusive(2001, 2002)`: the specification says Java classes support single inheritance only, a blog says multiple. The predicate is declared exclusive in its second argument, both Claims pass the relevance threshold (`b = 22/25` and `b = 3/10`), and `lt` reports the pair once with the lower identifier first. The values must differ (`neq`); two Claims asserting the same value are corroboration, not conflict.

The severity is computed in PatLang code, not in a rule, because it needs arithmetic over several facts and a minimum. With projected probabilities `P(2001) = 22/25 + (1/2)(1/10) = 93/100` and `P(2002) = 3/10 + (1/2)(3/5) = 3/5`, and a centrality of `3/10` (the fraction of active goals, investigations and learner models that reference either member, which the reflection-service counts from its indexes), the severity is `min(93/100, 3/5) × 3/10 = 9/50`, exactly 0.18 (Ontology chapter 3, section 3.6.3). The reflection-service records the Contradiction with `ContradictionDetected`, carrying the rule name `exclusive` as `detected_by_rule`, the severity and an explanation record in the payload (Volume 5, EVT-TYP-15).

### 5.4.3 Stance against Claim

`stance_claim(ben, 14630, 14700)`: Ben accepts a Claim whose proposition is the opposite of one the DLA accepts. This is the structural signature of a misconception (Ontology chapter 3, section 3.6.1), and it does not apply the relevance threshold to Ben's Claim, because what matters is Ben's position on it, not its confidence. The rule excludes the DLA itself as holder (`neq(H, "self")`), so the DLA's own Beliefs are compared with Claims by `direct` and `exclusive` only.

### 5.4.4 The other conflict types

The remaining types of Ontology chapter 3, section 3.6.1 have the same shape. **Stance-stance** conflict is `stance_claim` with a second person's Stance in place of the DLA's Belief. **Prediction-outcome** conflict compares a Claim of modality `prediction` with a later `report` Claim on the same subject; for self-predictions the reflection-service does this in code (chapter 7). **Temporal** conflict adds validity intervals to the `sclaim` fact and requires overlapping intervals with `le`/`ge`. **Inferential** conflict applies the inference rules of the `claims` store first and then `direct` to the derived facts; since a derived fact can feed another derivation, inference rules over Claims must be checked for cycles before they are added (section 5.6).

Text-only Claims take no part in any rule. Candidate pairs among them are found by shared subjects and domain, judged by a language model through the broker, and enter as `ContradictionProposed` at hypothesis strength; the reflection-service confirms or rejects each against the structured evidence (Ontology chapter 3, section 3.6.2; chapter 8 of this volume).

## 5.5 Trust in the store, propagation in code

The `trust` store holds recommender relations as facts, `rec(Trustor, Trustee, Domain, B, D, U)`. Chapter 4, section 4.5.2 showed that a recursive `reach` rule over such facts can exceed the solver's depth limit on a graph with a cycle and stop the service. The trust-service therefore enumerates paths in PatLang code with a visited list and a hop limit, using the store only for the one-step lookup "out-edges of X in domain D", which is a first-argument-indexed solve.

```patlang
include "sl.patlang"
# Bounded, cycle-safe path enumeration over recommender facts in the trust store.
make a function called out_edges takes t, from, domain returns xs
  return solve_in(t, "rec", [from, logic_var("Y"), domain, logic_var("B"), logic_var("D"), logic_var("U")])
end

make a function called paths takes t, from, to, domain, limit, visited returns found
  let found = []
  if list_len(visited) > limit then
    return found
  end
  let es = out_edges(t, from, domain)
  let i = 0
  while i < list_len(es) do
    let e = es[i]
    let nxt = e[1]
    let seen = false
    let j = 0
    while j < list_len(visited) do
      if visited[j] == nxt then
        let seen = true
      end
      let j = j + 1
    end
    if not seen then
      let op = sl_opinion(e[3], e[4], e[5], 1/2)
      if nxt == to then
        let found = list_push(found, [list_push(visited, nxt), [op]])
      else
        let deeper = paths(t, nxt, to, domain, limit, list_push(visited, nxt))
        let k = 0
        while k < list_len(deeper) do
          let chain = [op]
          let m = 0
          while m < list_len(deeper[k][1]) do
            let chain = list_push(chain, deeper[k][1][m])
            let m = m + 1
          end
          let found = list_push(found, [deeper[k][0], chain])
          let k = k + 1
        end
      end
    end
    let i = i + 1
  end
  return found
end

# Fold a path's opinions by discounting, from the trustee back to the trustor;
# each intermediary after the first adds the path-length discount (4/5, 0, 1/5).
make a function called path_opinion takes ops returns o
  let o = ops[list_len(ops) - 1]
  let i = list_len(ops) - 2
  while i >= 0 do
    let o = sl_discount(ops[i], o)
    let i = i - 1
  end
  let extra = list_len(ops) - 2
  while extra > 0 do
    let o = sl_discount(sl_opinion(4/5, 0, 1/5, 1/2), o)
    let extra = extra - 1
  end
  return o
end

let t = logic_store_named("trust")
rule_add_to(t, "rec", ["dla", "sam", "recursion", 4/5, 1/20, 3/20], [])
rule_add_to(t, "rec", ["sam", "dara", "recursion", 7/10, 1/10, 1/5], [])
rule_add_to(t, "rec", ["dla", "ama", "recursion", 1/2, 1/10, 2/5], [])
rule_add_to(t, "rec", ["ama", "dara", "recursion", 4/5, 0, 1/5], [])
rule_add_to(t, "rec", ["sam", "ama", "recursion", 3/5, 1/10, 3/10], [])
rule_add_to(t, "rec", ["ama", "sam", "recursion", 3/5, 1/10, 3/10], [])
let ps = paths(t, "dla", "dara", "recursion", 3, ["dla"])
let i = 0
while i < list_len(ps) do
  print(str_join(ps[i][0], " > ") + "  " + sl_show(path_opinion(ps[i][1])))
  let i = i + 1
end
print("no path to eli: " + paths(t, "dla", "eli", "recursion", 3, ["dla"]))
```

Output:

```
dla > sam > dara  (0.560, 0.080, 0.360; 0.500)
dla > sam > ama > dara  (0.307, 0.000, 0.693; 0.500)
dla > ama > dara  (0.400, 0.000, 0.600; 0.500)
dla > ama > sam > dara  (0.168, 0.024, 0.808; 0.500)
no path to eli: []
```

The graph contains the cycle Sam ↔ Ama that stopped the recursive rule in chapter 4. The code finds all four acyclic paths to Dara of at most three hops, and answers the query for Eli, who has no path, with an empty list instead of stopping. The two-hop paths reproduce Ontology chapter 4, section 4.6.3's path values `(0.56, 0.08, 0.36)` and `(0.40, 0, 0.60)`. The three-hop paths are weaker, both because they are discounted at one more hop and because each carries the path-length discount `(0.8, 0, 0.2)` for its second intermediary (Ontology chapter 4, section 4.6.2: a path with a single intermediary has no path-length discount).

The combination step is then as chapter 4 describes: paths that share an intermediary are not independent evidence, so only the best of them (by projected probability) is kept, and the independent survivors are fused cumulatively (Ontology chapter 4, section 4.6.3). The two three-hop paths each pass through both Sam and Ama, so they add nothing independent of the two-hop paths; the two-hop paths share no intermediary, and fusing them gives chapter 4's `(20/31, 2/31, 9/31)`.

The search costs at most `deg³` path extensions per query, which at the reference scale is small; the trust-service caches propagated opinions per key and invalidates a cached value when any relation on one of its paths changes (Ontology chapter 6, section 6.5). Cycle-safe recursion in the solver itself (tabling) would allow the rule form; it is GAP-23.

## 5.6 Gap rules

The `discovery` store's `gap` rules turn conditions into Gaps (Ontology chapter 5, section 5.3.1; ADD chapter 8, section 8.3.1). The run found three:

- **low-confidence 1790**: the spaced-practice Claim is referenced by the adopted goal `support-revision` and its uncertainty `37106544/49579537 ≈ 0.748` exceeds the threshold `1/4`;
- **contested 3001**: a Claim with `b = 2/5 ≥ 3/10` and `d = 7/20 ≥ 3/10`, "substantial belief and disbelief mass";
- **misconception 14630**: from the stance-claim contradiction.

After `ConfidenceUpdated` 31400 applies the investigation's result (`(0.786, 0.005, 0.209)`, chapter 4, section 4.4), the low-confidence gap is gone: the rule no longer holds. The discovery-service learns this by re-running the rule for the Claim whose confidence changed, which is a query with the Claim's identifier bound, and emits `GapResolved` with the event that resolved it. A Gap is an element with a life of its own (it has salience, investigations and a resolution); the rule decides whether the *condition* holds, and the discovery-service's apply and react functions decide what that means for the Gap element.

Gap rules for the other kinds follow the same pattern: `missing-claim` uses `not` over a goal's conditions with no matching `sclaim`; `learner-prerequisite` joins a learner's adopted goal, the prerequisite relation in the concept graph and the learner's competence Claims; `coverage` counts Claims per Concept in code (counting is not a rule operation), then asserts a fact the rule reads.

Inference rules over Claims (in the `claims` store) are the one place where recursion over data is tempting, for example the transitivity of a prerequisite relation. Each such rule is admitted only after the catalogue checks that the relation it recurses over is declared acyclic (the concept graph's prerequisite relation is, by validation at `RelationshipChanged`); otherwise the closure is computed in code as in section 5.5.

## 5.7 Goals: satisfaction by negation as failure

A goal is satisfied when all its desired-state conditions are met (Ontology chapter 5, section 5.1.2). "All" is expressed with two negations, as is usual in logic programming: a goal is `unmet` if some condition is `not met`, and `satisfied` if it is a goal and `not unmet`. Before the investigation, `support-revision` requires `b ≥ 7/10` and `u ≤ 1/4` for Claim 1790, which has `b ≈ 0.253`, so it is unmet and not satisfied. After `ConfidenceUpdated` 31400 it is satisfied, and the goal-service emits `GoalSatisfied` (ADD chapter 8, section 8.2.2).

The solver's rule for `not` matters here: a variable that is unbound inside `not` and used by a later goal stops the program (values-and-memory specification, section 1.13), because the answer would depend on goal order. In `unmet`, the variables `C1`, `Bmin` and `Umax` are bound by `cond` before the `not`, and nothing after the `not` uses a variable only it could bind, so the rule is safe. Every rule with `not` in the DLA's stores is written with its variables bound first, and the rule-loading code checks this with a test query at start-up.

## 5.8 Policy rules

### 5.8.1 Thresholds and inference policy as facts

The belief policy thresholds (`accept` when `b ≥ 0.7` and `u ≤ 0.25`; Ontology chapter 3, section 3.3.2) and the identity-service's stance inference policy are facts in the `policy` store, loaded from policy Claims, so they can be read by rules and by code and changed only by recorded policy revisions. The stance inference policy gives evidence weights for an inferred stance by the kind of statement it was inferred from: one clear statement counts as `r = 3, s = 0`, a hedged one as `r = 1, s = 0`. With the prior weight `W = 2`, one clear statement gives `(3/5, 0, 2/5)`, which is the opinion of Ben's inferred stance in Volume 5, chapter 1, section 1.12.2 and the rule that example refers to. A hedged statement gives `(1/3, 0, 2/3)`.

### 5.8.2 Disclosure

Volume 7, chapter 3, section 3.4 states the disclosure rules in logic notation and defers their PatLang form to this volume. The run implements the public-data rule, the personal-data rule with a grant and the peer-trust safeguard, both `never_disclose` rules, and `disclose` as "may and not never". The thresholds are Volume 7's: integrity trust `b ≥ 0.6` and `u ≤ 0.3` for `peer_trust_ok`, and `d ≥ 0.3` for `never_disclose`. (The benevolence conjunct of Volume 7's `peer_trust_ok` is a second `trust` goal of the same shape and is left out to keep the listing short.)

The results show the properties Volume 7 argues for:

- the public Claim 2001 may go to both peers with agreements covering Claims;
- Ama's personal Claim 40211 may go to `dla.ben-01`, for which Ama has a grant and in which the DLA's integrity trust is `(2/3, 1/6, 1/6)`;
- it may not go to `dla.reading-cop-01` even though Ama granted it, because the DLA's integrity trust in that peer is `(1/2, 7/20, 3/20)`: `b` is below 0.6, so `peer_trust_ok` fails, and `d ≥ 0.3`, so `never_disclose` holds. A grant is necessary for personal data and never sufficient on its own;
- the internal Claim 40300 never goes to any peer;
- anything with no rule permitting it is refused, because `disclose` holds only where a `may_disclose` rule succeeds. This is default deny by construction, not by a final catch-all rule.

In a deployment, the `trust` facts the policy rules read are not stored in the policy store: the policy-service asks the trust-service with the `trust` query and records the answer and its `as_of` in the decision's provenance (Volume 5, chapter 9). The rule form is the same; the facts are asserted for the duration of the decision.

## 5.9 Rebuilding, determinism and cost

### 5.9.1 Rebuilding from the log

The run deleted every store with `store_delete`, re-added the rules, replayed the same seventeen events and compared the answers to the gap and contradiction queries with those before: identical. The same holds for any replay, because apply functions are deterministic and the solver returns solutions in a defined order (stores in the order listed, rules within a store in the order added). That order is itself a consequence of replay order, so a rebuilt store yields its answers in the same order as the live one; the services nevertheless never depend on answer order for decisions, sorting where order matters.

Rule stores live in memory. PatLang has no call that serialises a store or loads one from a file, so a store is rebuilt by replay or loaded from a snapshot part that lists its facts (chapter 3, section 3.10). This is GAP-20.

### 5.9.2 Retirement

Retiring Claim 2002 removes its `sclaim` fact, and the exclusive contradiction disappears from the query. The Contradiction element recorded earlier does not disappear: it is an element with its own history, and the reflection-service resolves it (`ContradictionResolved` with resolution `one_rejected` and the retirement as rationale) when its condition no longer holds.

### 5.9.3 The layout of facts decides the cost

A goal whose first argument is bound looks only at the matching rules; one whose first argument is unbound scans the predicate. The `exclusive` rule above, asked for the conflicts of one new Claim, binds the new Claim's identifier, finds its predicate and subject, and then needs every Claim with that predicate and subject. With facts keyed by identifier, that second lookup has an unbound first argument and scans every Claim. The program below measures one incremental check against `n` stored Claims with two layouts: facts keyed by identifier only, and the same facts also indexed by subject first.

```patlang
# Incremental contradiction check for one new Claim, against n stored Claims.
make a function called setup takes n returns s
  let s = logic_store_new()
  let C1 = logic_var("C1")
  let C2 = logic_var("C2")
  let P = logic_var("P")
  let A = logic_var("A")
  let X = logic_var("X")
  let Y = logic_var("Y")
  rule_add_to(s, "exclusive", ["value_of"], [])
  # form 1: claims keyed by id
  rule_add_to(s, "excl1", [C1, C2], [["sclaim", [C1, P, A, X]], ["exclusive", [P]], ["sclaim", [C2, P, A, Y]], ["neq", [X, Y]]])
  # form 2: the same facts also indexed by subject first
  rule_add_to(s, "excl2", [C1, C2], [["sclaim", [C1, P, A, X]], ["exclusive", [P]], ["by_subject", [A, P, C2, Y]], ["neq", [X, Y]]])
  let i = 0
  while i < n do
    rule_add_to(s, "sclaim", [i, "value_of", "thing-" + i, "v"], [])
    rule_add_to(s, "by_subject", ["thing-" + i, "value_of", i, "v"], [])
    let i = i + 1
  end
  rule_add_to(s, "sclaim", [n, "value_of", "thing-7", "w"], [])
  rule_add_to(s, "by_subject", ["thing-7", "value_of", n, "w"], [])
  return s
end

let sizes = [1000, 2000, 4000, 8000]
let i = 0
while i < list_len(sizes) do
  let n = sizes[i]
  let s = setup(n)
  let t0 = clock_ms()
  let k = 0
  while k < 20 do
    let r1 = solve_in(s, "excl1", [n, logic_var("C")])
    let k = k + 1
  end
  let t1 = clock_ms()
  let k = 0
  while k < 20 do
    let r2 = solve_in(s, "excl2", [n, logic_var("C")])
    let k = k + 1
  end
  let t2 = clock_ms()
  print("n=" + n + "  by id: " + r1 + " " + ((t1 - t0) / 20) + " ms/check   by subject: " + r2 + " " + ((t2 - t1) / 20) + " ms/check")
  let i = i + 1
end
```

Output:

```
n=1000  by id: [[1000, 7]] 23/20 ms/check   by subject: [[1000, 7]] 1/5 ms/check
n=2000  by id: [[2000, 7]] 43/20 ms/check   by subject: [[2000, 7]] 1/10 ms/check
n=4000  by id: [[4000, 7]] 89/20 ms/check   by subject: [[4000, 7]] 3/20 ms/check
n=8000  by id: [[8000, 7]] 163/20 ms/check   by subject: [[8000, 7]] 1/10 ms/check
```

Keyed by identifier, the check costs 1.15, 2.15, 4.45 and 8.15 ms: linear in the number of stored Claims, which makes a sweep over all new Claims quadratic. Indexed by subject, it costs between 0.1 and 0.2 ms at every size: constant. (The times are means over twenty checks, printed as exact rationals because the division of two integers gives one.) At the reference scale of 250,000 active Claims (ADD chapter 4, section 4.3), the first layout would cost about a quarter of a second per check and over half a day for a nightly sweep of 200,000 changed Claims; the second costs well under a second per thousand checks.

The `claims` store therefore keeps each structured Claim twice, as `sclaim(Id, ...)` for lookups by identifier and as `by_subject(Subject, Pred, Id, Value)` for contradiction and gap rules, both maintained by the same apply function. Every rule is reviewed for the binding of its goals' first arguments, and every rule used on a hot path has a benchmark at four sizes in the service's test suite. The cost is memory: at 250,000 Claims, two facts each of a few short strings and integers is tens of megabytes, which the projection budget of ADD chapter 12 allows.

## 5.10 Summary

| Concern | PatLang form | Section |
|---|---|---|
| Claims, confidence, stances | facts in `claims`, replaced on update with `fact_remove_in` | 5.2 |
| Contradictions | rules in `contradiction` over `claims`, relevance threshold, `lt`/`neq` | 5.4 |
| Severity | PatLang code over facts | 5.4.2 |
| Trust propagation | bounded, visited-list search in code; one-step lookups in `trust` | 5.5 |
| Gaps | rules in `discovery`; Gap elements managed by the service | 5.6 |
| Goal satisfaction | double negation with `not`, variables bound first | 5.7 |
| Belief, inference and disclosure policy | facts and rules in `policy`; default deny | 5.8 |
| Participation modes | rules over windowed counts in `community` | 5.3 |
| Rebuild | rules from code, facts by replay or snapshot; identical answers | 5.9.1 |
| Cost | first-argument indexing; subject-first secondary facts | 5.9.3 |
