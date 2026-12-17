"""Optional regression tests of the reflection argument on genuine semigroups."""
from collections import defaultdict
from small import literal, LIMIT


def test(m, a, b, c, answer):
    # The expected counts come from ordinary addition and sums of positives.
    L, D, E = answer
    d, q = a-m, (c+m-1)//m
    rho = q*m-c
    reps = {}
    for j in range((c+m-1)//b + 1):
        for i in range((c+m-1-j*b)//a + 1):
            w = i*a+j*b
            if w % m not in reps or (w, j, i) < reps[w % m]:
                reps[w % m] = (w, j, i)
    F = {(i, j) for w, j, i in reps.values()}
    assert len(F) == D
    R, C, t, r = {}, {}, {}, {}
    for i, j in F:
        assert (i == 0 or (i-1,j) in F) and (j == 0 or (i,j-1) in F)
        R[j] = max(R.get(j,0), i)
        C[i] = max(C.get(i,0), j)
        w = i*a+j*b
        t[i,j] = (c-w+m-1)//m
        r[i,j] = (w+rho) % m
    assert sum(t.values()) == L
    P = {j: (end+1)*t[end,j] +
         sum(i*d % m > r[end,j] for i in range(end+1)) for j,end in R.items()}
    H = sum(x < rho for x in r.values())
    W = {}
    bad = {}
    for i,j in F:
        k = C[i]
        l = k-j
        Q = t[i,l]-j*b//m
        Z = int((i*d % m)+(j*b % m) >= m)
        assert Q >= t[i,k] >= 0
        W[i,j] = Q-Z
        if Q < Z:
            assert r[i,l] < m-j*b%m <= i*d%m
            assert (j,l) not in bad
            bad[j,l] = i
    assert rho >= H and E == rho-H+sum(P.values())+sum(W.values())
    assert len({j for j,l in bad}) < d
    assert len({l for j,l in bad}) <= d
    if d<=6 and m>q*d and b-a>=24:
        # Simulate the payments in the proof.
        groups = defaultdict(list)
        claimed = set()
        for (j,l), i in bad.items():
            delta = m-r[0,l]
            K = (delta+d-1)//d
            z = (i*a+j*b) % m
            assert P[l]>=K and 0<z<delta and z%d
            if K<=4:
                assert C[i-1]==C[i] and t[i-1,C[i]] >= 1
                if z<d:
                    assert (i-1,j) not in claimed and W[i-1,j]>=1
                    claimed.add((i-1,j))
                    continue
            groups[l].append(i)
        debt = 0
        spare = set()
        for l, cols in groups.items():
            K = (m-r[0,l]+d-1)//d
            if len(cols)>K:
                debt += len(cols)-K
                spare.update((i-1,0) for i in cols)
        assert len(spare)>=debt and not (claimed & spare)
        assert all(W[cell] >= 1 for cell in spare)
    return rho-H, sum(P.values()), sum(max(0,w) for w in W.values()), len(bad)


def run():
    count = negcells = 0
    for d in range(1,7):
        for m in range(2,LIMIT):
            a=m+d
            for b in range(a+1,LIMIT):
                for c,answer in enumerate(literal(m,a,b,LIMIT), b+1):
                    if answer is not None:
                        negcells += test(m,a,b,c,answer)[3]
                        count += 1
    print('through', LIMIT, 'admissible', count, 'bad cells', negcells)
    print('m a b c L D E rho-H sumP positiveColumnTerms badCells')
    for case in [(7,11,12,18), (19,26,27,90), (100,101,218,500), (102,108,222,509),
                 (60,66,104,246), (60,66,110,252), (241,247,495,9411)]:
        m,a,b,c = case
        answer = list(literal(m,a,b,c))[-1]
        assert answer is not None
        print(*case, *answer, *test(*case,answer))


if __name__ == '__main__':
    run()
