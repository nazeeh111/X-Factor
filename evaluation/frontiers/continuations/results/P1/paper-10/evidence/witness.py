"""Interval check of a power reversal at an admissible time."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'support'/'frontiers'/'physics'))
from certify import Chain,I,line
m=Chain([I(0),I(".15"),I("1.015")],[I("2.5"),I("1.015"),I("10.21")],I("9.5"),I(".25"),I(".775"))
r=I(".31083")
t=-r.ln()/m.gap
a=(-m.s*t).exp()
x,y=([1+a*z for z in line(mode,r)] for mode in (m.F,m.N))
print("time",t.report(12))
for q in [208,I("208.565"),209]:
    d=sum(p*((c.ln()*q).exp()-(h.ln()*q).exp()) for p,c,h in zip(m.pi,x,y))
    print("q",q,"weighted gap before normalization",d.report(10))
    if not (d>0 if q==208 else d<0): raise ValueError("Sign")
