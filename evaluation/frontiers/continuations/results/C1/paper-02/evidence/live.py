"""Direct set checks for the refined 4-face inequality."""
from pathlib import Path
from functools import lru_cache
from itertools import combinations

def counts(S,n):
    return [sum((x^(1<<i)) in S for x in S)//2 for i in range(n)]

def deg(S,n,x):
    return sum((x^(1<<i)) in S for i in range(n))

def valid(S,n):
    rest=set(S)
    for v in S:
        if deg(S,n,v)>2: return False
    while rest:
        leaves={v for v in rest if deg(rest,n,v)<=1}
        if not leaves: return False
        rest-=leaves
    return True

@lru_cache(None)
def bound(M):
    S={x for x in range(16) if M>>x&1}
    if valid(S,4): return sum(counts(S,4))
    return max(bound(M^(1<<x)) for x in S)

def data(A,t):
    a=len(A)
    d=64-a
    assert 58<=a<=60 and valid(A,7)
    c=counts(A,7)
    e=sum(c)
    f=min(113-a,114-a-(t+1)//2)
    if e>48 or e+f<7*t or e+f+t<101: return
    iso=sum(deg(A,7,x)==0 for x in A)
    if iso>t+2 or sum(deg(A,7,x)<2 for x in A)<t: return
    for r in range(2,8):
        s=sum(sorted(c)[:r])
        if (r-1)*t>2*s+r*d or (r in (3,4) and (r-1)*t>3*s+2*d):return
    for I in combinations(range(7),4):
        other=sorted(set(range(7))-set(I))
        masks=[65535]*8
        for x in A:
            i=sum((x>>u&1)<<j for j,u in enumerate(I))
            k=sum((x>>u&1)<<j for j,u in enumerate(other))
            masks[k]^=1<<i
        caps=[bound(m) for m in masks]
        s=sum(c[i] for i in I)
        if s+sum(caps)<3*t:
            return dict(a=a,e=e,c=c,t=t,f=f,iso=iso,I=I,s=s,masks=masks,caps=caps)

def probe():
    for a in (60,59,58):
        for line in Path('build/q'+str(a)).read_text().splitlines():
            lo,hi=map(int,line.split())
            A={x for x in range(128) if (lo|(hi<<64))>>x&1}
            c=counts(A,7)
            for t in range(14,-1,-1):
                f=min(113-a,114-a-(t+1)//2)
                if sum(c)+f+t<101: break
                if sum(c)+f<7*t:continue
                result=data(A,t)
                if result:
                    print(lo,hi,result)
                    return

if __name__=='__main__':
    probe()
