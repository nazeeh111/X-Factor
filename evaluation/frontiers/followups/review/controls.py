"""Independent checks of supplied baselines ONLY. Run from the X-Factor root."""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path


def pivots(matrix):
    """Exact symmetric elimination for these matrices with nonzero leading minors."""
    a = [row[:] for row in matrix]
    for i in range(len(a)):
        pivot = a[i][i]
        assert pivot
        yield pivot
        for j in range(i + 1, len(a)):
            r = a[j][i] / pivot
            for k in range(i + 1, len(a)):
                a[j][k] -= r * a[i][k]


def gls(values, cov):
    """Whiten the data and the constant column together using rational elimination."""
    z = [row + [F(y), F(1)] for y, row in zip(values, cov)]
    zz = zo = oo = F(0)
    for i, row in enumerate(z):
        p = row[i]
        assert p > 0
        v, a = row[-2:]
        zz += v * v / p
        zo += v * a / p
        oo += a * a / p
        for j in range(i + 1, len(z)):
            r = z[j][i] / p
            for k in range(i + 1, len(row)):
                z[j][k] -= r * row[k]
    return zo / oo, zz - zo * zo / oo


def baseline_physics():
    raw = Path('evaluation/frontiers/followups/physics/observations.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == 'bb4a9608904146a2c553e6bbcc6672e58855489022fe8a580b6f6be03de2c337'
    o = json.loads(raw, parse_float=F)
    assert o['unit'] == '1e-17 m^3 kg^-1 s^-2'
    # CODATA 2022, Table XXX in print order, packet rows one-based.
    printed = [(6672480,430),(6672900,500),(6673980,700),(6674255,92),
               (6675590,270),(6674220,980),(6673870,270),(6672220,870),
               (6674250,120),(6673490,180),(6675540,160),(6671910,990),
               (6674350,130),(6674184,78),(6674484,77),(6672600,250)]
    order = [11,12,8,14,1,15,10,3,16,4,2,9,13,6,5,7]
    assert [tuple(o['archive']['obs'][i-1]) for i in order] == printed
    assert o['apparatus_id'] == order[10] == 2
    link = [(order[i-1], order[j-1], F(k,1000)) for i,j,k in [(1,3,351),(8,10,134),(10,14,68)]]
    expected = sorted((min(i,j),max(i,j),r) for i,j,r in link)
    assert [tuple(r) for r in o['archive']['links']] == expected
    x, sig = zip(*o['archive']['obs'])
    y = o['current_estimates']
    assert y == [6673642,6674021,6672637,6673636]
    assert o['relative_uncertainty_tenths_ppm'] == [232,303,375,939]
    corr = o['correlation_hundredths']
    assert corr == [[100,42,38,12],[42,100,23,23],[38,23,100,25],[12,23,25,100]]
    tau = [F(z*t,10**7) for z,t in zip(y,o['relative_uncertainty_tenths_ppm'])]
    cov = [[F(0)] * 20 for _ in range(20)]
    for i, s in enumerate(sig):
        cov[i][i] = F(s*s)
    for i,j,r in expected:
        cov[i-1][j-1] = cov[j-1][i-1] = r*sig[i-1]*sig[j-1]
    for i in range(4):
        for j in range(4):
            cov[16+i][16+j] = tau[i]*tau[j]*corr[i][j]/100
    assert all(p > 0 for p in pivots(cov))
    print('physics: all printed values, uncertainties, correlations and apparatus map match. Both blocks positive definite.')
    data = list(x) + y
    for omit in [None, o['apparatus_id']-1]:
        def fit(n):
            idx = [i for i in range(n) if i != omit]
            return gls([data[i] for i in idx], [[cov[i][j] for j in idx] for i in idx])
        mean, q = fit(16)
        _, joint = fit(20)
        n = 16 - (omit is not None)
        d = n-1
        f = (joint-q)*d/(4*q)
        t = F(d)/(d+4*f)
        # Survival = I_t(d/2, 2). All values through tail squared are exact.
        tail2 = t**d*(1 + d*(1-t)/2)**2
        # Kumar Tables 1 and 4.  Six decimals in the source unit equal 1 in packet units.
        mean0, inc0, p0 = {16: (6674300,47172,486), 15: (6674227,42625,382)}[n]
        assert abs(1000*q-{16:195679,15:132088}[n]) < F(1,2)
        assert abs(mean-mean0) < F(1,2)
        assert abs((joint-q)*1000-inc0) < F(1,2)
        assert F(2*p0-1,2000)**2 < tail2 < F(2*p0+1,2000)**2
        print(f'n={n}, mean={float(mean):.9f}, Qarchive={float(q):.9f}, '
              f'Qincrement={float(joint-q):.9f}, F={float(f):.9f}, p={float(tail2)**.5:.9f}')


def direct_semigroup(m,a,b,c):
    left = {0}
    for i in range(1,c):
        if any(i-g in left for g in (m,a,b)):
            left.add(i)
    sums = {i+j for i in left if i for j in left if j}
    if c-1 in left or left-sums != {0,m,a,b}:
        return None
    q = (c+m-1)//m
    D = len(sums & set(range(c,c+m)))
    E = 3*len(left)-q*D+q*m-c
    W = (3+m-D)*len(left)-c
    assert W == E+(m-D)*(len(left)-q)
    return (len(left),q,D,E,W)


def baseline_math():
    old = direct_semigroup(19,26,27,90)
    assert old == (23,5,15,-1,71)
    print('math: published gap-7 example (L,q,D,E,W) =', old)
    assert direct_semigroup(6,8,10,14)[:3] == (5,3,3)   # noncoprime, nonmultiple, duplicate sums
    assert direct_semigroup(6,8,10,13) is None           # c-1 is generated
    assert direct_semigroup(6,8,12,14) is None           # b is decomposable
    print('math: domain edge controls passed')
    # Counting workload only, without constructing any instance or evaluating any E.
    for C in [512,2048]:
        count = sum(max(0,c-m-d-2) for c in range(1,C+1)
                    for m in range(2,(c-1)//3+1) for d in range(1,7))
        print(f'math: raw (c,m,d,b) box with q>=4 and b<=c-2, c<={C}: {count:,}')


def baseline_engineering():
    # Old parameter control only, degree 15 and speed 11. Basis x^2,...,x^15.
    def moment(coeff, n):
        return sum(F(a,n+i+1) for i,a in enumerate(coeff))
    a = [1,F(-1,2)]
    cube = [1,F(-3,2),F(3,4),F(-1,8)]
    tension = [F(1,3),0,F(-1,2),F(1,6)]
    def form(i,j):
        k = i*(i-1)*j*(j-1)*moment(cube,i+j-4)
        g = i*j*moment(tension,i+j-2)
        mass = moment(a,i+j)
        return k+121*(g-9*mass)
    matrix = [[form(i,j) for i in range(2,16)] for j in range(2,16)]
    signs = ''.join('+' if p>0 else '-' for p in pivots(matrix))
    assert signs.count('-') == 2
    print('engineering: old parameters only, nonzero exact pivots at s=11', signs)


if __name__ == '__main__':
    baseline_physics()
    baseline_math()
    baseline_engineering()
