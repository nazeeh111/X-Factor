"""Check the refined attachment cases again using sets of labelled positions."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import argparse
import re
from stage import HERE,check,manifest,require
from trace import count,plan

class Cube:
    def __init__(self,n):
        self.vertices=set(range(1<<n))
        self.adj=[{x^(1<<j) for j in range(n)} for x in range(1<<n)]
        self.colour=[{x for x in self.vertices if x.bit_count()%2==c} for c in (0,1)]
    def forest(self,s):
        left=set(s)
        comp={};sizes=[]
        while left:
            stack=[left.pop()]
            twice=n=0
            while stack:
                x=stack.pop()
                live=self.adj[x]&s
                if len(live)>2:return None
                comp[x]=len(sizes)
                n+=1;twice+=len(live)
                new=live&left
                stack.extend(new);left-=new
            if twice!=2*n-2:return None
            sizes.append(n)
        return comp,sizes
    def feasible(self,s,goal,quota,actual=None):
        comp,sizes=self.forest(s)
        tips={x for x in s if len(self.adj[x]&s)==1}
        isolated={x for x in s if not self.adj[x]&s}
        tries=nodes=0
        for p in range(len(isolated),quota+1):
            h=goal-len(sizes)-1+p
            for missed in combinations(tips,p-len(isolated)):
                k=(tips|isolated)-set(missed)
                if actual is not None and k!=s&actual:continue
                if not k or any(self.adj[x]&k for x in k):continue
                tries+=1
                require(len(k)==2*len(sizes)-p,'degree identity')
                free=set();single=set();double=set()
                for x in self.vertices-s:
                    src=self.adj[x]&k
                    if len(src)==0:free.add(x)
                    elif len(src)==1:single.add(x)
                    elif len(src)==2 and len({comp[y] for y in src})==2:double.add(x)
                # No selected free position can reach K via a double.
                reached=set(single)
                stack=list(single)
                while stack:
                    x=stack.pop()
                    unseen=self.adj[x]&free-reached
                    reached.update(unseen)
                    stack.extend(unseen)
                free&=reached
                if actual is not None:require(actual<=(free|k|single|double),'lost position')
                def check_pool(g):
                    nonlocal nodes
                    nodes+=1
                    possible=g|single
                    allc=single|double
                    def sources(t):
                        return len(k&set().union(*(self.adj[x] for x in t)))
                    def contacts(t):
                        return min(len(t),(sources(t)+sources(t&single))//2)
                    dead=[];bounds=[];inside=[]
                    for i,group in enumerate(self.colour):
                        dead.append(len(k&group)-sources(allc-group))
                        available=allc&group
                        productive={x for x in single&group if self.adj[x]&possible}
                        deg=[len(self.adj[x]&possible) for x in g&group]
                        m=sources(available)
                        w=sources(productive)
                        q=contacts(available)
                        full=contacts(productive|(double&group))
                        bounds.append((len(deg),sum(v>=2 for v in deg),m,w,q,full))
                        inside.append(sum(min(v,2) for v in deg)+w)
                    if min(inside)+len(k)-sum(dead)<h:return False
                    for r0 in range(3-p):
                        for i,r in enumerate((r0,2-p-r0)):
                            twice=h-len(k&self.colour[i])+r
                            if twice<0 or twice%2:break
                            wanted=twice//2
                            if actual is not None and wanted!=len((actual-k)&self.colour[i]):break
                            available,strong,m,w,q,full=bounds[i]
                            # c contacts use at most m sources. At least 2c-m
                            # are singles, of which at most w can continue.
                            for c in range(max(0,wanted-available),min(wanted,q)+1):
                                contact_ends=max(0,c-full,2*c-m-w)
                                free_ends=max(0,wanted-c-strong)
                                if dead[i]+contact_ends+free_ends<=r:break
                            else:break
                        else:return True
                    return False
                if check_pool(free):return True,tries,nodes
        return False,tries,nodes

def controls(path):
    c=Cube(3);whole=Cube(4)
    checks=negative=0
    def known(c,s,t):
        nonlocal checks,negative
        p=2*(len(c.forest(s)[1]))-len(s&t)
        require(0<=p<=2 and c.feasible(s,len(t),p,t)[0],'lost complete path')
        checks+=1
        if p:
            require(not c.feasible(s,len(t),p-1,t)[0],'invented endpoint assignment')
            negative+=1
    sets={i:{x for x in range(8) if i>>x&1} for i in range(1,256)}
    for s in sets.values():
        for t in sets.values():
            forest=whole.forest(s|{x+8 for x in t})
            if forest is not None and len(forest[1])==1:known(c,s,t)
    require(checks==2264,'incomplete four-cube controls')
    turns=''.join(re.findall(r'"([0-8]{10,})"',path.read_text()))
    vertices=[0]
    for v in turns:
        x=vertices[-1]^(1<<int(v))
        require(all((x^y).bit_count()>1 for y in vertices[:-1]),'known path')
        vertices.append(x)
    require(len(vertices)==192,'wrong construction')
    c=Cube(8)
    for i in range(9):
        def drop(x):return ((x>>(i+1))<<i)|(x&((1<<i)-1))
        for b in (0,1):
            known(c,{drop(x) for x in vertices if (x>>i)&1==b},
                  {drop(x) for x in vertices if (x>>i)&1!=b})
    print('Known placements',checks,'endpoint reductions rejected',negative,flush=True)
def check_cases(path):
    expected=Counter({j['name']:count(j) for j in plan()})
    cube=Cube(8)
    tested=Counter();unresolved=Counter();distinct=set()
    attempts=nodes=high=0
    for line in path.read_text().splitlines():
        name,a,b,bound=line.split()
        a=int(a,16);b=int(b,16)
        require(a.bit_length()<=128 and b.bit_length()<=128,'input record')
        word=a|(b<<128)
        s={x for x in range(256) if word>>x&1}
        _,sizes=cube.forest(s)
        require(len(s)==111 and len(sizes)<=12 and sum(v<=2 for v in sizes)<=1,'wrong local graph')
        yes,k,m=cube.feasible(s,111,1)
        attempts+=k;nodes+=m
        tested[name]+=1;high+=int(bound)>=111;distinct.add(word)
        if yes:
            unresolved[name]+=1
            if sum(unresolved.values())<=3:print('Pending',name,a,b)
    require(tested==expected,'wrong placement counts')
    print('Rechecked',sum(tested.values()),'distinct',len(distinct),'rough caps at least 111',high,
          'crossing choices',attempts,'pool checks',nodes,'unresolved',sum(unresolved.values()),flush=True)
    require(tested and not unresolved,'unresolved labelled placement')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--review221',type=Path,default=HERE.parent.parent/'cube221/review')
    a=p.parse_args()
    check(HERE,manifest(HERE/'proof.sha256'))
    controls(a.review221/'more/controls.cpp')
    check_cases(HERE/'placements.txt')
if __name__=='__main__':main()
