"""Rational interval certificate. Use python3 -B -S evidence/verify.py with no flags."""
from fractions import Fraction as Q
from itertools import combinations
from math import factorial
if not __debug__:
    raise RuntimeError("Run with assertions enabled")

S = 10**62

def ceildiv(a,b):
    return -((-a)//b)

class I:
    """[lo/S, hi/S]. All elementary operations enclose both endpoints."""
    def __init__(self,lo,hi):
        assert lo <= hi
        self.lo, self.hi = lo, hi
    def __neg__(x):
        return I(-x.hi,-x.lo)
    def __add__(x,y):
        y = box(y)
        return I(x.lo+y.lo,x.hi+y.hi)
    __radd__ = __add__
    def __sub__(x,y):
        return x+(-box(y))
    def __rsub__(x,y):
        return -x+y
    def __mul__(x,y):
        y = box(y)
        p = [a*b for a in (x.lo,x.hi) for b in (y.lo,y.hi)]
        return I(min(p)//S, ceildiv(max(p),S))
    __rmul__ = __mul__
    def __truediv__(x,y):
        y = box(y)
        assert y.lo > 0 or y.hi < 0
        return x*I(S*S//y.hi,ceildiv(S*S,y.lo))
    def __rtruediv__(x,y):
        return box(y)/x
    def sign(x):
        return (x.lo>0)-(x.hi<0)
    def __str__(x):
        # Print outward to 25 places
        T = 10**25
        def fmt(a):
            return ('-' if a<0 else '') + str(abs(a)//T) + '.' + str(abs(a)%T).zfill(25)
        return '['+fmt(x.lo*T//S)+','+fmt(ceildiv(x.hi*T,S))+']'

def box(t):
    if isinstance(t,I):
        return t
    assert not isinstance(t,float)
    q = Q(t)*S
    return I(q.numerator//q.denominator,ceildiv(q.numerator,q.denominator))

def expneg(x):
    y = -Q(x)/16
    assert -1 < y <= 0
    hi = sum(y**j/factorial(j) for j in range(51))
    lo = hi+y**51/factorial(51)
    assert lo>0
    return I(box(lo**16).lo,box(hi**16).hi)

def minimum(seq):
    return I(min(x.lo for x in seq),min(x.hi for x in seq))

def maximum(seq):
    return I(max(x.lo for x in seq),max(x.hi for x in seq))

def cross(x,y):
    return [x[i-2]*y[i-1]-x[i-1]*y[i-2] for i in range(3)]

def dot(x,y):
    return sum(a*b for a,b in zip(x,y))

def check(label,q,d,H,C,mlow,glow,limit):
    print(label)
    assert all((q[i]-q[i+1]).lo>0 for i in range(3)) and q[3].lo>0
    assert all(v.lo>0 for v in H+C)
    D = [[0]*4 for _ in q]
    for (i,j),v in zip(combinations(range(4),2), d.split()):
        D[i][j] = D[j][i] = box(v)
        assert D[i][j].lo>0
    margins = {}
    L = [[-q[j]*D[i][j] for j in range(4)] for i in range(4)]
    for i in range(4):
        L[i][i] = -sum(L[i])
    for i,j,k in combinations(range(4),3):
        a,b,r = -L[j][i],-L[k][i],-L[k][j]
        z = q[j]/q[i]
        K = (b+r)/(a*(1+z))
        norm = maximum([a,b,r])
        low = (r-b*z)/norm
        high = (a*(1-z)-b*(1+q[k]/(2*q[i]))+r*(1+q[k]/(2*q[j])))/norm
        triple=100*(i+1)+10*(j+1)+k+1
        assert (K-1).sign()==(-1 if triple==234 else 1)
        assert low.lo>0 and high.lo>0
        margins[triple]=high if (K-1).sign()>0 else low
        print(100*(i+1)+10*(j+1)+k+1,'K',K,'low',low,'high',high)
    m = minimum(list(margins.values()))
    assert all(margins[limit].hi < v.lo for key,v in margins.items() if key!=limit)
    assert (m-mlow).lo>0

    # Difference coordinates g_i=f_i-f_4 remove constants.
    def rows(t):
        return [[L[i][j]-L[3][j]-(t if i==j else 0) for j in range(3)] for i in range(3)]
    def sign(t):
        a,b,c = rows(t)
        return dot(a,cross(b,c)).sign()
    # Find three disjoint strict sign-change intervals for a cubic.
    roots=[]
    left = Q(0)
    sl = sign(left)
    assert sl
    for j in range(1,2001):
        right = Q(j,10)
        sr = sign(right)
        if sr == 0:
            continue
        if sr != sl:
            roots.append((left,right))
            if len(roots)==3:
                break
        left,sl = right,sr
    assert len(roots)==3
    for i,(a,b) in enumerate(roots):
        sa = sign(a)
        for _ in range(130):
            t = (a+b)/2
            if sign(t) == sa:
                a=t
            else:
                b=t
        assert sa*sign(b)==-1
        roots[i] = I(box(a).lo,box(b).hi)
        print('root',roots[i])
        assert roots[i].lo>0 and (i==0 or (roots[i]-roots[i-1]).lo>0)
    r,s,_ = rows(roots[0])
    g = cross(r,s) + [box(0)]
    mean = dot(q,g)/sum(q)
    assert (g[0]-mean).sign()
    f = [(x-mean)/(g[0]-mean) for x in g]
    print('f', *f)
    assert not dot(q,f).sign()
    for i in range(4):
        assert not (dot(L[i],f)-roots[0]*f[i]).sign()
    bh,bc = dot(H,f)/sum(H), dot(C,f)/sum(C)
    assert bh.hi<0 and bc.hi<0
    G = 1-bh/bc
    assert (G-glow).lo>0
    print('b(h)',bh,'b(c)',bc,'m',m,'G',G)

def example(x,d,h,c,mlow,glow,cap=6,limit=124):
    h,c = Q(h),Q(c)
    x = list(map(Q,x.split()))
    assert 0<h<c<1 and x[0]==0 and x[3]<=Q(cap)
    print('x',*x,'h',h,'c',c)
    def law(t):
        return [expneg(t*xi) for xi in x]
    check('new point',law(1),d,law(h),law(c),Q(mlow),Q(glow),limit)

def log_bounds(x):
    r=(x-1)/(x+1)
    assert isinstance(r,Q) and abs(r)<1
    N=60
    a=2*sum(r**(2*i+1)/(2*i+1) for i in range(N))
    radius=2*abs(r)**(2*N+1)/((2*N+1)*(1-r*r))
    return I(box(a-radius).lo,box(a+radius).hi)

def check_gain_cutoff():
    h=Q('.063001904')
    B=1-h
    a=Q('.01')
    def values(v):
        y=a+(h-a)*v
        L=log_bounds(3*y/(B*v))
        return (B*v*L-log_bounds((1-a)*(1-v)),B*(L-a/y)+1/(1-v),
                box(1/(1-v)**2-B*a*a/(v*y*y)))
    f,g,s=values(Q('.3'))
    print('left endpoint',f,g,s)
    assert (g+Q('.13')).hi<0 and (s-Q('1.57')).lo>0
    f,g,s=values(Q('.3722436557'))
    print('tangent',f,g,s)
    assert (f-Q('2e-9')).lo>0
    assert (g-Q('1e-10')).hi<0 and (g+Q('1e-10')).lo>0

if __name__ == '__main__':
    check_gain_cutoff()
    def powers(r):
        return [box(Q(r)**n) for n in (0,1,13,150)]
    check('control',powers('19/21'),'0.01646 2.504 2.648 29.12 2.928 3.044',
          powers('499/500'),powers('179/180'),Q('.0010231681076394'),Q('.0120900202250567'),124)
    example('0 .0000001 .22462 6', '.0000008 1 1.010058 2.22216 1.011068 1.01385',
          '.000001','.053937','.0010000705001605','.0096157156831427',limit=234)

    example('0 1e-20 1e-10 11.211737',
            '.5 1 1 2 1.00000000000000000001 1.00000000000000000002',
            '.09899','.09899157','4.9999e-21','1.54919023410011e-11','11.211737',234)

    example('0 1e-20 1e-10 14.09584',
            '.5 1 1 2 1.00000000000000000001 1.00000000000000000002',
            '.0630019','.096746147','4.9999e-21','.01000000215863','14.09584',234)
    example('0 1e-10 .224613165011 6',
            '1e-10 1 1.010057955041 2.222099434225 1.011067771401 1.013849480813',
            '1e-10','.053937604373','.00100000002951','.00961653059915')
    example('0 1e-10 .272021827031 15.505130525625',
            '1e-10 1 1.008344331286 2.226685978009 1.009353685009 1.012276467962',
            '.05729686618','.08903603210','.00100000002996','.01000000100095','15.505131',234)
    example('0 1e-10 .225263986518 6.038974957564',
            '1e-10 1 1.010029121991 2.222169480937 1.011038957355 1.013822565497',
            '1e-10','.054762140441','.00100000002975','.01000000100022','6.038975')
    example('0 1e-10 .212871025552 6',
            '1e-10 1 1.009416577689 2.218484618709 1.010314370070 1.012756464153',
            '1e-10','.054949487891','.00088972799862','.01000000100010')
