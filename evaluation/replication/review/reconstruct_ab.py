from fractions import Fraction as F
from math import gcd,lcm
from itertools import combinations,product
import json

def data(i):
    return json.loads(next(s for s in open(f"R0{i}.1.txt") if s.startswith("{")))

def eg(a,b):
    if b==0:
        return abs(a),1 if a>=0 else -1,0
    g,s,t=eg(b,a%b)
    return g,t,s-(a//b)*t

def graph(edges,n):
    L=[[0]*n for _ in range(n)]
    for u,v in edges:
        for i,j in [(u,v),(v,u)]:
            if i:
                L[i-1][i-1]+=1
                if j:
                    L[i-1][j-1]-=1
    M=[[F(a) for a in row]+[F(int(i==j)) for j in range(n)] for i,row in enumerate(L)]
    det=1
    for i,r in enumerate(M):
        p=r[i]
        assert p
        det*=p
        M[i]=[v/p for v in r]
        for j,t in enumerate(M):
            if j!=i:
                M[j]=[x-t[i]*y for x,y in zip(t,M[i])]
    inv=[[F(0)]*n]+[r[n:] for r in M]
    result={}
    for u,v in combinations(range(n+1),2):
        ab=[x-y for x,y in zip(inv[u],inv[v])]
        k=lcm(*(v.denominator for v in ab))
        result[(u,v)]=(k,[int(x*k) for x in ab])
    return L,inv,int(det),result

def laplacian(inp):
    A,B,C=inp["A"],inp["B"],inp["C"]
    local=graph(A,4)[-1][tuple(inp['local'])][0]
    for revision in (False,True):
        L,inv,volume,pairs=graph(A+B+C+([[8,9]] if revision else []),12)
        p=[k for k,f in pairs.values()]
        exponent=lcm(*p)
        peak=max(p)
        ties=[pair for pair,(k,f) in pairs.items() if k==peak]
        u,v=ties[0]
        k,f=pairs[(u,v)]
        solve=lambda vec:[sum(a*b for a,b in zip(row,vec)) for row in L]
        assert solve(f)==[k*((j==u)-(j==v)) for j in range(1,13)]
        g=k
        coeff=[]
        for x in f:
            g,s,t=eg(g,x)
            coeff=[s*c for c in coeff]+[t]
        assert g==1
        z=[sum(j*h for j,h in zip(row,coeff))*exponent for row in inv[1:]]
        if exponent!=peak:
            print("requires blockwise adaptation",peak,exponent)
            blocks=(range(1,5),range(5,8),range(8,13))
            participating={i for block in blocks if u in block or v in block for i in block}
            z=[sum(j*h for j,h in zip(row,coeff))*peak if i in participating else 0 for i,row in enumerate(inv[1:],1)]
        assert all(x.denominator==1 for x in z)
        y=[int(x)%peak for x in z]
        assert not any(x%peak for x in solve(y))
        assert gcd(peak,([0]+y)[u]-([0]+y)[v])==1
        print("ties",ties)
        print(json.dumps(dict(local=local,probe=pairs[tuple(inp['probe'])][0],volume=volume,exponent=exponent,peak=peak,ties=len(ties),spectrum=[[t,p.count(t)] for t in sorted(set(p))],pair=[u,v],period=k,fire=f,modulus=k,potential=y)))
laplacian(data(1))

def alias(inp):
    (e0,e1),(b0,b1),(p0,p1),nulls,(c0,c1)=[inp[k] for k in ['epoch','second','period','nulls','campaign']]
    lo=(b0-e1+p1-1)//p1
    hi=(b1-e0)//p0
    print('span',lo,hi)
    for revision in (False,True):
        if revision:
            nulls[-1]=[366354,366381]
        survive=[]
        possible=[]
        guaranteed=[]
        for n in range(lo,hi+1):
            constraints=[(1,0,e0,e1),(0,1,b0,b1),(-1,1,p0*n,p1*n)]
            box=list(product([e0,e1],[b0,b1]))
            def bounds(j):
                sides=[(n-j)*e+j*b for e,b in box]
                return min(sides),max(sides)
            forbidden=[]
            for x,y in nulls:
                for j in range(n+1):
                    a,b=bounds(j)
                    if a<=n*y and b>=n*x:
                        forbidden.append((n-j,j,x*n,y*n))
            lines=[(u,v,w) for u,v,m,M in constraints+forbidden for w in (m,M)]
            cells={}
            for (u,v,w),(U,V,W) in combinations(lines,2):
                D=u*V-U*v
                if not D:
                    continue
                e,b=F(w*V-v*W,D),F(u*W-U*w,D)
                if not all(m<=a*e+c*b<=M for a,c,m,M in constraints):
                    continue
                if any(m<a*e+c*b<M for a,c,m,M in forbidden):
                    continue
                key=tuple(a*e+c*b<=m for a,c,m,M in forbidden)
                cells.setdefault(key,set()).add((e,b))
            if not cells:
                continue
            survive.append(n)
            points=set.union(*cells.values())
            if n==13:
                print('control',min(-e+14*b for e,b in points))
            if n==22:
                period=[b-e for e,b in points]
                print("period",min(period),max(period))
                f=lambda e,b:-e+3*b
                intervals=sorted((min(f(*pt) for pt in cell),max(f(*pt) for pt in cell)) for cell in cells.values())
                print("forecast",intervals)
                print("first, last",[(float(e),float(b)) for e,b in points if f(e,b) in [intervals[0][0],max(h for l,h in intervals)]])
            indices=[j for j in range(1,(c1-e0)//p0+1) if bounds(j)[0]<=c1*n and bounds(j)[1]>=c0*n]
            assert len(indices)<=1
            if indices:
                j=indices[0]
                ranges=[(min((n-j)*e+j*b for e,b in cell),max((n-j)*e+j*b for e,b in cell)) for cell in cells.values()]
                if any(x<=c1*n and y>=c0*n for x,y in ranges):
                    possible.append(n)
                if all(c0*n<=x<=y<=c1*n for x,y in ranges):
                    guaranteed.append(n)
        print(json.dumps(dict(survive=survive,possible=possible,guaranteed=guaranteed)))
alias(data(2))
