"""Strict reversal with a physical boundary preparation. Run from the replay root."""
import sys
sys.path.insert(0,"support/frontiers/physics")
from certify import I,Chain,line
m=Chain([I(0),I(".15"),I("1.015")],[I("2.5"),I("1.015"),I("10.212")],
        I("9.5"),I(".25"),I(".775"))
r=I(".31083")
u=(m.s*r.ln()/m.gap).exp()
x,y=[[1+u*w for w in line(st,r)] for st in (m.F,m.N)]
def sign(q):
    scale=y[1]
    d=sum(z*(((a/scale).ln()*q).exp()-((b/scale).ln()*q).exp())
          for z,a,b in zip(m.pi,x,y))
    print(q,d.report(16))
    return d
if not sign(208)>0>sign(209):
    raise ValueError("unexpected signs")
