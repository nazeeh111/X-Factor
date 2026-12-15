"""Exact continuation using labelled eight-cube masks and binary branching."""
from itertools import combinations
from collections import Counter
from pathlib import Path
import sys
from challenge import TURNS, check, cut, parity

ALL=(1<<256)-1
COLOR=tuple(sum(1<<v for v in range(256) if parity(v)==i) for i in range(2))
LOW=[sum(1<<v for v in range(256) if not v&1<<i) for i in range(8)]
HIGH=[ALL^u for u in LOW]
SINGLE=[sum(1<<(v^(1<<i)) for i in range(8)) for v in range(256)]
def flip(s,i):return ((s&LOW[i])<<(1<<i)) | ((s&HIGH[i])>>(1<<i))
def neighbors(s):
    y=0
    for i in range(8):y|=flip(s,i)
    return y
def degrees(s):
    one=two=three=0
    for i in range(8):
        v=flip(s,i)
        three|=two&v
        two|=one&v
        one|=v
    return one,two,three
def bits(mask):
    while mask:
        p=mask&-mask
        yield p
        mask^=p
def vertices(mask):
    return [v.bit_length()-1 for v in bits(mask)]
def widths(s):return [(s&flip(s,i)).bit_count()//2 for i in range(8)]
def mask(xs):return sum(1<<x for x in xs)

def connected_path(s,t):
    p=set(vertices(s)) | {256+z for z in vertices(t)}
    if not p:return None
    expected=len(p)
    graph={v:{v^1<<i for i in range(9)}&p for v in p}
    if any(len(u)>2 for u in graph.values()):return None
    ends=[v for v,w in sorted(graph.items()) if len(w)==1]
    if len(ends)!=2:return None
    path=[ends[0]]
    p.remove(path[-1])
    while p:
        take=graph[path[-1]]&p
        if len(take)!=1:return None
        path.append(take.pop())
        p.remove(path[-1])
    check(len(path)==expected and path[-1]==ends[1],'bad terminal path')
    return path

class Search:
    def __init__(self,s,size,stats,least=True):
        self.s=s
        self.stats=stats
        self.tsize=size
        self.length=s.bit_count()+size-1
        check(s and size and not self.length%2,'even positive length')
        self.sw=widths(s)
        self.least=least
        a,b,c=degrees(s)
        check(not c&s,'first degree')
        self.base=s&~b
        self.isolated=s&~a
        self.tips=s&a&~b
    def endpoints(self):
        for c in (0,1):
            if self.isolated&~COLOR[c]:continue
            for p in range(self.isolated.bit_count(),3):
                for omissions in combinations(bits(self.tips&COLOR[c]),p-self.isolated.bit_count()):
                    k=self.base^sum(omissions)
                    if not k or (self.least and k.bit_count()>self.length//9):continue
                    yield c,p,k
    def setup(self,c,p,k):
        self.k=k
        self.x=k.bit_count()
        self.r=2-p
        self.ends=COLOR[1-c] if self.r else 0
        self.target=[self.length//2+int(i!=c)-(self.s&COLOR[1-i]).bit_count() for i in range(2)]
        check(sum(self.target)==self.tsize,'parity target')
        self.free,self.twice,self.over=degrees(k)
        self.free=ALL^self.free
        self.need=[max(0,self.x-v) for v in self.sw]
        self.stats['tested']+=1
        return self.free&k==k
    def visit(self,f,u,depth=0):
        self.stats['nodes']+=1
        self.stats['depth']=max(depth,self.stats['depth'])
        ends=self.ends
        while True:
            self.stats['passes']+=1
            if f&~u:return None
            u1,u2,u3=degrees(u)
            f1,f2,f3=degrees(f)
            # A crossing has one available edge, an ordinary label two.
            # Only T endpoints can be one short. The T endpoints have
            # the same projected colour and their number is exactly r.
            saturated=(f1&self.k)|(f2&~self.k)
            short=(self.k&~u1)|(~self.k&~u2)
            forced_ends=f&short
            if forced_ends&~ends or forced_ends.bit_count()>self.r:return None
            if forced_ends.bit_count()==self.r:ends=forced_ends
            forbid=f3|(self.k&f2)|(~ends&short)|(~self.k&~u1)
            if forbid&f:return None
            available=u&~forbid
            available&=~(neighbors(f&saturated)&~f)
            exactly_min=(self.k&~ends&~u2)|(~self.k&~ends&~u3)|(~self.k&ends&~u2)
            forced=f|(u&neighbors(f&exactly_min))
            for i in (0,1):
                required=self.target[i]
                z=available&COLOR[i]
                fixed=forced&COLOR[i]
                if z.bit_count()<required or fixed.bit_count()>required:return None
                if fixed.bit_count()==required:available&=~(COLOR[i]&~fixed)
                if z.bit_count()==required:forced|=z
                # Every single contact needs a different crossing. A
                # double consumes both of its distinct sources.
                ordinary=z&~self.k
                free=ordinary&self.free
                contacts=ordinary&~(self.free|self.over)
                singles=contacts&~self.twice
                live=(neighbors(contacts)&self.k).bit_count()
                one=(neighbors(singles)&self.k).bit_count()
                keep=(z&self.k).bit_count()+free.bit_count()+min(contacts.bit_count(),(live+one)//2)
                if keep<required:return None
                if keep==required:forced|=free
            if forced&~available:return None
            if available!=u or forced!=f:
                f,u=forced,available
                continue
            if self.least:
                for i,n in enumerate(self.need):
                    if not n:continue
                    both=u&flip(u,i)
                    if both.bit_count()<2*n:return None
                    if both.bit_count()==2*n:forced|=both
            # Any retained component in T must reach a crossing.
            reach=self.k
            while True:
                next_reach=reach|(u&neighbors(reach))
                if next_reach==reach:break
                reach=next_reach
            if reach!=u or forced!=f:
                f,u=forced,reach
                continue
            break
        if f==u:
            self.stats['terminals']+=1
            if f.bit_count()!=self.tsize or self.s&f!=self.k:return None
            return connected_path(self.s,f)
        # Split on membership of an optional label. Both children
        # strictly decrease the number of undecided labels.
        choices=u&~f
        p=max(vertices(choices),key=lambda v:(SINGLE[v]&f).bit_count()*16+(SINGLE[v]&u).bit_count())
        added=1<<p
        return self.visit(f,u^added,depth+1) or self.visit(f|added,u,depth+1)
    def solve(self):
        for c,p,k in self.endpoints():
            if self.setup(c,p,k):
                self.stats['independent']+=1
                q=self.visit(k,(ALL^self.s)|k)
                if q:return q
        return None

def small():
    expected=set()
    for s in range(1,256):
        for t in range(1,256):
            if (s.bit_count()+t.bit_count())%2==0:continue
            path=connected_path(s,t)
            if not path:continue
            c=parity(path[0])
            p=sum(v<256 for v in (path[0],path[-1]))
            expected.add((s,t.bit_count(),c,p,s&t))
    stats=Counter()
    answers=set()
    for s in range(1,256):
        if s&degrees(s)[2]:continue
        for n in range(1,9):
            if (s.bit_count()+n)%2==0:continue
            job=Search(s,n,stats,False)
            for c,p,k in job.endpoints():
                if job.setup(c,p,k) and job.visit(k,(255^s)|k):
                    answers.add((s,n,c,p,k))
    check(answers==expected,'Q4 continuation mismatch')
    check(stats['tested']>len(answers)>0 and stats['depth']>0,'Q4 challenge')
    print('Q4 successful queries',len(answers),dict(stats))

def challenge():
    small()
    # Permit every true label and ten additional positions. Fix only
    # the crossings and the endpoint allocation of the supplied path.
    path=[0]
    for c in TURNS[:190]:path.append(path[-1]^1<<int(c))
    stats=Counter()
    for axis in range(9):
        for side in (0,1):
            left,right=cut(path,axis)[::1-2*side]
            s,t=mask(left),mask(right)
            p=sum((z>>axis&1)==side for z in (path[0],path[-1]))
            solver=Search(s,len(right),stats,(s&t).bit_count()==min(TURNS[:190].count(str(i)) for i in range(9)))
            check((side,p,s&t) in solver.endpoints(),'missing actual endpoints')
            check(solver.setup(side,p,s&t),'nonindependent known path')
            extra=sum(list(bits(ALL^(s|t)))[:10])
            answer=solver.visit(s&t,t|extra)
            check(answer and len(answer)==191,'lost a known path')
    check(stats['tested']==18,'coverage')
    print('Known path checks',dict(stats))

def records(files):
    for name in files:
        for line in Path(name).read_text().splitlines():
            if line.startswith('Residual '):
                _,ah,al,bh,bl,w,e,h=line.split()
                a=(int(ah,16)<<64)|int(al,16)
                b=(int(bh,16)<<64)|int(bl,16)
                s=a|(b<<128)
                check(s.bit_count()==111 and sum(widths(s))==int(e.split('=')[1])>=98,'record geometry')
                check((a&b).bit_count()==int(w.split('=')[1])==min(widths(s)),'record split')
                check(int(h.split('=')[1])>=110,'record cap')
                yield s

def solve(inputs):
    stats=Counter()
    for s in inputs:
        stats['forests']+=1
        path=Search(s,110,stats).solve()
        if path:
            print('Witness',path,flush=True)
            raise SystemExit(2)
    print('Continuation',dict(stats))

if __name__=='__main__':
    if sys.argv[1:]==['--check']:challenge()
    else:
        check(len(sys.argv)>1,'supply logs or --check')
        solve(records(sys.argv[1:]))
