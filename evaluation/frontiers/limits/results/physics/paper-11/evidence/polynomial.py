"""Exact coefficient check for the hot-preparation inequality."""
from fractions import Fraction as F

if not __debug__:
    raise RuntimeError("Assertions required")


def exp_bounds(x):
    """Rational lower and upper bounds on exp(x) for x in [0,2]."""
    assert 0<=x<=2
    t=s=F(1)
    for k in range(1,25):
        t=t*x/k
        s+=t
    return s,s+t*x/25/(1-x/26)

def critical_point():
    # Bracket 3*rho*exp(1+rho)=1 using monotonicity.
    lo,hi=F(109,1000),F(1,9)
    assert 3*lo*exp_bounds(1+lo)[1]<1
    assert 3*hi*exp_bounds(1+hi)[0]>1
    for _ in range(42):
        mid=(lo+hi)/2
        e,f=exp_bounds(1+mid)
        if 3*mid*f<1:
            lo=mid
        else:
            assert 3*mid*e>1
            hi=mid
    for name,l,h in (('rho',lo,hi),('critical h',lo/(1+lo),hi/(1+hi))):
        print(name,'in',l*10**14//1,-((-h*10**14)//1),'times 10^-14')
    assert F(9899157811385,10**14)<lo/(1+lo)<hi/(1+hi)<F(9899157811386,10**14)
    assert hi<F(11,100)
    assert exp_bounds(F(3,2))[0]>4
    assert exp_bounds(F(1,2))[1]<2
    assert exp_bounds(F(32,25))[0]*279>1000

critical_point()
class P(dict):
    """Polynomial in a,b,rho with integer coefficients."""
    def __add__(self,b):
        t=P(self)
        for ijk,c in polynomial(b).items():
            t[ijk]=t.get(ijk,0)+c
        return t
    __radd__=__add__
    def __neg__(self):
        return P({ijk:-v for ijk,v in self.items()})
    def __sub__(self,b):
        return self+(-b)
    def __rsub__(self,b):
        return -self+b
    def __mul__(self,b):
        p=P()
        for (i,j,k),x in self.items():
            for (l,m,n),y in polynomial(b).items():
                if x and y:
                    ijk=i+l,j+m,k+n
                    p[ijk]=p.get(ijk,0)+x*y
        return p
    __rmul__=__mul__

def polynomial(v):
    return v if isinstance(v,P) else P({(0,0,0):v})

a=P({(1,0,0):1})
b=P({(0,1,0):1})
rho=P({(0,0,1):1})
power=polynomial(1)
series=power
for _ in range(9):
    power=a*power
    series+=power
# S is rho times the enlarged geometric sum in the proof.
S=rho*series+(1-9*rho)*power

def expressions(w, y):
    # y is 1000 times the lower or upper bound for -b*log b.
    # C, D and H are the proof quantities scaled by the common factor B.
    N=1+a+b
    extra=3*(b-w)-2*(1-w)*N
    C=1000*(1+a)*(9*(S-rho)+extra*S)
    D=18000*rho*a-4000*(1-w)*a*(1-a)*S+(1+2*w)*y*(1+a)*S
    M=2000*a*(1-a)+y*(1+a)
    H=D*N-(9*(S-rho)+extra*S)*M
    return H, H*((1-rho)*C+D)-3*rho*C*C

def transformed(p, axis, lo, hi, den=1):
    """Clear denominators after x = (lo + hi*u) / (den*(1+u))."""
    degree=max(ijk[axis] for ijk,val in p.items() if val)
    basis=[]
    for e in range(degree+1):
        row=[1]
        for j in range(degree):
            const,linear=(lo,hi) if j<e else (den,den)
            row=[const*x+linear*y for x,y in zip(row+[0],[0]+row)]
        basis.append(row)
    out=P()
    for ijk,c in p.items():
        if not c:
            continue
        for i,k in enumerate(basis[ijk[axis]]):
            exps=ijk[:axis]+(i,)+ijk[axis+1:]
            out[exps]=out.get(exps,0)+k*c
    return out,degree

def check(p):
    degrees=[]
    for axis,(lo,hi) in enumerate([(F(1,2),1),(0,1),(F(109,1000),F(1,9))]):
        p,degree=transformed(p,axis,lo,hi)
        degrees.append(degree)
    negative=[(e,v) for e,v in p.items() if v<0]
    positive=sum(v>0 for v in p.values())
    print(degrees,positive,'positive,',len(negative),'negative')
    if negative:
        print(negative[:5])
    assert not negative
    assert p[0,0,0]>0

for w in (0,b):
    for y in (0,279+280*b):
        for p in expressions(w,y):
            check(p)


# Additional bound for a 1% gain. The third polynomial variable now represents g.
def rate_polynomials(k,w,y,fac):
    '''fac = 900*K and y = 1000*Y. Common scale 100000*(1+a)*g*S.'''
    u=sm=polynomial(1)
    g=rho
    for _ in range(k-1):
        u=a*u
        sm+=u
    S=g*sm+(1-(k-1)*g)*u   # g times the geometric-sum expression
    N=1+a+b
    C0=900*(S-g)+(300*(b-w)-fac*(1-w)*N)*S
    C=1000*(1+a)*C0
    D=(1800000*g*a-2000*fac*(1-w)*a*(1-a)*S
       +(300-fac*(1-w))*y*(1+a)*S
       +(11-100*g)*1000*(1+a)*(9*(S-g)+3*(b-w)*S))
    M=2000*a*(1-a)+y*(1+a)
    H=D*N-C0*M
    return H,H*(89*C+100*D)-33*C*C

def verify_rate(p,box):
    # Nonnegativity throughout the box, including b and g endpoints.
    # a is always interior. Check a positive coefficient for each b,g corner.
    deg=[]
    for axis,(lo,hi,den) in enumerate(box):
        p,d=transformed(p,axis,lo,hi,den)
        deg.append(d)
    assert min(p.values())>=0
    for j in (0,deg[1]):
        for k in (0,deg[2]):
            assert p[0,j,k]>0
    return sum(v>0 for v in p.values())

assert exp_bounds(F(69,100))[0]*502>1000
for k in range(10,16):
    gbox=(k-1,k,k*(k-1)) if k>10 else (10,11,100)
    counts=[]
    for b_box,top,fac in [((0,1,2),279+280*b,216),((1,2,2),502-310*b,200)]:
        for w in (0,b):
            for y in (0,top):
                for p in rate_polynomials(k,w,y,fac):
                    counts.append(verify_rate(p,((1,2,2),b_box,gbox)))
    print('Rate bound k =',k,':',len(counts),'polynomials,',sum(counts),'positive coefficients')
t0=F(11,111)
h=F(3187,50000)
assert (h/t0)**11*((1-h)/(1-t0))**100>F(99,100)**100
print('Certified G < 0.01 for h >= 0.06374')
