"""Independent R06 checker. Explicitly enumerate physical states before encoding."""
import json, functools
from pathlib import Path
data=json.loads(next(x for x in (Path(__file__).parent/'../confirmation/R06.txt').read_text().splitlines() if x.startswith('{"n"')))
n, moves, mark, prior, spot, stock = [data[x] for x in ('n','moves','marks','prior','spot','inherited')]
start=frozenset((p,l,0) for l in range(2) for p in prior[l])
def full(l):
    t=[10**9]*n;t[0]=0
    for _ in range(n):
        for p in range(n):
            t[p]=min(t[p],min(c+t[(p+v[l])%n] for c,*v in moves))
    return max(t[p] for p in prior[l])
def paths(p,l,k,m,c,e):
    if k==-1:
        yield p,c,e
        return
    j,*u=stock[k]
    q=(p+moves[j][l+1])%n
    C=c+moves[j][0]
    yield from paths(q,l,u[mark[q]],m+1,C,e)
    if not e and q==spot:
        assert mark[q]==1
        yield from paths(q,l,u[0],m+1,C,m+1)
perfect=[];errors=[]
for p,l,_ in sorted(start):
    for q,c,e in paths(p,l,len(stock)-1,0,0,None):
        if not e:perfect.append((q,c))
        elif q:errors.append([l,p,e,q])
ans={'full':[full(l) for l in range(2)],'stock':-1 if any(p for p,c in perfect) else max(c for p,c in perfect),
    'exposed':len(set(tuple(x[:2]) for x in errors)),'failure':errors[-1]}
print('errors',errors,'partial',ans,flush=True)
def terminal(B):return all(p==0 for p,l,e in B)
def mask(B):return sum(1<<(p+n*l+2*n*e) for p,l,e in B)
@functools.cache
def after(B,j):
    C=[set(),set()]
    for p,l,e in B:
        q=(p+moves[j][1+l])%n
        C[mark[q]].add((q,l,e))
        if q==spot and e==0:
            C[0].add((q,l,1))
    return tuple(sorted((frozenset(s) for s in C if s),key=len,reverse=True))
@functools.cache
def can(B,b):
    if terminal(B):return b>=0
    return any(b>=c and all(can(T,b-c) for T in after(B,j)) for j,(c,*_) in enumerate(moves))
@functools.cache
def price(B):
    return next(b for b in range(101) if can(B,b))
def openprice(B,j):
    return moves[j][0]+max(price(T) for T in after(B,j))
policy={}
def synth(B):
    if terminal(B) or mask(B) in policy:return
    j=next(j for j in range(len(moves)) if openprice(B,j)==price(B))
    policy[mask(B)]=j
    for T in after(B,j):synth(T)
refute={}
def reject(B,b):
    if refute.get(mask(B),-1)>=b:return
    assert not can(B,b)
    refute[mask(B)]=b
    for j,(c,*_) in enumerate(moves):
        if b<c:continue
        bad=[T for T in after(B,j) if not can(T,b-c)]
        assert bad
        reject(max(bad,key=lambda T:(refute.get(mask(T),-1),len(T))),b-c)
perfect_start=frozenset((p,l,1) for p,l,_ in start)
ans['original']=price(perfect_start)
ans['opening']=[openprice(start,j) for j in range(len(moves))]
ans['bill']=ans['lower']=price(start)
print('costs',ans,'search',can.cache_info(),after.cache_info(),flush=True)
synth(start)
reject(start,price(start)-1)
ans['policy']=[list(k) for k in sorted(policy.items())]
ans['refute']=[list(k) for k in sorted(refute.items())]
print('policy/refute/bytes',len(policy),len(refute),len(json.dumps(ans)))
assert max(len(policy),len(refute))<=512 and len(json.dumps(ans))<=32768
Path(__file__).with_suffix('.json').write_text(json.dumps(ans))
