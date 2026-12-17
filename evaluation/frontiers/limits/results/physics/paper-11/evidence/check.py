"""Standalone rational interval check for four-state thermal reversal.
Run with standard Python 3, without -O. All constants below are exact.
"""
from fractions import Fraction as F
from itertools import combinations, permutations
from math import factorial

if not __debug__:
    raise ValueError("Assertions must be enabled")
B = 10**52

class I:
    """Enclosing interval in integer multiples of 1/B."""
    def __init__(self, a, b=None):
        if b is not None:
            assert type(a) is int and type(b) is int and a <= b
            self.a, self.b = a, b
        else:
            a = F(a)*B
            self.a, self.b = a//1, -((-a)//1)
    def __add__(self, v):
        v = iv(v)
        return I(self.a+v.a, self.b+v.b)
    __radd__ = __add__
    def __neg__(self):
        return I(-self.b, -self.a)
    def __sub__(self, v):
        return self+(-iv(v))
    def __rsub__(self, v):
        return iv(v)+(-self)
    def __mul__(self, v):
        v = iv(v)
        p = (self.a*v.a, self.a*v.b, self.b*v.a, self.b*v.b)
        return I(min(p)//B, -((-max(p))//B))
    __rmul__ = __mul__
    def __truediv__(self, v):
        v = iv(v)
        assert v.a*v.b > 0
        return self*I(B*B//v.b, -((-B*B)//v.a))
    def __rtruediv__(self, v):
        return iv(v)/self
    def __abs__(self):
        return self if self.a>=0 else -self if self.b<=0 else I(0,max(-self.a,self.b))
    def __str__(self):
        def dec(x):
            a,b=divmod(abs(x),10**26)
            return ('-' if x<0 else '') + '%d.%026d'%(a,b)
        s = 10**26
        return '['+dec(self.a//s)+', '+dec(-((-self.b)//s))+']'
    def inside(self, lo, hi):
        assert F(lo)*B<self.a<=self.b<F(hi)*B, (str(self),lo,hi)

def iv(v):
    return v if isinstance(v,I) else I(v)

def imax(*xs):
    return I(max(x.a for x in xs),max(x.b for x in xs))

def imin(*xs):
    return -imax(*(-x for x in xs))

def ex(x):
    """Enclose exp(-x), x nonnegative rational."""
    assert 0<=x<=32
    k=150
    a=F(1)
    for j in range(k,0,-1):
        a=1+x*a/j
    tail=x**(k+1)/factorial(k+1)/(1-x/(k+2))
    return I(I(1/(a+tail)).a, I(1/a).b)

def det(A):
    n=len(A)
    total=I(0)
    for p in permutations(range(n)):
        sign=(-1)**sum(p[i]>p[j] for i,j in combinations(range(n),2))
        term=I(sign)
        for i,j in enumerate(p):
            term*=A[i][j]
        total+=term
    return total

def certify(q, w, d, brackets):
    A=[[I(0) for j in range(4)] for i in range(4)]
    for (i,j),v in zip(combinations(range(4),2),d):
        assert v>0
        A[i][j]=-q[j]*v
        A[j][i]=-q[i]*v
    for i in range(4):
        A[i][i]=-sum(A[i])
    def shift(u):
        return [[a-(u if i==j else 0) for j,a in enumerate(row)] for i,row in enumerate(A)]
    def sign(v):
        a=det(shift(v))
        assert a.a*a.b>0
        return 1 if a.a>0 else -1
    last=F(0)
    assert len(brackets)==3
    for j,(lo,hi) in enumerate(brackets):
        lo,hi=F(lo),F(hi)
        assert last<lo<hi and sign(lo)*sign(hi)==-1
        last=hi
        if j==0:
            left_sign=sign(lo)
            for _ in range(88):
                mid=(lo+hi)/2
                if sign(mid)==left_sign: lo=mid
                else: hi=mid
            slow=I(I(lo).a,I(hi).b)
    print("lambda",slow)
    rows=shift(slow)[1:]
    C=[r[1:] for r in rows]
    D=det(C)
    assert D.a*D.b>0
    f=[I(1)]
    for k in range(3):
        T=[r[:] for r in C]
        for l in range(3):
            T[l][k]=-rows[l][0]
        f.append(det(T)/D)
    print("f",*f)
    assert sum(a*b for a,b in zip(q,f)).a<=0<=sum(a*b for a,b in zip(q,f)).b
    def mode(y):
        return sum(a*b for a,b in zip(y,f))/sum(y)
    bh,bc=map(mode,w)
    G=1-abs(bh)/abs(bc)
    print("b(h)",bh,"b(c)",bc,"G",G)
    margins=[]
    for i,j,k in combinations(range(4),3):
        a,b,d1=-A[j][i],-A[k][i],-A[k][j]
        z=q[j]/q[i]
        K=(b+d1)/(a*(1+z))
        scale=imax(a,b,d1)
        plus=(a*(1-z)-b*(1+q[k]/(2*q[i]))+d1*(1+q[k]/(2*q[j])))/scale
        minus=(d1-b*z)/scale
        assert K.a>B or K.b<B
        assert (K.a>B) == (i==0)  # 123, 124, 134 high, 234 low in these examples
        assert plus.a>0 and minus.a>0
        margins.append(plus if K.a>B else minus)
        print(str(i+1)+str(j+1)+str(k+1),"K",K,"R+/max",plus,"R-/max",minus)
    m=imin(*margins)
    print("m",m)
    return m,G,bh,bc

def point(x,d,h,c,brackets):
    x=list(map(F,x.split()))
    d=list(map(F,d.split()))
    h,c=F(h),F(c)
    assert len(x)==4 and x[0]==0<x[1]<x[2]<x[3]
    assert len(d)==6 and 0<h<c<1
    return certify([ex(t) for t in x], [[ex(t*r) for t in x] for r in (h,c)],d,brackets)

def control():
    def vec(r):
        return [I(F(r)**k) for k in (0,1,13,150)]
    print("Supplied rational control")
    m,G,bh,bc=certify(vec('19/21'),[vec('499/500'),vec('179/180')],
        list(map(F,'.01646 2.504 2.648 29.12 2.928 3.044'.split())),[(1,2),(6,7),(35,38)])
    bh.inside('-.175982142','-.175982140')
    bc.inside('-.178135808','-.178135806')
    m.inside('.00102316','.00102318')
    G.inside('.0120900','.0120901')

def compact():
    print("Compact example")
    m,G,_,_=point('0 .000001 .225 6','.000001 1 1.01 2.225 1.011012 1.0138',
                  '.0000001','.054',[(1,2),('2.5',3),(4,5)])
    m.inside('.00100056873895077','.0011')
    G.inside('.00961115738274868','.01')


def additional_examples():
    standard=[('.5','1.5'),('2.5',3),(4,5)]
    print("Both margins at h = 0.05728")
    m,G,_,_=point('0 .0000001 .272 15.5','.000001 1 1.0083 2.226 1.009310 1.012234',
                  '.05728','.089',standard)
    m.inside('.00100058382835','.0011')
    G.inside('.01000974094146','.011')
    print("Just beyond the requested span")
    m,G,_,_=point('0 .00000001 .22528 6.0391','.000001 1 1.0100283 2.22217 1.0110382 1.013822',
                  '.00000001','.05478',standard)
    m.inside('.00100005271625','.0011')
    G.inside('.01000102450477','.011')
    print("Higher gain at span 6")
    m,G,_,_=point('0 1e-10 .22461319 6','1e-10 1 1.01005795 2.2220992 1.011067767 1.01384948',
                  '1e-10','.0539376',standard)
    m.inside('.00100000066764','.0011')
    G.inside('.00961652742182','.01')
    print("Near the sharp threshold")
    m,G,_,_=point('0 1e-20 1e-10 11.212','.5 1 1 2 1.00000000000000000002 1.00000000000000000003',
                  '.09899','.0989915',[(2,'2.5'),(3,'3.5'),(4,5)])
    print('m times 10^20',m*10**20)
    m.inside('4.9999999994e-21','6e-21')
    G.inside('1.545224e-11','2e-11')

    print("Larger triplet margin at span 6")
    m,G,_,_=point('0 1e-10 .22818271 6','1e-10 1 1.01025578 2.2232051 1.01130119 1.01419201',
                  '1e-10','.0536264',standard)
    m.inside('.00103500638478','.0011')
    G.inside('.00950022261813','.0096')

if __name__=='__main__':
    control()
    compact()
    additional_examples()
