from pathlib import Path
from collections import Counter

primes = [n for n in range(2, 344) if all(n % i for i in range(2,n))]
P = tuple(map(int,Path("support/engelsma.txt").read_text().split()))
rows = [tuple(map(int,r.split())) for r in Path("support/optimal342.txt").read_text().splitlines() if r.strip()]

def violations(A):
    return [p for p in primes if p <= len(A) and len(set(x%p for x in A)) == p]

def check(A,n,d):
    assert len(A)==n and tuple(sorted(set(A)))==A
    assert A[0]==0 and A[-1]==d and not violations(A)

if __name__=="__main__":
    check(P,343,2340)
    print("record",len(P),P[0],P[-1],len(primes),"primes checked")
    assert len(rows)==len(set(rows))==16
    for A in rows:
        check(A,342,2328)
    for d in [2330,2332,2334,2336,2338]:
        blockers = [violations(A+(d,)) for A in rows]
        assert all(blockers)
        assert all(violations((2328-d,)+A) for A in rows)
        print(d,Counter(p for b in blockers for p in b))
