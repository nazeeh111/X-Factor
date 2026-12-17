"""Independent set-based necessary capacity check for opposite order 110."""
from collections import Counter
from functools import lru_cache
from itertools import combinations,groupby,permutations,product
from pathlib import Path
import sys

def need(x,tag):
    if not x:raise ArithmeticError(tag)
def color(x):return x.bit_count()&1
def nhood(n):return [{v^1<<i for i in range(n)} for v in range(1<<n)]

def components(s,adj):
    assignment={}
    for x in s:
        if x in assignment:continue
        stack=[x]
        assignment[x]=x
        edges=count=0
        while stack:
            u=stack.pop()
            near=adj[u]&s
            need(len(near)<=2,'degree')
            count+=1
            edges+=len(near)
            for z in near:
                if z not in assignment:
                    assignment[z]=x
                    stack.append(z)
        need(edges==2*count-2,'cycle')
    return assignment

def matching(sources,pairs):
    @lru_cache(None)
    def best(active):
        if len(active)<2:return 0
        q=min(active)
        others=active-{q}
        return max([best(others)]+[1+best(others-{r}) for r in others if frozenset({q,r}) in pairs])
    return best(frozenset(sources))

def query(n,s,adj,number,degree,total,c,p,k,least):
    # The opposite-side internal edges contribute one incidence per
    # colour. Projected opposite endpoints all have colour 1-c.
    if not k or any(adj[i]&k for i in k):return 'independence'
    length=len(s)+total-1
    x=len(k)
    if least and x*(n+1)>length:return 'width'
    h=length-x-sum(degree.values())//2
    targets={}
    for i in (0,1):
        twice=h-sum(color(v)==i for v in k)+(2-p if i!=c else 0)
        if twice<0 or twice%2:return 'colour'
        targets[i]=twice//2
    need(sum(targets.values())==total-x,'parity size')
    contacts={u:adj[u]&k for u in range(1<<n) if u not in s}
    avail={u for u,m in contacts.items() if len(m)<=2 and len({number[v] for v in m})==len(m)}
    free={u for u in avail if not contacts[u]}
    while True:
        missing=[v for v in k if not adj[v]&avail]
        if len(missing)>2-p or any(color(v)==c for v in missing):return 'missing'
        left=2-p-len(missing)
        # A double has no further slots. At most one selected label
        # can use a specified contact source. Two neighbours of a
        # free vertex therefore need disjoint sets of sources.
        links={v:{u for u in adj[v]&avail if len(contacts[u])<2 and contacts[u].isdisjoint(contacts[v])}
               for v in avail if len(contacts[v])<2}
        drop=set()
        for v,a in links.items():
            degree_needed=2-len(contacts[v])-int(left>0 and color(v)!=c)
            if len(a)<degree_needed or (degree_needed==2 and not any(contacts[u].isdisjoint(contacts[w]) for u,w in combinations(a,2))):
                drop.add(v)
        if drop:
            avail-=drop
            continue
        # Every chosen free component must be joined to an occupied
        # single. A double cannot connect it to K.
        reachable={v for v in links if contacts[v]}
        stack=list(reachable)
        while stack:
            v=stack.pop()
            for u in links[v]-reachable:
                reachable.add(u)
                stack.append(u)
        drop=(avail&free)-reachable
        if not drop:break
        avail-=drop
    for i in (0,1):
        pool={v for v in avail if color(v)==i}
        untreated=pool&free
        singles={next(iter(contacts[v])) for v in pool if len(contacts[v])==1}
        doubles={frozenset(contacts[v]) for v in pool if len(contacts[v])==2}
        rest={v for v in k if color(v)!=i}-singles
        cap=len(untreated)+len(singles)+matching(rest,doubles)
        if cap<targets[i]:return 'matching'
        useful={next(iter(contacts[v])) for v in pool if len(contacts[v])==1 and links[v]}
        supply=sum(min(2,len(links[v])) for v in untreated)+len(useful)
        if h>x-len(missing)+supply:return 'edge supply'
    if least:
        for j in range(n):
            possible=sum((v^1<<j) in s for v in s)//2
            possible+=sum((v^1<<j) in avail for v in k)
            possible+=sum((v^1<<j) in a for v,a in links.items())//2
            if possible<x:return 'direction'
    return 'retained'

def placements(s):
    adj=nhood(8)
    labels=components(s,adj)
    degree={v:len(adj[v]&s) for v in s}
    isolates={v for v in s if degree[v]==0}
    tips={v for v in s if degree[v]==1}
    for c in (0,1):
        if any(color(v)!=c for v in isolates):continue
        for p in range(len(isolates),3):
            for omit in combinations(sorted(v for v in tips if color(v)==c),p-len(isolates)):
                k=isolates|(tips-set(omit))
                result=query(8,s,adj,labels,degree,110,c,p,k,True)
                yield c,p,k,result

def control():
    # All labelled even-length Q4 paths crossing its last coordinate.
    adj=nhood(3)
    stats=Counter()
    def visit(path,pool):
        if len(path)%2 and path[-1]>path[0] and any(z<8 for z in path) and any(z>=8 for z in path):
            s={v for v in path if v<8}
            t={v-8 for v in path if v>=8}
            c=color(path[0])
            p=int(path[0]<8)+int(path[-1]<8)
            degree={v:len(s&adj[v]) for v in s}
            least=len(s&t)==min(sum((u^v)==1<<j for u,v in zip(path,path[1:])) for j in range(4))
            key=query(3,s,adj,components(s,adj),degree,len(t),c,p,s&t,least)
            need(key=='retained',key)
            stats[p]+=1
            stats['least']+=least
        for v in sorted(pool):
            if (v^path[-1]).bit_count()==1:
                visit(path+[v],{x for x in pool if (x^path[-1]).bit_count()!=1})
    for v in range(16):visit([v],set(range(16))-{v})
    need(all(stats[p] for p in (0,1,2,'least')),'empty test')
    print('Labelled even Q4 paths by first-side endpoints',stats[0],stats[1],stats[2],'minimum cuts',stats['least'])

def canonical(s):
    # The odd order gives a unique majority side for each axis.
    # All permutations within tied signatures are included.
    need(len(s)==111,'canonical scope')
    adj=nhood(8)
    flip=sum(1<<i for i in range(8) if sum(v>>i&1 for v in s)>55)
    a={v^flip for v in s}
    def signature(i):
        side={v for v in a if v>>i&1}
        return len(side),sum(v^1<<i in a for v in side),sum(len(adj[v]&side) for v in side)
    groups=[tuple(v) for k,v in groupby(sorted(range(8),key=signature),key=signature)]
    best=None
    for order in product(*(permutations(g) for g in groups)):
        positions=[0]*8
        for j,i in enumerate(v for row in order for v in row):positions[i]=1<<j
        mapped=[0]*256
        for x in range(1,256):
            mapped[x]=mapped[x&(x-1)]|positions[(x&-x).bit_length()-1]
        candidate=sum(1<<mapped[v] for v in a)
        best=candidate if best is None else min(candidate,best)
    return best

def run(files):
    stats=Counter()
    forms=Counter()
    for f in files:
        for line in Path(f).read_text().splitlines():
            if not line.startswith('Residual '):continue
            _,ah,al,bh,bl,w,e,h=line.split()
            lab=sum(int(word,16)<<(64*i) for i,word in enumerate([al,ah,bl,bh]))
            s={v for v in range(256) if lab>>v&1}
            need(len(s)==111,'order')
            stats['forests']+=1
            forms[canonical(s)]+=1
            for c,p,k,result in placements(s):
                stats[result]+=1
                if result=='retained':
                    print('Necessary test retained',line,c,p,sorted(k))
    stats['orbits']=len(forms)
    for key,value in sorted(forms.items()):print('Representative',format(key,'064x'),'multiplicity',value)
    print('Contact check',dict(sorted(stats.items())))

if __name__=='__main__':
    if sys.argv[1:]==['--check']:control()
    else:
        need(len(sys.argv)>1,'supply logs or --check')
        run(sys.argv[1:])
