"""Rational interval certificate. Python 3 standard library only. Run with assertions on."""
from fractions import Fraction as F
from itertools import combinations

if not __debug__:
    raise RuntimeError('Use Python without -O')

S=10**58
def floor(x):
    return F((x*S)//1,S)

class I:
    def __init__(self,x,y=None):
        if isinstance(x,I):
            self.l,self.h=x.l,x.h
        else:
            self.l=floor(F(x))
            self.h=-floor(-F(x if y is None else y))
        assert self.h>=self.l
    def __add__(self,y):
        y=I(y)
        return I(self.l+y.l,self.h+y.h)
    __radd__=__add__
    def __neg__(self):
        return I(-self.h,-self.l)
    def __sub__(self,y):
        return self+(-I(y))
    def __rsub__(self,y):
        return -self+y
    def __mul__(self,y):
        y=I(y)
        p=[a*b for a in (self.l,self.h) for b in (y.l,y.h)]
        return I(min(p),max(p))
    __rmul__=__mul__
    def __truediv__(self,y):
        y=I(y)
        assert y.l*y.h>0
        return self*I(1/y.h,1/y.l)
    def __rtruediv__(self,y):
        return I(y)/self
    def __abs__(self):
        assert self.h<0 or self.l>0
        return self if self.l>0 else -self
    def sign(self):
        return 1 if self.l>0 else -1 if self.h<0 else 0
    def __str__(self):
        return out(self.l,False)+' .. '+out(self.h,True)

def out(x,upper):
    scale=10**30
    n=-((-x*scale)//1) if upper else (x*scale)//1
    return ('-' if n<0 else '')+str(abs(n)//scale)+'.'+str(abs(n)%scale).zfill(30)

def expminus(x):
    # Reciprocal of the positive-argument Taylor sum, with an explicit tail.
    x=F(x)
    assert 0<=x<=16
    term=series=F(1)
    for k in range(1,121):
        term*=x/k
        series+=term
    return 1/I(series,series+2*term*x/121)

def new_weights(t):
    return [expminus(x*F(t)) for x in map(F,('0','.0000003','.224632','6'))]

def prior_weights(a,b):
    return [I(F(a,b)**n) for n in (0,1,13,150)]

def conductances(v):
    d=[[I(0) for _ in range(4)] for _ in range(4)]
    assert len(v)==6
    for (i,j),r in zip(combinations(range(4),2),v):
        d[i][j]=d[j][i]=I(r)
        assert d[i][j].l>0
    return d

def triples(q,d,verbose=True):
    margins=[]
    for i,j,k in combinations(range(4),3):
        a,b,e=q[i]*d[i][j],q[i]*d[i][k],q[j]*d[j][k]
        z=q[j]/q[i]
        norm=I(max(v.l for v in (a,b,e)),max(v.h for v in (a,b,e)))
        K=(b+e)/(a*(1+z))
        high=(a*(1-z)-b*(1+q[k]/(2*q[i]))+e*(1+q[k]/(2*q[j])))/norm
        low=(e-b*z)/norm
        branch=(K-1).sign()
        assert branch
        margins.append(high if branch==1 else low)
        if verbose:
            print(''.join(str(h+1) for h in (i,j,k)), 'K',K,'R+ normalized',high,'R- normalized',low)
    return I(min(x.l for x in margins),min(x.h for x in margins))

def cross(b,c):
    return [b[i-2]*c[i-1]-b[i-1]*c[i-2] for i in range(3)]

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def slow(q,d,grid):
    # Quotient of -M^T by constants, in coordinates f_i - f_1, i=2,3,4.
    B=[[q[j]*(d[0][j]-d[i][j])+(dot(d[i],q) if i==j else I(0))
        for j in range(1,4)] for i in range(1,4)]
    def shifted(x):
        return [[t-(x if i==j else 0) for j,t in enumerate(row)] for i,row in enumerate(B)]
    def det(x):
        a,b,c=shifted(x)
        return dot(a,cross(b,c))
    assert grid[0]==0 and all(u<v for u,v in zip(grid,grid[1:]))
    signs=[det(x).sign() for x in grid]
    assert signs==[1,-1,1,-1],signs
    lo,hi=map(F,grid[:2])
    for _ in range(135):
        t=(lo+hi)/2
        s=det(t).sign()
        assert s
        if s==1: lo=t
        else: hi=t
    lam=I(lo,hi)
    print('positive decay rate',lam,'other roots in',grid[1:3],grid[2:])
    _,b,c=shifted(lam)
    y=[I(0)]+cross(b,c)
    mean=dot(q,y)/sum(q)
    assert mean.sign()
    return [1-v/mean for v in y]

def amp(f,p):
    return dot(f,p)/sum(p)

def check(q,D,p_h,p_c,grid,thresholds):
    assert all(x.l>y.h>0 for x,y in zip(q,q[1:]))
    d=conductances(D)
    m=triples(q,d)
    f=slow(q,d,grid)
    for i,v in enumerate(f): print('f'+str(i+1),v)
    bh=amp(f,p_h)
    bc=amp(f,p_c)
    G=1-abs(bh)/abs(bc)
    print('b(h)',bh,'b(c)',bc)
    print('m',m,'G',G)
    assert m.l>F(thresholds[0]) and G.l>F(thresholds[1])
    return f

if __name__=='__main__':
    print('Prior example')
    check(prior_weights(19,21),('.01646','2.504','2.648','29.12','2.928','3.044'),
          prior_weights(499,500),prior_weights(179,180),[0,2,10,100],('.001','.01'))
    print('Energy span six')
    D=('.000001','.990041','1','2.20014','1.00100016','1.0037546')
    q=new_weights(1)
    f=check(q,D,new_weights('.000000001'),new_weights('.053936'),[0,2,4,10],(".00100006146234125",".00961568092821858"))
    assert (abs(amp(f,new_weights('.1')))-abs(amp(f,new_weights('.2')))).l>0
    assert triples(q,conductances(D[:-1]+('1.001',)),False).h<0
    print('Both negative controls fail in the expected direction.')
    print('Near the sharp threshold')
    eps=F('1e-10')
    def near_weights(t):
        return [expminus(F(t)*x) for x in (0,eps**2,eps,F('11.211737'))]
    check(near_weights(1),('.5','1','1','2',1+eps**2,1+2*eps**2),
          near_weights('.09899157'),near_weights('.098991578'),
          [0,F('2.5'),4,6],('4.99e-21','3.9e-16'))
    for h,sign in (('.09899157811',1),('.09899157812',-1)):
        a=1/F(h)-1
        residual=a*expminus(1+1/a)-3
        print('threshold equation residual at',h,residual)
        assert residual.sign()==sign
    print('Energy-span six hot limit')
    lo,hi=F(0),F('0.1')
    for _ in range(56):
        mid=(lo+hi)/2
        sign=((5-6*mid)*expminus(6*mid)-3).sign()
        assert sign
        if sign>0: lo=mid
        else: hi=mid
    print('h6',I(lo,hi))
    print('Approaching the minimum energy span')
    def short_weights(t):
        return [expminus(F(t)*x) for x in (0,eps**2,eps,F('4.00001'))]
    check(short_weights(1),('.5','1','1','2',1+eps**2,1+2*eps**2),
          short_weights('.00000001'),short_weights('.0000004'),
          [0,F('2.5'),4,6],('4.99e-21','1e-13'))
