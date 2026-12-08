from sl import *

print("Ont 1.4.2 Ben", fmt(from_counts(4,1)), float(P(from_counts(4,1))), fmt(from_counts(20,5)), float(P(from_counts(20,5))))
print("Ont 1.5.3 Rowan", fmt(discount(op(.8,.05,.15), op(.7,.1,.2))))
# 3.5.2
r1=op(.85,.05,.10); r2=op(.3,.2,.5); sam=op(.7,.05,.25); eli=op(.2,.1,.7); lit=op(.8,.05,.15); tes=op(.6,.1,.3)
# ADR-021: R1 peer-reviewed, no doubt; R2 unreviewed, unknown author (good faith);
# Sam and Eli testimony discounted by their general integrity records
e1=item("supports",1,r1,lit); e2=item("supports",1,discount(op(.5,0,.5),r2),lit)
e3=item("supports",1,discount(op(.9,.02,.08),sam),tes); e4=item("refutes",1,discount(op(.6,.05,.35),eli),tes)
# 4.4.3 effective integrity: Ben, general r=6; java s=2 (one negative); learning-science sees java at 1/4
print("4.4.3 Ben java", fx(from_counts(6,2)), "learning-science", fx(from_counts(6,F(1,2))), "gate", gate(from_counts(6,F(1,2)),op(.5,.1,.4)))
print("3.5.2", fmt(e1),fmt(e2),fmt(e3),fmt(e4), fmt(averaging(e1,e2)), fmt(cumulative(averaging(e1,e2),e3,e4)))
# 4.4.2 Sam Kotlin
print("4.4.2", fmt(discount(op(.3,0,.7), op(.8,.05,.15))))
print("4.6.1", fmt(from_counts(8,2)), fmt(from_counts(8,1)))
p1=discount(op(.8,.05,.15),op(.7,.1,.2)); p2=discount(op(.5,.1,.4),op(.8,0,.2))
print("4.6.3", fmt(p1),fmt(p2),fmt(cumulative(p1,p2)), [float(x) for x in to_counts(p1)+to_counts(p2)])
print("4.9 gate", float(gate(op(.9,.02,.08),op(.8,.05,.15))))
# 5.5.4
base=cumulative(averaging(e1,e2),e3,e4)
st=item("supports",3,r1,lit)
print("5.5.4 study", fmt(st), fmt(cumulative(base,st,st,st,st,st)))
# Vol 7 2.6.1
att=discount(op(.6,.1,.3),op(.7,.1,.2)); print("V7 2.6.1 att",fmt(att), "gate", float(gate(op(.5,0,.5),att)), fmt(from_counts(9,2)))
# Vol7 3.9.4 integrity (0.70,0.05,0.25) + two negatives beta=2
r,s=to_counts(op(.7,.05,.25)); print("V7 3.9.4", float(r), float(s), fmt(from_counts(r,s+4)))
# Vol7 4.4.3
rel=discount(op(.8,.05,.15),discount(op(.6,.1,.3),from_counts(1,0))); ver=discount(lit,discount(r1,from_counts(3,0)))
print("V7 4.4.3", fx(rel), fx(ver), fmt(cumulative(rel,ver,ver)))
# Vol 7 attestation basis 23/1
print("V7 4.3.6 basis", fmt(from_counts(23,2)), fmt(from_counts(23,1)))
# recursion band
print("P Ama recursion (0.71,0.09,0.20)", float(P(op(.71,.09,.20))), "ADD 7.3.5", float(P(op(.71,.07,.22))), float(P(op(.62,.08,.30))))
