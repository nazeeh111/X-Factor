"""Tight endpoint bounds on the critical face, conditional on proof.cpp.

No root finder, machine floats or ordinary decimal powers enter the certificate.
"""
from fractions import Fraction as F
from math import factorial
from pathlib import Path
import sys

PHYSICS = Path(__file__).resolve().parents[1] / "physics"
sys.path.insert(0, str(PHYSICS))
from certify import Chain, I, line
from review.rounding_proof import require, high, proof


def auxiliary():
    proof()
    # Tangent slope on the bath-to-warm arc. Concave in d after rearranging.
    e = F(".15")
    for d in (F(".5"), F("1.015")):
        require(e*high(d/F(".775")) < d-e, "temperature monotonicity")
    m0, p0, z0 = F(-3, 8), F("1.45"), F("1.366")
    L, M = F("1.016"), F("1.113")
    require(high(e/F("9.5")) < L and high(F("1.015")/F("9.5")) < M, "bath factors")
    require((p0-1-M)/(2*p0-1) > m0 and 1+M < 3, "slope clips")
    require(L*(1-m0)/3 < 1, "warm perturbation")
    require(L*(z0-1) < z0, "hazard ordering")
    require(p0*z0/(8*(p0-z0)+z0) < 1, "late-time cone")
    # exp(t) on [0,1/2] and -8 atanh(a). Include the binary threshold
    # used by the guard on the interval approximation to a.
    require(2*F(1, 2)**16/factorial(16) < F(1, 2**58), "exp tail")
    a = F("0.2701")
    require(8*a**41/(41*(1-a*a)) < F(1, 2**60), "log tail")


X = I("10.2115377667033283728773426174")
Y = I(".310825897140421252534569254386")
LOW = I("208.564336067119053187565962")
HIGH = I("208.564336067119053187565963")
MU = I(1)/1024
M = 4096


def chain(x):
    return Chain([I(0), I(".15"), I("1.015")], [I("2.5"), I("1.015"), x],
                 I("9.5"), I(".25"), I(".775"))


def gap(x, r, q):
    """Use the original generator and spectral projectors from the prior packet."""
    state = chain(x)
    decay = (state.s*r.ln()/state.gap).exp()
    cold, warm = [[1+z*decay for z in line(t, r)] for t in (state.F, state.N)]

    def power(a):
        return ((a/warm[1]).ln()*q).exp()

    return sum(p*(power(c)-power(w)) for p, c, w in zip(state.pi, cold, warm))/state.pi[0]


def in_rectangle(x, r):
    require(I("9.5")+I(363)/512 < x < I("9.5")+I(366)/512, "B23 rectangle")
    require(I(2545)/8192 < r < I(2548)/8192, "r rectangle")


def certificate():
    left = I(208)+I(591749)/2**20
    require(left < LOW < HIGH < left+I(1)/2**20, "outside dyadic strip")
    in_rectangle(X, Y)
    h = I("1e-22")
    in_rectangle(X+I(-1, 1)*h, Y+I(-1, 1)*h)
    gx = (gap(X+h, Y, LOW)-gap(X-h, Y, LOW))/(2*h)+I(-M, M)*h/2
    gy = (gap(X, Y+h, LOW)-gap(X, Y-h, LOW))/(2*h)+I(-M, M)*h/2
    lower = gap(X, Y, LOW)-(gx*gx+gy*gy)/(2*MU)
    upper = gap(X, Y, HIGH)
    require(lower > "1.09e-27" and upper < "-1.20e-27", "unresolved power comparison")
    require(gap(X, Y, I(209)) < 0, "integer control")
    print("global sign via local lower bound", lower)
    print("negative upper witness", upper)
    print("q* strictly between", LOW.lo, "and", HIGH.hi)
    strip = I(LOW.lo, HIGH.hi)
    radius = I("1e-10")
    require(2*gap(X, Y, strip) < MU*radius*radius, "contact enclosure")
    bx = X+I(-1, 1)*radius
    rr = Y+I(-1, 1)*radius
    in_rectangle(bx, rr)
    contact_time = -rr.ln()/chain(bx).gap
    require("10.211537766603" < bx < "10.211537766804", "B23 enclosure")
    require(".310825897040" < rr < ".310825897241", "r enclosure")
    require("1.165939883715" < contact_time < "1.165939884382", "time enclosure")
    print("B23", bx.report(12), "r", rr.report(12), "tau", contact_time.report(12))


if __name__ == "__main__":
    auxiliary()
    certificate()
