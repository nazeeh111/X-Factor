"""Interval certificate for a rounded heating law at order 209."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'support/frontiers/physics'))
from certify import I, Chain, line

def power(x,n):
    if n == 1:
        return x
    y=power(x,n//2)
    return y*y*x if n%2 else y*y

def check():
    c=Chain([I(0),I('.15'),I('1.015')],[I('2.5'),I('1.015'),I('10.2')],
            I('9.5'),I('.25'),I('.775'))
    r=I('.3107')
    t=-r.ln()/c.gap
    d=(-t*c.s).exp()
    X,Y=[[1+d*x for x in line(v,r)] for v in (c.F,c.N)]
    print("tau",t.report(15))
    for q in (208,209):
        D=sum(p*(power(x,q)-power(y,q)) for p,x,y in zip(c.pi,X,Y))
        print("gap numerator",q,D.report(15))
        if not (D>0 if q==208 else D<0):
            raise ArithmeticError("unresolved sign")
if __name__=="__main__":
    check()
