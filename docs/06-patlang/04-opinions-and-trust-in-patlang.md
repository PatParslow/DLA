# Chapter 4: Opinions and Trust in PatLang

This chapter gives the PatLang implementation of the opinion arithmetic defined in Ontology chapter 1 (sections 1.4 and 1.5) and used by the confidence algorithm (Ontology chapter 3, section 3.5) and the trust calculus (Ontology chapter 4). It shows that PatLang's exact rationals meet the determinism requirement of ADR-018, gives one small library (`sl.patlang`) holding every operator, and reproduces the worked examples of Ontology chapters 1, 3, 4 and 5 with real program output. Every program in this chapter was run with `D:/PatLang/self_hosting/build/v2_interp.exe FILE.patlang < /dev/null` on the v2 toolchain, and the output shown is what it printed.

## 4.1 Why PatLang's numbers suit opinions

Opinions are computed by the trust-service, the model-service, the reflection-service and the goal-service, and every one of those computations must give the same answer when the log is replayed on another machine, on another day, after a projection rebuild (conventions section 4; ADR-018). Floating-point arithmetic cannot promise that: the result of a chain of multiplications and divisions depends on evaluation order and, in principle, on the platform's handling of rounding. A replay that reorders two fusions could then move a Claim across a belief threshold and change what the DLA tells a learner. Exact arithmetic removes the question.

PatLang's numeric tower gives exactly what is needed without a library. An `int` is 64 bits and overflows into a `bigint` rather than wrapping; dividing two integers gives a `rational` when the result is not whole, and an `int` when it is; rationals are always held in lowest terms, so equality is structural. The following program checks each of these properties.

```patlang
let x = 22/7
print(rational_num(x))
print(rational_den(x))
print(floor(x))
print(type_of(floor(x)))
print(rational_floor(x))
print(floor(0 - x))
print(numeric_kind(x))
print(x * 7)
print(type_of(x*7))
print(pow(998/1000, 3))
print(pow(2, 64) * pow(3, 40))
print(type_of(pow(2,64)))
print(x < 4)
print(1/3 == 2/6)
print(round(5/2))
print(to_s(3/4))
print(to_num("3/4"))
print(type_of(to_num("3/4")))
print(to_num("0.5"))
print(type_of(to_num("0.5")))
```

Output:

```
22
7
3
int
3
-4
rational
22
int
124251499/125000000
224269343257001716702690972139746492416
bigint
true
true
3
3/4
3/4
rational
0.5
float
```

Several consequences for the DLA follow directly from this output.

**Rationals print and parse in `n/d` form.** `to_s(3/4)` gives `3/4` and `to_num("3/4")` gives back the rational. This is the representation the event log uses for opinion components and evidence weights: they are carried in canonical JSON as strings such as `"242862/959887"` (chapter 3, section 3.3). JSON numbers are kept for integers only, because `to_num("0.5")` gives a `float`, and a float in an event payload would reintroduce exactly the platform dependence that exact arithmetic exists to remove. The interface contract in Volume 5 therefore forbids non-integer JSON numbers in envelopes and payloads; a service that receives one rejects the event at validation.

**`round` is not the rounding the ontology needs.** `round(5/2)` gives `3`: PatLang rounds halves away from zero. Ontology chapter 1, section 1.5.6 requires round-half-to-even for quantisation, so `sl.patlang` defines its own `sl_round_half_even` on top of `floor`, which is exact on rationals. This matters only at exact ties, which are rare in practice but occur systematically in some cases (an evidence weight of exactly 2.5 millionths), and a systematic bias at ties is exactly the kind of drift that accumulates over years of daily decay.

**`rational_num` and `rational_den` accept rationals only.** Calling `rational_num(5)` stops the program with a contract violation (`value_class(r) == 5`). Code that inspects the parts of a number must first test `type_of(x) == "rational"`. The library avoids needing the parts except in display code.

**Comparison is exact.** `x < 4` and `1/3 == 2/6` behave as mathematics says. Belief-policy thresholds (`b ≥ 0.7`, `u ≤ 0.25`, Ontology chapter 3, section 3.3.2) are written as rationals (`7/10`, `1/4`) and compared without any tolerance constant.

## 4.2 The opinion library

An opinion `(b, d, u; a)` is represented as the PatLang list `[b, d, u, a]`, and an evidence pair `(r, s)` as `[r, s]`. A list is a value in PatLang (TUTORIAL section 3, "Lists and strings"): passing an opinion to a function never lets the callee alter the caller's copy, which is the right semantics for a value that is computed, compared and stored, never mutated in place. A class with named fields was considered and rejected for the core representation: opinions are created in very large numbers during replay (one per Evidence item per recomputation), and an object has identity, which an opinion should not have. Where an opinion is a field of a larger element (a Trust relation, a Claim's confidence) it sits inside that element's object or list.

The library uses the prefix `sl_` (subjective logic). The obvious prefix `op_` is taken: the v2 runtime defines `op_add`, `op_mul`, `op_div` and the other operator functions, and a user function of the same name would shadow them.

```patlang
# sl.patlang: subjective-logic opinions on exact rationals.
# An opinion is the list [b, d, u, a]; evidence weights are [r, s].

# ---- exact rounding and display ----

# Round half to even: the nearest integer, ties to the even one.
make a function called sl_round_half_even takes x returns n
  let f = floor(x)
  let diff = x - f
  if diff > 1/2 then
    return f + 1
  end
  if diff < 1/2 then
    return f
  end
  if (f % 2) == 0 then
    return f
  end
  return f + 1
end

# Quantise to a multiple of 1/1,000,000 (Ontology 1.5.6).
make a function called sl_quantise takes x returns q
  return sl_round_half_even(x * 1000000) / 1000000
end

# A decimal string with `places` digits, rounded half to even.
make a function called sl_fmt takes x, places returns s
  let scale = pow(10, places)
  let neg = x < 0
  let m = x
  if neg then
    let m = 0 - x
  end
  let n = sl_round_half_even(m * scale)
  let whole = floor(n / scale)
  let frac = n - whole * scale
  let fs = "" + frac
  while str_len(fs) < places do
    let fs = "0" + fs
  end
  let out = "" + whole
  if places > 0 then
    let out = out + "." + fs
  end
  if neg and (n != 0) then
    let out = "-" + out
  end
  return out
end

make a function called sl_show takes o returns s
  return "(" + sl_fmt(o[0], 3) + ", " + sl_fmt(o[1], 3) + ", " + sl_fmt(o[2], 3) + "; " + sl_fmt(o[3], 3) + ")"
end

# ---- construction and invariants ----

make a function called sl_opinion takes b, d, u, a returns o
  require (b >= 0) and (d >= 0) and (u > 0)
  require (b + d + u) == 1
  require (a > 0) and (a < 1)
  return [b, d, u, a]
end

# Evidence weights to an opinion, prior weight w (Ontology 1.4.2).
make a function called sl_from_evidence takes r, s, w, a returns o
  require (r >= 0) and (s >= 0) and (w > 0)
  let t = r + s + w
  let o = [r / t, s / t, w / t, a]
  ensure (o[0] + o[1] + o[2]) == 1
  return o
end

# An opinion back to evidence weights [r, s] (needs u > 0).
make a function called sl_to_evidence takes o, w returns ev
  require o[2] > 0
  return [w * o[0] / o[2], w * o[1] / o[2]]
end

make a function called sl_projected takes o returns p
  return o[0] + o[3] * o[2]
end

# ---- operators ----

# Uncertainty-favouring discount: trust t in the source, the source's opinion o.
make a function called sl_discount takes t, o returns r
  let res = [t[0] * o[0], t[0] * o[1], t[1] + t[2] + t[0] * o[2], o[3]]
  ensure (res[0] + res[1] + res[2]) == 1
  return res
end

# Cumulative fusion of two opinions on independent evidence (opinion form).
make a function called sl_cumulative takes o1, o2 returns r
  let k = o1[2] + o2[2] - o1[2] * o2[2]
  require k > 0
  let res = [(o1[0] * o2[2] + o2[0] * o1[2]) / k, (o1[1] * o2[2] + o2[1] * o1[2]) / k, (o1[2] * o2[2]) / k, o1[3]]
  ensure (res[0] + res[1] + res[2]) == 1
  return res
end

# Averaging fusion of two opinions that may share evidence.
make a function called sl_averaging takes o1, o2 returns r
  let k = o1[2] + o2[2]
  require k > 0
  let res = [(o1[0] * o2[2] + o2[0] * o1[2]) / k, (o1[1] * o2[2] + o2[1] * o1[2]) / k, (2 * o1[2] * o2[2]) / k, o1[3]]
  ensure (res[0] + res[1] + res[2]) == 1
  return res
end

# Cumulative fusion of a list of opinions, in evidence space.
make a function called sl_cumulative_all takes ops, w returns o
  let r = 0
  let s = 0
  let i = 0
  while i < list_len(ops) do
    let ev = sl_to_evidence(ops[i], w)
    let r = r + ev[0]
    let s = s + ev[1]
    let i = i + 1
  end
  return sl_from_evidence(r, s, w, ops[0][3])
end

# Decay evidence weights by k per period over n whole periods.
make a function called sl_decay takes ev, k, n returns out
  require (k > 0) and (k <= 1) and (n >= 0)
  let f = pow(k, n)
  return [ev[0] * f, ev[1] * f]
end

# Quantise stored weights, then bound r + s by proportional scaling.
make a function called sl_store_weights takes ev returns out
  let r = sl_quantise(ev[0])
  let s = sl_quantise(ev[1])
  let cap = 1000000
  if (r + s) > cap then
    let scale = cap / (r + s)
    let r = sl_quantise(r * scale)
    let s = sl_quantise(s * scale)
  end
  return [r, s]
end
```

### 4.2.1 Contracts as invariants, not as data checks

Every constructor and operator carries `require` and `ensure` clauses. The `ensure (res[0] + res[1] + res[2]) == 1` clause after each operator is the executable form of invariant 3 of Ontology chapter 1, section 1.11 ("every opinion has `b + d + u = 1`"). With rationals it is an exact test: there is no epsilon to choose, and a defect in an operator (a sign error, a wrong term) fails it on the first call that exercises the defect.

These contracts guard the arithmetic, not the data. A failing `require` or `ensure` stops the whole PatLang program with exit code 3 (TUTORIAL section 4, "Design by contract"); PatLang has no exception handling. A service must therefore never feed unvalidated input to a contracted operator. Validation of incoming data (an opinion in a `TrustAssigned` payload with `u < 0.1`, a negative evidence weight in a malformed event) happens in the service's validation step, which rejects the event as data (`ProposalRejected`, or rejection at the sequencer) without calling the operator. The operator's contracts then hold by construction, and a violation means a programming defect, which is the right moment for a service to stop and be restarted by its supervisor. Chapter 7 develops this distinction for self-predictions, where the same rule applies: a prediction that turns out false is a result to record, not a contract failure.

The `require u > 0` in `sl_opinion` encodes "no dogmatic opinions" (Ontology chapter 1, section 1.4.3). Because every opinion the DLA stores is built from finite evidence with `W = 2`, or assigned with `u ≥ 0.1`, the precondition cannot fail on valid data; it would fail only if code constructed an opinion by hand with `u = 0`.

### 4.2.2 Where each operator is used

| Operator | Function | Used by | Ontology reference |
|---|---|---|---|
| Evidence to opinion | `sl_from_evidence` | every service that holds evidence counts | 1.4.2 |
| Opinion to evidence | `sl_to_evidence` | fusion in evidence space; converting assigned trust to weights | 1.4.2, 4.6.6 |
| Projected probability | `sl_projected` | ordering candidates (never stored) | 1.4.1, 1.5.7 |
| Discount | `sl_discount` | confidence (source and method trust); propagation hops; domain transfer; gating | 1.5.3, 3.5.1, 4.4.2, 4.6.2, 4.9 |
| Cumulative fusion | `sl_cumulative`, `sl_cumulative_all` | independent evidence groups; independent propagation paths; direct with propagated trust | 1.5.4, 3.5.1, 4.6.3 |
| Averaging fusion | `sl_averaging` | evidence within one independence group | 1.5.5, 3.5.1 |
| Decay | `sl_decay` | trust review; confidence review of decaying classifications | 1.5.2 |
| Quantisation and bound | `sl_store_weights` | every stored evidence weight | 1.5.6 |

The opinion-form and evidence-space forms of cumulative fusion are mathematically equal for opinions sharing `W`, and section 4.5 checks this on the trust propagation example. The services use the evidence-space form because it extends directly to the weighted aggregation of the calculus (`r = Σ wᵢ·rᵢ`) and because stored weights are what quantisation applies to.

## 4.3 Evidence counts and discounting: Ontology chapter 1

Ontology chapter 1, section 1.4.2 works through a learner, Ben, who answers four questions on Java interfaces correctly and one incorrectly, then twenty correctly and five incorrectly. Section 1.5.3 discounts Rowan's opinion by the DLA's trust in Rowan.

```patlang
include "sl.patlang"

# Ontology 1.4.2: Ben answers 4 right, 1 wrong; then 20 right, 5 wrong.
let ben = sl_from_evidence(4, 1, 2, 1/2)
print("ben after 5:  " + ben[0] + " " + ben[1] + " " + ben[2] + "  P=" + sl_projected(ben))
print("  as decimals " + sl_show(ben) + "  P=" + sl_fmt(sl_projected(ben), 3))
let ben2 = sl_from_evidence(20, 5, 2, 1/2)
print("ben after 25: " + ben2[0] + " " + ben2[1] + " " + ben2[2] + "  P=" + sl_projected(ben2))
print("  as decimals " + sl_show(ben2) + "  P=" + sl_fmt(sl_projected(ben2), 3))

# Ontology 1.5.3: the DLA's trust in Rowan discounts Rowan's own opinion.
let t_rowan = sl_opinion(80/100, 5/100, 15/100, 1/2)
let rowan_says = sl_opinion(70/100, 10/100, 20/100, 1/2)
let d = sl_discount(t_rowan, rowan_says)
print("discounted:   " + d[0] + " " + d[1] + " " + d[2] + "  = " + sl_show(d))
print("type of b:    " + type_of(d[0]))
```

Output:

```
ben after 5:  4/7 1/7 2/7  P=5/7
  as decimals (0.571, 0.143, 0.286; 0.500)  P=0.714
ben after 25: 20/27 5/27 2/27  P=7/9
  as decimals (0.741, 0.185, 0.074; 0.500)  P=0.778
discounted:   14/25 2/25 9/25  = (0.560, 0.080, 0.360; 0.500)
type of b:    rational
```

Every figure matches the ontology: `4/7 ≈ 0.571`, `1/7 ≈ 0.143`, `2/7 ≈ 0.286`, `P = 5/7 ≈ 0.714`; after twenty-five answers `20/27 ≈ 0.741`, `5/27 ≈ 0.185`, `2/27 ≈ 0.074`, `P ≈ 0.778`; and the discounted opinion `(0.56, 0.08, 0.36)`. The exact values are worth noticing. The projected probability after twenty-five answers is exactly `7/9`, and the discounted opinion is exactly `(14/25, 2/25, 9/25)`. Two machines replaying Ben's answers will store these exact fractions, not two floating-point approximations that might differ in the last bit.

The example also shows the representation choice paying off for the learner model. The two Ben opinions have nearly the same projected probability (`5/7` and `7/9`), and a system storing only that number would see almost no change. The uncertainty term, `2/7` against `2/27`, records that the second estimate rests on five times the evidence. The identity-service's open learner model view (Ontology chapter 6, section 6.3.3) renders that difference to Ben in plain language ("I am now much more confident about this, because it rests on twenty-five answers rather than five"), and the discovery-service's low-confidence gap rule (Ontology chapter 5, section 5.3.1) reads the `u` component, not the projected probability.

## 4.4 The confidence algorithm: Ontology chapter 3

Ontology chapter 3, section 3.5.2 computes confidence in the Claim "Spaced practice improves retention compared with massed practice" from four Evidence items, two of which (the review article R1 and the blog post R2 that cites it) share an independence group. The program below follows the seven steps of section 3.5.1 literally: base opinion per item, discount by source trust (ability discounted by integrity: in full for testimony and the unreviewed blog post, on doubt only for the peer-reviewed R1; ADR-021), discount by method trust, averaging fusion within the group, cumulative fusion across groups, quantisation, and the belief policy of section 3.3.2. It then continues with the investigation of Ontology chapter 5, section 5.5.4.

```patlang
include "sl.patlang"

# Ontology 3.5.2: "Spaced practice improves retention compared with massed practice".
make a function called item_opinion takes direction, raw returns o
  if direction == "supports" then
    return sl_from_evidence(raw, 0, 2, 1/2)
  elif direction == "refutes" then
    return sl_from_evidence(0, raw, 2, 1/2)
  end
  return sl_from_evidence(raw / 2, raw / 2, 2, 1/2)
end

# Source trust (Ontology 3.5.1, step 3; ADR-021): ability discounted by
# integrity. Testimony and unreviewed documents take the full effective
# integrity; a reviewed publication discounts on doubt only, by (1 - d, d, 0).
make a function called source_trust takes integrity, ability, reviewed returns o
  if reviewed then
    let doubt = [1 - integrity[1], integrity[1], 0, integrity[3]]
    return sl_discount(doubt, ability)
  end
  return sl_discount(integrity, ability)
end

make a function called item_strength takes direction, raw, source_trust, method_trust returns o
  let base = item_opinion(direction, raw)
  let by_source = sl_discount(source_trust, base)
  return sl_discount(method_trust, by_source)
end

let half = 1/2
let r1 = sl_opinion(85/100, 5/100, 10/100, half)
let r2 = sl_opinion(30/100, 20/100, 50/100, half)
let sam = sl_opinion(70/100, 5/100, 25/100, half)
let eli = sl_opinion(20/100, 10/100, 70/100, half)
let litrev = sl_opinion(80/100, 5/100, 15/100, half)
let testimony = sl_opinion(60/100, 10/100, 30/100, half)
# integrity in learning-science: none recorded against R1 (peer-reviewed);
# R2's author unknown (presumption of good faith); Sam's and Eli's general records
let no_record = sl_opinion(0, 0, 1, half)
let good_faith = sl_opinion(1/2, 0, 1/2, half)
let sam_int = sl_opinion(90/100, 2/100, 8/100, half)
let eli_int = sl_opinion(60/100, 5/100, 35/100, half)

let t1 = source_trust(no_record, r1, true)
let t2 = source_trust(good_faith, r2, false)
let t3 = source_trust(sam_int, sam, false)
let t4 = source_trust(eli_int, eli, false)
print("source trust R1 " + sl_show(t1) + "  R2 " + sl_show(t2))
print("source trust Sam " + sl_show(t3) + "  Eli " + sl_show(t4))
let e1 = item_strength("supports", 1, t1, litrev)
let e2 = item_strength("supports", 1, t2, litrev)
let e3 = item_strength("supports", 1, t3, testimony)
let e4 = item_strength("refutes", 1, t4, testimony)
print("e1 " + sl_show(e1) + "   exact " + e1[0] + ", " + e1[1] + ", " + e1[2])
print("e2 " + sl_show(e2))
print("e3 " + sl_show(e3))
print("e4 " + sl_show(e4))

# e2 cites R1: same independence group, averaging fusion.
let g12 = sl_averaging(e1, e2)
print("{e1,e2} averaged " + sl_show(g12))
let ev12 = sl_to_evidence(g12, 2)
let ev3 = sl_to_evidence(e3, 2)
let ev4 = sl_to_evidence(e4, 2)
print("evidence {e1,e2} r=" + sl_fmt(ev12[0], 3) + " s=" + sl_fmt(ev12[1], 3))
print("evidence {e3}    r=" + sl_fmt(ev3[0], 3) + " s=" + sl_fmt(ev3[1], 3))
print("evidence {e4}    r=" + sl_fmt(ev4[0], 3) + " s=" + sl_fmt(ev4[1], 3))

let conf = sl_cumulative_all([g12, e3, e4], 2)
print("confidence " + sl_show(conf))
print("exact b = " + conf[0])
let stored = sl_store_weights(sl_to_evidence(conf, 2))
print("stored weights r=" + stored[0] + " s=" + stored[1])
let requant = sl_from_evidence(stored[0], stored[1], 2, half)
print("recomputed from stored " + sl_show(requant))

# Belief policy (Ontology 3.3.2)
let pos = "suspend"
if (conf[0] >= 7/10) and (conf[2] <= 1/4) then
  let pos = "accept"
elif (conf[1] >= 7/10) and (conf[2] <= 1/4) then
  let pos = "reject"
end
print("belief position: " + pos)

# Ontology 5.5.4: five experimental results, raw weight 3, each from a
# source trusted like R1 and obtained by literature review.
let total_r = stored[0]
let total_s = stored[1]
let k = 0
while k < 5 do
  let item = item_strength("supports", 3, t1, litrev)
  let ev = sl_to_evidence(item, 2)
  let total_r = total_r + ev[0]
  let total_s = total_s + ev[1]
  let k = k + 1
end
let after = sl_from_evidence(total_r, total_s, 2, half)
print("after investigation " + sl_show(after))
let pos2 = "suspend"
if (after[0] >= 7/10) and (after[2] <= 1/4) then
  let pos2 = "accept"
end
print("belief position: " + pos2)
```

Output:

```
source trust R1 (0.850, 0.050, 0.100; 0.500)  R2 (0.150, 0.100, 0.750; 0.500)
source trust Sam (0.630, 0.045, 0.325; 0.500)  Eli (0.120, 0.060, 0.820; 0.500)
e1 (0.227, 0.000, 0.773; 0.500)   exact 17/75, 0, 58/75
e2 (0.040, 0.000, 0.960; 0.500)
e3 (0.126, 0.000, 0.874; 0.500)
e4 (0.000, 0.024, 0.976; 0.500)
{e1,e2} averaged (0.143, 0.000, 0.857; 0.500)
evidence {e1,e2} r=0.335 s=0.000
evidence {e3}    r=0.288 s=0.000
evidence {e4}    r=0.000 s=0.049
confidence (0.233, 0.018, 0.748; 0.500)
exact b = 11560537/49579537
stored weights r=6231/10000 s=2459/50000
recomputed from stored (0.233, 0.018, 0.748; 0.500)
belief position: suspend
after investigation (0.786, 0.005, 0.209; 0.500)
belief position: accept
```

### 4.4.1 Agreement with the ontology

Each intermediate value agrees with Ontology chapter 3, section 3.5.2 to the three decimal places shown there: the source trusts `(0.850, 0.050, 0.100)`, `(0.150, 0.100, 0.750)`, `(0.630, 0.045, 0.325)` and `(0.120, 0.060, 0.820)`; e1 after source and method discounting `(0.227, 0, 0.773)`; e2 `(0.040, 0, 0.960)`; e3 `(0.126, 0, 0.874)`; e4 `(0, 0.024, 0.976)`; the averaged group `(0.143, 0, 0.857)`; evidence weights `0.335`, `0.288` and `0.049`; and the final confidence `(0.233, 0.018, 0.748)`. A reviewed document's doubt-only discount `(1 − d, d, 0)` is an argument to the discount operator, never a stored opinion, so it does not offend the rule that stored opinions keep `u > 0`. The belief policy leaves the DLA's Belief at `suspend`, as the ontology says.

Step 6 of the algorithm ("include the prior") contributes no separate arithmetic in this implementation: the prior is already present as the `W = 2` term in `sl_from_evidence` and the base rate `a = 1/2` carried through every operator. A predicate with a different base rate (rare events) passes that base rate into `item_opinion`; the fusion functions keep the first input's base rate, which is correct when all inputs share it, as they do for items bearing on one Claim. The certainty-weighted base-rate combination of Ontology chapter 1, section 1.5.4 is needed only when fusing opinions with different base rates, which the confidence algorithm never does; the trust-service's fusion of a direct with a propagated relation uses the same base rate on both sides by policy.

The investigation figures of Ontology chapter 5, section 5.5.4 ("raising confidence to roughly `(0.79, 0.01, 0.21)`") are reproduced as `(0.786, 0.005, 0.209)`. The ontology does not state the source and method trust used for the five new items. The program assumes each primary study is a peer-reviewed publication trusted like R1 (`(0.85, 0.05, 0.10)`, ability in `learning-science`, no integrity evidence against it) and obtained by literature review (`(0.80, 0.05, 0.15)`), each in its own independence group because the experiments are independent. With those assumptions the result rounds to the ontology's figures, and the Belief moves to `accept` because `b ≥ 0.7` and `u ≤ 0.25`. Volume 8, SCN-07 fixes the trust values event by event; if it uses different ones, the result will differ slightly while keeping the same character.

### 4.4.2 What quantisation does to the stored value

The exact confidence belief is `11560537/49579537`. Its evidence weights, exactly `r = 189517/304152` and `s = 3/61`, quantise to `r = 6231/10000` and `s = 2459/50000`, which is what the model-service stores in the Claim's projection and in the `ConfidenceUpdated` payload. Recomputing the opinion from the stored weights gives the same three-decimal display. Quantisation changes the opinion by less than one part in a million of a unit of evidence, far below any threshold the DLA decides on, and makes every later operation start from a fraction with a denominator of at most one million.

The order of operations matters for determinism, and the services fix it. The confidence algorithm computes exactly from current inputs, then quantises once at the end of step 7. It does not quantise intermediate discounted opinions, because they are not stored. Decay, by contrast, is applied to stored weights and quantised after every application (section 4.6). Both rules are deterministic, so a replay reproduces them exactly; what matters is that every implementation of the model-service applies them in the same order, which is why they are written into the apply functions and recorded with the policy version in each explanation record.

## 4.5 Trust: Ontology chapter 4

The program below reproduces the four numeric examples of Ontology chapter 4: domain transfer (section 4.4.2), direct trust with asymmetric weights (section 4.6.1), propagated trust over two independent paths (section 4.6.3), and the trust-gating weight (section 4.9).

```patlang
include "sl.patlang"
let half = 1/2

# 4.4.2 domain transfer: Sam's Java trust carried to Kotlin (related).
let sam_java = sl_opinion(80/100, 5/100, 15/100, half)
let related = sl_opinion(3/10, 0, 7/10, half)
print("Sam on Kotlin      " + sl_show(sl_discount(related, sam_java)))

# 4.6.1 direct trust in dla.ben-01: 8 corroborations, 1 refutation.
make a function called apply_outcomes takes pos, neg, alpha, beta returns ev
  return [alpha * pos, beta * neg]
end
let ev = apply_outcomes(8, 1, 1, 2)
let ben = sl_from_evidence(ev[0], ev[1], 2, half)
print("dla.ben-01 beta=2  " + sl_show(ben) + "  exact " + ben[0] + " " + ben[1] + " " + ben[2])
let ev1 = apply_outcomes(8, 1, 1, 1)
print("dla.ben-01 beta=1  " + sl_show(sl_from_evidence(ev1[0], ev1[1], 2, half)))

# 4.6.3 propagated trust in Dara as a peer explainer in recursion.
let p1 = sl_discount(sl_opinion(80/100, 5/100, 15/100, half), sl_opinion(70/100, 10/100, 20/100, half))
let p2 = sl_discount(sl_opinion(50/100, 10/100, 40/100, half), sl_opinion(80/100, 0, 20/100, half))
print("path 1 via Sam     " + sl_show(p1))
print("path 2 via Ama     " + sl_show(p2))
let e1 = sl_to_evidence(p1, 2)
let e2 = sl_to_evidence(p2, 2)
print("path evidence      r1=" + sl_fmt(e1[0], 2) + " s1=" + sl_fmt(e1[1], 2) + " r2=" + sl_fmt(e2[0], 2) + " s2=" + sl_fmt(e2[1], 2))
let dara = sl_cumulative_all([p1, p2], 2)
print("fused              " + sl_show(dara) + "  exact " + dara[0] + " " + dara[1] + " " + dara[2])
print("opinion-form check " + sl_show(sl_cumulative(p1, p2)))

# 4.9 trust-gated learning weight.
let integrity = sl_opinion(90/100, 2/100, 8/100, half)
let ability = sl_opinion(80/100, 5/100, 15/100, half)
let gate = sl_discount(integrity, ability)
print("gate opinion       " + sl_show(gate) + "  g = " + gate[0])
let unknown = sl_opinion(0, 0, 1, half)
print("unknown source g = " + sl_discount(unknown, unknown)[0] + ", projected " + sl_projected(unknown))
```

Output:

```
Sam on Kotlin      (0.240, 0.015, 0.745; 0.500)
dla.ben-01 beta=2  (0.667, 0.167, 0.167; 0.500)  exact 2/3 1/6 1/6
dla.ben-01 beta=1  (0.727, 0.091, 0.182; 0.500)
path 1 via Sam     (0.560, 0.080, 0.360; 0.500)
path 2 via Ama     (0.400, 0.000, 0.600; 0.500)
path evidence      r1=3.11 s1=0.44 r2=1.33 s2=0.00
fused              (0.645, 0.065, 0.290; 0.500)  exact 20/31 2/31 9/31
opinion-form check (0.645, 0.065, 0.290; 0.500)
gate opinion       (0.720, 0.045, 0.235; 0.500)  g = 18/25
unknown source g = 0, projected 1/2
```

Every value agrees with Ontology chapter 4: Sam on Kotlin `(0.24, 0.015, 0.745)`; `dla.ben-01` at `(0.667, 0.167, 0.167)` with the asymmetry and `(0.727, 0.091, 0.182)` without it; the two paths `(0.56, 0.08, 0.36)` and `(0.40, 0, 0.60)`; their evidence weights `3.11`, `0.44`, `1.33` and `0`; the fused opinion `(0.645, 0.065, 0.290)`; and the gate `g = 0.72`. The two forms of cumulative fusion agree, as they must.

The exact results are again informative. The trust in `dla.ben-01` is exactly `(2/3, 1/6, 1/6)`, and the propagated trust in Dara exactly `(20/31, 2/31, 9/31)`. The gating weight is exactly `18/25`. An unknown source's gating weight is exactly `0`, while its projected probability would be `1/2`: this is the property Ontology chapter 4, section 4.9 relies on to make a flood of new accounts contribute nothing to learned updates, and the program confirms it holds without any special case.

### 4.5.1 Implementing the trust update in the trust-service

A `TrustObserved` event carries one outcome for one key `(trustor, trustee, domain, facet)`. The trust-service's apply function for it is a direct composition of the library functions, in a fixed order: apply pending decay to the stored weights (section 4.6), quantise, add `α·weight` to `r` or `β·weight` to `s`, quantise and bound, recompute the opinion, write an explanation record and emit `TrustRevised` (in live mode only; in replay mode the `TrustRevised` event is already in the log and is applied instead of recomputed). The policy parameters `α`, `β`, `W` and the decay factors are not constants in the code: they are read from the policy projection (the `policy` rule store, chapter 5) at the sequence number of the event, so that a replay after a policy change applies to each event the parameters in force when it was originally processed.

```pseudocode
on TrustObserved(ev) in live mode:
  rel   = trust_relation(ev.key)                      # projection lookup, or new with r = s = 0
  pol   = policy_at(ev.seq)                           # alpha, beta, W, k for this facet and domain
  n     = whole_periods(rel.last_decayed_at, ev.occurred_at, pol.period)
  w     = sl_store_weights(sl_decay([rel.r, rel.s], pol.k, n))
  if ev.outcome == "positive": w = [w[0] + pol.alpha * ev.weight, w[1]]
  else:                        w = [w[0], w[1] + pol.beta * ev.weight]
  w     = sl_store_weights(w)
  emit TrustRevised(key, r = w[0], s = w[1], opinion = sl_from_evidence(w[0], w[1], pol.W, a), explanation = ...)
```

This fragment is marked pseudocode because it depends on the trust-service's projection and policy lookup, which belong to the service skeleton of chapter 2 rather than to this chapter's library; every function it calls on numbers is the library's, run above.

### 4.5.2 Propagation over a small graph

Propagation (Ontology chapter 4, section 4.6.2) needs path enumeration over the recommender graph, bounded at three hops, with no cycles and no path through the trustee. It is natural to think of writing it as a recursive rule in the trust rule store (`reach(X, Y) :- rec(X, Z), reach(Z, Y)`). That is unsafe in PatLang today. The v2 solver has no tabling or cycle check: on a graph with a cycle, a query whose answer is "no" recurses until the search is 2,000 rules deep, and the runtime then stops the program with exit code 89. The following program shows it.

```patlang
let t = logic_store_named("trust")
let X = logic_var("X")
let Y = logic_var("Y")
let Z = logic_var("Z")
rule_add_to(t, "rec", ["dla", "sam"], [])
rule_add_to(t, "rec", ["sam", "ama"], [])
rule_add_to(t, "rec", ["ama", "sam"], [])
rule_add_to(t, "reach", [X, Y], [["rec", [X, Y]]])
rule_add_to(t, "reach", [X, Y], [["rec", [X, Z]], ["reach", [Z, Y]]])
print(solve_up_to_in(t, "reach", ["dla", "ama"], 1))
print(solve_in(t, "reach", ["dla", "dara"]))
print("not reached")
```

Output (exit code 89):

```
[[dla, ama]]
solve: the search for rec went deeper than 2000 rules: a rule that leads back to itself, or a chain longer than solve follows (spec 1.13)
```

The first query succeeds because a proof is found before the cycle is explored again; the second, for a trustee with no path, never terminates within the depth limit, and the whole service stops. Recommender graphs among students and colleagues routinely contain cycles (Sam recommends Ama, Ama recommends Sam), so this is not hypothetical. The trust-service therefore enumerates paths in PatLang code, not in rules: a bounded depth-first search over an adjacency list held in the trust projection, with a visited list per path and a hop limit of three. The rule store holds the recommender facts for other queries (who recommends whom in a domain) but no recursive rule over them. This is recorded as a capability gap in chapter 9 (cycle-safe recursion in rule stores), with the bounded search as the workaround.

The path search, for the default limit of three hops, examines at most `deg³` paths per key, where `deg` is the out-degree of the recommender graph in the domain. At the reference scale (one owner, forty learners, a few dozen colleagues and peer DLAs; ADD chapter 4, section 4.3) that is a few thousand paths per key in the worst case, and propagated estimates are cached per key and invalidated when a relation on a cached path changes (Ontology chapter 6, section 6.5). The combination rule of Ontology chapter 4, section 4.6.3 (best path per first-hop intermediary, best path per group of paths sharing any intermediary, cumulative fusion across groups) is applied to the enumerated paths using `sl_projected` for "best" and `sl_cumulative_all` for the fusion. Each path beyond the first hop is additionally discounted by `(λ, 0, 1 − λ)` with `λ = 4/5`, a rational, so the path-length discount is exact too.

## 4.6 Decay and the cost of exactness

Ontology chapter 1, section 1.5.2 gives decay as `r' = r·kⁿ` with a rational per-period factor `k` and a whole number of periods `n`, and claims half-lives for the default factors. Section 1.5.6 claims that unquantised daily decay over a year produces fractions with hundreds of digits. The program below checks both, and shows quantisation and round-half-to-even.

```patlang
include "sl.patlang"

# Whole days until evidence falls to half (smallest n with k^n <= 1/2), by bisection on pow.
make a function called half_life takes k returns n
  let lo = 0
  let hi = 4096
  while (hi - lo) > 1 do
    let mid = floor((lo + hi) / 2)
    if pow(k, mid) <= 1/2 then
      let hi = mid
    else
      let lo = mid
    end
  end
  return hi
end
print("k=998/1000: " + half_life(998/1000) + " days")
print("k=999/1000: " + half_life(999/1000) + " days")
print("k=995/1000: " + half_life(995/1000) + " days")
print("k=99/100:   " + half_life(99/100) + " days")

# Growth of an exact weight decayed daily for a year, unquantised.
let exact = sl_decay([20, 5], 998/1000, 365)
print("exact r after 365 days: " + sl_fmt(exact[0], 6) + ", numerator digits " + str_len("" + rational_num(exact[0])) + ", denominator digits " + str_len("" + rational_den(exact[0])))

# The same decay applied day by day with quantisation after every step.
let w = [20, 5]
let day = 0
while day < 365 do
  let w = sl_store_weights(sl_decay(w, 998/1000, 1))
  let day = day + 1
end
print("quantised r after 365 daily steps: " + w[0] + " = " + sl_fmt(w[0], 6))
print("difference from exact: " + sl_fmt(w[0] - exact[0], 9))
let o = sl_from_evidence(w[0], w[1], 2, 1/2)
print("opinion after a year " + sl_show(o) + " (was " + sl_show(sl_from_evidence(20, 5, 2, 1/2)) + ")")

# Round half to even at the quantisation boundary.
print(sl_quantise(1/4000000) + " " + sl_quantise(3/2000000) + " " + sl_quantise(5/2000000) + " " + sl_quantise(7/3000000))
```

Output (the run took 26.8 seconds in the interpreter, almost all of it in `pow` on large exponents during the bisection):

```
k=998/1000: 347 days
k=999/1000: 693 days
k=995/1000: 139 days
k=99/100:   69 days
exact r after 365 days: 9.631137, numerator digits 985, denominator digits 984
quantised r after 365 daily steps: 4815569/500000 = 9.631138
difference from exact: 0.000000890
opinion after a year (0.686, 0.172, 0.142; 0.500) (was (0.741, 0.185, 0.074; 0.500))
0 1/500000 1/500000 1/500000
```

**Half-lives.** The default factors give half-lives of 347 days (`k = 0.998`, "about 1 year"), 693 days (`0.999`, "about 2 years"), 139 days (`0.995`, "about 4.5 months") and 69 days (`0.99`, "about 10 weeks"). All four agree with the table in Ontology chapter 1, section 1.5.2.

**Growth.** A weight decayed exactly for 365 days has a numerator of 985 digits and a denominator of 984. The ontology's "hundreds of digits" understates this slightly; nearly a thousand is the measured figure (for `k = 998/1000`, which reduces to `499/500`). A separate timing run measured the cost directly: computing `pow(999/1000, 2048)` alone took 4,124 ms in the interpreter, while 365 quantised daily decay steps took 31 ms and 1,000 discount operations on small rationals took 46 ms. Unquantised exact decay is therefore not merely untidy; at the reference scale of about 250,000 active Claims (ADD chapter 4, section 4.3) it would be prohibitively slow. Quantisation is load-bearing.

**Drift.** Quantising after every one of 365 daily steps leaves the weight `8.9 × 10⁻⁷` above the exact value: less than one millionth of a unit of evidence after a year. The resulting opinion shows decay doing its job: from `(0.741, 0.185, 0.074)` to `(0.686, 0.172, 0.142)`, the same direction with nearly double the uncertainty.

**Ties.** `1/4000000` (a quarter of a millionth) quantises to `0`; `3/2000000` (1.5 millionths) to two millionths (`1/500000`); `5/2000000` (2.5 millionths) to two millionths, because the tie goes to the even neighbour; and `7/3000000` (2.33 millionths) to two millionths.

### 4.6.1 Lazy decay and whole periods

Decay is applied lazily, when a relation or confidence is next read for a decision or during a scheduled review, and always by an event (`TrustReviewed`, `ConfidenceUpdated`). The number of periods `n` is computed from timestamps in the events (`last_decayed_at` in the projection and the triggering event's `occurred_at`), never from the host clock at replay time, so that replay gives the same `n`. A whole-period count keeps `kⁿ` rational. When `n` is large (a relation untouched for a year), the service applies decay in one `sl_decay(w, k, n)` call followed by one quantisation, not day by day. These two procedures give slightly different quantised results (one rounding against 365), so which one is used must be fixed in the specification: the trust-service applies decay once per review with the full `n`, and the explanation record states `n`. The day-by-day loop above exists only to measure drift.

The `pow(k, n)` cost for large `n` is bounded by the review schedule: relations used in the last 30 days are reviewed weekly and others monthly (Ontology chapter 4, section 4.7), so `n` rarely exceeds 31, and `pow(998/1000, 31)` is cheap. A relation unreviewed for years is a defect in the agenda, which the agenda-service's status reporting would show.

## 4.7 Scaling of the opinion operators

The operators are constant-time on bounded inputs, because quantisation bounds every stored weight's denominator by one million and the bound on `r + s` bounds its size. The discount, fusion and conversion functions therefore operate on fractions whose numerators and denominators have at most a few dozen digits, and the measured cost of 46 µs per discount in the interpreter (1,000 discounts in 46 ms) is the cost of a handful of small bigint multiplications. A full recomputation of confidence for a Claim with `m` Evidence items costs `O(m)` discounts and fusions. A replay that recomputes confidence for every Claim is linear in the total number of Evidence items. Compiling the services with `v2.exe` rather than interpreting them reduces the constant further; the measurements here are interpreter figures and therefore conservative.

## 4.8 Summary of agreement with the ontology

| Example | Ontology | PatLang result | Agreement |
|---|---|---|---|
| Ben, 4 right 1 wrong | 1.4.2 | `4/7, 1/7, 2/7`, `P = 5/7` | exact |
| Ben, 20 right 5 wrong | 1.4.2 | `20/27, 5/27, 2/27`, `P = 7/9` | exact |
| Discount Rowan | 1.5.3 | `(14/25, 2/25, 9/25)` = `(0.56, 0.08, 0.36)` | exact |
| Spaced-practice confidence | 3.5.2 | `(0.233, 0.018, 0.748)`, Belief `suspend` | to three places at every step |
| After the investigation | 5.5.4 | `(0.786, 0.005, 0.209)`, Belief `accept` | rounds to "roughly (0.79, 0.01, 0.21)" under the stated trust assumptions |
| Sam on Kotlin | 4.4.2 | `(0.240, 0.015, 0.745)` | exact |
| `dla.ben-01`, β = 2 and β = 1 | 4.6.1 | `(2/3, 1/6, 1/6)`; `(0.727, 0.091, 0.182)` | exact / three places |
| Dara by propagation | 4.6.3 | `(20/31, 2/31, 9/31)` = `(0.645, 0.065, 0.290)` | exact |
| Gating weight | 4.9 | `g = 18/25 = 0.72`; unknown source `g = 0` | exact |
| Half-lives | 1.5.2 | 347, 693, 139, 69 days | agrees |
| Unquantised growth | 1.5.6 | 985-digit numerator after a year | "hundreds of digits" is an understatement |
