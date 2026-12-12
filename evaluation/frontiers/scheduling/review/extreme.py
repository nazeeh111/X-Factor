"""Directly dispatch every distance-60 optimum of the Boolean conflict system.
The independent SAT recurrence maximizes weight and enumerates only maximizing
assignments. Its recurrence omits polynomial arithmetic entirely.
"""
from functools import cache
from pathlib import Path
import sys
from count import inputs,filter_rows,conflicts,direct,need,J,H

def maxima(formula,variables):
    size=len(variables)
    @cache
    def split(form):
        components=[]
        for u,v in form:
            z=u|v
            rest=[]
            for c in components:
                if z&c: z|=c
                else: rest.append(c)
            components=rest+[z]
        target=min(components,key=int.bit_count)
        z=min((u|v for u,v in form if (u|v)&target),key=int.bit_count)
        b=max((1<<i for i in range(size) if z&(1<<i)),
              key=lambda b:sum(bool((u|v)&b) for u,v in form))
        yes=tuple(sorted({(u&~b,v) for u,v in form if not v&b}))
        no=tuple(sorted({(u,v&~b) for u,v in form if not u&b}))
        return b,yes,no
    # Use exclusion-first optimization: minimize the number of false variables.
    # If a variable drops out it must be true in every minimum-omission solution.
    @cache
    def optimum(form):
        if optimum.cache_info().misses>12000: raise RuntimeError("optimization budget")
        if (0,0) in form: return size+1
        if not form: return 0
        b,yes,no=split(form)
        return min(optimum(yes),1+optimum(no))
    def collect(form,omitted):
        if not form:
            yield ((1<<size)-1)^omitted
            return
        b,yes,no=split(form)
        if optimum(no)+1==optimum(form): yield from collect(no,omitted|b)
        if optimum(yes)==optimum(form): yield from collect(yes,omitted)
    floor=optimum(formula)
    print("Minimum omitted",floor,"optimization subproblems",optimum.cache_info().misses,flush=True)
    need(floor==21,"wrong maximum")
    return collect(formula,0)

def replay(folder):
    jobs,p,t=inputs(Path(folder))
    lo,hi,possible=filter_rows(jobs,p,H,t)
    clauses,v=conflicts(jobs,p,lo,hi,possible)
    seen=set()
    changed=set()
    for x in maxima(clauses,v):
        need(len(seen)<20000 and x.bit_count()==60 and x not in seen,"bad model")
        seen.add(x)
        moves=[divmod(a,J) for i,a in enumerate(v) if (x>>i)&1]
        need(all((m,i+1) not in moves for m,i in moves),"overlap")
        changed.add(len({m for m,_ in moves}))
        need(direct(jobs,p,moves)==H,"extreme assignment failed to dispatch")
    print("Distinct maximum assignments dispatched",len(seen),"changed-row counts",sorted(changed))
    need(len(seen)==15360,"extreme cardinality")

if __name__=="__main__": replay(sys.argv[1])
