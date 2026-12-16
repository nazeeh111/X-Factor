"""Rational enclosures for the triplets, three nonzero modes and reversal.
Run with ordinary Python 3, without -O. No external packages or data."""
from fractions import Fraction as F
from itertools import combinations

if not __debug__:
    raise RuntimeError("Enable assertions")

def point(v):
    return v if isinstance(v,I) else I(v)

class I:
    def __init__(self, a, b=None):
        self.a=F(a)
        self.b=self.a if b is None else F(b)
        assert self.a<=self.b
    def __neg__(s): return I(-s.b,-s.a)
    def __add__(s,t):
        t=point(t)
        return I(s.a+t.a,s.b+t.b)
    __radd__=__add__
    def __sub__(s,t): return s+(-point(t))
    def __rsub__(s,t): return point(t)+(-s)
    def __mul__(s,t):
        t=point(t)
        p=[x*y for x in (s.a,s.b) for y in (t.a,t.b)]
        return I(min(p),max(p))
    __rmul__=__mul__
    def __truediv__(s,t):
        t=point(t)
        assert t.a*t.b>0
        return s*I(1/t.b,1/t.a)
    def __rtruediv__(s,t): return point(t)/s
    def __str__(s):
        scale=10**14
        def dec(n):return ('-' if n<0 else '')+str(abs(n)//scale)+'.'+str(abs(n)%scale).zfill(14)
        return '['+dec(s.a*scale//1)+', '+dec(-(-s.b*scale//1))+']'
    def round(s):
        n=10**24
        return I(F(s.a*n//1,n),F(-(-s.b*n//1),n))

def log_unit(y):
    assert 1<=y<=2
    t=(y-1)/(y+1)
    a=2*sum(t**k/k for k in range(1,60,2))
    return I(a,a+2*t**61/(61*(1-t*t))).round()

def energy(q):
    assert 0<q<=1
    n=0
    y=1/q
    while y>2:
        y/=2
        n+=1
    return n*log_unit(F(2))+log_unit(y)

def boltzmann(x,t):
    z=x*t
    assert 0<=z.a<=z.b<=1
    term=I(1)
    acc=I(1)
    for i in range(1,26):
        term=(-term*z/i).round()
        prev=acc
        acc+=term
    return I(acc.a,prev.b)

def cross(a,b):
    return [a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3)]

def dot(a,b): return sum(u*v for u,v in zip(a,b))

def spectrum(q,d):
    L=[[-q[j]*d[i][j] for j in range(4)] for i in range(4)]
    for i in range(4):
        L[i][i]=-sum(L[i])
    A=[[L[i][j]-L[3][j] for j in range(3)] for i in range(3)]
    def mat(z):
        return [[A[i][j]-(z if i==j else 0) for j in range(3)] for i in range(3)]
    def det(z):
        a,b,c=mat(z)
        return dot(a,cross(b,c))
    # Locate three sign changes. Verify each bracket by bisection.
    left=F(0)
    roots=[]
    for k in range(1,501):
        right=F(k,10)
        if det(left)*det(right)<0:
            lo,hi=left,right
            for _ in range(86):
                mid=(lo+hi)/2
                if det(lo)*det(mid)<0: hi=mid
                else: lo=mid
            assert det(lo)*det(hi)<0 and lo>0
            roots.append(I(lo,hi))
        left=right
        if len(roots)==3: break
    assert len(roots)==3 and roots[0].b<roots[1].a and roots[1].b<roots[2].a
    print("Decay rates",*(str(i) for i in roots))
    a,b,c=mat(roots[0])
    g=cross(a,b)+[I(0)]
    offset=dot(q,g)/sum(q)
    f=[(v-offset)/(g[0]-offset) for v in g]
    print("Left eigenfunction",*(str(i) for i in f))
    for i in range(4):
        r=dot(L[i],f)-roots[0]*f[i]
        assert F('-1e-16')<r.a<=0<=r.b<F('1e-16')
    return f

def check(name,q,conductances,times,lower_m,lower_G,prior=False):
    print(name)
    assert q[0]==1 and all(0<q[i+1]<q[i] for i in range(3))
    x=list(map(energy,q))
    print("Energies",*(str(v) for v in x))
    if not prior:
        assert x[3].b<=6
    d=[[0]*4 for _ in range(4)]
    for (i,j),r in zip(combinations(range(4),2),conductances):
        d[i][j]=d[j][i]=F(r)
        assert d[i][j]>0
    margins=[]
    for i,j,k in combinations(range(4),3):
        a,b,r=q[i]*d[i][j],q[i]*d[i][k],q[j]*d[j][k]
        z=q[j]/q[i]
        K=(b+r)/(a*(1+z))
        Rhi=a*(1-z)-b*(1+q[k]/(2*q[i]))+r*(1+q[k]/(2*q[j]))
        Rlo=r-b*z
        m=(Rhi if K>1 else Rlo if K<1 else min(Rhi,Rlo))/max(a,b,r)
        print("Triple",str(i+1)+str(j+1)+str(k+1),"K",I(K),"Rhi",I(Rhi),"Rlo",I(Rlo),"margin",I(m))
        margins.append(m)
    m=min(margins)
    assert m>=F(lower_m)
    f=spectrum(q,d)
    vals=[]
    last=F(0)
    for t in times:
        if prior:
            weights=[I(t**n) for n in (0,1,13,150)]
            temp=energy(t)/x[1]
        else:
            weights=[boltzmann(v,t) for v in x]
            temp=I(t)
        assert last<temp.a<=temp.b<1
        last=temp.b
        b=dot(weights,f)/sum(weights)
        print("t",temp,"b",b)
        assert b.b<0
        vals.append(b)
    G=1-vals[0]/vals[1]
    print("m",I(m),"G",G)
    assert G.a>=F(lower_G)

if __name__=="__main__":
    check("Prior",[F(19,21)**n for n in (0,1,13,150)],
          ".01646 2.504 2.648 29.12 2.928 3.044".split(),
          [F(499,500),F(179,180)],"0.00102","0.012",True)
    check("Small energy range",list(map(F,"1 .9999999 .7988 .002479".split())),
          ".000001 .9901 1 2.2 1.001 1.003756".split(),
          [F(1,100000),F(27,500)],"0.001","0.0095")
