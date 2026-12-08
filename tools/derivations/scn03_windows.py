from sl import *
# windows W1..W20 (weekly from 12 Oct 2026)
# cohesion: +1 per window where cluster persists above thresholds, s+1 per window below
coh = [1,1,1,1,1,0,1,1,1,1,1,0,0,0,1,1,1,1,1,1]
r=s=0
print("cohesion")
for i,c in enumerate(coh,1):
    if c: r+=1
    else: s+=1
    o=from_counts(r,s)
    if i in (3,5,6,8,11,14,16,20): print(f" W{i} r={r} s={s} {fmt(o)} {fx(o)}")
# is_cop: per window, each characteristic met -> +1/3, not met -> s +1/3
dom = [1]*20
eng = [0,0,1,1,1,0,1,1,1,1,1,0,0,0,1,1,1,1,1,1]
rep = [0,0,0,0,0,0,0,1,1,1,1,0,0,0,1,1,1,1,1,1]
r=s=F(0)
print("is_cop")
for i in range(20):
    for ch in (dom[i],eng[i],rep[i]):
        if ch: r+=F(1,3)
        else: s+=F(1,3)
    o=from_counts(r,s)
    if i+1 in (3,8,10,11,14,16,20): print(f" W{i+1} r={r} s={s} {fmt(o)} {float(o[0]):.4f} {float(o[2]):.4f}")
# gating weights
integ = op(.5,0,.5)
abil = {"Ama":from_counts(4,1),"Ben":from_counts(2,1),"Dara":from_counts(3,0),"Chen":from_counts(5,1),"Eli":(F(0),F(0),F(1))}
g = {k:gate(integ,v) for k,v in abil.items()}
for k,v in g.items(): print("g",k,v,float(v))
# label "arrow rule" usages per window: list of (window, labeller)
uses = [(4,"Ama"),(4,"N1"),(5,"Chen"),(5,"Ama"),(5,"N1"),(6,"Ben"),(7,"Ama"),(7,"Chen"),(7,"N2"),(7,"Dara"),
        (8,"Chen"),(8,"Ama"),(8,"Ben"),(8,"N1"),(9,"Ama"),(9,"Chen"),(9,"Dara"),(9,"N3"),(10,"Chen"),(10,"Ama"),
        (10,"Ben"),(10,"Dara"),(10,"N1"),(11,"Ama"),(11,"Chen"),(11,"Dara"),(11,"Ben")]
tot=F(0); raw=0; who=set()
for w in range(1,13):
    for (ww,l) in uses:
        if ww==w:
            raw+=1; tot+=g.get(l,F(0))
            if g.get(l,F(0))>0: who.add(l)
    print(f" W{w} raw usages {raw} weighted {float(tot):.4f} exact {tot} distinct-trusted {len(who)}")
# participation mode opinions: windows consistent/inconsistent since assignment
print("Dara observer W1-4:", fmt(from_counts(4,0)))
print("Dara peripheral after 3 windows W5-7:", fmt(from_counts(3,0)), "W8:", fmt(from_counts(4,0)))
print("Dara contributor W9-12 (4 consistent):", fmt(from_counts(4,0)), "W16 (6 consistent, 1 not):", fmt(from_counts(6,1)))
print("Ama contributor W4-12 9 consistent 0:", fmt(from_counts(9,0)), "practitioner W16-19 4:", fmt(from_counts(4,0)))
print("Eli observer W1-12 (8 consistent, 4 no signal):", fmt(from_counts(8,0)))
# attribution trust events
t = Trust.assigned(integ, day=0); o=t.observe("+",0); print("Ben integrity +", fmt(o), fx(o))
t = Trust(0,0,day=0); o=t.observe("+",0); print("Dara explorer +", fmt(o), fx(o))
# Dara's g after explorer evidence doesn't change ability in 903
# strand Ama peer explainer opinion
print("Ama peer explainer strand 3 obs", fmt(from_counts(3,0)), "5 obs", fmt(from_counts(5,0)))
