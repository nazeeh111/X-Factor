"""Cross-check the two endpoint root counts without incremental updates."""
Q = sorted(int(x)//2 for x in open("support/engelsma.txt").read().split())
primes = [n for n in range(2,344) if all(n%d for d in range(2,n))]

# Independent count of endpoint cases. Work with explicit sets and permit
# any omitted class that alone respects the required entries and loss bound.
from itertools import product

rows = {}
for p in primes[1:]:
    part = [set() for _ in range(p)]
    for x in Q:
        part[x % p].add(x)
    if part.count(set()) == 1:
        rows[p] = part

def roots(b):
    forced = {p:part.index(set()) for p,part in rows.items()
              if all(len(row) > b for row in part if row)}

    def allowed(x):
        return all(x%p != r for p,r in forced.items())

    cases = 0
    feasible = []
    for s in range(Q[342-b]-1169, Q[b]+1):
        if not allowed(s):
            continue
        for t in range(s+1167, s+1170):
            if not allowed(t):
                continue
            for u,v in product(range(s+1,t-1164), range(s+1165,t)):
                if not (allowed(u) and allowed(v)):
                    continue
                cases += 1
                must = {s,u,v,t}
                lost = {x for x in Q if x not in must and not u<x<v}
                if len(lost) > b:
                    continue
                possible = True
                for p,part in rows.items():
                    banned = {x%p for x in must}
                    if not any(len(row | lost) <= b
                               for r,row in enumerate(part) if r not in banned):
                        possible = False
                        break
                if possible:
                    feasible.append((s,u,v,t))
    print("endpoint budget",b,"range",Q[342-b]-1169,Q[b],
          "fixed",sorted(forced),"cases",cases,"roots",len(feasible))
    print(feasible)
    return cases, len(feasible)

roots(22)
roots(24)
