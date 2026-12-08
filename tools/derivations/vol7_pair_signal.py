from fractions import Fraction as F
# pair signal computation for Ama-Ben
lam = dict(i=F(35,100), o=F(20,100), v=F(15,100), t=F(20,100), k=F(10,100))
def w(i,o,v,t,k): return lam['i']*i+lam['o']*o+lam['v']*v+lam['t']*t+lam['k']*k
# Ama-Ben: 8 responds_to in window -> i=min(1,8/10)=0.8; objects A={q1,q2,q3,ex4,ex5}, B={q1,q2,ex4,ex5,ex6,proj} -> J=4/7
i=F(8,10); o=F(4,7)
# vocab: Ama 40 labels, Ben 35, shared 18; overlap coefficient = 18/35; base rate for domain 0.25
ov=F(18,35); base=F(1,4); v=max(F(0),(ov-base)/(1-base))
# trust: modelled trust Ama->Ben (0.6,0.1,0.3) Ben->Ama (0.7,0.05,0.25): t = min belief = 0.6
t=F(6,10)
k=F(2,3) # tools Jaccard: shared channel, shared IDE, repo: 2 of 3
print("v",v,float(v)); wab=w(i,o,v,t,k); print("w_AB",wab,float(wab))
edges={('A','B'):float(wab),('A','C'):0.48,('A','D'):0.41,('B','C'):0.55,('B','D'):0.30,('C','D'):0.44,
('D','E'):0.18,('A','E'):0.12,('C','E'):0.25,('S','A'):0.15,('S','R'):0.58,('S','C'):0.10,('R','E'):0.05}
th=0.2
E={e:x for e,x in edges.items() if x>=th}
print(E)
nodes=sorted({n for e in E for n in e})
deg={n:0 for n in nodes}
for (a,b),x in E.items(): deg[a]+=x; deg[b]+=x
m=sum(E.values())
def Q(part):
    q=0
    for c in part:
        Lc=sum(x for (a,b),x in E.items() if a in c and b in c)
        dc=sum(deg[n] for n in c)
        q+=Lc/m-(dc/(2*m))**2
    return q
for part in [[set('ABCDE'),set('SR')],[set('ABCD'),set('E'),set('SR')],[set('ABCD'),set('ESR')],[set('ABCDESR')]]:
    print([''.join(sorted(c)) for c in part], round(Q(part),4))
print(deg, m)
