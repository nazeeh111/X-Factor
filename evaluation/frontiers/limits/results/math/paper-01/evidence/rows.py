"""Check the shared overlap of the published optimal rows with the record."""
P = set(map(int, open('support/engelsma.txt').read().split()))
rows = [set(map(int, s.split())) for s in open('support/optimal342.txt')]
assert len(P) == 343 and len(rows) == 16 and all(len(R)==342 for R in rows)
family = []
for i,R in enumerate(rows,1):
    A = {2+x for x in R}
    B = {2330-x for x in R}
    aligned = max((A,B),key=lambda Q: len(Q & P))
    assert len(aligned & P) == 330 and len(aligned - P) == 12
    family.append(aligned)
    print(i, '2+x' if A==aligned else '2330-x', len(aligned & P))
print('union', len(set.union(P,*family)), 'common', len(set.intersection(P,*family)))
sieve = [p for p in range(2,54) if all(p % j for j in range(2,p))]
extra = set(range(-14,2353)) - P
for p in sieve:
    occupied = {x % p for x in P}
    assert len(occupied) == p-1
    extra = {x for x in extra if x % p in occupied}
assert sorted(extra) == [12,228,254,422,432,468,630,704,872,1142,1164,1310,1370,
                         1392,1428,1680,1748,1994,2168,2324,2342]
print('remaining outside record after p=53', len(extra))
qualifying = [p for p in range(7,140) if all(p%d for d in range(2,p)) and
              len({x%p for x in P}) == p-1]
occupied = {p:{x%p for x in P} for p in qualifying}
positions = set()
for a in range(-14,15,2):
    for d in (2334,2336,2338):
        for L in range(2,d-2328,2):
            for R in range(2,d-2328,2):
                G = [a,a+L,a+d-R,a+d]
                if any(x % p == 1 for x in G for p in (3,5)):
                    continue
                changes = [p for p in qualifying if any(x%p not in occupied[p] for x in G)]
                assert len(changes)>=2 or changes == [59]
                positions.add((d,a))
                print(d,a,L,R,changes)
assert positions == {(2334,a) for a in (-12,-10,0,8)} | {(2336,a) for a in (-12,-6,12)} | {(2338,a) for a in (-10,2,14)}
