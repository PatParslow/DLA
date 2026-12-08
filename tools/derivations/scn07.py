"""SCN-07 with integrity-discounted source trust (ADR-021).

Every value quoted in docs/08-scenarios/SCN-07-knowledge-gap-resolution.md,
Ontology section 3.5.2 and section 5.5.4 comes from this script."""
from datetime import date
from sl import *

# trust in learning-science
r1_ab = op(.85, .05, .10); r2_ab = op(.3, .2, .5); sam_ab = op(.7, .05, .25); eli_ab = op(.2, .1, .7)
# Documents: integrity discounts on doubt only, by (1 - d_I, d_I, 0) (ADR-021).
# Reviewed publications (R1, the five studies) discount on doubt only; none is recorded: d_I = 0.
# Unreviewed documents (the blog R2) are weighed like their author's testimony.
def doubt(o): return (1 - o[1], o[1], F(0))
no_doubt = (F(1), F(0), F(0))
r1_int = no_doubt                                 # reviewed: doubt only, none recorded
r2_int = op(.5, 0, .5)                            # unreviewed blog: testimony of its author, presumption of good faith
sam_int = op(.9, .02, .08); eli_int = op(.6, .05, .35)   # testimony: full integrity discount (general records)
lit = op(.8, .05, .15); tes = op(.6, .1, .3); desk = op(.75, .05, .20); ask = op(.7, .05, .25)

src = {n: discount(i, a) for n, i, a in [("R1", r1_int, r1_ab), ("R2", r2_int, r2_ab),
                                         ("Sam", sam_int, sam_ab), ("Eli", eli_int, eli_ab)]}
for n, o in src.items():
    print("source trust", n, fmt(o), fx(o))
e1 = item("supports", 1, src["R1"], lit); e2 = item("supports", 1, src["R2"], lit)
e3 = item("supports", 1, src["Sam"], tes); e4 = item("refutes", 1, src["Eli"], tes)
for n, e in [("e1", e1), ("e2", e2), ("e3", e3), ("e4", e4)]:
    print(n, fmt(e), fx(e))
g12 = averaging(e1, e2); print("g12", fmt(g12))
base = cumulative(g12, e3, e4)
rq, sq = [quant(x) for x in to_counts(base)]
b0 = from_counts(rq, sq)
print("base", fmt(base), "stored r s", rq, sq, "P", round(float(P(b0)), 3), belief_policy(b0, None))

# each primary study: trusted like R1 (same journal-propagated integrity), raw weight 3
study = item("supports", 3, src["R1"], lit); rs = to_counts(study)[0]
print("study", fmt(study), fx(study), "units", rs, float(rs))
exp = from_counts(rq + 3 * rs, sq); red = 1 - exp[2] / b0[2]
print("expected after 3 studies", fmt(exp), "reducible", round(float(red), 3), "salience", round(float(F(7, 10) * red * 1), 3))   # urgency 1: operational knowledge (#3)
allnow = from_counts(rq + 5 * rs, sq); print("all five on 1 March, no decay", fmt(allnow))

k = F(499, 500)   # standard decay class for operational knowledge (#5; Ontology 1.5.2)
r, s = rq, sq; last = date(2027, 3, 1)
for i, d in enumerate([date(2027, 3, 10), date(2027, 3, 12), date(2027, 3, 14), date(2027, 3, 16), date(2027, 3, 18)], 1):
    r, s = decay(r, s, k, (d - last).days); last = d; r = quant(r + rs)
    o = from_counts(r, s)
    print(f"study {i} {d}", fmt(o), belief_policy(o, "suspend"), "r s", r, s, float(r), float(s), "P", round(float(P(o)), 3))
def step(label, when, add=None):
    global r, s, last
    r, s = decay(r, s, k, (when - last).days); last = when
    if add is not None:
        a, b = to_counts(add); r, s = quant(r + a), quant(s + b)
    o = from_counts(r, s)
    print(label, when, fmt(o), "r s", float(r), float(s), "hyst", belief_policy(o, "accept"), "no-hyst", belief_policy(o, None))
step("15 Apr review", date(2027, 4, 15))
qual = item("qualifies", 3, src["R1"], lit); print("qualifying item", fmt(qual))
step("17 Apr qualifying study", date(2027, 4, 17), qual)
pre = item("refutes", 3, discount(op(.5, 0, .5), r1_ab), lit)   # unreviewed preprint, authors unknown: good faith
print("preprint item", fmt(pre))
step("12 May preprint of a failed replication", date(2027, 5, 12), pre)
step("21 Jun before", date(2027, 6, 21))
pub = item("refutes", 3, src["R1"], lit); print("published replication item", fmt(pub))
r, s = quant(r + to_counts(pub)[0]), quant(s + to_counts(pub)[1]); o = from_counts(r, s)
print("21 Jun published independent replication", fmt(o), "r s", float(r), float(s), belief_policy(o, "accept"))
# Eli's erasure (Volume 1, PRV): recompute without e4
noeli = cumulative(g12, e3); print("without e4", fmt(noeli), fx(noeli))
