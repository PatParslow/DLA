from sl import *
r1=op(.85,.05,.10); lit=op(.8,.05,.15); k=F(99,100)
r,s=F(7597533,1000000),F(83333,1000000)
print("Mar18", fmt(from_counts(r,s)), float(P(from_counts(r,s))))
r,s=decay(r,s,k,28); o=from_counts(r,s); print("Apr15 review", float(r), float(s), fmt(o), "b",float(o[0]),"u",float(o[2]), "no-hyst", belief_policy(o), "hyst", belief_policy(o,"accept"))
r,s=decay(r,s,k,2); s6=item("qualifies",3,r1,lit); a,b=to_counts(s6)
r,s=quant(r+a),quant(s+b); o=from_counts(r,s); print("Apr17 S6", float(r), float(s), fmt(o), "b",float(o[0]),"u",float(o[2]), belief_policy(o), belief_policy(o,"accept"))
r2,s2=decay(r,s,k,28); o=from_counts(r2,s2); print("May15 review", float(r2), float(s2), fmt(o), float(o[0]), float(o[2]), belief_policy(o,"accept"))
for n in range(20,29):
    x,y=decay(r,s,k,n); oo=from_counts(x,y); print(n, round(float(oo[0]),4), round(float(oo[2]),4))
# gap reopen salience: goal satisfied/ended -> importance low
print("contested?", o[0]>=F(3,10) and o[1]>=F(3,10))
