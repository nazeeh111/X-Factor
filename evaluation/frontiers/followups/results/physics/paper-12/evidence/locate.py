"""Optional numerical search. No part of the proof depends on this approximation."""
from decimal import Decimal as D, getcontext
from certificate import x,y,j,s,mo,qo,wo,my,qy,wy,qa

getcontext().prec = 48

def decimal(q):
    return D(q.numerator)/q.denominator

mo,qo,wo,my,qy,wy,qa = map(decimal, (mo,qo,wo,my,qy,wy,qa))

def best(t):
    lo,hi = min(mo,my),D(x[j])
    for _ in range(110):
        m = (lo+hi)/2
        a = (x[j]-m)/s
        n = (qy+wy*(m-my)**2).sqrt()
        h = wy*(m-my)
        # Half the derivative multiplied by (1-t^2), for m < x[j].
        deriv = (1-t*t)*wo*(m-mo) + h - a/s + t*(a*h/n-n/s)
        if deriv < 0:
            lo = m
        else:
            hi = m
    value = qo+wo*(m-mo)**2+(a*a+n*n+2*t*a*n)/(1-t*t)
    return value, m, [s*t*(m-v)/n for v in y]

lo,hi = D(0),D(1)
for _ in range(100):
    t = (lo+hi)/2
    q,m,b = best(t)
    z = qa/q
    if z**15 * (1+15*(1-z)/2)**2 > D("0.0025"):
        lo = t
    else:
        hi = t
print("Approximate radius",t)
print("Trial mean",m)
print("Approximate joint Q",q)
print("Approximate vector", *b)
for n in (4,6):
    print("Rounding to",n,"places",*(round(v,n) for v in b))
