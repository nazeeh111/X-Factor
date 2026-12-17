from pathlib import Path
P=list(map(int,Path('support/engelsma.txt').read_text().split()))
primes=[p for p in range(2,344) if all(p%d for d in range(2,p))]
assert sorted(set(P))==P and len(P)==343 and P[0]==0 and P[-1]==2340
def missing(V,p):return sorted(set(range(p))-{a%p for a in V})
def check(V):
    assert all(missing(V,p) for p in primes if p<=len(V))
check(P)
rows=[list(map(int,s.split())) for s in Path('support/optimal342.txt').read_text().splitlines()]
assert len(set(map(tuple,rows)))==len(rows)==16
for row in rows:
    check(row)
    assert sorted(set(row))==row and len(row)==342 and row[0]==0 and row[-1]==2328
    for d in [2334,2336,2338]:
        for V in [row+[d],row+[2328-d]]:
            assert any(not missing(V,p) for p in primes)
            if d==2334: assert not missing(V,5)
print(len(P),P[0],P[-1],len(rows),'rows checked, primes through',primes[-1])
for p in primes[:32]:
    counts=[sum(x%p==r for x in P) for r in range(p)]
    print(p,missing(P,p),sorted(counts)[:10],max(counts))
