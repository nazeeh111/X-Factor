"""Check the small normalization choices without using the C++ generators."""
from itertools import combinations, permutations, product
from math import comb

if not __debug__:
    raise RuntimeError('Run without -O')

labels = tuple(permutations(range(3)))
keep0 = tuple(p for p in labels if p[0] == 0)
avoid0 = tuple(p for p in labels if p[0] != 0)

def move(p, row, col):
    transformed = [None] * 3
    for a, b in enumerate(p):
        transformed[row[a]] = col[b]
    return tuple(transformed)

def transfer(p, target):
    # The new index of p[a] is target[a].
    return tuple(target[p.index(b)] for b in range(3))

def five():
    slots = list(product(range(3), repeat=2))
    reps = {(0, 1), (0, 3), (0, 4)}
    seen = set()
    for pair in combinations(slots, 2):
        images = {tuple(sorted(3*internal[i]+column[j] for i,j in pair))
                  for internal, column in product(labels, repeat=2)}
        assert len(images & reps) == 1
        seen |= images & reps
    assert seen == reps
    print("five", comb(9,2), "mark pairs", len(seen), "types")

def isolate():
    seen = set()
    n = 0
    # Each free interior block is permuted bijectively by the relabeling.
    # They need no enumeration except the restriction on block (1,1).
    for p00,p11,p01,p10,p02,p20 in product(avoid0,avoid0,keep0,keep0,labels,labels):
        n += 1
        hits = []
        for r0,c0 in product(keep0,repeat=2):
            if move(p00,r0,c0) != (1,0,2):
                continue
            r1 = tuple(c0[p10[a]] for a in range(3))
            r2 = tuple(c0[p20[a]] for a in range(3))
            c1, c2 = transfer(p01,r0), transfer(p02,r0)
            assert r1[0] == c1[0] == 0
            for p,r,c in ((p10,r1,c0),(p20,r2,c0),(p01,r0,c1),(p02,r0,c2)):
                assert move(p,r,c) == (0,1,2)
            hits.append(move(p11,r1,c1))
        assert len(hits) == 1 and hits[0] in avoid0
        seen.add(hits[0])
    assert seen == set(avoid0)
    print("isolate", n, "boundary choices", len(seen), "remaining (1,1) choices")

def ends():
    central = frozenset(((0,0),(0,1),(1,0),(2,2)))
    absent = frozenset(((0,1),(0,2),(1,0),(2,0)))
    X,Y,Z = (3,6),(1,3),(0,3)
    reps = {(central,l,r) for l,r in ((X,X),(X,Y),(X,Z),(Y,Y),(Y,Z))}
    reps |= {(absent,l,r) for l,r in ((X,X),(X,Y),(Y,Y))}
    def choices(C):
        return [s for s in combinations(sorted(C | {3,6}),2) if s[0]//3 != s[1]//3]
    def map_two(S,p,g):
        return tuple(sorted(p[x] if x<3 else 3*g[x//3] for x in S))
    seen = set()
    n = 0
    for matrix in combinations(product(range(3),repeat=2),4):
        if any(tuple(side.count(i) for i in range(3)) != (2,1,1)
               for side in zip(*matrix)):
            continue
        for l,r in product(choices({a for a,b in matrix if b == 0}),
                           choices({b for a,b in matrix if a == 0})):
            if 0 in l and 0 in r:
                continue
            n += 1
            images = set()
            for a,b,g,h in product(keep0,repeat=4):
                M = frozenset((a[x],b[y]) for x,y in matrix)
                left,right = map_two(l,a,g),map_two(r,b,h)
                images.add((M,left,right))
                images.add((frozenset((y,x) for x,y in M),right,left))
            assert len(images & reps) == 1
            seen |= images & reps
    assert seen == reps and n == 109
    print("ends", n, "boundary choices", len(seen), "types")

if __name__ == "__main__":
    five()
    isolate()
    ends()
