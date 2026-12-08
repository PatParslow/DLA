from sl import *
from datetime import date
D0 = date(2026, 3, 9)  # bootstrapping assignment date
def day(m, d, y=2027): return (date(y, m, d) - D0).days
KA = F(499, 500)

# Part A: tutorial site T, java ability, assigned at bootstrapping (0.70, 0.05, 0.25) by Sam
T = Trust.assigned(op(.7, .05, .25), k=KA, day=0)
print("assigned", fmt(T.op()), float(T.r), float(T.s))
# two corroborations in autumn
T.observe("+", day(10, 20, 2026)); T.observe("+", day(11, 24, 2026))
T.decay_to(day(1, 18)); before = T.op()
print("Jan 18 before", fmt(before), float(T.r), float(T.s), "P", float(P(before)))
o = T.observe("-", day(1, 18)); print("after refutation", fmt(o), float(T.r), float(T.s), "P", float(P(o)), "drop", float(P(before) - P(o)), "significant", P(before) - P(o) > F(15, 100))
Tafter = o
# second refutation found in review of dependent claims (Jan 19)
o2 = T.observe("-", day(1, 19)); print("after second refutation", fmt(o2), "P", float(P(o2)), "drop", float(P(Tafter) - P(o2)))
T2 = o2

desk = op(.75, .05, .20); jls = op(.9, .02, .08); tes = op(.6, .1, .3)
# Sam: ability in java discounted by integrity (general record) (ADR-021). T (edited) and the
# JLS (a specification) are reviewed documents with no doubt recorded; the runner is an instrument.
sam = discount(op(.9, .02, .08), op(.7, .05, .25))
meas = from_counts(12, 0); runner = from_counts(30, 0)
# C_bad: "== on Integer objects with equal values always true": T doc + experiment refutes (runner, measurement method), JLS doc refutes (exclusive)
def show(lbl, items):
    o = cumulative(*items); print(f"  {lbl}: {fmt(o)} P={float(P(o)):.3f} b={float(o[0]):.4f} u={float(o[2]):.4f}"); return o
print("C_bad")
show("before (T doc + two learners' conversation, unknown->0)", [item("supports", 1, before, desk)])
expt = item("refutes", 3, runner, meas)
print(" experiment item", fmt(expt))
show("after experiment, T at old trust", [item("supports", 1, before, desk), expt])
show("after experiment and JLS, T at new trust", [item("supports", 1, T2, desk), expt, item("refutes", 1, jls, desk)])

# D3 "a switch on String compares with equals()" : T doc + Sam conversation + measurement (runner test)
print("D3 switch-on-String")
d3_other = [item("supports", 1, sam, tes), item("supports", 1, runner, meas), item("supports", 1, runner, meas)]
d3b = show("before", [item("supports", 1, before, desk)] + d3_other)
d3a = show("after", [item("supports", 1, T2, desk)] + d3_other)
print("  belief", belief_policy(d3b, "suspend"), belief_policy(d3a, "accept"))
# D4 "ArrayList default capacity is 10" : T doc only + one learner
print("D4 ArrayList capacity")
d4b = show("before", [item("supports", 1, before, desk)])
d4a = show("after", [item("supports", 1, T2, desk)])
# D1 "string literals with same content are the same object": T + JLS
print("D1 interning")
show("before", [item("supports", 1, before, desk), item("supports", 1, jls, desk)])
show("after", [item("supports", 1, T2, desk), item("supports", 1, jls, desk)])
# D5 a claim where T was pivotal for belief: T doc + 2 Sam? compute one that crosses
print("D5 'HashMap permits one null key' : T + Sam + one measurement")
d5o = [item("supports", 1, sam, tes), item("supports", 1, runner, meas)]
d5b = show("before", [item("supports", 1, before, desk)] + d5o)
d5a = show("after", [item("supports", 1, T2, desk)] + d5o)

# Part B: flood
print("\nPart B")
# sleepers: 6 corroborated answers over two weeks (java ability), 3 credited re-shares (integrity general)
ab = Trust(0, 0, k=KA, day=0)
for i in range(6): ab.observe("+", 0)
ig = Trust(0, 0, k=F(999, 1000), day=0)
for i in range(3): ig.observe("+", 0)
print("sleeper ability", fmt(ab.op()), "integrity", fmt(ig.op()), "g", float(gate(ig.op(), ab.op())))
sl_item = item("supports", 1, discount(ig.op(), ab.op()), tes)   # testimony: ability discounted by integrity (ADR-021)
print("sleeper conversation item", fmt(sl_item), [float(x) for x in to_counts(sl_item)])
flood3 = cumulative(sl_item, sl_item, sl_item); print("C_flood with 3 sleeper items (independent)", fmt(flood3))
flood3dep = averaging(averaging(sl_item, sl_item), sl_item); print("C_flood if dependent", fmt(sl_item))
zero = item("supports", 1, (F(0), F(0), F(1)), tes); print("zero-trust item", fmt(zero))
# foundational pass-by-value claim: JLS doc raw 1 x several + Sam + experiments ; assume stored (0.91, 0.01, 0.08)? compute from evidence
fv = cumulative(item("supports", 1, jls, desk), item("supports", 1, jls, desk), item("supports", 1, sam, tes),
                item("supports", 3, runner, meas), item("supports", 3, runner, meas), item("supports", 3, runner, meas))
print("pass-by-value claim", fmt(fv), float(fv[0]), float(fv[2]))
# severity: min(P(members)) * centrality
print("severity", float(min(P(flood3), P(fv)) * F(3, 5)))
# genuine claim corroborated by sleepers: "ArrayList is not synchronised": JLS? javadoc doc + Sam + sleeper corroborations
gen = [item("supports", 1, jls, desk), item("supports", 1, sam, tes)]
gb = cumulative(*(gen + [sl_item, sl_item])); ga = cumulative(*gen)
print("genuine claim before/after rollback", fmt(gb), fmt(ga), belief_policy(gb), belief_policy(ga, belief_policy(gb)))
# label gating: 'pass by reference' label usage weighted
print("label weight 3 sleepers x 2 uses", float(6 * gate(ig.op(), ab.op())))
