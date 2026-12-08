from sl import *
from datetime import date
k=F(99,100); r1=op(.85,.05,.10); lit=op(.8,.05,.15)
st=item("supports",3,r1,lit); rs=to_counts(st)[0]
r,s=F(705641,1000000),F(83333,1000000); last=date(2027,3,1)
for d in [date(2027,3,10),date(2027,3,12),date(2027,3,14),date(2027,3,16),date(2027,3,18)]:
    r,s=decay(r,s,k,(d-last).days); last=d; r=quant(r+rs)
    o=from_counts(r,s); print(d, float(r), float(s), fmt(o), float(o[0]), float(o[2]), belief_policy(o,"suspend"), float(P(o)))
r,s=decay(r,s,k,28); o=from_counts(r,s); print("Apr15",float(r),float(s),fmt(o),float(o[0]),float(o[2]),belief_policy(o),belief_policy(o,"accept"))
r,s=decay(r,s,k,2); a,b=to_counts(item("qualifies",3,r1,lit)); r,s=quant(r+a),quant(s+b); o=from_counts(r,s); print("Apr17",float(r),float(s),fmt(o),float(o[0]),float(o[2]),belief_policy(o,"accept"))
for n in range(20,32):
    x,y=decay(r,s,k,n); oo=from_counts(x,y); print(n, float(x), float(y), fmt(oo), round(float(oo[0]),4), round(float(oo[2]),4))
