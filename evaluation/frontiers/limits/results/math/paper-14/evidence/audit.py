"""Audit supplied records and compute the rigid initial sieve from scratch."""
from pathlib import Path

def read(source):
    return [tuple(map(int, line.split())) for line in Path(source).read_text().splitlines() if line.strip()]

primes = [n for n in range(2,344) if all(n % d for d in range(2,n))]

def full(A):
    return [p for p in primes if len(set(x % p for x in A)) == p]

def audit(A, k, width):
    assert len(set(A)) == len(A) == k
    assert min(A) == 0 and max(A) == width
    assert not full(A)

P, = read("support/engelsma.txt")
audit(P,343,2340)
assert all(x % 2 == 0 for x in P)
print("343 record verified with", len(primes), "primes")
E = read("support/optimal342.txt")
assert len(set(tuple(sorted(A)) for A in E)) == len(E) == 16
for A in E:
    audit(A,342,2328)
for w in [2334,2336,2338]:
    for x in [w,2328-w]:
        failures = [full(A+(x,)) for A in E]
        assert all(failures)
        if w == 2334:
            assert all(5 in F for F in failures)
        print("excluded extensions", x, "rows",len(failures))
Q = sorted(x//2 for x in P)
for b in [13,15,17,18]:
    fixed = []
    for p in primes[1:]:
        classes = [sum(x%p==r for x in Q) for r in range(p)]
        if classes.count(0)==1 and min(c for c in classes if c)>b:
            fixed.append((p,classes.index(0)))
    left,right = Q[-1-b]-1169,Q[b]
    allowed = lambda x: all(x%p!=r for p,r in fixed)
    starts = [x for x in range(left,right+1) if allowed(x)]
    print("budget",b,"forced",fixed,"range",left,right,"starts",len(starts))
    print(starts)
    print("initial candidates", [sum(allowed(y) for y in range(x,x+1170)) for x in starts])
assert list(P) == sorted(P)
for p in primes:
    if 2 < p <= 53:
        assert all((1328-x)%p != 0 for x in Q)
print("verified common omission 1328 in divided coordinates for odd primes through 53")
