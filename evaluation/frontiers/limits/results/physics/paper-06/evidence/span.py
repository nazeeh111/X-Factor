"""Two exact inequalities for the span-six proof. Python 3, no dependencies.

The thermal inequality is a positive lower polynomial on [0,1]. The rate
inequality uses simple endpoint bounds on rational boxes. Neither check
uses floating point, a candidate spectrum, or a numerical optimizer.
"""
from fractions import Fraction as Q
from math import prod
if not __debug__:
    raise RuntimeError("Run with assertions enabled")

# All floors of polynomial coefficients below are lower bounds on [0,1].
def positive_convex(coeff):
    assert all(c >= 0 for c in coeff[2:])
    coeff = [int((10**18*c)//1) for c in coeff]
    deriv = [i*c for i,c in enumerate(coeff) if i]
    def eval_at(poly,x):
        y=0
        for c in reversed(poly):
            y=y*x+c
        return y
    a,b=Q(0),Q(1)
    for _ in range(14):
        t=(a+b)/2
        if eval_at(deriv,t)>0:
            b=t
        else:
            a=t
    # A minimizer lies in [a,b], including a boundary minimum.
    return eval_at(coeff,a)+min(0,eval_at(deriv,a))*(b-a)>0

def thermal(W,cap,p0,p1,depth=0):
    # p in [p0,p1]. d=1-p, beta=min(.03*d,cap).
    # B bounds beta/d from below. The upper bound for exp(-W) is .007.
    assert depth<40
    d=1-p0
    B=min(Q(3,100),cap/d)
    def log_factor(p):
        r=(1-p)/(1+p)
        return 2*(1+r*r/3+r**4/5)/(W*(1+p))
    y=d*log_factor(p0)                  # upper bound on y0
    a=log_factor(p1)                    # lower bound on y0/d
    assert 0<=y<1
    factor=Q('3.9612')-d*(1+B)           # lower bound on 3.9612-C
    assert factor>0
    coeff=[Q('.0388')*(1+Q('.993')*B)]
    for n in range(1,10):
        coeff.append(factor*a/n)
        a*=1-y/n
    coeff[1]+=Q('2.9612')*B-1
    if positive_convex(coeff):
        return 1
    mid=(p0+p1)/2
    return thermal(W,cap,p0,mid,depth+1)+thermal(W,cap,mid,p1,depth+1)

# Fixed-point positive interval endpoints. All integers denote multiples of
# 10^-18, including the recursively bisected box bounds. No overflow in Python.
ONE=10**18
def fixed(x):
    v=Q(x)*ONE
    assert v.denominator==1
    return v.numerator

def lo(*args):
    assert min(args)>=0
    return prod(args)//ONE**(len(args)-1)
def hi(*args):
    assert min(args)>=0
    return -(-prod(args)//ONE**(len(args)-1))
def down(x,y):
    assert x>=0 and y>0
    return (x*ONE)//y
def up(x,y):
    assert x>=0 and y>0
    return -((-x*ONE)//y)

m=fixed('.001')
lmax=fixed('.007')
lhalf=fixed('.0035')
cmax=fixed('.0165')
slope=fixed('.03')

def rates(cap,p0,p1,x0,x1,a0,a1,depth=0):
    # p in [p0,p1], xi in [x0,x1], alpha in [a0,a1].
    # A suffix 0 gives a lower bound and 1 an upper bound.
    assert depth<60
    beta1=min(cap,hi(slope,ONE-p0))
    a1=min(a1,15*hi(beta1,x1))
    x1=min(x1,up(ONE,ONE+p0))
    if a0>a1 or x0>x1:
        return 0
    z0,z1=ONE-a1,ONE-a0
    chi1=min(up(a1,2*(ONE+p0))+hi(beta1,x1),hi(cmax,x1))
    eta0=max(x0,ONE-hi(p1,x1)-hi(lmax,chi1))
    eta1=ONE-lo(p0,x0)
    e0,e1=max(0,eta0-x1),eta1-x0
    if e1<0:
        return 0
    i0,i1=ONE+down(eta0,z1),ONE+up(eta1,z0)
    g1=hi(p1,ONE+up(x1,z0))
    d0,d1=ONE-hi(z1,p1),ONE-lo(z0,p0)
    k0,k1=lo(z0,p0),hi(z1,p1+lhalf)
    G0,G1=down(2*p0,ONE+p0),up(2*p1,ONE+p1)+lhalf
    M0=lo(ONE-hi(p1,x1),ONE+down(x0,z1))
    M1=hi(ONE-lo(p0,x0),ONE+up(x1,z0))
    N0=ONE-hi(2*ONE+lmax,chi1)
    xmc0=max(0,x0-chi1)
    # Both L and U were proved positive before the box check.
    L0=max(0,lo(N0,d0)-hi(chi1,g1,k1))
    U0=max(0,lo(p0,xmc0,d0)-hi(chi1,g1,k1))
    # A necessary inequality for K_234 >= 1. If violated on the whole
    # box, we may take G=p (the coefficient from the low branch).
    if lo(x0,U0)>hi(chi1,hi(M1,k1)+hi(e1,d1)):
        G0,G1=p0,p1
    den1=hi(z1,ONE+lhalf)
    left=(lo(lo(L0,e0,G0)+lo(eta0-chi1,m,M0,k0),down(a0+m,den1))
          +lo(U0,m,e0+lo(x0,i0))+lo(p0,xmc0,m,m,M0))
    right=hi(chi1,i1,hi(e1,d1,G1)+hi(m,M1,k1))
    if left>right:
        return 1
    # Split the widest scaled interval. Each child includes its dividing face.
    bounds=[p0,p1,x0,x1,a0,a1]
    widths=[p1-p0,x1-x0,40*(a1-a0)]
    i=2*widths.index(max(widths))
    mid=(bounds[i]+bounds[i+1])//2
    assert bounds[i]<mid<bounds[i+1]
    first=bounds.copy()
    first[i+1]=mid
    bounds[i]=mid
    return rates(cap,*first,depth+1)+rates(cap,*bounds,depth+1)

def main():
    for W,p0,p1,cap in [(5,'0','1','0'),(6,'0','.6','0'),
                        (6,'.6','.73','.0025'),(6,'.73','.77','.00291'),
                        (6,'.77','1','.00302')]:
        n=thermal(W,Q(cap),Q(p0),Q(p1))
        print('thermal',W,p0,p1,cap,'certified intervals',n,flush=True)
        if Q(cap):
            n=rates(fixed(cap),fixed(p0),fixed(p1),0,fixed('.625'),0,fixed('.029'))
            print('rates',p0,p1,cap,'certified nonempty or enclosing boxes',n,flush=True)
    print('All inequalities verified.')

if __name__=='__main__':
    main()
