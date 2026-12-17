"""Try all residual interval types after trivial small prime restrictions."""
from probe import data
from collections import Counter
from time import process_time

def trial(a,counts,budget=8,stop_at=10):
    start=process_time()
    k=len(a)
    locks=[(p,c.index(0)) for p,c in counts.items() if c.count(0)==1 and min(i for i in c if i)>budget]
    lo=a[-1-budget]-2338
    hi=a[budget]
    ss=[y for y in range(lo,hi+2339,2) if all(y%p!=r for p,r in locks)]
    ss=a+sorted(set(ss).difference(a))
    seed=(1<<k)-1
    mods={}
    for p in counts:
        if any(p==q for q,x in locks):continue
        m=[0]*p
        for i,x in enumerate(ss):m[x%p]|=1<<i
        if all(m):mods[p]=m
    print('budget',budget,'locks to',locks[-1][0],'fresh',len(ss)-k,'initial unresolved',len(mods),flush=True)
    stats=Counter()

    def visit(s,remaining):
        stats['calls']+=1
        if stats['calls']%4096==0 and process_time()-start>=stop_at:
            print('timeout',stats,flush=True)
            raise TimeoutError
        excess=s.bit_count()-k
        avail=(s&seed).bit_count()-(k-budget)
        for j,m in enumerate(remaining):
            if all(c&s for c in m):
                stats['branches']+=1
                for c in m:
                    out=c&s
                    if (out&seed).bit_count()>avail or out.bit_count()>excess:continue
                    visit(s^out,remaining[j+1:])
                return
        raise RuntimeError('feasible in relaxation')

    for b in range(lo,hi+1,2):
        if b not in ss:continue
        s=sum(1<<i for i,x in enumerate(ss) if b<=x<=b+2338)
        stats['intervals']+=1
        visit(s,list(mods.values()))
        print('b',b,stats['calls'],process_time()-start,flush=True)
    print('checked',dict(stats))

if __name__=='__main__':
    start=process_time()
    trial(*data())
    print('CPU seconds',process_time()-start)
