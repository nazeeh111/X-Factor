"""Adversarial recomputation from the weak beam problem and paper formulas.

No submitted source or data file is loaded. Polynomials are in a Bernstein
basis. Quadrature is replaced by beta integrals. Inertia uses a verified
factorization without modifying the input. Text output uses one-based
positions for both members of each pair, including zero-based papers.
"""
from fractions import Fraction as Q
from math import comb, factorial, lcm
import sys
import time

start, wall = time.process_time(), time.perf_counter()

if not __debug__:
    raise RuntimeError("Run with assertions")


class B:
    """Integer coefficients on x^j (1-x)^(d-j) over a common denominator."""
    def __init__(self, v, den=1):
        self.v = tuple(v)
        self.d = len(self.v)-1
        self.den = den
        assert self.d >= 0 and den>0
        assert isinstance(den,int) and all(isinstance(c,int) for c in self.v)

    def __mul__(self, other):
        if isinstance(other,(int,Q)):
            return B([x*other.numerator for x in self.v],self.den*other.denominator)
        vals = [0]*(self.d+other.d+1)
        for i,x in enumerate(self.v):
            if x:
                for j,y in enumerate(other.v):
                    vals[i+j] += x*y
        return B(vals, self.den*other.den)

    __rmul__ = __mul__

    def raise_by(self, n):
        return self * B([comb(n,k) for k in range(n+1)])

    def __add__(self, other):
        if isinstance(other,(int,Q)):
            other = B([other.numerator],other.denominator)
        if self.d != other.d:
            n = max(self.d,other.d)
            return self.raise_by(n-self.d)+other.raise_by(n-other.d)
        return B([u*other.den+v*self.den for u,v in zip(self.v,other.v)],self.den*other.den)

    __radd__ = __add__

    def __sub__(self, other):
        return self+other*(-1)

    def derivative(self):
        d = self.d
        return B([(j+1)*self.v[j+1] - (d-j)*self.v[j] for j in range(d)],self.den)

    def integral(self):
        # Antiderivative at zero. The derivative takes successive differences
        # of normalized Bernstein coefficients and multiplies by the degree.
        d = self.d
        scale = lcm(*(comb(d,j) for j in range(d+1)))
        g, acc = [0], 0
        for j,v in enumerate(self.v):
            acc += v*(scale//comb(d,j))
            g.append(comb(d+1,j+1)*acc)
        f = B(g, self.den*scale*(d+1))
        assert not any((f.derivative()-self).v)
        return f

    def tip(self):
        return Q(self.v[-1], self.den)


facts = tuple(factorial(i) for i in range(100))


def pair(f,g):
    """Integrate each term against the beta weight with integer arithmetic."""
    h = f*g
    return Q(sum(x*facts[j]*facts[h.d-j] for j,x in enumerate(h.v)),
             h.den*facts[h.d+1])


def area(left, right):
    # Evaluation at the two ends fully specifies a linear Bernstein polynomial.
    n = lcm(left.denominator, right.denominator)
    return B([int(n*left),int(n*right)], n)


def tension(x, a):
    # T'(x)=-(1/8+x)a, T(1)=0 is applied first on the whole unit interval.
    y = ((x+Q(1,8))*a).integral()
    assert y.tip()==Q(31,80)
    return y.tip()+(-1)*y


def matrix(n,m,entry):
    return [[entry(i,j) for j in range(m)] for i in range(n)]


def gram(a,fs,gs=None):
    if gs is None:
        gs = fs
    return [[pair(u,v) for v in gs] for u in (a*f for f in fs)]


def fit(a,n,m=None):
    m = n if m is None else m
    return [r[:m] for r in a[:n]]


def form(n,*terms):
    return matrix(n,n,lambda i,j: sum(c*g[i][j] for c,g in terms))


def ldlt(A):
    """Return lower triangular L and diagonal d with A=L diag(d) L^t.
    Each row is found by substitution into prior rows, with an independent
    reconstruction check covering all entries of the original A.
    """
    n = len(A)
    L = []
    d = []
    for i,r in enumerate(A):
        assert len(r)==n and all(isinstance(v,(int,Q)) for v in r)
        v = []
        for j,u in enumerate(L):
            y = r[j]-sum(c*b*h for b,c,h in zip(u,v,d) if b and c)
            v.append(y/d[j])
        pivot = Q(r[i])-sum(c*c*h for c,h in zip(v,d) if c)
        assert pivot
        L.append(v+[Q(1)])
        d.append(pivot)
    for i,r in enumerate(A):
        for j,u in enumerate(L[:i+1]):
            assert A[j][i] == r[j] == sum(c*b*h for c,b,h in zip(u,L[i],d) if c and b)
    return L,d


def negative(A, reverse=False):
    if reverse:
        A = [r[::-1] for r in A[::-1]]
    _,d = ldlt(A)
    return tuple(i for i,v in enumerate(d,1) if v<0)


def loss(G, coupling, target):
    """Return projection loss from a basis with Gram G. Rows of coupling
    pair targets with basis members. Compute the captured Gram by substitution.
    """
    L,d = ldlt(G)
    assert all(v>0 for v in d)
    vectors = []
    for r in coupling:
        y = []
        for a,b in zip(r,L):
            y.append(a - sum(c*v for c,v in zip(b,y) if c and v))
        vectors.append(y)
    n = len(target)
    def entry(i,j):
        return target[i][j]-sum(c*b/h for b,c,h in zip(vectors[i],vectors[j],d) if b and c)
    result = matrix(n,n,entry)
    assert all(result[i][i]>=0 for i in range(n))
    return result


def projecting(g,k):
    return loss(fit(g,k),fit(g,len(g),k),g)


def diagonal(n,c=1):
    return matrix(n,n,lambda i,j: Q(c,2*i+1) if i==j else Q(0))


def mass_allowance(n,s=20):
    return 16*Q(s)**2/((2*n-1)*(2*n-3))**2


X = B([0,1])
one = B([1])
area0 = area(1,Q(2,5))
T = tension(X,area0)
a3 = area0*area0*area0
floor = Q(8,125)
assert pair(T,one)==Q(1,8)*pair(X,area0)+pair(X*X,area0)
assert T.tip()==0 and a3.tip()==floor
L = [B([(-1)**(k-i)*comb(k,i)**2 for i in range(k+1)]) for k in range(32)]
V = [ell.integral() for ell in L]
U = [ell.integral() for ell in V]
for i in range(1,31):
    assert not any((V[i]*(4*i+2)-L[i+1]+L[i-1]).v)
    # Ratio of normalized upward and downward coefficients, squared.
    for j in (i-1,i+1):
        actual = pair(V[i],L[j])**2*(2*i+1)*(2*j+1)
        assert actual == Q(1,4*(2*i+1)*(2*j+1)) <= Q(1,4*(2*i-1)**2)
        if j==i+1:
            assert actual < Q(1,4*(2*i+1)**2)  # printed upward value, squared
assert pair(V[1],L[2])**2*3*5 == Q(1,60)
assert gram(one,L)==diagonal(len(L))
K = gram(a3,L)
R = gram(T,V)
M = gram(area0,U)
D = form(len(L),(1,R),(-16,M))
for i in range(len(L)):
    for j in range(len(L)):
        if abs(i-j)>5:
            assert not R[i][j] and not M[i][j]
        if abs(i-j)>3:
            assert not K[i][j]


def trial(n,t):
    return form(n,(1,K),(t,D))


def pairs(*labels):
    a,b,c,d = labels
    return (a,b,c,d,'20')


d12 = pairs('1.033632282409','1.033632282410','5.680851854246','5.680851854247')
d15 = pairs('1.033632282409018','1.033632282409019','5.680851854246942','5.680851854246943')
d17 = pairs('1.03363228240901830','1.03363228240901831','5.68085185424694251','5.68085185424694252')
p4 = pairs(d12[0],d12[1],d12[2],'5.680851854248')
e8 = pairs('1.0336','1.0337','5.6805','5.6813')
e32 = pairs('1.033632','1.033633','5.680851','5.680854')
for points,w1,w2 in [(d12,12,12),(d15,15,15),(d17,17,17),(p4,12,12),(e8,4,4),(e32,6,6)]:
    a,b,c,d,e = map(Q,points)
    assert 0<a<b<c<d<e==20 and max(b-a,d-c)<Q(1,100)
    assert b-a==Q(1,10**w1)
    assert d-c==Q(2 if points==p4 else 8 if points==e8 else 3 if points==e32 else 1,10**w2)
    q,r,s,t,_ = map(Q,d17)
    assert a<=q<r<=b and c<=s<t<=d


def pattern(i=13,j=18):
    return ((),(i,),(1,),(1,j),(1,2))


def compare(title, points, worker, upper=pattern(), lower=None):
    print(title,flush=True)
    if lower is None:
        lower=upper
    for j,label in enumerate(points):
        t = Q(label)**2
        trial_signs, compared = worker(t)
        print(f" {label:<20} trial {str(trial_signs):<17} comparison {compared}",flush=True)
        if upper:
            assert trial_signs==upper[j]
        if lower:
            assert compared==lower[j]
        assert len(trial_signs)==len(compared)==(0,1,1,2,2)[j]


def projected_five(n,c,d,t,augmented=False):
    # Weighted bending projection and five integrated couplings.
    assert 0<c<=floor and 0<d<=c-16*t/((2*n-1)*(2*n-3))**2
    A = trial(n,t)
    w = form(n,(1,K),(-c,diagonal(n)))
    E = projecting(w,n-3)
    assert all(not E[i][j] for i in range(n-3) for j in range(n))
    def corrected(i,j):
        residual = sum((2*k+1)*D[i][k]*D[j][k] for k in range(n,n+5))
        return A[i][j]-E[i][j]-t*t*residual/d
    lower = negative(matrix(n,n,corrected))
    if augmented:
        # In 05 the order is auxiliary, low, five extra. Verify all pivots.
        m = n-3
        leading = [[-x for x in r[:m]]+r+[0]*5 for r in w[:m]]
        core = form(n,(c,diagonal(n)),(t,D))
        mid = [w[i][:m]+core[i]+[t*x for x in D[i][n:n+5]] for i in range(n)]
        end = [[0]*m+[t*x for x in D[k][:n]]+
               [d/(2*k+1) if k==j else 0 for j in range(n,n+5)] for k in range(n,n+5)]
        full = negative(leading+mid+end)
        assert full==tuple(range(1,m+1))+tuple(m+i for i in lower)
    return negative(A),lower


def first_family():
    old = [one,X]
    oldv = [u.integral() for u in old]
    oldu = [u.integral() for u in oldv]
    test = form(2,(1,gram(a3,old)),(100,gram(T,oldv)),(-1600,gram(area0,oldu)))
    a,b,c = test[0][0],test[0][1],test[1][1]
    assert (a,b,c,a*c-b*b)==(Q(-35719,1000),Q(-11968357,1260000),Q(-64579,25200),Q(2080360683551,1587600000000))
    assert pair(area0,X*X*X)==Q(13,100)
    print("01 trial at 10",a,b,c,"determinant",a*c-b*b)
    compare("01/15 n=20",d12,lambda t: projected_five(20,floor,Q(1,20),t))
    for label in d12:
        lo,hi=projected_five(16,floor,Q(1,20),Q(label)**2)
        print("  01 diagnostic n=16",label,lo,hi)
        if label==d12[3]:
            assert (len(lo),len(hi))==(1,2)
    compare("02/17 n=20, varying d",d12,lambda t: projected_five(20,floor,floor-16*t/(39*37)**2,t))
    for n in (20,24):
        compare("02/17 n=%d d=3/50"%n,d12,lambda t: projected_five(n,floor,Q(3,50),t),None)
    coarse = projected_five(10,floor,floor-mass_allowance(10),Q(400))
    assert tuple(map(len,coarse))==(2,4)
    print("  02 diagnostic at 20",coarse)
    crude = K[21][21]+6*K[21][22]+9*floor/45
    assert crude==Q(-1758771,207152500)
    print("05 crude coefficient at zero",crude)
    assert mass_allowance(26)==Q(6400,6245001)
    c=Q(1,32)
    compare("05/10 n=26, auxiliary indices 1 to 23 omitted, remaining shifted down by 23",
            d15,lambda t: projected_five(26,c,c-mass_allowance(26),t,True),pattern(15,19))
    assert floor-mass_allowance(24)==Q(1399432,22366125)
    compare("06/19 n=24",d17,lambda t: projected_five(24,floor,floor-mass_allowance(24),t),pattern(17,21))
    checks = []
    for label in d17:
        checks.append(tuple(map(len,projected_five(16,floor,floor-mass_allowance(16),Q(label)**2))))
    assert checks==[(0,1),(0,1),(1,2),(1,2),(2,2)]
    print("  06 diagnostic n=16",checks)


def projection_worker(n):
    assert floor>2*mass_allowance(n)
    error = [projecting(form(n,(1,K),(-floor,diagonal(n))),n-3)]
    for w,k,f,G in ((T,n-4,V,R),(area0,n-3,U,M)):
        error.append(loss(gram(w,L[:k]),gram(w,f[:n],L[:k]),fit(G,n)))
    def work(t):
        trial_matrix = trial(n,t)
        reduced = form(n,(1,trial_matrix),(-1,error[0]),(-t,error[1]),(-16*t,error[2]))
        return negative(trial_matrix),negative(reduced)
    return work


def projected_square(t,coarse=False):
    h = Q(6400,(4*16**2-1)*(4*15**2-1))
    assert h==Q(6400,919677)
    assert Q(1,32)-Q(1,1000)-h>Q(1,50)
    A=trial(21,t)
    b=area0-Q(1,4)
    assert not any((a3-Q(3,2)*b*b-((area0-Q(1,2))*(area0-Q(1,2))*(area0-Q(1,2))+Q(1,32))).v)
    J=gram(b,L[16:21],L[:20])
    for i in range(16,21):
        for j in range(16,21):
            norm=Q(i==j,2*j+1)
            if coarse:
                A[i][j]=(floor-h)*norm
            else:
                A[i][j]=norm/50 + Q(3,2)*sum((2*k+1)*u*v for k,(u,v) in enumerate(zip(J[i-16],J[j-16])))
    neg=negative(A)
    return tuple(i for i in neg if i<=16),neg


def coupled(n,t,c,extra,reverse=False):
    k = n-5
    assert floor>c>(2 if extra else 1)*mass_allowance(n if extra else k)
    if not extra:
        assert floor >= 2*c
    H = form(n,(1,K),(t,R),(-c,diagonal(n)))
    E = projecting(H,k)
    A = trial(n,t)
    F = form(n,(1,A),(-1,E))
    if extra:
        for i in range(k,n):
            for j in range(k,n):
                F[i][j] -= 16*t*M[i][j]
    ans=negative(A),negative(F)
    if reverse:
        left = form(n,(c,diagonal(n)),(-16*t,M))
        W = [a+b[:k] for a,b in zip(left,H)]+[r+[-x for x in r[:k]] for r in H[:k]]
        assert len(negative(W))==k+len(ans[1])
    return ans


def majorant(t,coarse=False):
    assert mass_allowance(20)==Q(6400,2082249)<floor/10
    assert Q(125,8)-1-Q(9,5)==Q(513,40)<13
    P=Q(125,8)*one if coarse else one+2*X+13*X*X
    A = trial(25,t)
    # Projection using the full trial coupling and reciprocal squared norms.
    H = []
    for i in range(20):
        h = sum(((2*k+1)*A[i][k])*L[k] for k in range(20,25))
        H.append(h)
    J = gram(P,H)
    return negative(fit(A,20)),negative(form(20,(1,A),(-Q(10,9),J)))


def more_families():
    assert floor-2*mass_allowance(20)==Q(15057992,260281125)
    compare("03/13 n=20",d12,projection_worker(20),pattern(),pattern(13,17))
    co=projection_worker(14)(Q(d12[3])**2)
    print("  03 diagnostic n=14",co)
    assert tuple(map(len,co))==(1,2)
    compare("04/07 n=16",p4,projected_square,pattern(13,16))
    co=projected_square(Q(400),True)
    assert co==((1,2),(1,2,17))
    print("  04 diagnostic at 20",co)
    legacy = area(1,Q(1,2))
    oldt = (X*legacy).integral()
    oldt = oldt.tip()+(-1)*oldt
    old = form(14,(1,gram(legacy*legacy*legacy,L[:14])),(121,gram(oldt,V[:14])),(-1089,gram(legacy,U[:14])))
    assert negative(old)==(1,3)
    print("  04 prior discrete control at 11",negative(old))
    compare("08/14 K=20, W auxiliary count removed",d12,lambda t: coupled(25,t,Q(4,125),False),None)
    compare("08/14 K=21, W auxiliary count removed",d12,lambda t: coupled(26,t,Q(1,40),False,True),None)
    co=coupled(20,Q(d12[2])**2,Q(4,125),False)
    print("  08 diagnostic K=15",co)
    assert tuple(map(len,co))==(1,2)
    compare("09/20 n=20",d12,majorant)
    co=majorant(Q(400),True)
    print("  09 diagnostic at 20",co)
    assert co==((1,2),(1,2,20))
    compare("11/18 n=22",d12,lambda t: coupled(22,t,Q(1,16),True),None)
    co=coupled(16,Q(d12[3])**2,Q(1,16),True)
    print("  11 diagnostic n=16",co)
    assert tuple(map(len,co))==(1,2)


def element_data(n):
    h=Q(1,n)
    # Hermite basis in Bernstein coordinates and five independent integrated
    # Legendre bubbles. The sixth bubble must give zero by degree.
    phi=[B(v) for v in ((1,3,0,0),(0,1,0,0),(0,0,3,1),(0,0,-1,0))]+U[2:8]
    dphi=[f.derivative() for f in phi]
    ddphi=[f.derivative() for f in dphi]
    for j,(f,v) in enumerate(zip(phi,dphi)):
        assert (Q(f.v[0],f.den),Q(v.v[0],v.den),f.tip(),v.tip())==tuple(int(k==j) for k in range(4))
    for m in range(n):
        x=area(h*m,h*(m+1))
        a=one-Q(3,5)*x
        pos=Q(a.v[0],a.den)
        # Integrate the load from physical x to the end by Simpson in a new
        # unit parameter. This rule is exact for the quadratic load.
        f=lambda xx: (xx+Q(1,8))*(one-Q(3,5)*xx)
        load=(one-x)*(f(x)+4*f((one+x)*Q(1,2))+f(one))*Q(1,6)
        yield (a.tip()**3, Q(4,3)*h**4*pos, gram(a*a*a,ddphi[:4],ddphi),
               gram(load,dphi[:4],dphi),gram(a,phi[:4],phi))


def element_worker(n):
    data=list(element_data(n))
    h=Q(1,n)
    assert Q(2,5)**3-Q(25,192)*(Q(2,5)+Q(3,40))==Q(413,192000)
    assert 3*Q(2,5)**2>Q(25,192)
    def work(t):
        A=matrix(2*n,2*n,lambda i,j: Q(0))
        B=matrix(2*n,2*n,lambda i,j: Q(0))
        for i,(a,b,k,r,m) in enumerate(data):
            gamma=a-t*b
            assert gamma>=Q(413,192000)
            q=matrix(4,10,lambda j,l: k[j][l]+t*h*h*r[j][l]-16*t*h**4*m[j][l])
            assert all(not row[-1] for row in q)
            for j,row in enumerate(q):
                u=2*i+j-2
                if u<0:
                    continue
                for l in range(4):
                    v=2*i+l-2
                    if v>=0:
                        A[u][v] += row[l]
                        B[u][v] += row[l]-sum((2*k+1)*row[k+2]*q[l][k+2] for k in range(2,7))/gamma
        ans=negative(A),negative(B)
        assert len(negative(A,True))==len(ans[0]) and len(negative(B,True))==len(ans[1])
        return ans
    return work


def elements():
    test=element_worker(8)
    compare("12/16 N=8",e8,test,((),(16,),(14,),(14,16),(9,15)),((),(16,),(14,),(14,16),(9,13)))
    co=test(Q('5.681')**2)
    print("  12 diagnostic at 5.681",co)
    assert co==((14,),(14,16))
    compare("12/16 N=32",e32,element_worker(32),((),(64,),(56,),(56,64),(40,63)))


if __name__=='__main__':
    print('Every pivot index is one-based. Auxiliary counts removed where stated.')
    first_family()
    more_families()
    elements()
    print('All exact endpoint and control tests passed.')
    print("Python",sys.version.split()[0],"CPU seconds %.5f elapsed %.5f" %
          (time.process_time()-start,time.perf_counter()-wall))
