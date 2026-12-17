"""Independent, exact check for packet C. Read only the provided input and final JSON data."""
from fractions import Fraction as R
import json
from math import gcd, lcm, comb
from decimal import Decimal, getcontext
from pathlib import Path
import time
import resource

START = time.process_time()
resource.setrlimit(resource.RLIMIT_CPU, (65, 70))
getcontext().prec = 45
ROOT = Path(__file__).resolve().parent.parent / "C"

def unique(entries):
    result = dict(entries)
    assert len(result) == len(entries)
    return result

def malformed(_):
    raise ValueError("Invalid constant")

def read(name):
    raw = (ROOT / name).read_bytes()
    assert len(raw) <= 32768
    return json.loads(raw.decode("utf-8"), parse_int=R, parse_float=R,
                      parse_constant=malformed, object_pairs_hook=unique)

params = read("input.json")
t, h, speeds, H = [params[k] for k in ("taper", "hub", "speeds", "harmonic")]
smax = speeds[-1]

def show(x):
    return str(Decimal(x.numerator) / Decimal(x.denominator))

def conv(f, g):
    a = [R(0)] * (len(f) + len(g) - 1)
    for i, c in enumerate(f):
        if c:
            for j, d in enumerate(g):
                if d:
                    a[i+j] += c*d
    return a

def between(f):
    # Local coordinate spans [-1,1].
    return sum(2*f[j] / (j+1) for j in range(0,len(f),2))

def primitive(f, old, dx):
    # dF/dx=f, F(-1)=old, dx=dx_dz dz.
    p = [dx*a/(k+1) for k, a in enumerate(f)]
    return [old+sum(p[::2])-sum(p[1::2])] + p

def assemble(cells, degree):
    # An independent curvature polynomial in the centered coordinate of each cell.
    m = degree-1
    size = cells*m
    dx = R(1,2*cells)
    u0 = [R(0)]*size
    v0 = [R(0)]*size
    def blank():
        return [[R(0)]*size for _ in range(size)]
    B,C,M,S = [blank() for _ in range(4)]
    for e in range(cells):
        xmid = (2*e+1)*dx
        a = [1-t*xmid,-t*dx]
        bend = conv(a,conv(a,a))
        load = conv(a,[h+xmid,dx])
        val = []
        for i in range((e+1)*m):
            c = [R(0)]*m
            if i // m == e:
                c[i % m] = R(1)
            v = primitive(c,v0[i],dx)
            u = primitive(v,u0[i],dx)
            v0[i], u0[i] = sum(v), sum(u)
            val.append((u,v,c))
        for i,(u,v,c) in enumerate(val):
            for j in range(i+1):
                f,g,k = val[j]
                B[i][j] += dx*between(conv(conv(c,k),bend))
                M[i][j] += dx*between(conv(conv(u,f),a))
                # C = integral load(y) integral_0^y u'(x)f'(x) dx dy.
                accum = primitive(conv(v,g),S[i][j],dx)
                S[i][j] = sum(accum)
                C[i][j] += dx*between(conv(load,accum))
    for X in (B,C,M):
        for i in range(size):
            for j in range(i):
                X[j][i] = X[i][j]
    return B,C,M

def linear(X, a, Y, b):
    return [[a*x+b*y for x,y in zip(v,w)] for v,w in zip(X,Y)]

def mul(A,B):
    cols = list(zip(*B))
    return [[sum(x*y for x,y in zip(row,col) if x and y) for col in cols] for row in A]

def eye(n):
    return [[int(i==j) for j in range(n)] for i in range(n)]

def inverse(A):
    n = len(A)
    mat = [row[:] + I for row,I in zip(A,eye(n))]
    for i in range(n):
        p = R(mat[i][i])
        assert p > 0   # SPD test on the exact leading pivots
        mat[i] = [z/p for z in mat[i]]
        for j in range(n):
            if i != j and mat[j][i]:
                v = mat[j][i]
                mat[j] = [a-v*b for a,b in zip(mat[j],mat[i])]
    result = [row[n:] for row in mat]
    assert mul(A, result) == eye(n)
    return result

def pencil(A,D):
    # Trace identities for det(I-y A^{-1} D). No determinant sampling.
    n = len(A)
    F = mul(inverse(A),D)
    scale = lcm(*(x.denominator for row in F for x in row))
    G = [[int(scale*x) for x in row] for row in F]
    trace = []
    co = [1]
    P = eye(n)
    for j in range(1,n+1):
        P = mul(P,G)
        trace.append(sum(P[i][i] for i in range(n)))
        val = -sum(a*b for a,b in zip(co, reversed(trace)))
        assert val % j == 0
        co.append(val//j)
    coeff = [a*scale**(n-i) for i,a in enumerate(co)]
    g = gcd(*coeff)
    return [a//g for a in coeff]

def right(coeff,r):
    # Strict count of roots > r via coefficients of the translate expanded binomially.
    u,v = r.numerator,r.denominator
    n = len(coeff)-1
    terms = [c * v**(n-j) for j,c in enumerate(coeff)]
    factors = [u**j for j in range(n+1)]
    polarity = 0
    flips = 0
    for i in range(n+1):
        value = sum(terms[j] * comb(j,i) * factors[j-i] for j in range(i,n+1))
        if value:
            if polarity*value < 0:
                flips += 1
            polarity = 1 if value > 0 else -1
    return flips

def at(coeff,s):
    return right(coeff,0)-right(coeff,s*s)

def locate(coeff,k,upper):
    assert at(coeff,0) < k <= at(coeff,upper)
    f = R(0)
    g = R(upper)
    for _ in range(100):
        x = (f+g)/2
        if at(coeff,x) >= k:
            g = x
        else:
            f = x
    return f,g

def inertia(A):
    # Direct rational Schur pivots for nonsingular test points.
    neg = 0
    while A:
        a = A[0][0]
        assert a != 0
        neg += a < 0
        c = [x/a for x in A[0][1:]]
        A = [[x-r[0]*y for x,y in zip(r[1:],c)] for r in A[1:]]
    return neg

def check_limits(A,D,rank,bracket):
    f,g = bracket
    assert 0 < f < g
    assert inertia(linear(A,1,D,-f*f)) == rank-1
    assert inertia(linear(A,1,D,-g*g)) == rank

def project(A,U):
    return mul(mul(U,A),list(zip(*U)))

def coordinate_models(cells,degree):
    if cells == 1:
        n = degree-1
        yield "power", [[R((i+2)*(i+1)*comb(i,j),2**i) for j in range(n)] for i in range(n)]
        return
    U = []
    for k in range(cells):
        U.append([2 if j%2==0 and j//2>=k else 0 for j in range(2*cells)])
        U.append([R(3*(1 if j%2 else j-2*k+1),cells) if j//2>=k else 0 for j in range(2*cells)])
    yield "truncated", U
    A = [[0]*(2*cells) for _ in range(2*cells)]
    for k in range(cells):
        for j,(u,v) in enumerate(((0,6),(-1,3),(0,-6),(1,3)),2*k-2):
            if j>=0:
                A[j][2*k:2*k+2] = [u*cells*cells,v*cells*cells]
    yield "scaled Hermite", A

def norm(A):
    return max(sum(abs(x) for x in row) for row in A)

def diagnostics(cells,degree,B,C,M):
    for name,U in coordinate_models(cells,degree):
        M0 = project(M,U)
        K0 = project(linear(B,1,C,smax**2),U)
        print("kappa_inf",name,degree, "M,K",
              *("%.8g" % float(norm(X)*norm(inverse(X))) for X in (M0,K0)))
        if name=="power":
            n = degree-2
            w = [(-1)**j * comb(n,j) * comb(n+j,j) for j in range(n+1)]
            r = [(-1)**j * comb(n,j) for j in range(n+1)]
            def bound(vec,mass=None):
                if mass is None:
                    mass = mul(mul([vec],M0),[[v] for v in vec])[0][0]
                return M0[0][0]*sum(x*x for x in vec)/mass
            weak = R(1,comb(2*n+5,4) * (2*n+1))
            assert weak == R(24, (2*n+1)*(2*n+2)*(2*n+3)*(2*n+4)*(2*n+5))
            print("kappa_2(M) lower bounds",degree,
                  *("%.9g" % float(x) for x in (bound(w),bound(r),bound(r,weak), M0[0][0]*(2*n+1)*w[{9:5,15:9,21:13}[degree]]**2)))
        if name != "scaled Hermite":
            assert [project(X,U)[0][0] for X in (B,C,M)]==probe

def solve():
    res = {"cubic":[], "ritz":[], "orders":[], "crossings":[]}
    for cells,degree,key in [(5,3,"cubic"),(1,9,"orders"),(1,15,"ritz"),(1,21,"orders")]:
        B,C,M = assemble(cells,degree)
        diagnostics(cells,degree,B,C,M)
        for s in ([smax] if key=="orders" else speeds):
            K = linear(B,1,C,s*s)
            P = pencil(K,M)
            n = len(B)
            assert right(P,0)==n
            r = [locate(P,k,128) for k in range(1,4)]
            for i,b in enumerate(r,1):
                check_limits(K,M,i,b)
            print("spectrum",key,degree,s,*[show(f)[:26] for f,g in r])
            res[key].append(r)
            if degree==21:
                lo,hi = locate(P,n,65536)
                check_limits(K,M,n,(lo,hi))
                print("highest", show(lo)[:25], "ratio squared",float((lo/r[0][0])**2))
        if degree in (3,15):
            D = linear(M,H**2,C,-1)
            P = pencil(B,D)
            print("crossing counts",degree,[at(P,s) for s in [R(0)]+speeds],"positive",right(P,0))
            assert inertia(linear(D,-1,B,0))==right(P,0)
            roots = [locate(P,k,smax) for k in range(1,at(P,smax)+1)]
            for k,g in enumerate(roots,1):
                check_limits(B,D,k,g)
            print("crossings",degree, [show(f)[:26] for f,g in roots])
            if degree==15:
                res["crossings"] = roots
                print("inverse-squares", [float(1/f**2) for f,g in roots])
                # Smallest absolute negative generalized eigenvalue via largest negative root.
                Q = [v*(-1)**i for i,v in enumerate(P)]
                r,_ = locate(Q, right(Q,0), 2**16)
                print("nearest negative inverse-square",float(-1/r**2))
    return res

def compare(data):
    def flatten(x):
        if isinstance(x,list):
            for v in x:
                yield from flatten(v)
        else:
            yield x
    for i in range(1,15):
        key = "record%02d" % i
        obj = read(key+"/final.json")
        assert set(obj) == set(data) | {"probe"}
        assert len(obj["probe"])==3 and all(isinstance(x,R) for x in obj["probe"])
        for name in data:
            assert len(obj[name]) == len(data[name])
            if name != "crossings":
                assert all(isinstance(row,list) and len(row)==3 for row in obj[name])
        actual = [x for k in data for x in flatten(obj[k])]
        assert all(isinstance(x,R) for x in actual)
        known = [b for k in data for b in flatten(data[k])]
        assert len(known)==len(actual)==26
        err = [max(abs(x-lo),abs(x-hi)) for x,(lo,hi) in zip(actual,known)]
        err_bin = [max(abs(R(float(x))-lo),abs(R(float(x))-hi)) for x,(lo,hi) in zip(actual,known)]
        err_probe = max(abs(x-y) for x,y in zip(obj["probe"],probe))
        print(key,"max errors printed probe, roots, binary roots",
              *("%.5g"%float(x) for x in (err_probe,max(err),max(err_bin))))
        if i in {1,2,10,12}:
            grid = R(1,10**{1:18,2:17,10:18,12:16}[i])
            assert all(x-grid < lo < hi <= x for x,(lo,hi) in zip(actual,known))
        if i==11:
            assert max(err) <= R(55,10**22)
        if i==7:
            assert max(err_bin) <= R(9,10**15)
        elif i not in {1,2,10,11,12}:
            assert max(err_bin) <= R(4,10**15)
    f,g = data["orders"][1][2]
    a,b = data["ritz"][-1][2]
    print("shift interval",show(f-b),show(g-a))
    for s,c,d in zip(speeds,data["cubic"],data["ritz"]):
        print("differences and percents",s,[(float(x-y), float(100*(x/y-1))) for (x,_),(y,_) in zip(c,d)])

def extra(result):
    # Same input. Target claims in the reports about further mesh and degree refinements.
    lower,upper = result["orders"][-1][-1]
    for cells,degree,interval in [
        (10,3,(R("62.99184648397088"),R("62.99184648397090"))),
        (20,3,(R("62.9835369815"),R("62.9835369825"))),
        (1,27,(lower-R("2.255e-15"),upper-R("2.245e-15")))
    ]:
        b,c,m = assemble(cells,degree)
        check_limits(linear(b,1,c,smax**2),m,3,interval)
        print("extra bracket",cells,degree,*[show(x) for x in interval])

probe = [R(15,8),R(7,45),R(7,60)]
if __name__=="__main__":
    result = solve()
    compare(result)
    extra(result)
    print("CPU seconds", time.process_time()-START)
