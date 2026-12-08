"""Subjective-logic helpers on exact rationals, following DLA Ontology ch 1.
Opinions are tuples (b, d, u) with base rate a carried separately (default 1/2)."""
from fractions import Fraction as F

W = F(2)
HALF = F(1, 2)
ALPHA = F(1)
BETA = F(2)
LAMBDA = F(4, 5)
Q = 1000000


def op(b, d, u):
    b, d, u = F(str(b)), F(str(d)), F(str(u))
    assert b + d + u == 1 and u > 0, (b, d, u)
    return (b, d, u)


def from_counts(r, s, w=W):
    r, s = F(r), F(s)
    t = r + s + w
    return (r / t, s / t, w / t)


def to_counts(o, w=W):
    b, d, u = o
    return (w * b / u, w * d / u)


def discount(t, o):
    b1, d1, u1 = t
    b2, d2, u2 = o
    return (b1 * b2, b1 * d2, d1 + u1 + b1 * u2)


def cumulative(*ops):
    r = sum(to_counts(o)[0] for o in ops)
    s = sum(to_counts(o)[1] for o in ops)
    return from_counts(r, s)


def averaging(o1, o2):
    b1, d1, u1 = o1
    b2, d2, u2 = o2
    k = u1 + u2
    return ((b1 * u2 + b2 * u1) / k, (d1 * u2 + d2 * u1) / k, 2 * u1 * u2 / k)


def P(o, a=HALF):
    return o[0] + a * o[2]


def rhe(x):
    """round half to even of a Fraction to an integer"""
    fl = x.numerator // x.denominator
    rem = x - fl
    if rem > F(1, 2):
        return fl + 1
    if rem < F(1, 2):
        return fl
    return fl if fl % 2 == 0 else fl + 1


def quant(x):
    return F(rhe(F(x) * Q), Q)


def decay(r, s, k, n):
    f = F(k) ** n
    return quant(r * f), quant(s * f)


def fmt(o, nd=3):
    return "(" + ", ".join(f"{float(x):.{nd}f}" for x in o) + ")"


def fx(o):
    return "(" + ", ".join(str(x) for x in o) + ")"


def gate(integrity, ability):
    return discount(integrity, ability)[0]


def item(direction, raw, source_trust, method_trust=None):
    raw = F(raw)
    if direction == "supports":
        base = from_counts(raw, 0)
    elif direction == "refutes":
        base = from_counts(0, raw)
    else:
        base = from_counts(raw / 2, raw / 2)
    x = discount(source_trust, base)
    if method_trust is not None:
        x = discount(method_trust, x)
    return x


def belief_policy(o, prev=None):
    b, d, u = o
    if prev == "accept":
        # hysteresis (ADD 7.5): stay accept unless b < 0.65 or u > 0.3
        if b < F(65, 100) or u > F(3, 10):
            pass
        else:
            return "accept"
    if b >= F(7, 10) and u <= F(1, 4):
        return "accept"
    if d >= F(7, 10) and u <= F(1, 4):
        return "reject"
    return "suspend"


class Trust:
    """direct trust relation with asymmetric accumulation, lazy decay by whole days"""

    def __init__(self, r=0, s=0, k=F(499, 500), day=0):
        self.r = quant(F(r))
        self.s = quant(F(s))
        self.k = F(k)
        self.day = day

    @classmethod
    def assigned(cls, o, **kw):
        r, s = to_counts(o)
        return cls(r, s, **kw)

    def decay_to(self, day):
        n = day - self.day
        if n > 0:
            self.r, self.s = decay(self.r, self.s, self.k, n)
            self.day = day

    def observe(self, outcome, day, weight=1):
        self.decay_to(day)
        if outcome == "+":
            self.r = quant(self.r + ALPHA * weight)
        else:
            self.s = quant(self.s + BETA * weight)
        return self.op()

    def op(self):
        return from_counts(self.r, self.s)
