"""Exact solve by matching half-population energy and moment contributions."""
from collections import defaultdict
from pathlib import Path
import json
import sys

def compositions(n, k):
    if k == 1:
        yield (n,)
    else:
        for i in range(n+1):
            for rest in compositions(n-i,k-1):
                yield (i,)+rest

def moments(e,h):
    return sum(i*j for i,j in zip(e,h)),sum(i*i*j for i,j in zip(e,h))

def solve(d):
    e=d['levels']
    low=defaultdict(list)
    for h in compositions(d['count_low'],5):
        low[moments(e[:5],h)].append(h)
    n=d['count_total']-d['count_low']
    rows=[[] for _ in range(n+1)]
    for h in compositions(n,5):
        m,s=moments(e[5:],h)
        for q in range(d['moment2_range'][0],d['moment2_range'][1]+1):
            for g in low.get((d['moment1']-m,q-s),[]):
                rows[h[-1]].append(g+h)
    allh=[h for row in rows for h in row]
    def v(h):return sum(h[k]*w for k,w in enumerate(d['response']))
    def summary(row):return dict(count=len(row),lo=min(map(v,row),default=None),hi=max(map(v,row),default=None))
    return dict(**summary(allh),argmin=min(allh,key=v),argmax=max(allh,key=v),slices={str(k):summary(row) for k,row in enumerate(rows)})

if __name__=='__main__':
    print(json.dumps(solve(json.loads(Path(sys.argv[1]).read_text())),indent=2))
