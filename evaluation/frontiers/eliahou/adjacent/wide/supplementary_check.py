"""Independent shortest paths for the two pinned mathematical artifacts."""
from heapq import heappop, heappush
from time import process_time
from collections import Counter
import sys
sys.dont_write_bytecode = True
from independent_check import literal,generate

start = process_time()
def shortest(m,k,b,raw=True):
    gens = m+1,m+k,b
    states = [(0,0,0,0,0)]
    result = {}
    while states:
        v = heappop(states)
        w,r,*coords = v
        z = w % m
        if z in result: continue
        result[z]=v
        for l,g in enumerate(gens):
            if (w+g)%m in result: continue
            y=coords.copy()
            y[l]+=1
            heappush(states,(w+g, r+g%m if raw else 0, *y))
    assert len(result)==m
    return result

def prefix(m,k,b,i,j):
    d=b%m
    # Only the first wrap in the v part is needed.
    for t in range(1,i+1):
        if (t*k+j*d)//m>((t-1)*k+j*d)//m:
            return t,(t*k+j*d)%m
    raise AssertionError('No wrap')

def carrying(m,k,b,x):
    h,i,j=x
    return (i*k%m+j*b%m)>=m

def case(m,k,b,t,j):
    if (k,t,j)==(5,1,1) and b==2*m-1: return 'A'
    if (k,t,j)==(6,1,1) and b==2*m-2: return 'B'
    if (k,t,j)==(6,1,1) and b==2*m-1: return 'C1'
    if (k,t,j)==(6,1,1) and b==3*m-1: return 'C2'
    if (k,t,j)==(6,2,1) and b==2*m-7: return 'D'
    if (k,t,j)==(6,1,2) and 2*b==3*m-1: return 'E'
    raise AssertionError((m,k,b,t,j))

def evaluate(m,k,b,c,paths):
    gens=m,m+1,m+k,b
    M=c+m-1
    X={(h,i,j):w for w,d,h,i,j in paths.values() if w<=M}
    H={x:(M-w)//m for x,w in X.items()}
    q=(c+m-1)//m
    assert paths[(c-1)%m][0]>c-1
    assert (0,0,1) in X and X[0,0,1]==b<c
    E=4*sum(H.values())-q*len(X)+q*m-c
    tops={}
    for x in X:
        for axis in range(3):
            key=axis,x[:axis]+x[axis+1:]
            if key not in tops or tops[key][axis]<x[axis]: tops[key]=x
    def R(x,a):
        y=tops[a,x[:a]+x[a+1:]]
        return H[y]
    flags=set()
    debts=[]
    cnt=0
    for x in X:
        h,i,j=x
        K=X[x]//m - h*(m+1)//m - i*(m+k)//m - j*b//m
        assert K==int(carrying(m,k,b,x))
        if not K: continue
        t,r=prefix(m,k,b,i,j)
        L=case(m,k,b,t,j)
        flags.add(L)
        assert t+j*(b//m)+1<r<k
        assert (t*k+j*(b%m))//m==1
        assert h<k-r
        cnt+=1
        if not R(x,0): debts.append(x)
    assert len(flags)==1
    name=next(iter(flags))
    assert E>=sum(R(x,a) for x in X for a in range(3))-cnt
    if name=='B':
        assert len(debts)<=3
        reserved = R((2,0,0),2)+R((3,0,0),2)
        assert reserved >= (3 if cnt>=2 else 1)
    else:
        assert len(debts)<=1
        if (1,0,1) not in X:
            reserved=R((1,0,0),2)
        else:
            assert name in ('D','E')
            reserved=R((1,0,1),1 if name=='D' else 2)
        assert reserved>=1
    assert reserved>=len(debts) and E>=0
    return name,len(debts),tuple(sorted(debts)),reserved,(q,sum(H.values()),len(X),E)

def run():
    counts=Counter()
    witnesses={}
    stronger={}
    for k in (5,6):
        for m in range(k+1,43):
            dp=generate((m,m+1,m+k),3*m+1)
            for b in range(m+k+1,3*m+1):
                if dp[b]: continue
                paths=shortest(m,k,b)
                if paths[b%m][2:]!=(0,0,1): continue
                hits=[w for w,d,h,i,j in paths.values() if carrying(m,k,b,(h,i,j))]
                if not hits: continue
                # Check every conductor where a carrying column first enters,
                # or a possible carrying top crosses the threshold.
                for c in sorted({c for w in hits for c in (w-m+1,w,w+1)}):
                    if c<=b or paths[(c-1)%m][0]<=c-1: continue
                    name,n,debt,res,values=evaluate(m,k,b,c,paths)
                    counts[name]+=1
                    if values[2]<m and values[0]>=4 and (name not in stronger or n>stronger[name][0]):
                        assert literal((m,m+1,m+k,b),c)==values
                        stronger[name]=(n,(m,k,b,c),debt,res,values)
                    if name not in witnesses or n>witnesses[name][0]:
                        assert literal((m,m+1,m+k,b),c)==values,(m,k,b,c,values)
                        witnesses[name]=(n,(m,k,b,c),debt,res,values)
    assert set(counts)=={'A','B','C1','C2','D','E'} and witnesses['B'][0]==3
    print('Checked events by row',dict(sorted(counts.items())))
    for key in sorted(witnesses): print(key,witnesses[key])
    print('q>=4 and right primitives',stronger)
    # Deliberately select the wrong tie by dropping the raw-residue key.
    for m in range(9,45):
        for k in (4,5,6):
            dp=generate((m,m+1,m+k),3*m+1)
            for b in range(m+k+1,3*m):
                if dp[b]: continue
                bad=shortest(m,k,b,False)
                if bad[b%m][2:]!=(0,0,1): continue
                for z,(w,_,h,i,j) in bad.items():
                    if not carrying(m,k,b,(h,i,j)): continue
                    t,r=prefix(m,k,b,i,j)
                    if t+j*(b//m)+(t*k+j*(b%m))//m!=r: continue
                    good=shortest(m,k,b)
                    for c in range(max(w-m+1,b+1),w+1):
                        if good[(c-1)%m][0]<=c-1: continue
                        assert literal((m,m+1,m+k,b),c) is not None
                        assert good[z][0]==w and good[z][2:]!=(h,i,j)
                        print('Rejected tie',(m,k,b,c),z,(h,i,j),good[z][2:],w)
                        return
    raise AssertionError('Missing tie control')

if __name__=='__main__':
    run()
    print('CPU %.4f s'%(process_time()-start))
