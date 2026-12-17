"""Sign and error certificate. Python 3, integer operations only."""
from fractions import Fraction as F
from itertools import combinations

S=10**48
class I:
    def __init__(self,v,hi=None):
        if hi is not None: self.l=v; self.u=hi
        elif isinstance(v,I): self.l=v.l; self.u=v.u
        else:
            a=F(v)*S
            self.l=a.numerator//a.denominator
            self.u=-((-a.numerator)//a.denominator)
        assert self.l<=self.u
    def __neg__(a): return I(-a.u,-a.l)
    def __add__(a,b):
        b=I(b)
        return I(a.l+b.l,a.u+b.u)
    __radd__=__add__
    def __sub__(a,b): return a+-I(b)
    def __rsub__(a,b): return I(b)+-a
    def __mul__(a,b):
        b=I(b)
        vals=[x*y for x in (a.l,a.u) for y in (b.l,b.u)]
        return I(min(vals)//S,-(-max(vals)//S))
    __rmul__=__mul__
    def __truediv__(a,b):
        b=I(b)
        assert b.l*b.u>0
        return a*I(S*S//b.u,-((-S*S)//b.l))
    def __rtruediv__(a,b): return I(b)/a
    def __str__(a):
        def fmt(t):
            return ('-' if t<0 else '')+str(abs(t)//10**15)+'.'+str(abs(t)%10**15).zfill(15)
        d=S//10**15
        return '['+fmt(a.l//d)+','+fmt(-((-a.u)//d))+']'
def mx(*V): return I(max(v.l for v in V),max(v.u for v in V))
def mn(*V): return -mx(*[-v for v in V])
def expminus(x):
    # x in [0,6]. Alternating series terms decrease for n>=6.
    assert 0<=x.l<=x.u<=6*S
    a=b=I(1)
    for k in range(1,91):
        a=a*(-x)/k
        prev=b
        b=b+a
    return I(prev.l,b.u)
def cross(u,v):
    return [u[i-2]*v[i-1]-v[i-2]*u[i-1] for i in range(3)]
def dot(v,w): return sum(x*y for x,y in zip(v,w))
def cert(X,D,H,C):
    x=list(map(I,X.split()))
    h,c=I(H),I(C)
    assert x[0].l==x[0].u==0 and all(u.u<v.l for u,v in zip(x,x[1:]))
    assert x[-1].u<=6*S and 0<h.l<=h.u<c.l<=c.u<S
    q=[expminus(t) for t in x]
    d=[[I(0)]*4 for _ in range(4)]
    for (i,j),v in zip(combinations(range(4),2),D.split()):
        d[i][j]=d[j][i]=I(v)
        assert d[i][j].l>0
    margins=[]
    for i,j,k in combinations(range(4),3):
        a,b,w=q[i]*d[i][j],q[i]*d[i][k],q[j]*d[j][k]
        z=q[j]/q[i]
        K=(b+w)/(a*(1+z))
        pos=a*(1-z)-b*(1+q[k]/(2*q[i]))+w*(1+q[k]/(2*q[j]))
        neg=w-b*z
        assert K.l>S or K.u<S
        m=(pos if K.l>S else neg)/mx(a,b,w)
        print('triple',i+1,j+1,k+1,'K',K,'R+',pos,'R-',neg,'m',m)
        margins.append(m)
    m=mn(*margins)
    A=[[q[j]*(d[0][j]-d[i][j])+(dot(d[i],q) if i==j else 0)
        for j in range(1,4)] for i in range(1,4)]
    def rows(t):
        return [[a-(t if i==j else 0) for j,a in enumerate(row)] for i,row in enumerate(A)]
    def sign(t):
        u,v,w=rows(t)
        a=dot(u,cross(v,w))
        assert a.l*a.u>0
        return 1 if a.l>0 else -1
    # Three disjoint brackets, crossing in each, exhaust the cubic.
    roots=[]
    for i in range(1,101):
        left=I(F(i-1,10));right=I(F(i,10))
        if sign(left)==sign(right): continue
        for k in range(86):
            mid=I((left.l+right.l)//2,(left.l+right.l)//2)
            if sign(mid)==sign(left): left=mid
            else: right=mid
        roots.append(I(left.l,right.u))
    assert len(roots)==3 and roots[0].l>0
    print('positive decay rates',*(str(t) for t in roots))
    u,v,w=rows(roots[0])
    g=[I(0)]+cross(v,w)
    z=dot(q,g)/sum(q)
    f=[1-y/z for y in g]
    print('f',*(str(y) for y in f))
    def b(t):
        p=[expminus(t*y) for y in x]
        return dot(p,f)/sum(p)
    bh,bc=b(h),b(c)
    assert bh.u<0 and bc.u<0
    G=1-bh/bc
    print('b(h)',bh,'b(c)',bc,'m',m,'G',G)
    assert m.l>10**45 and G.l>95*10**44
if __name__=='__main__': cert('0 .0000001 .224 6','.000001 .99 1 2.2 1.00101 1.0038','.0000001','.054')
