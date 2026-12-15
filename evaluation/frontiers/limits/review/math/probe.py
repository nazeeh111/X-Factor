"""Elementary checks for narrow admissible tuples. Execute from task root."""
from hashlib import sha256
from math import isqrt
from pathlib import Path
from collections import Counter
from time import process_time

def data():
    b=Path('engelsma.txt').read_bytes()
    a=list(map(int,b.split()))
    assert len(a)==len(set(a))==343 and a==sorted(a)
    assert a[0]==0 and a[-1]==2340
    primes=[p for p in range(2,len(a)+1) if all(p%d for d in range(2,isqrt(p)+1))]
    counts={p: [sum(x%p==j for x in a) for j in range(p)] for p in primes}
    assert all(0 in counts[p] for p in primes)
    print('seed SHA256',sha256(b).hexdigest(), 'entries',len(a),'diameter',a[-1]-a[0])
    print('relevant primes',len(primes),'max',primes[-1])
    return a, counts

def profile(a,counts,budget=8):
    print('prime, number omitted, least positive count')
    locked=[]
    for p,c in counts.items():
        m=min(x for x in c if x)
        if c.count(0)==1:
            print(p,c.count(0),m)
            if m>budget:
                locked.append((p,c.index(0)))
    print('locks',locked)
    lo=a[-1-budget]-2338
    hi=a[budget]
    print('left ends',lo,hi)
    for b in range(lo,hi+1,2):
        outside=[x for x in a if not b<=x<=b+2338]
        fresh=[y for y in range(b,b+2339,2) if y not in a and all(y%p!=r for p,r in locked)]
        print('left,forced outs, possible ins',b,len(outside),len(fresh))
    others=[y for y in range(lo,hi+2339,2) if y not in a and all(y%p!=r for p,r in locked)]
    print('possible ins anywhere',len(others))
    hits=Counter(tuple(p for p,c in counts.items() if c.count(0)==1 and not c[y%p]) for y in others)
    print('single omission primes hit',sorted(hits.items()))

if __name__=='__main__':
    start=process_time()
    profile(*data())
    print('CPU seconds',process_time()-start)
