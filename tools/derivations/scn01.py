from sl import *
from datetime import date

D0 = date(2026, 10, 2)
def day(m, d, y=2026):
    return (date(y, m, d) - D0).days

K = F(199, 200)  # learner competence decay per day 0.995

T_checker = from_counts(40, 0)   # exercise checker, ability in object-reference-semantics
T_quiz = from_counts(20, 0)      # weekly practice quiz (VLE), ability
T_meas = from_counts(12, 0)      # method measurement in 903
T_probe = from_counts(6, 0)      # method probe-learner in 903
T_obs = from_counts(4, 0)        # method observation in 903
T_self = from_counts(8, 1)       # self-trust judging-understanding:903
# Ama as a source on themself: ability in self-report (3/5, 0, 2/5), discounted by
# their integrity, assigned in general at onboarding (1/2, 0, 1/2) (ADR-021)
AMA_SELF = discount(op(.5, 0, .5), op(.6, 0, .4))
for n, t in [("checker", T_checker), ("quiz", T_quiz), ("meas", T_meas), ("probe", T_probe), ("obs", T_obs), ("self", T_self)]:
    print(n, fx(t), fmt(t))

items = []  # (name, day, opinion)
def add(name, d, direction, raw, src, meth):
    o = item(direction, raw, src, meth)
    items.append((name, d, o))
    r, s = to_counts(o)
    print(f"  item {name} day {d} {direction} raw {raw}: {fmt(o)} r={float(r):.4f} s={float(s):.4f}")

def conf(at):
    r = F(0); s = F(0)
    for name, d, o in items:
        if d <= at:
            rr, ss = to_counts(o)
            f = K ** (at - d)
            r += rr * f; s += ss * f
    r, s = quant(r), quant(s)
    return r, s, from_counts(r, s)

prev = "suspend"
def show(label, at):
    global prev
    r, s, o = conf(at)
    pos = belief_policy(o, prev)
    goal = o[0] >= F(7, 10) and o[2] <= F(1, 4)
    print(f"{label} day {at}: r={float(r):.6f} s={float(s):.6f} conf {fmt(o)} P={float(P(o)):.3f} belief {prev}->{pos} G1met={goal}")
    prev = pos
    return o

add("e1 quiz Oct2 q7 wrong", day(10, 2), "refutes", 1, T_quiz, T_meas)
add("e1b quiz Oct2 q3 right", day(10, 2), "supports", 1, T_quiz, T_meas)
show("after Oct 2 quiz", day(10, 2))
# Nov 5 tutorial: 4 exercises auto-checked, 3 right 1 wrong; one live explanation observation x1.5
for i in range(3):
    add(f"e2.{i+1} ex{i+1} right", day(11, 5), "supports", 1, T_checker, T_meas)
add("e3 ex4 wrong", day(11, 5), "refutes", 1, T_checker, T_meas)
add("e4 live explanation", day(11, 5), "supports", F(3, 2), T_self, T_probe)
show("after Nov 5 tutorial", day(11, 5))
# Nov 20 probe: 3 exercises right, one explanation
for i in range(4):
    add(f"e5.{i+1} probe ex right", day(11, 20), "supports", 1, T_checker, T_meas)
add("e6 probe explanation", day(11, 20), "supports", F(3, 2), T_self, T_probe)
show("after Nov 20 probe", day(11, 20))
add("e6b quiz Nov27 right", day(11, 27), "supports", 1, T_quiz, T_meas)
add("e6c quiz Nov27 right", day(11, 27), "supports", 1, T_quiz, T_meas)
show("after Nov 27 quiz", day(11, 27))
show("Dec 21 review", day(12, 21))
show("Jan 20 review", day(1, 20, 2027))
show("Feb 17 review", day(2, 17, 2027))
add("e7 peer explanation to Ben", day(2, 18, 2027), "supports", 1, T_self, T_obs)
show("Feb 18 peer explanation", day(2, 18, 2027))
add("e8 quiz Mar4 right", day(3, 4, 2027), "supports", 1, T_quiz, T_meas)
add("e8b quiz Mar4 right", day(3, 4, 2027), "supports", 1, T_quiz, T_meas)
show("Mar 4 quiz", day(3, 4, 2027))
for i in range(2):
    add(f"e9.{i+1} revision probe right", day(4, 21, 2027), "supports", 1, T_checker, T_meas)
show("Apr 21 revision probe", day(4, 21, 2027))
show("May 10 exam day", day(5, 10, 2027))

print("\n--- Ama's stance on claim 14630 (copy on assignment) ---")
st = [(F(3), F(0), "Oct 14 inferred from statement")]
print("Oct 14", fmt(from_counts(3, 0)), fx(from_counts(3, 0)))
print("Nov 5 stated reversal s+=3", fmt(from_counts(3, 3)), fx(from_counts(3, 3)))
print("Nov 20 probe explanation s+=3", fmt(from_counts(3, 6)), fx(from_counts(3, 6)))


print("\n--- interfaces competence claim (with decay) ---")
T_cw = from_counts(20, 0)
T_self_if = from_counts(6, 1)
T_probe_if = from_counts(5, 0)
print("T_self_if", fmt(T_self_if), "T_probe_if", fmt(T_probe_if))
items2 = []
def add2(name, d, direction, raw, src_, meth):
    o = item(direction, raw, src_, meth); items2.append((name, d, o))
    r, s = to_counts(o); print(f"  {name} day {d} {direction} raw {raw}: {fmt(o)} r={float(r):.4f} s={float(s):.4f}")
def conf2(at):
    r = F(0); s = F(0)
    for n, d, o in items2:
        if d <= at:
            rr, ss = to_counts(o); f = K ** (at - d); r += rr * f; s += ss * f
    r, s = quant(r), quant(s); return r, s, from_counts(r, s)
def sh2(l, at):
    r, s, o = conf2(at); print(f"{l} day {at}: r={float(r):.6f} s={float(s):.6f} {fmt(o)} P={float(P(o)):.3f} b,d,u exact? {o[0]>=F(7,10)}")
add2("Nov26 tutorial explanation live x1.5", day(11, 26), "supports", F(3, 2), T_self_if, T_probe_if)
sh2("after Nov 26", day(11, 26))
for q in ["q4 wrong", "q5 wrong"]:
    add2("Dec11 cw " + q + " open-book x0.5", day(12, 11), "refutes", F(1, 2), T_cw, T_meas)
add2("Dec11 cw q2 right open-book x0.5", day(12, 11), "supports", F(1, 2), T_cw, T_meas)
sh2("after Dec 11", day(12, 11))
sh2("Jan 12 before contest", day(1, 12, 2027))
add2("Jan12 contest testimony self-report x0.5", day(1, 12, 2027), "supports", F(1, 2), AMA_SELF, op(.6, .1, .3))
sh2("Jan 12 after contest", day(1, 12, 2027))
for i in range(3):
    add2(f"Jan20 probe ex{i+1} right", day(1, 20, 2027), "supports", 1, T_checker, T_meas)
add2("Jan20 probe explanation live x1.5", day(1, 20, 2027), "supports", F(3, 2), T_self_if, T_probe_if)
sh2("Jan 20 after probe", day(1, 20, 2027))
sh2("Apr 22 before", day(4, 22, 2027))
for i in range(3):
    add2(f"Apr28 revision probe ex{i+1} right", day(4, 28, 2027), "supports", 1, T_checker, T_meas)
add2("Apr28 revision explanation live x1.5", day(4, 28, 2027), "supports", F(3, 2), T_self_if, T_probe_if)
sh2("Apr 28 after revision probe", day(4, 28, 2027))
sh2("May 10 exam", day(5, 10, 2027))

print("\n--- self-trust explaining:903 ---")
t = Trust(5, 2, k=F(499, 500), day=day(10, 30))
print("Oct30", fmt(t.op()), float(P(t.op())))
o = t.observe("+", day(11, 5)); print("Nov5 +", t.r, t.s, float(t.r), float(t.s), fmt(o), float(P(o)))
print("\n--- strand peer explainer ---", fmt(from_counts(3, 0)), fmt(from_counts(4, 0)))
print("goal priorities", F(3, 5) * F(5, 4), F(3, 5) * F(3, 2), "salience old", F(3, 4) * F(1, 2) * F(3, 4), "new", F(9, 10) * F(1, 2) * 1)
print("interest claim self-report x1.5", fmt(item("supports", F(3, 2), AMA_SELF, op(.6, .1, .3))))
print("gate Ama 903", gate(op(.5, 0, .5), (F(0), F(0), F(1))))
print("misconception salience", F(7,10)*F(3,5)*1)
# exact values for key states of 903 claim
for lab, at in [("Nov27", day(11,27)), ("Dec21", day(12,21)), ("Feb17", day(2,17,2027)), ("Mar4", day(3,4,2027))]:
    r, s, o = conf(at); print(lab, "exact b", float(o[0]), "u", float(o[2]))
