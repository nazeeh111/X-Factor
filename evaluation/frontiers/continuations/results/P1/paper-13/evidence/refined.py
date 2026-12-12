"""Reproducible strict sign using the provided decimal enclosure arithmetic."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"support/frontiers/physics"))
from certify import Chain, I, line
model = Chain([I(0),I(".15"),I("1.015")],[I("2.5"),I("1.015"),I("10.21")],I("9.5"),I(".25"),I(".775"))
r=I(".3109")
tau=-r.ln()/model.gap
decay=(-model.s*tau).exp()
C,H=[[1+v*decay for v in line(state,r)] for state in (model.F,model.N)]
print("time", tau.report(15))
print("cold", [v.report(15) for v in C])
print("warm", [v.report(15) for v in H])
for q in (208,I("208.56"),I("208.57"),209):
    diff=sum(p*((q*x.ln()).exp()-(q*y.ln()).exp()) for p,x,y in zip(model.pi,C,H))/(q*(q-1))
    print("q",q, "F gap",diff.report(18))
    if not (diff>0 if q<I("208.565") else diff<0):
        raise ArithmeticError("sign")
