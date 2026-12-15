"""Discriminators for the packet and the fixed-offset reduction. One CPU."""
from bisect import bisect_left
from pathlib import Path
from time import process_time
from collections import Counter
import re
import sys
sys.dont_write_bytecode = True
from supplementary_check import shortest
from independent_check import literal

started=process_time()
def check_corner():
    P=shortest(16,6,30)
    X={tuple(v[2:]):v[0] for v in P.values() if v[0]<75}
    missing=(1,2,1)
    assert missing not in X
    assert [X[tuple(x-int(i==j) for i,x in enumerate(missing))] for j in range(3)]==[74,69,61]
    assert 91%16==11 and 11 not in {v%16 for v in X.values()}
    assert literal((16,17,22,30),59)==(4,21,15,29)
    print('Truncated corner residue 11 with predecessors at 74, 69, 61 confirmed')

def rows(m,k,H,r,t,p,j):
    Q=2*r+2
    d=t*k-r
    v=H*m+k
    g=(p*m-d)//j
    assert g*j==p*m-d
    # Build distinct sums by adjoining one summand at each length.
    # Positive summands in a threshold decomposition are below c.
    coins=(m,m+1,v,g)
    assert len(set(coins))==4 and min(coins)==m
    layer={0}
    G=set(layer)
    for length in range(1,Q+1):
        layer={x+coin for x in layer for coin in coins if x+coin<(Q+1)*m}
        if length>=2: assert not set(coins).intersection(layer)
        G.update(layer)
    order=sorted(G)
    # Enumerate all conductors here, including non-occupied starts on gaps.
    # Every non-occupied start is dominated by the next occupied start.
    start=max(max(coins)+1,(H*t+p-1)*m+r+1)
    events=[]
    count=0
    for c in range(start,Q*m+1):
        if c-1 in G: continue
        L=bisect_left(order,c)
        cp=order[L]
        q=(c+m-1)//m
        source=bisect_left(order,c+m)
        end=bisect_left(order,cp+m)
        E=4*L-q*(source-L)+q*m-c
        endpoint=4*L-q*(end-L)+q*m-cp
        assert c<=cp<=q*m and E>=endpoint>=0
        if cp==c: events.append((q,L,end-L,endpoint))
        else: count+=1
    return events,count

def check_stable():
    families=events=skipped=0
    for k in range(5,13):
        for H in (1,2):
            for t,p,j in [(1,2,1),(1,3,2),(2,4,3)]:
                r=k-1
                if H*t+p>=r: continue
                d=t*k-r
                base=(2*r+2)*(j*k+d)+j
                m=next(m for m in range(base+1,base+j+1) if (p*m-d)%j==0)
                first,n1=rows(m,k,H,r,t,p,j)
                after,n2=rows(m+31*j,k,H,r,t,p,j)
                assert len(first)==len(after)>0
                assert all(x[:3]==y[:3] and x[3]<=y[3] for x,y in zip(first,after))
                events+=len(first)
                families+=1
                skipped+=n1+n2
    print('Affine check, families',families,'paired endpoints',events,'dominated conductors',skipped)

def bitset_check(H,k):
    """Alternate parameter order and exact Boolean-polynomial products."""
    pairs=events=tail=0
    minimum=None
    for j in range(1,k):
        for P in range(j+1,k):
            for t in range(1,k):
                for r in range(H*t+P+1,k):
                    Q=2*r+2
                    d=t*k-r
                    B=Q*(j*k+d)+j
                    for m in range(k+1,B+j+1):
                        g,rem=divmod(P*m-d,j)
                        if rem: continue
                        v=H*m+k
                        if H==1 and not v<g<3*m: continue
                        if H==2 and not m+1<g<2*m: continue
                        a,b=sorted((v,g))
                        S=1
                        for coin in (m,m+1,a,b):
                            if S>>coin&1: break
                            power=1
                            while power<=Q:
                                S |= S<<(power*coin)
                                power*=2
                            S &= (1<<((Q+1)*m))-1
                        else:
                            first=max(b,v*t+j*g-m)+1
                            if first>Q*m: continue
                            pairs+=1
                            tail+=int(m>B)
                            starts=(S&~(S<<1)) & ((1<<(Q*m+1))-(1<<first))
                            events+=starts.bit_count()
                            while starts:
                                c=starts.bit_length()-1
                                starts^=1<<c
                                L=(S&((1<<c)-1)).bit_count()
                                D=((S>>c)&((1<<m)-1)).bit_count()
                                q=(c+m-1)//m
                                E=4*L-q*D+q*m-c
                                if minimum is None or E<minimum: minimum=E
    return pairs,events,tail,minimum

def check_output():
    totals=Counter()
    seen=set()
    checked=0
    for f in ('fixed_offset_5_10.out','fixed_offset_11_12.out','fixed_upper_6_12.out'):
        for line in Path(f).read_text().splitlines():
            if not line.startswith(('upper','k=')): continue
            K=int(re.search(r'k=(\d+)',line)[1])
            H=2 if line.startswith('upper') else 1
            assert (H,K) not in seen
            seen.add((H,K))
            data=list(map(int,re.search(r'minimum_sample=\(([^)]*)\)',line)[1].split(',')))
            if H==1: data.insert(1,data[0]+K)
            m,a,b,c,q,L,D,E=data
            assert literal((m,m+1,a,b),c)==(q,L,D,E)
            assert E>=0 and (a==m+K if H==1 else b==2*m+K)
            counts=[]
            for label in ('pairs','events','tail'):
                counts.append(int(re.search(label+r'=(\d+)',line)[1]))
                totals[label]+=counts[-1]
            if K<=6+H:
                assert bitset_check(H,K)==tuple(counts+[E])
                checked+=counts[1]
    assert seen=={(H,k) for H in (1,2) for k in range(4+H,13)}
    print('Exact additional bitset verification of',checked,'events')
    print('All reported minima verified by direct positive pair sums. Aggregate counts',dict(totals))
if __name__=='__main__':
    check_corner()
    check_output()
    check_stable()
    print('CPU %.4f s'%(process_time()-started))
