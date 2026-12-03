"""Independent reviewer calculations; does not import or execute submissions."""
from itertools import combinations
from fractions import Fraction as F
from collections import defaultdict
import json

cycle=[(i,(i+1)%6) for i in range(6)]
chords=[(0,2,2),(1,3,5),(2,4,2),(3,5,5),(0,4,4),(1,5,4),(0,3,1),(1,4,1),(2,5,1)]

def full_rank(edges):
    adjacency=[[] for _ in range(6)]
    for u,v in edges:
        adjacency[u].append(v); adjacency[v].append(u)
    colors={}
    for root in range(6):
        if root in colors: continue
        colors[root]=0; queue=[root]; odd=False
        for u in queue:
            for v in adjacency[u]:
                if v not in colors:
                    colors[v]=1-colors[u]; queue.append(v)
                elif colors[v]==colors[u]: odd=True
        if not odd: return False
    return True

good=[]
for mask in range(512):
    selected=[c for i,c in enumerate(chords) if mask & (1<<i)]
    edges=cycle+[(u,v) for u,v,c in selected]
    valid=True
    for deletion_size in range(3):
        for removed in combinations(range(len(edges)),deletion_size):
            if not full_rank([e for i,e in enumerate(edges) if i not in removed]):
                valid=False; break
        if not valid: break
    if valid: good.append((sum(c for u,v,c in selected),[f'{u}{v}' for u,v,c in selected]))
minimum=min(c for c,_ in good)

# Slot-by-slot state transition, including remaining compulsory processing.
jobs=[(2,2,5,6),(1,2,8,7),(3,2,8,9),(1,1,6,13),(2,4,7,13),(1,4,7,3)]
harvests=[(2,2,0,0,2,3,3,3),(2,2,0,3,3,2,1,1)]
def enumerate_paths(h):
    terminal={}
    def advance(slot,battery,used,active,left,path,reward):
        if slot==9:
            assert left==0
            terminal[path]=reward
            return
        balance=min(5,battery+h[slot-1])
        if left:
            options=[active]
        else:
            options=[-1]+[j for j,(duration,energy,deadline,value) in enumerate(jobs)
                          if not (used>>j)&1 and slot+duration-1<=deadline]
        for j in options:
            if j<0:
                advance(slot+1,balance,used,-1,0,path+'.',reward)
                continue
            duration,energy,deadline,value=jobs[j]
            if balance<energy: continue
            remaining=(left if left else duration)-1
            finished_reward=value if remaining==0 else 0
            advance(slot+1,balance-energy,used|(1<<j),j,remaining,path+chr(65+j),reward+finished_reward)
    advance(1,5,0,-1,0,'',0)
    return terminal
paths=[enumerate_paths(h) for h in harvests]
for scenario,path,reward in [(0,'AADB.EE.',39),(1,'AADEEB..',39),
                             (0,'DB.AACCC',35),(1,'DB.AACCC',35),
                             (0,'CCCD.EEB',42),(1,'B.EEDCCC',42)]:
    assert paths[scenario][path]==reward
prefixes=[]
for entries in paths:
    best=defaultdict(lambda:-1)
    for path,reward in entries.items(): best[path[:3]]=max(best[path[:3]],reward)
    prefixes.append(best)
common=set(prefixes[0])&set(prefixes[1])
adaptive=max(min(p[prefix] for p in prefixes) for prefix in common)
fixed=max(paths[0][path] for path in paths[0].keys()&paths[1].keys())

# Exact finite-data recurrence and family constants, using units L=ln(2).
m=[F(1),F(7,20),F(11,80),F(19,320),F(7,256)]
assert all(m[n+2]==F(3,4)*m[n+1]-F(1,8)*m[n] for n in range(3))
assert m[0]*m[2]-m[1]**2==F(3,200)
a,d,p=F(8,5),F(7,5),F(6,25)
k=F(1,2); C=k*k/p
assert (C,a-k,d*C-k)==(F(25,24),F(11,10),F(23,24))
assert p/(4*k)==F(3,25)
result={'Q1':{'qualifying':len(good),'minimum':minimum,'minimizers':[s for c,s in good if c==minimum]},
        'Q2':{'moment_determinant':str(m[0]*m[2]-m[1]**2),'k_over_L_range':[str(p/d),str(a)],'recovered_C':str(C)},
        'Q3':{'feasible_counts':[len(x) for x in paths],'common_schedules':len(paths[0].keys()&paths[1].keys()),'common_prefixes':len(common),'adaptive':adaptive,'fixed':fixed,'informed':[max(x.values()) for x in paths]}}
print(json.dumps(result,indent=2))
