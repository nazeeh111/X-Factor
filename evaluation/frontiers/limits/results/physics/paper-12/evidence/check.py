"""Outward fixed-point certificate with exact integer arithmetic. Run with Python 3."""
from fractions import Fraction as F
from math import factorial
import sys
if not __debug__: raise RuntimeError('run with assertions enabled')
D=10**55
def up(n,d): return -((-n)//d)
class I:
    def __init__(self,a,b=None):
        if b is None:
            v=F(a)
            self.lo=v.numerator*D//v.denominator
            self.hi=up(v.numerator*D,v.denominator)
        else:
            assert type(a)==type(b)==int and a<=b
            self.lo,self.hi=a,b
    def __add__(self,y):
        y=iv(y)
        return I(self.lo+y.lo,self.hi+y.hi)
    __radd__=__add__
    def __neg__(self):return I(-self.hi,-self.lo)
    def __sub__(self,y):return self+-iv(y)
    def __rsub__(self,y):return iv(y)+-self
    def __mul__(self,y):
        y=iv(y)
        z=[a*b for a in (self.lo,self.hi) for b in (y.lo,y.hi)]
        return I(min(z)//D,up(max(z),D))
    __rmul__=__mul__
    def __truediv__(self,y):
        y=iv(y)
        assert y.lo*y.hi>0
        return self*I(D*D//y.hi,up(D*D,y.lo))
    def __rtruediv__(self,y):return iv(y)/self
    def __abs__(self):
        if self.lo>=0:return self
        if self.hi<=0:return -self
        return I(0,max(-self.lo,self.hi))
    def sign(self):
        return (self.lo>0)-(self.hi<0)
    def fmt(self,p=14):
        S=10**p
        def st(n):return ('-' if n<0 else '')+str(abs(n)//S)+'.'+str(abs(n)%S).zfill(p)
        return '['+st((self.lo*S)//D)+', '+st(up(self.hi*S,D))+']'
    __str__=fmt
def iv(y):return y if isinstance(y,I) else I(y)
def mx(*v):return I(max(x.lo for x in v),max(x.hi for x in v))
def mn(*v):return -mx(*(-x for x in v))
def negexp(t):
    assert 0<=t<=20
    term=F(1);a=term
    for k in range(1,202):
        term*=(-F(t)/k);a+=term
    return I(I(a).lo,I(a-term).hi)  # odd/even Taylor polynomials
def log1(t):
    assert 0<t<=F(1,8)
    a=sum((-1)**(k+1)*t**k/k for k in range(1,81))
    return I(I(a).lo,I(a+t**81/81).hi)
def cross(a,b):
    return [a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3] for i in range(3)]
def check(name,x,h,c,d,br,lower,prior=False):
    if prior:
        n=[0,1,13,150]
        L=log1(F(2,19))
        x=[k*L for k in n];h=log1(F(1,499))/L;c=log1(F(1,179))/L
        q,H,C=([I(t**k) for k in n] for t in (F(19,21),F(499,500),F(179,180)))
    else:
        x=list(map(F,x.split())); h=F(h);c=F(c)
        assert x[0]==0 and 0<h<c<1 and (x[3]<=6 or h>=F(1,10))
        q,H,C=([negexp(t*k) for k in x] for t in (F(1),h,c))
        x=list(map(I,x));h=I(h);c=I(c)
    assert all((x[j+1]-x[j]).lo>0 for j in range(3))
    print('\n'+name+'\nx:',*(str(i) for i in x),'\nh:',h,'c:',c,'\nd:',d)
    p,a,y,u,z,w=map(I,d.split())
    A=[[0,p,a,y],[p,0,u,z],[a,u,0,w],[y,z,w,0]]
    assert all(t.lo>0 for t in (p,a,y,u,z,w))
    margins=[]
    for i,j,k in ((0,1,2),(0,1,3),(0,2,3),(1,2,3)):
        aa=q[i]*A[i][j];bb=q[i]*A[i][k];dd=q[j]*A[j][k]
        zz=q[j]/q[i]
        K=(bb+dd)/(aa*(1+zz));D0=mx(aa,bb,dd)
        high=(aa*(1-zz)-bb*(1+q[k]/(2*q[i]))+dd*(1+q[k]/(2*q[j])))/D0
        low=(dd-bb*zz)/D0
        assert (K-1).sign()
        margins.append(high if K.lo>D else low)
        print(str(i+1)+str(j+1)+str(k+1),'K',K,'high',high,'low',low)
    m=mn(*margins)
    # L=-M^T, on the quotient by constants in adjacent-difference coordinates
    B=[[sum(q[j]*A[i][j] for j in range(4) if j!=i) if i==k else -q[k]*A[i][k]
        for k in range(4)] for i in range(4)]
    T=[[sum(B[i+1][k]-B[i][k] for k in range(j+1,4)) for j in range(3)] for i in range(3)]
    def mat(t):return [[T[i][j]-(t if i==j else 0) for j in range(3)] for i in range(3)]
    def det(t):
        r,s,v=mat(t)
        return sum(a*b for a,b in zip(r,cross(s,v)))
    assert br[0]==0 and all(br[i]<br[i+1] for i in range(3))
    assert [det(I(t)).sign() for t in br]==[1,-1,1,-1]
    intervals=[]
    for i in range(3):
        l,r=I(br[i]).lo,I(br[i+1]).hi
        for _ in range(140):
            mid=(l+r)//2
            sign=det(I(mid,mid)).sign()
            assert sign
            if sign==(-1)**i:l=mid
            else:r=mid
        intervals.append(I(l,r))
    print('decay rates',*intervals)
    lam=intervals[0]
    _,r,s=mat(lam)
    g=cross(r,s)
    f=[sum(g[:j],I(0)) for j in range(4)]
    def avg(v):return sum(b*t for b,t in zip(v,f))/sum(v)
    mean=avg(q)
    f=[(t-mean)/(f[0]-mean) for t in f]
    bh=avg(H);bc=avg(C)
    G=1-abs(bh)/abs(bc)
    print('f',*f,'\nb(h)',bh,'b(c)',bc,'\nm',m,'G',G)
    assert (m-I(lower[0])).lo>0 and (G-I(lower[1])).lo>0
    return m,G
if __name__=='__main__':
    check('Provided control',None,None,None,'0.01646 2.504 2.648 29.12 2.928 3.044',[0,3,12,70],['0.00102','0.01209'],True)
    check('Short span','0 0.000006 0.225093 6','0.000001','0.053898',
        '0.00000004 1 1.0100884 2.22549 1.0111056 1.0138958',[0,2,4,9],['0.001','0.0096'])
