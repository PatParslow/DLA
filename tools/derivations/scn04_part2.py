from sl import *
from datetime import date
D0=date(2026,12,2)
def day(m,d,y=2027): return (date(y,m,d)-D0).days
KI=F(999,1000)
b=Trust.assigned(op(.6,0,.4),k=KI,day=0)
b.decay_to(day(2,1)); o=b.op(); print("benev Feb1",fmt(o),float(b.r),float(o[2]), o[0]>=F(1,2) and o[2]<=F(2,5))
b.observe("+",day(2,10)); b.observe("+",day(2,24)); b.decay_to(day(3,3)); o=b.op(); print("benev Mar3",fmt(o),o[0]>=F(1,2) and o[2]<=F(2,5))
i=Trust.assigned(op(.5,0,.5),k=KI,day=0)
for d in [day(12,9,2026),day(12,16,2026),day(1,6),day(1,13),day(1,27),day(2,3),day(2,10),day(2,24),day(3,2),day(3,3)]:
    i.observe("+",d)
i.decay_to(day(2,1)); 
