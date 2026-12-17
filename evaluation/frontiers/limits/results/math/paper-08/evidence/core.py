from check import P, rows, primes
from collections import Counter
# C = T interior at d=2334, translated to [0,2328].
# The outer points of T in these coordinates are -2 and 2332.
corners=(-2,0,2328,2332)
bounds=[]
for A in rows:
    best=(0,0)
    for p in primes:
        counts=Counter(x%p for x in A)
        m={x%p for x in corners}
        if len(m)==p:raise ValueError
        best=max(best,(min(counts[r] for r in range(p) if r not in m),p))
    bounds.append(best)
print("Minimum necessary deletions from rows in file order, with witnessing prime:",bounds)
print("Universal lower bound on row deletions",min(z[0] for z in bounds))
assert min(z[0] for z in bounds)>=50

def cheapest_union(A, targets):
    # An omitted class for each p cannot contain any corner.
    # On A we therefore lose at least the size of the union of the chosen classes.
    choices=[]
    for p in targets:
        forbidden={x%p for x in corners}
        choices.append([{x for x in A if x%p==r} for r in range(p) if r not in forbidden])
    from itertools import product
    return min(len(set().union(*combo)) for combo in product(*choices))

def simple(A):
    p=3 if any(x%3==2 for x in A) else 7
    return cheapest_union(A,[p])
assert min(map(simple,rows))>=50
for targets in [[3,7],[3,7,23]]:
    losses=[cheapest_union(A,targets) for A in rows]
    print("Primes",targets,"minimum losses by row",losses,"overall",min(losses))
