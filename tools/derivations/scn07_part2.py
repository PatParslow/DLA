from sl import *
r1 = op(.85, .05, .10); lit = op(.8, .05, .15)
ra, sa = F(7597533,1000000), F(83333,1000000)
k = F(99, 100)
s6 = item("qualifies", 3, r1, lit); r6, s6s = to_counts(s6)
for days in [18,21,25,28,30,35]:
    rr, ss = decay(ra, sa, k, days)
    o0=from_counts(rr,ss)
    r7, s7 = quant(rr + r6), quant(ss + s6s)
    o = from_counts(r7, s7)
    print(days, "before", fmt(o0), "after S6", fmt(o), float(o[0]), float(o[2]), belief_policy(o,"accept"), belief_policy(o,None))
    for more in range(1, 60):
        a, b_ = decay(r7, s7, k, more)
        oo = from_counts(a, b_)
        if oo[0] < F(65, 100) or oo[2] > F(3, 10):
            print("   reverts after", more, "more days", fmt(oo), float(oo[0]), float(oo[2])); break
