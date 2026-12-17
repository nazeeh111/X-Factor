"""Independent R06 stress tests by bit rotations and reverse label setting."""
from grading_checks import *
from collections import defaultdict
import heapq
s='R06'
a=data[s]
d=json.loads(tasks.packet(s).split('\nData\n')[1].splitlines()[0])
n=d['n'];block=(1<<n)-1
cost=[r[0] for r in d['moves']]
start=sum(1<<(l*n+p) for l,ps in enumerate(d['prior']) for p in ps)
goal=sum(1<<(i*n) for i in range(4))
one=sum(1<<(i*n+p) for i in range(4) for p,x in enumerate(d['marks']) if x)
spot=sum(1<<(i*n+d['spot']) for i in range(2))
def branches(B,j):
    y=0
    for k in range(4):
        v=(B>>(k*n))&block
        r=d['moves'][j][k%2+1]%n
        y|=(((v<<r)|(v>>(n-r)))&block)<<(k*n)
    return tuple(x for x in [y&one,(y&~one)|((y&spot)<<(2*n))] if x)
def terminal(B):return B & ~goal==0
def distances(root):
    # Settle terminal labels and relax an action once all children are settled.
    reverse=defaultdict(list);pending={};graph={};heap=[];stack=[root]
    while stack:
        B=stack.pop()
        if B in graph:continue
        graph[B]=[]
        if terminal(B):
            heapq.heappush(heap,(0,B));continue
        for j,c in enumerate(cost):
            children=branches(B,j)
            graph[B].append(children)
            pending[B,j]=len(children)
            for C in children:
                reverse[C].append((B,j));stack.append(C)
    value={}
    while heap:
        v,B=heapq.heappop(heap)
        if B in value:continue
        value[B]=v
        for parent,j in reverse[B]:
            pending[parent,j]-=1
            if not pending[parent,j]:
                heapq.heappush(heap,(v+cost[j],parent))
    assert len(value)==len(graph)
    return graph,value
G,V=distances(start)
G0,V0=distances(start<<(2*n))
def forced(B,j):return cost[j]+max(V[C] for C in G[B][j])
assert V[start]==a['lower']==a['bill']
assert V0[start<<(2*n)]==a['original']
assert [forced(start,j) for j in range(len(cost))]==a['opening']
print('settled corrected/perfect',len(V),len(V0),'opening costs',a['opening'])
def replay(rows):
    # Expand every history separately. The same belief can be visited on unequal-cost histories.
    acts=dict(rows)
    if len(acts)!=len(rows) or any(not (0<=j<len(cost)) for j in acts.values()):return None
    stack=[(start,0)];seen=set();peak=0
    while stack:
        B,c=stack.pop()
        if c>22:return None
        if terminal(B):
            peak=max(peak,c);continue
        if B not in acts:return None
        seen.add(B)
        j=acts[B]
        stack.extend((C,c+cost[j]) for C in branches(B,j))
    return peak if seen==set(acts) else None
def make(overrides,reverse=False):
    acts={};stack=[start]
    while stack:
        B=stack.pop()
        if B in acts or terminal(B):continue
        options=[j for j in range(len(cost)) if forced(B,j)==V[B]]
        j=overrides.get(B,options[-1 if reverse else 0])
        acts[B]=j
        stack.extend(G[B][j])
    return [[B,j] for B,j in acts.items()]
def proof(lower,prefer):
    rows={};stack=[start]
    while stack:
        B=stack.pop()
        if B in rows:continue
        b=V[B]-1 if B!=start else lower-1
        assert b>=0
        rows[B]=b
        for j,c in enumerate(cost):
            if c<=b:
                possible=[C for C in G[B][j] if V[C]>b-c]
                C=prefer(possible,key=lambda X:(V[X],X))
                stack.append(C)
    rows=[[B,b] for B,b in rows.items()]
    assert len(rows)<=512
    return rows
def sound(rows,lower):
    if not 16<=lower<=V[start]:return False
    U=dict(rows)
    if len(U)!=len(rows) or U.get(start,-1)<lower-1:return False
    for B,b in rows:
        if not (0<B<1<<(4*n) and 0<=b<=100) or terminal(B):return False
        if B in V:assert V[B]>0
        for j,c in enumerate(cost):
            if c<=b and max(U.get(C,-1) for C in branches(B,j))<b-c:return False
    return True
def checkpolicy(rows):
    bill=replay(rows)
    claimed=bill if bill is not None else V[start]
    expected=72 if bill is None else 100 if bill==V[start] else 88
    points(s,{**a,'policy':rows,'bill':claimed},expected)
    return bill
def checkproof(rows,lower):
    valid=sound(rows,lower)
    pts=72 if not valid else 100 if lower==V[start] else 80
    points(s,{**a,'refute':rows,'lower':lower},pts)
    if valid:
        assert all(b<V[B] for B,b in rows if B in V)
    return valid
assert replay(a['policy'])==V[start]
assert checkproof(a['refute'],a['lower'])
assert checkproof(tasks.TRUTH[s]['answer']['refute'],a['lower'])
tested=defaultdict(int)
for first in range(len(cost)):
    for reverse in (False,True):
        policy=make({start:first},reverse)
        assert checkpolicy(policy)==a['opening'][first]
        for B,j in policy:
            for k in range(len(cost)):
                if k==j:continue
                rows=make({start:first,B:k},reverse)
                tested[checkpolicy(rows)]+=1
print('altered policies by cost (None = invalid or over cap)',dict(tested))
for lower in range(16,V[start]+1):
    for pick in (min,max):
        rows=proof(lower,pick)
        assert checkproof(rows,lower)
        print('proof',lower,pick.__name__,len(rows))
base=a['refute'];rng=random.Random(771)
stats={True:0,False:0}
for i in range(240):
    rows=copy.deepcopy(base)
    k=rng.randrange(len(rows))
    if i%6==0:rows[k][0]^=1<<rng.randrange(4*n)
    elif i%6==1:rows[k][1]+=1
    elif i%6==2:rows[k][1]-=1
    elif i%6==3:rows.pop(k)
    elif i%6==4:rows.append(rows[k])
    else:rows[k][0]=goal
    stats[checkproof(rows,V[start])]+=1
print('perturbed proofs',stats)
for rows in ['refute','policy']:
    for extra in [[1,0],[goal,0],[0,0],[(1<<(4*n)),0],a[rows][0]]:
        points(s,{**a,rows:a[rows]+[extra]},72)
# Distinct, valid nonterminal rows unused by a proof are permitted. Fill to the transport limit of 512 rows.
used=dict(base)
extras=[[x,0] for x in range(2,1200) if x not in used and not terminal(x)]
large=base+extras[:512-len(base)]
assert len(large)==512 and checkproof(large,V[start])
points(s,{**a,'refute':large+[extras[600]]},0)
print('all tray audit tests passed',flush=True)
