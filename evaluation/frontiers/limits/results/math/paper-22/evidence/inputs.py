"""Direct check of the published sets. No claim of optimality from these tests."""
def primes(k):
    return [p for p in range(2,k+1) if all(p%i for i in range(2,p))]

def covers(T):
    return [p for p in primes(len(T)) if len({x%p for x in T})==p]

def check(T,n,h):
    assert T==sorted(set(T)) and len(T)==n and (T[0],T[-1])==(0,h)
    assert not covers(T)

P=list(map(int,open('support/engelsma.txt').read().split()))
check(P,343,2340)
print('verified P:',len(P),'elements, diameter',P[-1],'primes',len(primes(343)))
opt=[list(map(int,l.split())) for l in open('support/optimal342.txt') if l.strip()]
assert len(opt)==len({tuple(R) for R in opt})==16
for R in opt:
    check(R,342,2328)
    assert [2328-x for x in reversed(R)] in opt
    for h in (2334,2336,2338):
        for y in (h,2328-h):
            bad=covers(R+[y])
            assert bad
            if h==2334:assert 5 in bad
print('verified 16 rows, reflection closure and failed extensions on both ends at each of the three diameters')
