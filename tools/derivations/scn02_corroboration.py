from sl import *

# testimony and authored work: ability discounted by integrity (ADR-021)
i_long = op(.9, .02, .08)          # Rowan's and Pat's general integrity records
i_reg = op(.5, 0, .5)               # regulars: integrity assigned in general at introduction
# Rowan's simulation runs in the DLA's isolated runner and its output is recorded directly:
# an instrument (Rowan's authored code), weighed by ability alone (Ontology 3.5.1, step 3)
rowan = op(.8, .05, .15)
pat = discount(i_long, op(.7, .05, .25))
reg = discount(i_reg, op(.4, .1, .5))
unknown = (F(0), F(0), F(1))
self_inf = from_counts(17, 1)      # self-trust trust-systems reasoning
self_comp = from_counts(17, 1)     # self-trust in its own trust computations (trust-systems)
m_logic = from_counts(8, 0)
m_sim = from_counts(15, 1)         # simulation in trust-systems, history
m_bench = from_counts(8, 0)
m_peer = from_counts(2, 2)
m_desk = op(.75, .05, .20)
calc = discount(i_long, op(.8, .05, .15))   # manuscript, no editorial record: its author Pat's integrity
print("m_sim", fmt(m_sim), fx(m_sim), "self", fmt(self_inf), "m_bench", fmt(m_bench))

def avg_n(*ops):
    rs = [to_counts(o) for o in ops]
    r = sum(x[0] for x in rs) / len(rs); s = sum(x[1] for x in rs) / len(rs)
    return from_counts(r, s)

ev = {}
ev["logic"] = item("qualifies", 1, self_inf, m_logic)
ev["calc"] = item("qualifies", 1, calc, m_desk)
runs = lambda src, m, raw: [item("supports", raw, src, m)] + [item("refutes", raw, src, m) for _ in range(3)]
ev["sim_rowan"] = avg_n(*runs(rowan, m_sim, 1))
ev["sim_pat"] = avg_n(*runs(pat, m_sim, 1))
ev["bench_self"] = avg_n(*runs(self_comp, m_bench, 2))
ev["pat_disc"] = item("refutes", 1, pat, m_peer)
ev["reg1"] = item("supports", 1, reg, m_peer)
ev["reg2"] = item("supports", 1, reg, m_peer)
ev["unk1"] = item("supports", 1, unknown, m_peer)
ev["unk2"] = item("supports", 1, unknown, m_peer)
for k_, v in ev.items():
    r, s = to_counts(v)
    print(f"{k_:10s} {fmt(v)} r={float(r):.4f} s={float(s):.4f}")
print("single sim run supports", fmt(item("supports", 1, rowan, m_sim)), "refutes", fmt(item("refutes", 1, rowan, m_sim)))
print("single bench run", fmt(item("refutes", 2, self_comp, m_bench)))

def total(keys):
    r = sum(to_counts(ev[k_])[0] for k_ in keys); s = sum(to_counts(ev[k_])[1] for k_ in keys)
    r, s = quant(r), quant(s)
    return r, s, from_counts(r, s)

seq = []
for label, add in [("logic", ["logic"]), ("lit desk-study calc", ["calc"]), ("peer discussion", ["pat_disc", "reg1", "reg2", "unk1", "unk2"]),
                   ("Rowan simulation", ["sim_rowan"]), ("Pat replication", ["sim_pat"]), ("DLA benchmark", ["bench_self"])]:
    seq += add
    r, s, o = total(seq)
    print(f"after {label:22s} r={float(r):.6f} s={float(s):.6f} {fmt(o)} P={float(P(o)):.3f} {belief_policy(o)}")
pr = sum(to_counts(ev[k_])[0] for k_ in ["pat_disc", "reg1", "reg2", "unk1", "unk2"]); ps = sum(to_counts(ev[k_])[1] for k_ in ["pat_disc", "reg1", "reg2", "unk1", "unk2"])
print("peer net r", float(pr), "s", float(ps))
for name, t0, out in [("simulation", m_sim, "+"), ("benchmarking", m_bench, "+"), ("peer-discussion", m_peer, "-")]:
    t = Trust.assigned(t0, day=0); o = t.observe(out, 0)
    print(name, out, fmt(t0), "->", fmt(o), "P", round(float(P(t0)), 3), "->", round(float(P(o)), 3))
print("gate regular", float(gate(i_reg, op(.4, .1, .5))))
# Rowan trust corroboration: Rowan's model claim corroborated
t = Trust.assigned(op(.8, .05, .15), day=0); o = t.observe("+", 0); print("rowan +", fmt(o))   # the ability relation itself, not the source trust
