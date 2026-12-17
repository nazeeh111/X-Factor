"""A direct finite-time instance in the rounding region, with directed enclosures."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/"support"/"frontiers"/"physics"))
from certify import Chain, I, line, require

chain = Chain([I(0), I(".15"), I("1.015")],
              [I("2.5"), I("1.015"), I("10.2")],
              I("9.5"), I(".25"), I(".775"))
r = I(".3107")
tau = -r.ln()/chain.gap
require(tau > 0, "finite positive time")
decay = (-chain.s*tau).exp()
x, y = [[1+decay*a for a in line(state,r)] for state in (chain.F,chain.N)]
print("time",tau.report(14))
for row in (x,y):
    print("ratios",*[a.report(14) for a in row])
def gap(q):
    return sum(w*((q*a.ln()).exp()-(q*b.ln()).exp()) for w,a,b in zip(chain.pi,x,y))/(q*(q-1))
for q in (208,209):
    print("F_c-F_h",q,gap(q).report(14))
require(gap(209) < 0 < gap(208),"power bracket")
