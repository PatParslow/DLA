from sl import *

# testimony and authored work: ability discounted by integrity (ADR-021)
i_long = op(.9, .02, .08)          # Rowan's and Pat's general integrity records
i_reg = op(.5, 0, .5)               # regulars: integrity assigned in general at introduction
# Rowan's simulation runs in the DLA's isolated runner and its output is recorded directly:
# an instrument (Rowan's authored code), weighed by ability alone (Ontology 3.5.1, step 3)
rowan = op(.8, .05, .15)
pat = discount(i_long, op(.7, .05, .25))
reg = discount(i_reg, op(.4, .1, .5))        # two reading-group regulars with some history
unknown = (F(0), F(0), F(1))
self_inf = from_counts(17, 1)
m_logic = from_counts(8, 0)
m_sim = op(.5, .1, .4)
m_peer = from_counts(2, 2)
m_desk = op(.75, .05, .20)
calc = discount(i_long, op(.8, .05, .15))  # calculus-of-trust resource, ability trust-systems   # manuscript, no editorial record: its author Pat's integrity
print("self_inf", fmt(self_inf), "m_logic", fmt(m_logic), "m_sim", fmt(m_sim), "m_peer", fmt(m_peer))

# Initial: Chen's claim C1 relayed by Rowan: evidence conversation source Chen (unknown) -> pure uncertainty
c_chen = item("supports", 1, unknown, op(.6, .1, .3))
print("Chen's testimony item", fmt(c_chen))

# Evidence on C1 = "propagation over <=3 hops with the discount operator alone is not systematically overestimated"
ev = {}
ev["logic"] = item("qualifies", 1, self_inf, m_logic)
# simulation: 3 runs, source Rowan (model author), method simulation, same independence group (same model, same source)
s0 = item("supports", 1, rowan, m_sim)   # 0% misreport: no overestimation
s10 = item("refutes", 1, rowan, m_sim)   # 10%: overestimates
s20 = item("refutes", 1, rowan, m_sim)   # 20%: overestimates
sim_group = averaging(averaging(s0, s10), s20)
# averaging is not associative in general; use n-ary averaging in evidence space: mean of evidence vectors
def avg_n(*ops):
    rs = [to_counts(o) for o in ops]
    r = sum(x[0] for x in rs) / len(rs); s = sum(x[1] for x in rs) / len(rs)
    return from_counts(r, s)
sim_avg = avg_n(s0, s10, s20)
print("sim items", fmt(s0), fmt(s10), "pairwise-avg", fmt(sim_group), "n-ary avg (evidence mean)", fmt(sim_avg))
ev["sim"] = sim_avg
# literature: calculus excerpt qualifies (degrades across hops; intermediaries' untrustworthiness suppresses)
ev["calc"] = item("qualifies", 1, calc, m_desk)
# peer discussion: Pat refutes, two regulars support, two unknown support
ev["pat"] = item("refutes", 1, pat, m_peer)
ev["reg1"] = item("supports", 1, reg, m_peer)
ev["reg2"] = item("supports", 1, reg, m_peer)
ev["unk1"] = item("supports", 1, unknown, m_peer)
for k_, v in ev.items():
    r, s = to_counts(v)
    print(k_, fmt(v), f"r={float(r):.4f} s={float(s):.4f}")

def total(keys):
    r = sum(to_counts(ev[k_])[0] for k_ in keys); s = sum(to_counts(ev[k_])[1] for k_ in keys)
    r, s = quant(r), quant(s)
    return r, s, from_counts(r, s)

for label, keys in [("after logic", ["logic"]), ("after sim", ["logic", "sim"]), ("after lit", ["logic", "sim", "calc"]),
                    ("after peer", ["logic", "sim", "calc", "pat", "reg1", "reg2", "unk1"])]:
    r, s, o = total(keys)
    print(label, float(r), float(s), fmt(o), "P", float(P(o)), belief_policy(o))

# peer discussion net direction
pr = sum(to_counts(ev[k_])[0] for k_ in ["pat", "reg1", "reg2", "unk1"]); ps = sum(to_counts(ev[k_])[1] for k_ in ["pat", "reg1", "reg2", "unk1"])
print("peer discussion net r", float(pr), "s", float(ps))

# second simulation round: Rowan's independent re-implementation by Pat? (independent source) 2 runs refutes
pat_sim = avg_n(item("refutes", 1, pat, m_sim), item("refutes", 1, pat, m_sim))
ev["sim2"] = pat_sim
r, s, o = total(["logic", "sim", "calc", "pat", "reg1", "reg2", "unk1", "sim2"])
print("after independent replication", float(r), float(s), fmt(o), float(P(o)), belief_policy(o))

# method trust feedback
for name, t0, out in [("simulation", m_sim, "+"), ("peer-discussion", m_peer, "-")]:
    t = Trust.assigned(t0, day=0); o = t.observe(out, 0)
    print(name, out, fmt(t0), "->", fmt(o), "P", float(P(t0)), "->", float(P(o)))
# gate for reading group regulars and unknowns
print("gate regular", float(gate(i_reg, op(.4, .1, .5))), "gate unknown", 0)
# salience
print("salience", F(4,5)*F(9,10)*F(3,4))
