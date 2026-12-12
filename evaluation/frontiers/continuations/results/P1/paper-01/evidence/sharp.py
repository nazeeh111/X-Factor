"""Outward interval certificate at a single heating law."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'support/frontiers/physics'))
from certify import I, Chain, line

def check():
    c=Chain([I(0),I('.15'),I('1.015')],[I('2.5'),I('1.015'),I('10.21154')],
            I('9.5'),I('.25'),I('.775'))
    r=I('.3108259')
    t=-r.ln()/c.gap
    d=(-t*c.s).exp()
    X,Y=[[1+d*x for x in line(v,r)] for v in (c.F,c.N)]
    print("tau",t.report(15))
    for q in ['208.56430','208.56433','208.564336','208.564337','208.56434','209']:
        def power(x):
            return (I(q)*x.ln()).exp()
        D=sum(p*(power(x)-power(y)) for p,x,y in zip(c.pi,X,Y))
        print("gap numerator",q,D.report(15))
        if not (D>0 if I(q)<I('208.5643365') else D<0):
            raise ArithmeticError("unresolved sign")
if __name__=="__main__":
    check()
