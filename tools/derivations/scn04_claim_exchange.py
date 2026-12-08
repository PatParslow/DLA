from sl import *
from datetime import date
D0 = date(2026, 12, 2)
def day(m, d, y=2026): return (date(y, m, d) - D0).days
KA = F(499, 500); KI = F(999, 1000)

rec_ben = op(.6, .1, .3)
att = op(.7, .1, .2)
attested = discount(rec_ben, att)
print("attested", fmt(attested), fx(attested), "counts", [float(x) for x in to_counts(attested)])
integ = Trust.assigned(op(.5, 0, .5), k=KI, day=day(12, 2))
print("integrity assigned", fmt(integ.op()), integ.r, integ.s)
benev = Trust.assigned(op(.6, 0, .4), k=KI, day=day(12, 2))
print("benevolence assigned", fmt(benev.op()), float(benev.r))
print("gate at negotiation", gate(integ.op(), attested), float(gate(integ.op(), attested)))

# Claim exchange Dec 9: Beta reputation expected value
paper = op(.85, .05, .10); desk = op(.75, .05, .20)
self_inf = from_counts(17, 1); m_logic = from_counts(8, 0)
relayed = discount(integ.op(), discount(attested, from_counts(1, 0)))
doc = item("supports", 1, paper, desk)
inf = item("supports", 1, self_inf, m_logic)
for n, o in [("relayed", relayed), ("doc", doc), ("inference", inf)]:
    r, s = to_counts(o); print(n, fmt(o), fx(o) if n == "relayed" else "", f"r={float(r):.4f}")
c1 = cumulative(relayed, doc); c2 = cumulative(relayed, doc, inf)
print("after excerpt check", fmt(c1), "after inference", fmt(c2), "P", float(P(c2)), belief_policy(c2))
print("sender_confidence shown only: (0.81,0.03,0.16)")
print("gating: peer g", float(gate(integ.op(), attested)), "< 0.3 -> ephemeral until corroborated")

# trust evidence Dec 9: ability direct + (claim corroborated), integrity + (excerpt fidelity)
ab = Trust(0, 0, k=KA, day=day(12, 9))
o = ab.observe("+", day(12, 9)); print("Dec9 ability direct", fmt(o))
o = integ.observe("+", day(12, 9)); print("Dec9 integrity", fmt(o), float(integ.r))
eff = cumulative(ab.op(), attested); print("Dec9 effective ability (direct+attested)", fmt(eff))

# Ten checked claims Dec 2026 - Mar 2027: dates and outcomes (first is Dec 9 above)
outs = [(day(12, 16), "+"), (day(1, 6, 2027), "+"), (day(1, 13, 2027), "+"), (day(1, 27, 2027), "-"),
        (day(2, 3, 2027), "+"), (day(2, 10, 2027), "+"), (day(2, 24, 2027), "+"), (day(3, 3, 2027), "+"), (day(3, 2, 2027) + 0, "+")]
outs = sorted(outs)
for d, out in outs:
    o = ab.observe(out, d)
    if out == "-": print(" refuted at day", d, fmt(o))
print("Mar 3 direct ability (with decay)", fmt(ab.op()), float(ab.r), float(ab.s), "no-decay would be", fmt(from_counts(9, 2)))
eff = cumulative(ab.op(), attested); print("Mar 3 effective ability", fmt(eff), "P", float(P(eff)))
# integrity: attribution preserved on 9 relayed claims (each +) plus refuted claim isn't integrity
for d, out in outs:
    integ.observe("+", d)
print("Mar 3 integrity", fmt(integ.op()), float(integ.r), float(integ.s))
benev.decay_to(day(3, 3, 2027)); print("Mar 3 benevolence", fmt(benev.op()))
print("gate Mar 3", float(gate(integ.op(), eff)))
# peer_trust_ok
io = integ.op(); bo = benev.op()
print("peer_trust_ok", io[0] >= F(6, 10) and io[2] <= F(3, 10), bo[0] >= F(1, 2) and bo[2] <= F(2, 5))

# attestation issued by pat about Josang & Ismail 2002 on Mar 3: assigned (0.85,0.05,0.10) + 4 corroborations
pt = Trust.assigned(paper, k=KA, day=day(12, 2))
for d in [day(12, 9), day(1, 6, 2027), day(2, 3, 2027), day(3, 3, 2027)]:
    pt.observe("+", d)
print("paper trust at attestation", fmt(pt.op()), fx(pt.op()) if False else "", float(pt.r), float(pt.s), "u<=0.4", pt.op()[2] <= F(2, 5))

# Apr 7 2027: attribution stripped -> integrity negative
o = integ.observe("-", day(4, 7, 2027)); print("Apr 7 integrity after stripped attribution", fmt(o), float(integ.r), float(integ.s), "P", float(P(o)))
io = integ.op(); print("peer_trust_ok now", io[0] >= F(6, 10) and io[2] <= F(3, 10), "blocked", io[1] >= F(3, 10))
# Apr 9: correction notice honoured -> integrity +
o = integ.observe("+", day(4, 9, 2027)); print("Apr 9 integrity after correction", fmt(o))
# Apr 14: ben revokes attestation 44017; pat ability effective = direct only
ab.decay_to(day(4, 14, 2027))
before = cumulative(ab.op(), attested); after = ab.op()
print("Apr 14 effective before revocation", fmt(before), "P", float(P(before)), "after", fmt(after), "P", float(P(after)), "drop", float(P(before) - P(after)))
# effect on the Dec 9 claim: relayed item recomputed with current ability and integrity
rel_before = discount(integ.op(), discount(before, from_counts(1, 0)))
rel_after = discount(integ.op(), discount(after, from_counts(1, 0)))
print("relayed item now before/after", fmt(rel_before), fmt(rel_after))
print("claim conf before", fmt(cumulative(rel_before, doc, inf)), "after", fmt(cumulative(rel_after, doc, inf)))
print("ama recursion band P", float(P(op(.62, .08, .30))))
print("gate Apr 14", float(gate(integ.op(), after)))
