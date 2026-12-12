"""Independent R04 check. No case answers imported."""
import itertools as it, math, json, sys
from pathlib import Path
data=json.loads(next(x for x in (Path(__file__).parent/'../confirmation/R04.txt').read_text().splitlines() if x.startswith('{"blocks"')))
N,M=data['N'], data['M']
q=2*M*N
def signs(n):
    fs=[]
    for i in range(2,math.isqrt(n)+1):
        if n%i==0:
            fs.append(i)
            while n%i==0:n//=i
    if n>1:fs.append(n)
    return [(N//math.prod(s),(-1)**k) for k in range(len(fs)+1) for s in it.combinations(fs,k)]
ds=signs(N)
def strings(n):
    return (''.join(s) for s in it.product('01',repeat=n))
def cyclic(s,bs):
    w=(s*(1+math.ceil(max(map(len,bs))/len(s))))
    return all(b not in w for b in bs)
def mul(A,B,m):
    cols=list(zip(*B))
    return [[sum(x*y for x,y in zip(r,c))%m for c in cols] for r in A]
def power(A,k,m):
    n=len(A)
    W=[[int(i==j) for j in range(n)] for i in range(n)]
    while k:
        if k&1:W=mul(W,A,m)
        A=mul(A,A,m)
        k//=2
    return W
def solve(H,b,p):
    d=1
    a=[r+[x] for r,x in zip(H,b)]
    for j in range(len(H)):
        t=next((i for i in range(j,len(H)) if a[i][j]%p),None)
        if t is None:return None,0
        if t!=j:a[j],a[t]=a[t],a[j];d=-d
        u=a[j][j]
        d=d*u%p
        a[j]=[x*pow(u,-1,p)%p for x in a[j]]
        for i in range(len(H)):
            if i==j:continue
            a[i]=[(x-a[i][j]*y)%p for x,y in zip(a[i],a[j])]
    return [r[-1] for r in a],d
def recurrence(F,p,n):
    for d in range(1,n+1):
        c,h=solve([F[i:i+d] for i in range(d)],F[d:2*d],p)
        if h and all((sum(x*y for x,y in zip(F[i:i+d],c))-F[i+d])%p==0 for i in range(len(F)-d)):
            return c[::-1],h
    raise AssertionError()
def transfer(bs):
    pre=sorted(set(b[:i] for b in bs for i in range(len(b)) if not any(t in b[:i] for t in bs)))
    def step(i,a):
        w=pre[i]+a
        if any(w.endswith(b) for b in bs):return -1
        return pre.index(max((t for t in pre if w.endswith(t)),key=len))
    T=[[step(i,a) for a in '01'] for i in range(len(pre))]
    return T,[[r.count(j) for j in range(len(pre))] for r in T]
def trace(A):
    return sum(r[j] for j,r in enumerate(A))
def counts(A,k):
    a=A;F=[]
    for _ in range(k):
        F.append(trace(a))
        a=[[sum(x*y for x,y in zip(r,c)) for c in zip(*A)] for r in a]
    return F
def closed(bs):return set(bs)|{w[::-1] for w in bs}
before=closed(data['blocks']); after=closed(data['blocks']+[data['add']])
ans={'old':[]}
for bs in [before,after]:
    T,A=transfer(bs)
    n=len(T);F=counts(A,n+100)
    print('states',n,'initial',F[:20])
    for j in range(1,13):assert F[j-1]==sum(cyclic(w,bs) for w in strings(j))
    for p in (2,3):
        c,h=recurrence(F,p,n)
        print(p,len(c),h,c)
        if bs==before:ans['old'].append(len(c))
        else:ans[f'c{p}']=c;ans[f'h{p}']=h
    if bs==before:old=F
j=next(i for i,(a,b) in enumerate(zip(old,F)) if a!=b)
ans['anchor']=F[data['anchor']-1]
ans['first']=[j+1,old[j],F[j]]
ans['lost']=next(w for w in strings(j+1) if cyclic(w,before) and not cyclic(w,after))
k=max(map(len,after))
def walk(i,w):
    for a in w:
        i=T[i][int(a)]
        if i<0:break
    return i
def boundary(w,fixed):
    v=w[::-1]+w[fixed:]
    return all(b not in v for b in after)
L=[];R=[]
for fix in [0,1]:
    ws=[w for w in strings(k) if boundary(w,fix)]
    L.append([0]*n)
    for w in ws:
        i=walk(0,w)
        assert i>=0
        L[-1][i]+=1
    R.append([sum(walk(i,w[::-1])>=0 for w in ws) for i in range(n)])
def axes(d,m):
    res=[]
    for r in (0,1):
        a,b=(1,0) if d%2 else (1-r,1-r)
        h=(d+a+b)//2
        if h<2*k:
            res.append(sum(cyclic(w+w[a:h-b][::-1],after) for w in strings(h))%m)
        else:
            x=mul([L[a]],power(A,h-2*k,m),m)[0]
            res.append(sum(i*j for i,j in zip(x,R[b]))%m)
    return res
print('divisors',ds,flush=True)
for d in range(1,12):
    ab=axes(d,4*M)
    for r in (0,1):
        assert ab[r]==sum(cyclic(w,after) and all(w[i]==w[(r-i)%d] for i in range(d)) for w in strings(d))
for d in [39,40,41,42]:
    ax=axes(d,q)
    print('medium sample',d,ax,flush=True)
    if d==39:assert ax[0]==sum(cyclic(w+w[1:][::-1],after) for w in strings(20))
B=S=0
for d,s in ds:
    f=trace(power(A,d,q))%q
    axis=axes(d,4*M)
    print(d,s,f,axis,flush=True)
    if d==N:ans['raw']=f;ans['axes']=axis
    B+=s*f;S+=s*sum(axis)
assert B%N==0 and S%2==0
ans['necklaces']=B//N%(2*M)
ans['symmetric']=S//2%(2*M)
assert (ans['necklaces']+ans['symmetric'])%2==0
ans['bracelets']=(ans['necklaces']+ans['symmetric'])//2%M
print(json.dumps(ans))
Path(__file__).with_suffix('.json').write_text(json.dumps(ans))
