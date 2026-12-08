from sl import *
before=(F(4711488,1000000)/F(6924390,1000000),F(212902,1000000)/F(6924390,1000000),F(2,1)/F(6924390,1000000))
T=Trust(F(4711488,1000000),F(212902,1000000)); before=T.op()
T.s=quant(T.s+2); T1=T.op(); T.s=quant(T.s+2); T2=T.op()
print("T before",fmt(before),"T1",fmt(T1),"T2",fmt(T2))
desk=op(.75,.05,.20); jls=op(.9,.02,.08); tes=op(.6,.1,.3)
sam=discount(op(.9,.02,.08),op(.7,.05,.25))  # ability discounted by integrity (ADR-021)
jdk=from_counts(40,0); mexp=from_counts(12,0)
ex=item("refutes",3,jdk,mexp); print("experiment item",fmt(ex),[float(x) for x in to_counts(ex)])
tdoc_b=item("supports",1,before,desk); tdoc_1=item("supports",1,T1,desk); tdoc_2=item("supports",1,T2,desk)
jd=item("refutes",1,jls,desk); sm=item("refutes",1,sam,tes)
for lbl,its in [("Jan 18 T doc only",[tdoc_b]),("after exp1 (T at old trust)",[tdoc_b,ex]),("after exp1+2+3",[tdoc_b,ex,ex,ex]),
                ("+ JLS 5.1.7",[tdoc_b,ex,ex,ex,jd]),("recomputed with T1",[tdoc_1,ex,ex,ex,jd]),("+Sam, T2",[tdoc_2,ex,ex,ex,jd,sm])]:
    o=cumulative(*its); print(f"{lbl:30s} {fmt(o)} {belief_policy(o)}")
# JLS-derived claim "boxing caches -128..127; outside not guaranteed identical": JLS doc + 3 experiments supporting
o=cumulative(item("supports",1,jls,desk),*[item("supports",3,jdk,mexp)]*3); print("JLS cache claim",fmt(o),belief_policy(o))
runner=from_counts(30,0); meas=from_counts(12,0)
cl={"D1 interning":[item("supports",1,jls,desk)],"D3 switch":[item("supports",1,sam,tes),item("supports",1,runner,meas),item("supports",1,runner,meas)],
    "D4 capacity":[],"D5 HashMap null":[item("supports",1,sam,tes),item("supports",1,runner,meas)]}
for k,oth in cl.items():
    vals=[cumulative(item("supports",1,t,desk),*oth) for t in (before,T1,T2)]
    print(k," -> ".join(fmt(v) for v in vals))
fin=cumulative(item("supports",1,before,desk)); fb=cumulative(item("supports",1,T1,desk))
print("finally claim before", fmt(fin), "with T1", fmt(fb))
d6=[item("supports",1,T1,desk),ex,ex]; print("D6 finally after two experiments (T1)",fmt(cumulative(*d6)), belief_policy(cumulative(*d6)))
d6b=[item("supports",1,T2,desk),ex,ex,item("refutes",1,jls,desk)]; print("D6 +JLS T2",fmt(cumulative(*d6b)), belief_policy(cumulative(*d6b)))
print("C_flood P", float(P(cumulative(*[item("supports",1,from_counts(6,0),op(.6,.1,.3))]*3))))
