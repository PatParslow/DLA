exec(open('scn02_corroboration.py').read().split("def total")[0])
from datetime import date
k=F(499,500); D0=date(2027,1,26)   # standard decay class (#5)
dated=[("logic",date(2027,1,26)),("calc",date(2027,1,29)),("bench_self",date(2027,2,2)),
       ("pat_disc",date(2027,2,4)),("reg1",date(2027,2,4)),("reg2",date(2027,2,4)),("unk1",date(2027,2,4)),("unk2",date(2027,2,4)),
       ("sim_rowan",date(2027,2,10)),("sim_pat",date(2027,2,24))]
def at(dt):
    r=F(0);s=F(0)
    for n,d in dated:
        if d<=dt:
            f=k**(dt-d).days; rr,ss=to_counts(ev[n]); r+=rr*f; s+=ss*f
    r,s=quant(r),quant(s); return r,s,from_counts(r,s)
for lbl,dt in [("Jan26",date(2027,1,26)),("Jan29",date(2027,1,29)),("Feb2",date(2027,2,2)),("Feb4",date(2027,2,4)),("Feb10",date(2027,2,10)),("Feb24",date(2027,2,24))]:
    r,s,o=at(dt); print(lbl, float(r), float(s), float(r+s), fmt(o), round(float(P(o)),3), belief_policy(o))
print("reducible est", 1-F(362,1000), float(F(4,5)*(1-F(362,1000))*F(3,4)))
for n,c,t in [("logic",F(3,10),m_logic),("desk",F(94,100),op(.75,.05,.2)),("lit",F(128,100),op(.8,.05,.15)),("sim",F(1332,100),m_sim),("bench",F(364,100),m_bench),("peer",F(2336,100),m_peer)]:
    print(n, float(c), round(float(P(t)),3), round(float(c/P(t)),3))
