"""Independent small-budget cross-check via bit sets in original coordinates."""
from pathlib import Path

def numbers(row):
    return [int(x) for x in row.split()]

primes = [p for p in range(2,344) if all(p%i for i in range(2,p))]
P = numbers(Path("support/engelsma.txt").read_text())
assert len(P)==len(set(P))==343 and min(P)==0 and max(P)==2340

def adm(X):
    return all(len({x%p for x in X})<p for p in primes)

assert adm(P) and not adm(P[:-1]+[2339])
rows = [numbers(r) for r in Path("support/optimal342.txt").read_text().splitlines() if r.strip()]
assert len({tuple(sorted(Y)) for Y in rows})==len(rows)==16
for Y in rows:
    assert min(Y)==0 and max(Y)==2328 and len(set(Y))==len(Y)==342 and adm(Y)
    for D in (2334,2336,2338):
        assert not adm(Y+[D]) and not adm(Y+[2328-D])

# Enumerate possible starts, including negative ones, by an intentionally
# loose bound. Each meets some member of P and P is contained in [0,2340].
B=13
P=set(P)
fixed={}
for p in primes:
    counts=[sum(x%p==a for x in P) for a in range(p)]
    opt=[a for a,c in enumerate(counts) if c<=B]
    if len(opt)==1:
        fixed[p]=opt[0]
assert max(fixed)==19
allowed={x for x in range(-2338,2340+2338+1) if all(x%p!=a for p,a in fixed.items())}
visits=0
windows=0
for L in sorted(allowed):
    if L>2340: break
    for D in (2334,2336,2338):
        R=L+D
        if R not in allowed: continue
        if sum(L<=x<=R for x in P)<343-B: continue
        X=sorted(x for x in allowed if L<=x<=R)
        def bits(pred):
            return sum(1<<i for i,x in enumerate(X) if pred(x))
        left=bits(lambda x: L<x<R-2328)
        right=bits(lambda x: L+2328<x<R)
        if not left or not right: continue
        windows+=1
        ref=bits(P.__contains__)
        ends=(1<<(len(X)-1))|1
        tables=[]
        for p in primes:
            if p in fixed: continue
            table=[0]*p
            for i,x in enumerate(X):
                table[x%p] |= 1<<i
            if all(table):
                tables.append([m for m in table if not m&ends])
        def walk(mask, index=0):
            global visits
            visits+=1
            if index==len(tables):
                raise RuntimeError('unexpected survivor')
            if any(not (mask & cls) for cls in tables[index]):
                walk(mask,index+1)
                return
            for cls in tables[index]:
                nxt=mask&~cls
                if (nxt&left and nxt&right and nxt.bit_count()>=343 and
                    (nxt&ref).bit_count()>=343-B):
                    walk(nxt,index+1)
                if nxt==mask:
                    break
        walk((1<<len(X))-1)
print('windows',windows,'calls',visits,'budget',B,'complete')
