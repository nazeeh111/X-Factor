"""Independent all-integer certificate for the order-50 spectral contradiction."""
from math import comb
scale=10**9
L=[-927949,15263712,82933932,111330993,21649654,-13582696,-3800000]
M=[-41093880,-195120506,-259796930,-26155176,84639446,943523,-6400000]
H=[88593235,363977481,348064048,-84459852,-61879218,6681791,3800000]
def trace(p):
    return sum(c*m for c,m in zip(p,[49,-4,184,-64,1144,-1024,7804]))

def minimum(p,left,right):
    # Endpoints in thousandths. Each of 256 adjacent subintervals
    # [a/D,b/D] is parameterized by (a+bt)/(D(1+t)), t>=0.
    n=256
    D=1000*n
    best=None
    for i in range(n):
        a=left*n+i*(right-left)
        b=a+right-left
        q=[p[6]]
        for k in range(1,7):
            # Homogeneous Horner expansion
            q=[a*s+b*t+p[6-k]*D**k*comb(k,j)
                for j,(s,t) in enumerate(zip(q+[0],[0]+q))]
        best=min(q) if best is None else min(best,*q)
    return best

T=[trace(p) for p in (L,M,H)]
print('traces scaled by',scale,T)
assert T[0]>17*scale and 10*T[1]+7*18*scale>110*scale
assert 100*T[2]<(1800+53*12)*scale
for l,r,u,v in [(-3000,-2449,1,0),(-1000,0,0,0),(2000,2450,0,1)]:
    bounds=[]
    for p,w,sign in [(L,v*scale,-1),(M,(10*u-7*v)*scale//10,-1),(H,(100*v+53*u)*scale//100,1)]:
        diff=[sign*(p[0]-w)]+[sign*c for c in p[1:]]
        bounds.append(minimum(diff,l,r))
    print('minimum coefficients',l,r,bounds)
    assert min(bounds)>0

# Controls: a positive constant and an upper certificate moved
# down by .00002 (negative near a root of f in the middle interval).
assert minimum([1]+[0]*6,-1000,0)>0
assert minimum([H[0]-20000]+H[1:],-1000,0)<0
print('Controls passed.')
