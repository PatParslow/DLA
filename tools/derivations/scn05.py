from sl import *
from datetime import date, timedelta
D0 = date(2026, 10, 5)
def dn(d): return (d - D0).days

def term_weeks(y):
    ws = []
    for start, n in [(date(y, 10, 5), 10), (date(y + 1, 1, 11), 10), (date(y + 1, 4, 19), 6)]:
        for i in range(n):
            ws.append(start + timedelta(weeks=i, days=2))  # Wednesdays
    return ws

def schedule(y, n_checks, n_wrong, seed_offset=0):
    """deterministic spread: n_checks over the year's teaching weeks; wrong ones spaced evenly"""
    ws = term_weeks(y)
    out = []
    for i in range(n_checks):
        d = ws[(i * len(ws)) // n_checks]
        out.append(d)
    wrong_idx = set((j * n_checks) // max(n_wrong, 1) + seed_offset for j in range(n_wrong)) if n_wrong else set()
    return [(d, "-" if i in wrong_idx else "+") for i, d in enumerate(out)]

K = F(499, 500)
def run(name, events, checkpoints, start_r=0, start_s=0, start_day=None):
    t = Trust(start_r, start_s, k=K, day=dn(start_day) if start_day else 0)
    ev = sorted(events)
    cps = sorted(checkpoints, key=lambda x: x[1])
    i = 0
    res = {}
    for cp_label, cp in cps:
        while i < len(ev) and ev[i][0] <= cp:
            t.observe(ev[i][1], dn(ev[i][0])); i += 1
        t.decay_to(dn(cp))
        o = t.op(); res[cp_label] = o
        print(f"{name:12s} {cp_label:22s} {cp} r={float(t.r):8.4f} s={float(t.s):7.4f} {fmt(o)} P={float(P(o)):.3f}")
    return res

cps = [("end autumn 2026", date(2026, 12, 11)), ("end Y1 teaching", date(2027, 5, 28)), ("start Y2", date(2027, 10, 4)),
       ("end Y2 teaching", date(2028, 5, 26)), ("start Y3", date(2028, 10, 2)), ("end Y3 teaching", date(2029, 5, 25))]

ex = schedule(2026, 36, 8) + schedule(2027, 40, 5, 3) + schedule(2028, 40, 4, 5)
print("explaining events", len(ex), sum(1 for e in ex if e[1] == "-"))
run("explaining", ex, cps)
rd = schedule(2026, 6, 3) + schedule(2027, 8, 3, 1) + schedule(2028, 8, 2, 2)
print("readiness events", len(rd), sum(1 for e in rd if e[1] == "-"))
run("readiness", rd, cps)

# capability claim can(self, explain, 903): evidence self-prediction-check, source = exercise checker (20/21,0,1/21), method reflection (6/7? use counts 10,1)
checker = from_counts(40, 0); m_refl = from_counts(10, 1)
pos = item("supports", 1, checker, m_refl); neg = item("refutes", 1, checker, m_refl)
print("check items", fmt(pos), fmt(neg), [float(x) for x in to_counts(pos)])
KC = F(99, 100)
def cap(events, at):
    r = F(0); s = F(0)
    for d, o in events:
        if d <= at:
            f = KC ** (dn(at) - dn(d)); rr, ss = to_counts(pos if o == "+" else neg); r += rr * f; s += ss * f
    r, s = quant(r), quant(s); return from_counts(r, s)
for lab, cp in cps:
    o = cap(ex, cp); print(f"capability  {lab:22s} {fmt(o)} P={float(P(o)):.3f} {belief_policy(o)}")
# summer gap: just before summer and after
for lab, cp in [("Y1 Jun 30", date(2027, 6, 30)), ("Y1 Sep 30", date(2027, 9, 30))]:
    o = cap(ex, cp); print(f"capability  {lab:22s} {fmt(o)}")

# extraction self-trust: year 3 model change. weekly 15 predictions; baseline 93% then 3 weeks at 81%
ext = []
for y in (2026, 2027):
    for w in term_weeks(y):
        for j in range(15):
            ext.append((w, "-" if j in (3,) else "+"))   # 14/15 = 93.3%
y3 = term_weeks(2028)
for wi, w in enumerate(y3):
    bad = (3, 7, 11) if 2 <= wi <= 4 else (3,)
    for j in range(15):
        ext.append((w, "-" if j in bad else "+"))
cps3 = [("end Y2 teaching", date(2028, 5, 26)), ("Y3 week 2", date(2028, 10, 14)), ("Y3 week 5 (after drop)", date(2028, 11, 4)), ("Y3 week 8", date(2028, 11, 25)), ("end Y3 teaching", date(2029, 5, 25))]
run("extraction", ext, cps3)
print("judging-readiness Ontology example", fmt(op(.40, .25, .35)), [float(x) for x in to_counts(op(.40, .25, .35))])
