from sl import *
k=F(99,100)**7
ev={4:'-',5:'-',6:None,7:'+',8:'+',9:None,10:'+',11:'+',12:'+'}
r=s=F(0)
for w in range(4,13):
    r,s=quant(r*k),quant(s*k)
    if ev[w]=='+': r+=1
    elif ev[w]=='-': s+=1
    o=from_counts(r,s); print("is_cop wk",w,fmt(o), "nodecay")
r=s=F(0)
for w in range(1,19):
    r=quant(r*k)+1; s=quant(s*k)
    if w in (3,8,10,11,12,18): print("cohesion wk",w,fmt(from_counts(r,s)), fmt(from_counts(w,0)))
# Chen contributor wk3: r=2,s=1
print("Chen", fmt(from_counts(2,1)), fmt(from_counts(3,1)))
# gated label 'print the boundary' usages by principals (g): integrity (1/2,0,1/2) x ability in recursion
integ=op(.5,0,.5)
ab={"Ama":from_counts(4,1),"Chen":from_counts(5,1),"Dara":from_counts(3,0),"p4":from_counts(2,0),"p5":from_counts(2,1)}
g={k_:gate(integ,v) for k_,v in ab.items()}; print({k_:(str(v),round(float(v),3)) for k_,v in g.items()})
uses={5:["Dara","Chen"],6:["Dara","Ama","Chen","n1"],7:["Dara","Ama","Chen","p4","n2","Ama"]}
tot=F(0); elems=0; who=set()
for w in (5,6,7):
    for u in uses[w]:
        elems+=1; tot+=g.get(u,F(0))
        if g.get(u,F(0))>0: who.add(u)
    print("wk",w,"raw",elems,"weighted",tot,float(tot),"gated labellers",len(who))
# Dara explorer + / Ben integrity +
print("Ama integrity after credit", fmt(from_counts(3,0)), "Chen explorer", fmt(from_counts(1,0)))
# DLA's own participation peripheral: windows consistent 8 -> 
print("Eli rows", [fmt(from_counts(n,0)) for n in (1,2,1,3,1,4)])
