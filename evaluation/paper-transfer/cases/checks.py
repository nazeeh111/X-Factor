"""Independent mathematical controls. No grader, model or network calls."""
from hashlib import sha256
import json
from math import cos, fsum, gamma, pi, sqrt, gcd, exp
import derive_A as semigroups


def inputs(A,B,C):
    """Validate the variant deltas and independent data transcription."""
    assert A == {
        'base':dict(max_genus=60,min_slack=0),
        'correction':dict(max_genus=60,min_slack=1),
        'stress':dict(max_genus=79,min_slack=0)}
    obs = B['base']['obs']
    links = [[3,4,0.134],[4,6,0.068],[8,11,0.351]]
    assert B['base']['links'] == links
    # Reverse the one uncertainty update to compare with the second source.
    raw = [pair.copy() for pair in obs]
    for j,ppm in ((4,11.61),(5,11.64)):
        assert round(obs[j][0]*ppm/1e6) == obs[j][1]
    raw[4][1] = 78
    packed = json.dumps(raw,separators=(',',':')).encode('ascii')
    assert sha256(packed).hexdigest() == (
        '7aa5431f88bbe90945fd128faba4cb8fa022263a45c87b5e68492cecbeb9e331')
    assert B['correction'] == dict(obs=obs[:6]+[[6672340,140]]+obs[7:],links=links)
    extra = [[1,2,0.955],[5,6,0.985]]
    assert B['stress'] == dict(obs=obs,links=sorted(links+extra))
    base = dict(taper=0.5,hub=0,speeds=[3,8,11],harmonic=3)
    assert C == dict(base=base,correction=dict(base,hub=1),
                     stress=dict(base,taper=0.96,harmonic=5))


def _record(L, c):
    """Use pair sums of actual left members, without generator formulas."""
    positive = L-{0}
    if not positive or c-1 in L:
        return
    m = min(positive)
    sums = {x+y for x in positive for y in positive}
    if any(s < c and s not in L for s in sums):
        return
    left = sorted(positive-sums)
    if len(left) != 3:
        return
    p = len((positive | set(range(c,c+m)))-sums)
    _,a,b = left
    q = 1+(c-1)//m
    slack = q*m-c
    ell = len(L)
    E = 3*ell-q*sum(s in sums for s in range(c,c+m))+slack
    W = p*ell-c
    assert W-E == (p-3)*(ell-q) >= 0
    return q,slack,[c-ell,m,a,b,c,ell,p,E,W]


def small_A():
    # Direct enumeration of left subsets. c <= 14 when g <= 7.
    for r in (0,1):
        groups,near = {},[]
        for c in range(4,15):
            for bits in range(1 << (c-3)):
                L = {0}|{i+2 for i in range(c-3) if bits>>i & 1}
                if c-len(L) > 7:
                    continue
                rec = _record(L,c)
                if not rec or rec[1] < r:
                    continue
                q,_,row = rec
                groups.setdefault(q,[]).append(row)
                if row[-2] < 0:
                    near.append(row)
        census,minima,witness = [],[],[]
        for q,rows in sorted(groups.items()):
            census.append([q,len(rows),sum(gcd(*a[1:4])>1 for a in rows)])
            E,W = ([a[i] for a in rows] for i in (-2,-1))
            minima.append([q,min(E),E.count(min(E)),min(W),W.count(min(W))])
            witness.append([q,*min(a[1:5] for a in rows if a[-2]==min(E))])
        expected = dict(census=census,minima=minima,witness=witness,near=sorted(near))
        assert groups and semigroups.solve(dict(max_genus=7,min_slack=r)) == expected


def _left(m,a,b,c):
    L = {0}
    for i in range(m,c):
        if any(i-d in L for d in (m,a,b)):
            L.add(i)
    return _record(L,c)


def check_A(variant,data,r):
    # Explicitly recompute the decompositions of every witness.
    for (q,m,a,b,c), (depth,E,_,W,_) in zip(r['witness'],r['minima']):
        k,rho,row = _left(m,a,b,c)
        assert k == q == depth and row[-2] == E and row[-1] >= W
        assert row[1:5] == [m,a,b,c] and row[0] <= data['max_genus']
        assert rho >= data['min_slack']
    for row in r['near']:
        assert _left(*row[1:5])[2] == row and row[-2] < 0
    if variant == 'base':
        # Eliahou & Fromentin, Table 1, g <= 60. Triples, conductors and both
        # invariants are compared, with genus, ell and p rederived above.
        assert [a[1:5] for a in r['near']] == [
            [14,22,23,56],[16,25,26,64],[17,26,28,68],[17,27,28,68],[18,28,29,72]]
        assert [a[-1] for a in r['near']] == [35,53,62,62,71]
        assert all(a[5] == 13 and a[-2] == -1 for a in r['near'])
    if variant == 'correction':
        assert not r['near'] and min(a[1] for a in r['minima']) == 0
    if variant == 'stress':
        # Further published examples at g=67 include one away from a multiple.
        assert any(a[:5] == [67,19,26,27,90] for a in r['near'])
        assert any(a[4] % a[1] != 0 for a in r['near'])


def _linear(A,*rhs):
    n = len(A)
    rows = [list(row)+list(b) for row,b in zip(A,zip(*rhs))]
    for j in range(n):
        q = max(range(j,n),key=lambda i:abs(rows[i][j]))
        rows[j],rows[q] = rows[q],rows[j]
        d = rows[j][j]
        rows[j] = [x/d for x in rows[j]]
        for i,row in enumerate(rows):
            if i != j and row[j] != 0:
                rows[i] = [x-row[j]*y for x,y in zip(row,rows[j])]
    return list(zip(*(row[n:] for row in rows)))


def _estimate(V,y):
    a,b = _linear(V,[1]*len(y),y)
    I = fsum(a)
    mean = fsum(b)/I
    Q = fsum((v-mean)*(t-mean*x) for v,t,x in zip(y,b,a))
    return mean, 1/sqrt(I), Q, [x/I for x in a]


def _inner(u,v):
    return fsum(x*y for x,y in zip(u,v))


def _simpson_tail(Q, df):
    # Integrate the chi density using t = sqrt(x) for x chi-squared.
    norm = 2**(1-df/2)/gamma(df/2)
    start,n = sqrt(Q),4096
    h = (16-start)/n
    def term(j):
        t = start+j*h
        weight = 1 if j in (0,n) else (4 if j%2 else 2)
        return weight*t**(df-1)*exp(-t*t/2)
    return norm*h*fsum(term(j) for j in range(n+1))/3


def check_B(variant,data,r):
    obs = data['obs']
    n = len(obs)
    center = 6670000
    y = [x-center for x,_ in obs]
    s = [u for _,u in obs]
    V = [[(s[i]**2 if i == j else 0) for j in range(n)] for i in range(n)]
    for i,j,p in data['links']:
        V[i-1][j-1] = V[j-1][i-1] = p*s[i-1]*s[j-1]
    m,u,Q,w = _estimate(V,y)
    assert abs(center+m-r['fit'][0]) < 1e-7 and abs(u-r['fit'][1]) < 1e-9
    assert max(abs(x-z) for x,z in zip(w,r['weights'])) < 1e-12
    assert abs(fsum(w)-1) < 1e-13
    assert max(abs((v-m)/d-z) for v,d,z in zip(y,s,r['residuals'])) < 1e-10
    k = r['tenths']
    extreme = max(map(abs,r['residuals']))
    assert extreme <= k/5 and (k == 10 or extreme > (k-1)/5)
    f = k/10
    adjusted = [[v*f*f for v in row] for row in V]
    new,ue,qe,_ = _estimate(adjusted,y)
    target = [ue,qe,sqrt(qe/(n-1)),_simpson_tail(qe,n-1)]
    assert abs(new-m) < 1e-9 and abs(qe-Q/f**2) < 1e-9
    assert max(abs(x-z) for x,z in zip(target,r['expanded'])) < 1e-10

    # Direct deletion, followed by solving the constrained prediction problem.
    for i in range(n):
        keep = [j for j in range(n) if j != i]
        A = [[V[j][k] for k in keep] for j in keep]
        b = [V[j][i] for j in keep]
        sub = [y[j] for j in keep]
        fit,_,_,w = _estimate(A,sub)
        assert abs(fit-m-r['shift'][i]) < 1e-8
        z, = _linear(A,b)
        coef = [v+(1-fsum(z))*weight for v,weight in zip(z,w)]
        var = V[i][i]-2*_inner(b,coef)+_inner(coef,[_inner(row,coef) for row in A])
        pred = (y[i]-_inner(sub,coef))/sqrt(var)
        assert abs(pred-r['score'][i]) < 1e-9

    tau,mt,ut = r['floor']
    A = [row.copy() for row in V]
    for i in range(n):
        A[i][i] += tau**2
    fitted,uf,qf,_ = _estimate(A,y)
    assert tau > 0 and abs(qf-n+1) < 1e-9
    assert abs(mt-center-fitted) < 1e-7 and abs(uf-ut) < 1e-9
    if variant == 'base':
        # 2018 Eq. 201 and 2022 Sec. XV.A. Compare at published precision.
        assert (round((m+center)/1e6,5),round(ue/1e6,5),k) == (6.67430,0.00015,39)
        assert (round(qe,1),round(target[3],2),round(target[2],2)) == (12.9,0.61,0.93)
        assert [round(r['residuals'][i-1],2) for i in (2,7)] == [7.75,-6.80]
    if variant == 'correction':
        assert obs[6] == [6672340,140] and k == 67
    if variant == 'stress':
        assert min(r['weights']) < 0 and target[3] < 0.05


def _legendre(z,n):
    vals = [1,z]
    for k in range(2,n+1):
        vals.append(((2*k-1)*z*vals[-1]-(k-1)*vals[-2])/k)
    return vals


def _quadrature(n):
    for j in range(n):
        z = cos(pi*(j+0.75)/(n+0.5))
        for _ in range(15):
            p = _legendre(z,n)
            slope = n*(p[-2]-z*p[-1])/(1-z*z)
            z -= p[-1]/slope
        yield (z+1)/2, 1/((1-z*z)*slope*slope)


def _global(x,p):
    # Unit Legendre polynomials as curvatures, integrated twice from the clamp.
    P = _legendre(2*x-1,p)
    I = [x]+[(P[k+1]-P[k-1])/(4*k+2) for k in range(1,p)]
    J = [x*x/2]+[(I[k+1]-I[k-1])/(4*k+2) for k in range(1,p-1)]
    return P[:p-1], I[:p-1], J


def _piecewise(cell,u):
    # Two independent curvature functions on each element, 1 and 2u-1.
    h = 1/5
    b,c,m = [],[],[]
    for k in range(5):
        if k < cell:
            b.extend([0,0])
            c.extend([h,0])
            m.extend([h*h*(cell+u-k-0.5),-h*h/6])
        elif k == cell:
            b.extend([1,2*u-1])
            c.extend([h*u,h*(u*u-u)])
            m.extend([h*h*u*u/2,h*h*(u**3/3-u*u/2)])
        else:
            b.extend([0,0])
            c.extend([0,0])
            m.extend([0,0])
    return b,c,m


def _gram(data,p):
    t,h = data['taper'],data['hub']
    cells = 5 if p == 3 else 1
    samples = [[],[],[]]
    # 24 nodes integrate to degree 47. The largest required degree is 43.
    for cell in range(cells):
        for u,w in _quadrature(24 if p != 3 else 6):
            x = (cell+u)/cells
            a = 1-t*x
            mid,half = (1+x)/2,(1-x)/2
            # Two-point Gaussian rule for the quadratic tension integrand.
            T = half*fsum((h+z)*(1-t*z) for z in
                          (mid-half/sqrt(3),mid+half/sqrt(3)))
            vals = _piecewise(cell,u) if p == 3 else _global(x,p)
            for target,weight,v in zip(samples,(a**3,T,a),vals):
                target.append((weight*w/cells,v))

    def form(sample):
        indices = range(len(sample[0][1]))
        return [[fsum(w*v[i]*v[j] for w,v in sample) for j in indices]
                for i in indices]
    return [form(s) for s in samples]


def _negative(operators,s,mu):
    """Count negative pivots by symmetric Schur complements away from roots."""
    B,C,M = operators
    A = [[b+s*s*c-mu*mu*m for b,c,m in zip(r,t,u)] for r,t,u in zip(B,C,M)]
    count = 0
    for j in range(len(A)):
        d = A[j][j]
        assert d != 0
        count += int(d < 0)
        for i in range(j+1,len(A)):
            v = A[i][j]/d
            for k in range(j+1,i+1):
                A[i][k] -= v*A[k][j]
    return count


def check_C(variant,data,r):
    op = {p:_gram(data,p) for p in (3,9,15,21)}
    cap = max(data['speeds'])
    for target,matrix in zip(r['probe'],op[15]):
        # First integrated basis function is x^2/2.
        assert abs(target-4*matrix[0][0]) < 1e-12

    def bracket(p,s,triplet):
        for j,mu in enumerate(triplet):
            assert _negative(op[p],s,mu-2e-10) == j
            assert _negative(op[p],s,mu+2e-10) == j+1
    for j,s in enumerate(data['speeds']):
        bracket(3,s,r['cubic'][j])
        bracket(15,s,r['ritz'][j])
    for p,triple in zip((9,21),r['orders']):
        bracket(p,cap,triple)
    for a,b,c in zip(r['orders'][0],r['ritz'][-1],r['orders'][1]):
        assert a >= b-1e-10 and b >= c-1e-10

    def below(s):
        return _negative(op[15],s,data['harmonic']*s)
    assert below(0) == 0 and below(cap) == len(r['crossings'])
    B,C,M = op[15]
    Z = [[0]*len(B) for _ in B]
    # Positive eigenvalues of h^2 M-C count all finite crossings.
    expected = {'base':2, 'correction':1, 'stress':4}
    assert _negative((Z,C,M),1,data['harmonic']) == expected[variant]
    for j,s in enumerate(r['crossings']):
        assert below(s-1e-8) == j and below(s+1e-8) == j+1
    if variant == 'base':
        # Hodges & Rutkowski Table 3, paired columns at speeds 3, 8, 11.
        table = [
            [5.0926865,5.0926669,19.690743,19.683900,48.750435,48.619011],
            [9.5542170,9.5539580,26.547188,26.543658,56.262644,56.159489],
            [12.485652,12.484474,32.112711,32.108482,63.073320,62.982874]]
        for row,x,y in zip(table,r['cubic'],r['ritz']):
            calc = [float(format(z,'.8g')) for pair in zip(x,y) for z in pair]
            assert calc == row
