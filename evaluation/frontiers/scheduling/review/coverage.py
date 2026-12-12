"""Independently count support masks. Use only on roots certified by bounds.cpp."""
from collections import Counter
from pathlib import Path
import sys

M=15
U=1<<M
LEVELS=(0,-1,1,2,3)
BIT=[1<<i for i in range(M)]

def require(ok, message):
    if not ok: raise ValueError(message)

def exclusions(keys):
    # Transform the indicator of each *exact* set of restricted rows into
    # the number of refuted selections it contains, by subset summation.
    # A fixed row satisfies the special tie restriction, which in turn
    # satisfies span <=1. Span <=k implies span <=k+1.
    inherited=[0]*U
    tables={}
    for width in reversed(LEVELS):
        direct=[0]*U
        for w,mask in keys:
            if w==width: direct[mask]=1
        for bit in BIT:
            for m in range(U):
                if m&bit: direct[m]+=direct[m^bit]
        inherited=[a+b for a,b in zip(inherited,direct)]
        tables[width]=inherited
    return tables

def compatible_minimum(tables):
    # The tightest sum of the four nested cardinality bounds alone may not
    # be realizable by compatible masks. Minimize over inclusion chains to
    # check this stronger consequence of the set information, with the tie
    # layer inserted at cost zero. A surviving chain is only a logical
    # possibility at the mask level. It need not define a feasible schedule.
    impossible=10000
    cost=[0]*U
    for w in LEVELS:
        for bit in BIT:
            for m in range(U):
                if m&bit: cost[m]=min(cost[m],cost[m^bit])
        for m in range(U):
            if tables[w][m]:
                cost[m]=impossible
            elif w!=-1: cost[m]+=M-m.bit_count()
    return min(cost)

def coverage(path):
    rows=Path(path).read_text().splitlines()
    keys=[tuple(map(int,r.split()[:2])) for r in rows]
    require(len(set(keys))==len(rows) and all(w in LEVELS and 0<m<U for w,m in keys),
            "malformed mask set")
    tables=exclusions(keys)
    for w,need in zip(LEVELS,[13,12,8,3,1]):
        hits=tables[w]
        nonhits=Counter(M-k.bit_count() for k,v in enumerate(hits) if not v)
        boundary=[v for k,v in enumerate(hits) if M-k.bit_count()==need-1]
        print("Restriction",w,"roots",sum(q==w for q,_ in keys),
              "boundary",len(boundary),"minimum covering roots",min(boundary),
              "unexcluded by violations",sorted(nonhits.items()),flush=True)
        require(min(boundary)>0 and min(nonhits)>=need,"coverage failure")
    print("Least nested inversion sum consistent with all root masks",
          compatible_minimum(tables),flush=True)
    weak=[k for k in keys if k!=(0,(1<<5)|(1<<12)|(1<<13))]
    missing=exclusions(weak)[0]
    gaps=[[i for i in range(M) if k&BIT[i]]
          for k,x in enumerate(missing) if k.bit_count()==3 and not x]
    print("Missing triples after deleting the example root",gaps,flush=True)
    require([5,12,13] in gaps,"coverage control failed")

if __name__=="__main__": coverage(sys.argv[1])
