from sl import *

r1 = op(.85, .05, .10); r2 = op(.3, .2, .5); sam = op(.7, .05, .25); eli = op(.2, .1, .7)
lit = op(.8, .05, .15); tes = op(.6, .1, .3); desk = op(.75, .05, .20); ask = op(.7, .05, .25)
e1 = item("supports", 1, r1, lit); e2 = item("supports", 1, r2, lit)
e3 = item("supports", 1, sam, tes); e4 = item("refutes", 1, eli, tes)
for n, e in [("e1", e1), ("e2", e2), ("e3", e3), ("e4", e4)]:
    print(n, fmt(e), fx(e))
g12 = averaging(e1, e2); print("g12", fmt(g12))
base = cumulative(g12, e3, e4)
rb, sb = to_counts(base); rq, sq = quant(rb), quant(sb)
print("base", fmt(base), "stored", rq, sq, float(rq), float(sq), "P", float(P(base)))
# salience estimator: expected plan adds 3 studies, each r = to_counts(study)
study = item("supports", 3, r1, lit); rs = to_counts(study)[0]
print("study", fmt(study), fx(study), "r", float(rs), rs)
exp = from_counts(rq + 3 * rs, sq)
red = 1 - exp[2] / base[2]
print("expected after 3 studies", fmt(exp), "reducible", float(red))
sal = F(7, 10) * red * F(3, 4)
print("salience", float(sal))
# planner costs: elapsed 0.05/h, compute 0.001/s, attention 1/min, intrusion 2/level
def cost(elapsed=0, compute=0, attention=0, intrusion=0):
    return F(5, 100) * elapsed + F(1, 1000) * compute + attention + 2 * intrusion
for name, c, t in [("litrev[library]", cost(24, 1800), lit), ("litrev[open-access]", cost(6, 1500), lit),
                   ("desk-study", cost(2, 1200), desk), ("ask-expert Sam", cost(48, 0, 10, 1), ask)]:
    print(name, "raw", float(c), "P(trust)", float(P(t)), "planning", float(c / P(t)))
# investigation result
after = cumulative(g12, e3, e4, study, study, study, study, study)
ra, sa = to_counts(after)
print("after", fmt(after), fx(after) if False else "", "stored", float(quant(ra)), float(quant(sa)), "P", float(P(after)))
ra, sa = quant(ra), quant(sa)
print("belief", belief_policy(from_counts(ra, sa), "suspend"))
# after each study incremental
cum = [g12, e3, e4]
for i in range(5):
    cum.append(study)
    o = cumulative(*cum)
    print(f" after study {i+1}", fmt(o), belief_policy(o, "suspend"))
# method trust feedback
for name, o in [("lit", lit), ("desk", desk), ("sam", sam), ("eli", eli)]:
    r, s = to_counts(o)
    print(name, "counts", float(r), float(s))
t = Trust.assigned(lit, k=F(499, 500), day=0); o = t.observe("+", 0); print("lit +", fmt(o), float(P(o)), "was", float(P(lit)))
t = Trust.assigned(desk, k=F(499, 500), day=0); o = t.observe("+", 0); print("desk +", fmt(o), float(P(o)), "was", float(P(desk)))
t = Trust.assigned(sam, k=F(499, 500), day=0); o = t.observe("+", 0); print("sam +", fmt(o), float(P(o)))
t = Trust.assigned(eli, k=F(499, 500), day=0); o = t.observe("-", 0); print("eli -", fmt(o), float(P(o)), "was", float(P(eli)))
# Hysteresis: 11 days decay at 0.99 then S6 qualifies raw 3
k = F(99, 100)
for days in [11, 14, 21, 25, 30]:
    rr, ss = decay(ra, sa, k, days)
    o = from_counts(rr, ss)
    print(f"decayed {days}d", fmt(o), float(o[0]))
rr, ss = decay(ra, sa, k, 11)
s6 = item("qualifies", 3, r1, lit); r6, s6s = to_counts(s6)
print("S6 qualifies", fmt(s6), float(r6), float(s6s))
o6 = from_counts(quant(rr + r6), quant(ss + s6s))
print("after S6", fmt(o6), float(o6[0]), float(o6[2]), "hysteresis keeps", belief_policy(o6, "accept"), "no-hysteresis", belief_policy(o6, None))
# when would it revert: further decay days after S6
r7, s7 = quant(rr + r6), quant(ss + s6s)
for days in range(1, 40):
    a, b_ = decay(r7, s7, k, days)
    o = from_counts(a, b_)
    if o[0] < F(65, 100) or o[2] > F(3, 10):
        print("reverts after", days, "more days", fmt(o)); break
