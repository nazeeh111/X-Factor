"""Check necessary conditions for the four-path case. Run with python3 check.py."""
from collections import Counter, defaultdict
from itertools import combinations_with_replacement, permutations, product
from time import process_time

start = process_time()
if not __debug__:
    raise RuntimeError("Run without -O")

# Overapproximate G by identifying the two A_i vertices, the two B_i vertices
# and all C vertices in their respective classes. Repetitions are allowed.
def graph(arrows):
    g = defaultdict(set)
    def edge(u, v):
        g[u].add(v)
        g[v].add(u)
    edge("C", "C")
    for i in "1234":
        for u, v in [("x", "a"+i), ("a"+i, "b"+i), ("b"+i, "y"),
                     ("a"+i, "A"+i), ("b"+i, "B"+i), ("A"+i, "C"), ("B"+i, "C")]:
            edge(u, v)
        for j in "1234":
            if arrows and i != j:
                edge("A"+i, "B"+j)
    return g

def walks(g, source, target):
    paths = [(source,)]
    for _ in range(3):
        paths = [p+(v,) for p in paths for v in g[p[-1]]]
        for p in paths:
            if p[-1] == target:
                yield p[1:-1]

full, empty = graph(True), graph(False)
for i, j in permutations("1234", 2):
    assert set(walks(empty, "A"+i, "A"+j)) == {("C",), ("C","C")}
    assert set(walks(full, "A"+i, "b"+j)) == {("B"+j,), ("C","B"+j)}
for i in "1234":
    for a, A, B in [("a","A","B"), ("b","B","A")]:
        paths = {p for p in walks(full, "C", a+i) if not p or p[0] not in ("A"+i, "B"+i)}
        assert paths == {("C", A+i)} | {(B+j, A+i) for j in "1234" if i != j}

# Subsets of colors use four-bit masks. Each label is an ordered pair (S,T).
labels = [(s,t) for s,t in product(range(1,16), repeat=2) if not s&t]
ordinary, ends, isolates = ([x for x in labels if (x[0]|x[1]).bit_count()==n]
                            for n in (2,3,4))
assert (len(ordinary), len(ends), len(isolates)) == (12,24,14)

def adjacent(u,v):
    return not ((u[0]&v[0]) or (u[1]&v[1]))

def check(arrows):
    def covered(x, a=(0,0), b=(0,0)):
        s,t = x
        reach_a, reach_b = s|t|a[0]|b[0], s|t|a[1]|b[1]
        for i,j in arrows:
            if t&j: reach_a |= i
            if s&i: reach_b |= j
        return reach_a == reach_b == 15

    # Test the repaired shared-color implication separately. No later search
    # filters by it. An outside neighbor can be an end and supply two colors.
    options = ordinary + (ends if len(arrows)<2 else [])
    active = {i for i,j in arrows} & {j for i,j in arrows}
    def extendible(u,v):
        return any(adjacent(u,w) and covered(u,v,w) and (w in ordinary or covered(w,u))
                   for w in options)
    for u,v in product(ordinary, repeat=2):
        if adjacent(u,v) and extendible(u,v) and extendible(v,u):
            assert set(u) & set(v) <= active

    # Grow nontrivial paths, retaining both last labels, including adjacent ends.
    states = {(u,v) for u in ends for v in ordinary+ends if adjacent(u,v) and covered(u,v)}
    if not arrows:
        assert not states
        # Two isolates, 20 ordinary cycle edges, four A-incidences on isolates.
        sizes = [x[0].bit_count() for x in isolates]
        capacity = max(20+(s*(s-1)+t*(t-1))//2 for s,t in product(sizes,repeat=2) if s+t==4)
        assert capacity == 23 < 24
        return "A-pair capacity 23"
    if len(arrows)==1:
        sizes = {1}  # single isolate
        for n in range(2,23):
            if any(v in ends and covered(v,u) for u,v in states):
                sizes.add(n)
            states = {(v,w) for u,v in states if v in ordinary for w in ordinary+ends
                      if adjacent(v,w) and covered(v,u,w)}
        assert sizes == {1} | {n for n in range(2,23) if n%4 in (0,3)}

    # Closed walks in the directed graph of consecutive ordinary labels.
    # Track parity of visits to either orientation of the first arrow's color pair.
    marked = {arrows[0], arrows[0][::-1]}
    follow = {(u,v): [(v,w) for w in ordinary if adjacent(v,w) and covered(v,u,w)]
              for u,v in product(ordinary, repeat=2) if adjacent(u,v)}
    states = {(k,k,0) for k in follow}
    cycles = set()
    for n in range(1,23):
        states = {(first,h,parity^(k[0] in marked))
                  for first,k,parity in states for h in follow[k]}
        if n>=6:
            cycles.update((n,p) for first,k,p in states if first==k)
    assert cycles  # equivalent tests must allow some local cycles
    totals = {(0,0)}
    for n in range(1,23):
        for length,p in cycles:
            for q in (0,1):
                if (n-length,q) in totals:
                    totals.add((n,p^q))
    if len(arrows)==1:
        assert all(22-n not in sizes for n,p in totals)
        return "incompatible path and cycle sizes"
    # A_i to b_j coverage gives 2 - multiplicity(i,j) copies of label (i,j).
    required = 4 - sum(a in marked for a in arrows)
    assert (22,required%2) not in totals
    return "wrong parity" if any(n==22 for n,p in totals) else "wrong cycle sizes"

for e in range(3):
    result = Counter(check(a) for a in combinations_with_replacement(ordinary,e))
    print(f"{e} arrows, {result.total()} multisets, {dict(result)}")
    assert result.total() == (1,12,78)[e]
print(f"All checks passed in {process_time()-start:.3f} CPU seconds")
