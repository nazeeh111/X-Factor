"""Supplementary exact-rational tests of the large-depth formulas.

These are arithmetic grids, not assumed to be semigroups. They stress floor
ties, the endpoints of the case splits and the complement identity. The proof
for arbitrary parameters is in the report.
"""
from fractions import Fraction as Q
from math import floor


def check(q, m, e, p):
    n, b, d = q + 1, m + e, 6
    assert m >= 4*n and e > d
    starts = [(p+b*j)//m for j in range(n) if p+b*j < n*m]
    r = Q(p, m)

    def F(x):
        return (n-x)*(q+2*r-3*x)/2

    B = sum((n-x)*(m*(q-3*x)+2*p) for x in starts)*Q(1, 2*m)
    costs = []
    for j, s in enumerate(starts):
        # First wrap in the untruncated row. No second wrap could
        # contribute a positive cost since m >= 4n.
        i = ((s+1)*m-p-j*b+d-1)//d
        if 3*(s+i) <= 2*q:
            costs.append(2*q-3*(s+i)+r)
    largest = sorted(costs, reverse=True)[:6]
    P = sum(largest)
    if e >= m:
        rhs = n*n*(Q(1, 4)-Q(5*m, 12*b))-4*n
        assert B-P >= rhs
        return

    w = Q(n*e, b)
    N = floor(w+r)
    u = w+r-N
    omitted = [((t*m-p)*b+p*e-1)//(m*e) for t in range(1, N+1)]
    assert sorted(starts+[x for x in omitted if x < n]) == list(range(n))
    assert B == r*n*(n+1)/2-sum(F(x) for x in omitted)
    if w >= 2:
        rhs = n*n*(Q(1, 4)-Q(1, 4)/w-Q(1, 8)/w**2-Q(5, 12)*w/n)-5*n
        assert B >= rhs
        if e >= 4*n:
            assert B-P >= rhs
        p2 = lambda x: x*x-x+Q(1, 6)
        p3 = lambda x: x*(x-1)*(x-Q(1, 2))
        one = Q(N*(N+1), 2)-N*r
        two = Q(N*(N+1)*(2*N+1), 6)-N*(N+1)*r+N*r*r
        direct = (N-4*one/w+3*two/w**2)/2
        assert direct == ((r-Q(1, 2))/2+(p2(u)+2*p2(r))/(2*w)
                          +(p3(r)-p3(u))/(2*w*w))
    elif (q-1)*b+p >= q*m:
        assert B >= 0
        if 20*m >= 13*n*n:
            F0 = B-r*sum(n-s for s in starts)
            assert F0+p >= sum(z-r for z in largest)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Enable Python assertions")
    count = 0
    for q in (199, 200, 201, 243, 307, 541, 1000):
        n = q+1
        for m in (4*n, n*n, n*n*11+1):
            for e in (m//n-1, m//n, m//n+1, 2*m//(n-2), 2*m//(n-2)+1, m//6,
                      m//5, 4*n-1, 4*n, m//2, m-1, m, m+1, 2*m-1, 2*m, m*(q-2)):
                if e <= 6:
                    continue
                for p in {0, 1, m-1, m//2, m//3, (-e)%m, (-q*e)%m, (13*e+17)%m}:
                    check(q, m, e, p)
                    count += 1
    print(count, "exact grid checks passed")
