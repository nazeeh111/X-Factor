"""Independent audit of endpoint and missing-residue prefilters."""
from pathlib import Path
from collections import Counter
import sys

B = int(sys.argv[1])
primes = [q for q in range(3,344) if all(q%d for d in range(2,q))]
P = [int(v)//2 for v in Path("support/engelsma.txt").read_text().split()]
R = set(P)
assert len(R)==343
# Compute cost on record indices that can still be retained.
def choices(p,keep,banned,budget):
    count=Counter(x%p for x in keep)
    blocked={x%p for x in banned}
    return [r for r in range(p) if r not in blocked and count[r]<=budget]

def conduct(l,a,b,r):
    must=(l,a,b,r)
    # These checks are only accelerators. Every admissible set passes.
    if any(len({x%p for x in must})==p for p in [3]): return
    available={l,r}|set(range(a,b+1))
    keep=available & R
    budget=B-len(R-keep)
    if budget<0:return
    for p in primes:
        f=choices(p,keep,must,budget)
        if not f:return
        if len(f)==1:
            available={x for x in available if x%p!=f[0]}
    if len(available)<343:return
    keep=R&available
    budget=B-len(R-keep)
    if budget<0 or any(not choices(p,keep,must,budget) for p in primes):return
    return len(available),budget

roots=0
observed=[]
for d in [1167,1168,1169]:
    for l in range(-d,P[-1]+1):
        # The interval must overlap P in at least 343-B terms.
        if sum(l<=x<=l+d for x in P)<343-B:continue
        for i in range(1,d-1164):
            for j in range(1,d-1164):
                args=(l,l+i,l+d-j,l+d)
                out=conduct(*args)
                if out:
                    roots+=1
                    observed.append(list(args+out))
                    print(*args,*out)
print("total",roots)
if len(sys.argv)>2:
    table=[list(map(int,r.split())) for r in Path(sys.argv[2]).read_text().splitlines() if r.strip()]
    assert all(len(t)==7 and t[-1]>0 for t in table)
    assert observed==[t[:6] for t in table]
    print("tabulated calls",sum(t[6] for t in table))
    for d in [1167,1168,1169]:
        print("diameter",2*d,"tabulated calls",sum(t[6] for t in table if t[3]-t[0]==d))
