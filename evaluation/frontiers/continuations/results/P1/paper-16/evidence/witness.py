"""Interval check at one physical tuple and two orders."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'support/frontiers/physics'))
from certify import Chain,I,line

model=Chain([I(0),I('.15'),I('1.015')],[I('2.5'),I('1.015'),I('10.2')],I('9.5'),I('.25'),I('.775'))
def test(r):
    r=I(r)
    t=-r.ln()/model.gap
    k=(-model.s*t).exp()
    X,Y=[[1+v*k for v in line(a,r)] for a in (model.F,model.N)]
    def gap(q):
        return sum(p*((q*(x/Y[1]).ln()).exp()-(q*(y/Y[1]).ln()).exp()) for p,x,y in zip(model.pi,X,Y))
    print(r,t.report(),gap(208).report(),gap(209).report())
    return gap(208)>0>gap(209)
if not test('.311'): raise ArithmeticError("wrong signs")
