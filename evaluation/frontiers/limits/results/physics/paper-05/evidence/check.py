"""Exact rational interval check. Run using python3 -B -S evidence/check.py."""
from fractions import Fraction as F
from itertools import combinations

D = 10**90

class I:
    def __init__(self, x, y=None):
        a, b = F(x), F(x if y is None else y)
        assert a <= b
        self.a, self.b = (a*D)//1, -((-b*D)//1)
    @staticmethod
    def from_ints(a,b):
        assert a <= b
        r = object.__new__(I)
        r.a, r.b = a,b
        return r
    def __add__(x,y):
        y = as_i(y)
        return I.from_ints(x.a+y.a,x.b+y.b)
    __radd__ = __add__
    def __neg__(x):
        return I.from_ints(-x.b,-x.a)
    def __sub__(x,y):
        return x + (-as_i(y))
    def __rsub__(x,y):
        return -x + y
    def __mul__(x,y):
        y = as_i(y)
        z = [a*b for a in (x.a,x.b) for b in (y.a,y.b)]
        return I.from_ints(min(z)//D,-((-max(z))//D))
    __rmul__ = __mul__
    def __truediv__(x,y):
        y = as_i(y)
        assert y.a*y.b > 0
        return x*I.from_ints((D*D)//y.b,-((-D*D)//y.a))
    def __rtruediv__(x,y):
        return as_i(y)/x
    def __abs__(x):
        if x.a >= 0: return x
        if x.b <= 0: return -x
        return I.from_ints(0,max(-x.a,x.b))
    def __repr__(x):
        # Outward display rounded to 14 decimal places.
        def fmt(n):
            return ('-' if n < 0 else '') + '%d.%014d'%divmod(abs(n),10**14)
        k = D//10**14
        return '['+fmt(x.a//k)+', '+fmt(-((-x.b)//k))+']'

def as_i(x):
    return x if isinstance(x,I) else I(x)

def maximum(*xs):
    return I.from_ints(max(x.a for x in xs),max(x.b for x in xs))

def weights(energies,t):
    # Reciprocal Taylor, first omitted term times 2 bounds entire tail.
    out = []
    for x in energies:
        r = F(t)*x
        assert 0 <= r <= 20
        term = s = F(1)
        for j in range(1,181):
            term = term*r/j
            s += term
        out.append(I(1/(s+2*term*r/181),1/s))
    return out

def cross(x,y):
    return [x[i-2]*y[i-1]-y[i-2]*x[i-1] for i in range(3)]

def dot(x,y):
    return sum(a*b for a,b in zip(x,y))

def verify(q,hw,cw,ds,cut,high,m0,g0):
    H = [[I(0) for i in q] for j in q]
    for (i,j),r in zip(combinations(range(4),2),ds.split()):
        H[i][j], H[j][i] = -q[j]*I(r), -q[i]*I(r)
        H[i][i] -= H[i][j]
        H[j][j] -= H[j][i]
    for i,j,k in combinations(range(4),3):
        a,b,d = -H[j][i], -H[k][i], -H[k][j]
        z = q[j]/q[i]
        K = (b+d)/(a*(1+z))
        S = maximum(a,b,d)
        hi = (a*(1-z)-b*(1+q[k]/(2*q[i]))+d*(1+q[k]/(2*q[j])))/S
        lo = (d-b*z)/S
        assert K.a>D or K.b<D
        assert hi.a>0 and lo.a>0
        R = hi if K.a>D else lo
        if abs(K-1).b < D//10**12:
            print('scaled 1e24*(K-1)',10**24*(K-1))
        if R.b < D//10**12:
            print('scaled 1e24*R/S',10**24*R)
        print('%d%d%d'%(i+1,j+1,k+1),'K',K,'Rhigh/S',hi,'Rlow/S',lo)
        assert (R-I(m0)).a>0
    A = [[H[i][j]-H[0][j] for j in range(1,4)] for i in range(1,4)]
    def shifted(t):
        return [[a-t if i==j else a for j,a in enumerate(row)] for i,row in enumerate(A)]
    def poly(t):
        a,b,c = shifted(I(t))
        return dot(a,cross(b,c))
    l,r = F(0),F(cut[0])
    assert poly(l).a>0 and poly(r).b<0 and poly(cut[1]).a>0 and poly(high).b<0
    for step in range(180):
        mid = (l+r)/2
        P = poly(mid)
        assert P.a>0 or P.b<0
        if P.a>0: l=mid
        else: r=mid
    lam = I(l,r)
    u,v,w = shifted(lam)
    # Select the pair giving the largest certified magnitude in at least
    # one coordinate. A fixed row pair can be ill-conditioned.
    choices = [cross(a,b) for a,b in combinations([u,v,w],2)]
    g = [I(0)] + max(choices,key=lambda g: max(abs(t).a for t in g))
    avg = dot(g,q)/sum(q)
    f = [1-x/avg for x in g]
    bh,bc = (dot(f,t)/sum(t) for t in [hw,cw])
    G = 1-abs(bh)/abs(bc)
    print('lambda',lam,'f',f,'\nb(h)',bh,'b(c)',bc,'G',G)
    if abs(bc).b<D//10**12:
        print('scaled 1e14*b(h), 1e14*b(c)',10**14*bh,10**14*bc)
    assert (G-I(g0)).a>0

print('Supplied example')
q,h,c = [[I(p**n) for n in (0,1,13,150)] for p in (F(19,21),F(499,500),F(179,180))]
verify(q,h,c,'.01646 2.504 2.648 29.12 2.928 3.044',(2,10),100,'.00102316','.01209')
print('Small span')
E = list(map(F,'0 .00000226 .224855 6'.split()))
verify(*(weights(E,t) for t in ('1','.000001','.0539174')),
       '.000001 .990028 1 2.2012 1.0010031 1.0037624',(2,3.3),15,'.001','.00960')

# Supplemental finite checks close to the prescribed targets.
for z, y, c, ds, m0, g0 in (
    ('6','.22456952786237525','.05393773453961308',
     '.0000000001 .9900390416962929 1 2.2002253108532592 1.0009997607911825 1.0037539670916866',
     '.001000000009','.00961653'),
    ('6.04','.22524050847090557','.05478372386949345',
     '.0000000001 .9900679184510406 1 2.2004158651153727 1.000999809366922 1.0037561029994109',
     '.001000000009','.01001013')):
    print('Boundary example, span',z)
    E = list(map(F,['0','.0000000001',y,z]))
    verify(*(weights(E,t) for t in ('1','.0000000001',c)),ds,(2,3.3),15,m0,g0)
print('One percent example near the hot cutoff for this gain')
E = list(map(F,'0 1e-24 1e-12 14.095842188965198'.split()))
verify(*(weights(E,t) for t in ('1','.06300190','.09674614599')),
       '.1 1 1 2 1.000000000000000000000002 1.000000000000000000000004',
       (2,4),10,'9e-25','.010000002')

# Check numerical threshold brackets. expneg evaluates exp(-x) by
# monotonicity and the same Taylor enclosure on the two endpoints.
def expneg(x):
    x = as_i(x)
    l,h = weights([F(x.b,D),F(x.a,D)],1)
    return I.from_ints(l.a,h.b)

def bracket(left, right, f):
    a,b = I(left),I(right)
    assert a.b < b.a and f(a).a>0 and f(b).b<0
    return I(left,right)

xi = bracket('.10986753920304','.10986753920305',lambda r: expneg(1+r)-3*r)
print('h_star',xi/(1+xi))
c6 = bracket('.07042223501749','.07042223501750',lambda r: (5-6*r)*expneg(6*r)-3)
g6 = 1-(3+expneg(6*c6))/(4*(1-c6))
print('c6',c6,'Gsup(span<=6)',g6)
assert (g6-I('.01692346')).a>0 and (g6-I('.01692347')).b<0

def L(b):
    return 1+b+3/expneg(b)

def k(r):
    return r/(1+3/expneg(r))

for hs,bl,br,sign in [
    ('.06300190','1.36371841270','1.36371841271',1),
    ('.06300191','1.36371832263','1.36371832264',-1)]:
    h = I(hs)
    b = bracket(bl,br,lambda r: k(r)-k(h*L(r)))
    z = L(b)
    c = b/z
    assert (1+xi-h*z).a>0 and (b-1-xi).a>0 and (c-h).a>0
    gain = 1-(1-h)*(3+expneg(b))/((1-c)*(3+expneg(h*z)))
    print('h',hs,'L',z,'c',c,'Gsup',gain)
    assert (sign*(gain-I('.01'))).a>0
