"""A finite heating counterexample with outward decimal bounds."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'support/frontiers/physics'))
from certify import Chain,I,line
c=Chain(list(map(I,['0','.15','1.015'])),list(map(I,['2.5','1.015','10.21'])),I('9.5'),I('.25'),I('.775'))
def test(r,q):
    tau=-r.ln()/c.gap
    D=(-tau*c.s).exp()
    x,y=([1+D*m for m in line(state,r)] for state in (c.F,c.N))
    return tau,sum(p*((i.ln()*q).exp()-(j.ln()*q).exp()) for i,j,p in zip(x,y,c.pi))
r=I('.3109')
tau,gap=test(r,209)
print(tau,gap)
assert 0<r<1 and 0<tau and gap<0
