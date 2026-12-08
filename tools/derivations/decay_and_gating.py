from fractions import Fraction as F
def op(r,s,W=2): t=r+s+W; return (r/t,s/t,W/t)
def disc(a,b): return (a[0]*b[0], a[0]*b[1], a[1]+a[2]+a[0]*b[2])
def ev(o,W=2): return (W*o[0]/o[2], W*o[1]/o[2])
def avg(o1,o2):
    k=o1[2]+o2[2]; return ((o1[0]*o2[2]+o2[0]*o1[2])/k,(o1[1]*o2[2]+o2[1]*o1[2])/k,2*o1[2]*o2[2]/k)
fl=lambda o: tuple(round(float(x),3) for x in o)
d=lambda x: F(str(x))
sup=op(1,0); ref=op(0,1)
lit=(d(.80),d(.05),d(.15)); tes=(d(.60),d(.10),d(.30))
e1=disc(lit,disc((d(.85),d(.05),d(.10)),sup))
e2=disc(lit,disc((d(.30),d(.20),d(.50)),sup))
e3=disc(tes,disc((d(.70),d(.05),d(.25)),sup))
e4=disc(tes,disc((d(.20),d(.10),d(.70)),ref))
g12=avg(e1,e2)
for n,o in [('e1',e1),('e2',e2),('e3',e3),('e4',e4),('g12',g12)]: print(n,fl(o),[round(float(x),3) for x in ev(o)])
r=sum(ev(o)[0] for o in [g12,e3,e4]); s=sum(ev(o)[1] for o in [g12,e3,e4])
print('all',fl(op(r,s)))
r2=sum(ev(o)[0] for o in [g12,e3]); s2=sum(ev(o)[1] for o in [g12,e3]); print('noEli',fl(op(r2,s2)))
# decay
k=F(998,1000); f=k**365; print('decay365', float(f), fl(op(8*f,2*f)))
f30=k**30; print('decay30', fl(op(8*f30,2*f30)))
print('2pos1neg', fl(op(2,2)))
print('ben45',fl(op(4,1)), float(F(5,7)))
print('gate',fl(disc((d(.9),d(.02),d(.08)),(d(.8),d(.05),d(.15)))))
# competence decay k=0.995: Ama r?
o=(d(.71),d(.07),d(.22)); rr,ss=ev(o); print('ama ev',float(rr),float(ss))
for days in (30,90,120):
  f=F(995,1000)**days; print(days, fl(op(rr*f,ss*f)))
# Ben 1 refuted claim from 3 corroborated new source
print('3pos1neg',fl(op(3,2)))
# self trust Ama example: start r=0 s=0; 14 predictions 11 correct 3 wrong
print('self 11/3', fl(op(11,6)))
# gate for source with 3 positive integrity and 2 ability
print('gate small', fl(disc(op(3,0),op(2,0))))
print(fl(op(3,0)), fl(op(2,0)))
# transfer kotlin
print('kotlin', fl(disc((d(.3),0,d(.7)),(d(.8),d(.05),d(.15)))))
# P of severity example
