"""Check each submitted-screen orbit and recompute every retained width.

This script is independent of both C++ implementations. It rechecks exported
masks and diagnostic counts. The proof of completeness belongs to the searches.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import re

base = Path(__file__).resolve().parent
transcript = (base/"reference.log").read_text()
expected = {}
for dim, size, total in re.findall(r"Q([67]) +v=(\d+).*?orbits=(\d+)", transcript):
    if int(size) != 57:
        expected[int(dim),int(size)] = int(total)
widths = {int(s):int(w) for s,w in re.findall(r"Q8 +vA=(\d+) +widths=(\d+)",transcript)}
if len(expected)!=11 or len(widths)!=7:
    raise ValueError("incomplete reference transcript")
sets = set()
seen, tested = Counter(), Counter()
best6 = Counter()
groups = [g for k in range(2,8) for g in combinations(range(7),k)]
for line in (base/"orbits.txt").read_text().splitlines():
    n,a,hi,lo = map(int,line.split())
    if (n,a) not in expected or not 0<=hi<2**64 or not 0<=lo<2**64:
        raise ValueError(line)
    s = (hi << 64) + lo
    if s in sets or s.bit_count()!=a or s.bit_length()>2**n:
        raise ValueError(line)
    sets.add(s)
    seen[n,a]+=1
    graph = {x:set() for x in range(2**n) if s>>x & 1}
    freq=[0]*n
    ones=[0]*n
    for x in graph:
        for d in range(n):
            if (x>>d)&1:
                ones[d]+=1
                y=x^(1<<d)
                if y in graph:
                    freq[d]+=1
                    graph[x].add(y)
                    graph[y].add(x)
    if any(len(k)>2 for k in graph.values()):
        raise ValueError("degree")
    order=[(abs(a-2*b),f) for b,f in zip(ones,freq)]
    if sorted(order)!=order:
        raise ValueError("axis order")
    iso=sum(not k for k in graph.values())
    unseen=set(graph)
    components=0
    while unseen:
        components+=1
        queue=[unseen.pop()]
        for x in queue:
            for y in graph[x]&unseen:
                queue.append(y)
                unseen.remove(y)
    e=sum(freq)
    if e!=a-components:
        raise ValueError("cycle")
    if n==6:
        best6[a]=max(best6[a],e)
        continue
    if e>48:
        raise ValueError("dense Q7 exception")
    d=64-a
    # Every direction subset is tested, including nonsorted ones.
    cap=15
    for g in groups:
        r=len(g)
        m=sum(freq[i] for i in g)
        cap=min(cap,(2*m+r*d)//(r-1))
        if r in (3,4):
            cap=min(cap,(3*m+2*d)//(r-1))
    live=[]
    for t in range(cap+1):
        f=48 if d>=6 else max(48,min(55,56-(t+1)//2))
        if 7*t<=e+f and e+f+t>=102:
            live.append(t)
    if not live:
        raise ValueError("unexpected empty width set")
    tested[a]+=sum(t+2>=iso for t in live)
if dict(seen)!=expected or dict(tested)!=widths:
    raise ValueError((seen,expected,tested,widths))
if best6!={v:24 for v in range(29,33)}:
    raise ValueError(best6)
print("Exact orbit counts",sorted(seen.items()))
print("Exact widths",sorted(tested.items()))
print(len(sets),"exported masks valid,",sum(tested.values()),"class-width pairs")
