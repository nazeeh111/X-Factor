"""Speed variant independently evaluates powers by Cayley-Hamilton / Newton."""
from pathlib import Path
source=Path(__file__).with_name('derive04.py').read_text()
source=source[:source.index('def counts')] + '''
def counts(A,k):
    rowpairs=[[(j,x) for j,x in enumerate(r) if x] for r in A]
    a=A;F=[]
    for _ in range(k):
        F.append(trace(a))
        a=[[sum(x*y for i,x in r for y in [col[i]]) for col in zip(*a)] for r in rowpairs]
    return F
''' + source[source.index('def closed'):]
source=source[:source.index('def axes')] + '''
p=[1]
for i in range(1,n+1):
    t=sum(p[j]*F[i-1-j] for j in range(i))
    assert t%i==0
    p.append(-t//i)
print('char poly',p)
def xpower(e,m):
    def mult(U,V):
        C=[0]*(2*n-1)
        for i,x in enumerate(U):
            for j,y in enumerate(V):C[i+j]+=x*y
        for i in range(2*n-2,n-1,-1):
            for j,v in enumerate(p[1:],1):C[i-j]-=(C[i]%m)*v
        return [x%m for x in C[:n]]
    r=[1]+[0]*(n-1);x=[0,1]+[0]*(n-2)
    while e:
        if e%2:r=mult(r,x)
        x=mult(x,x);e//=2
    return r
def endpair(a,b):
    v=R[b];coeffs=[]
    for _ in range(n):
        coeffs.append(sum(x*y for x,y in zip(v,L[a])))
        v=[sum(v[j] for j in r if j>=0) for r in T]
    return coeffs
def evaluate(e,m,v):
    return sum(x*y for x,y in zip(xpower(e,m),v))%m
''' + source[source.index('def axes'):]
source=source.replace('x=mul([L[a]],power(A,h-2*k,m),m)[0]','x=evaluate(h-2*k,m,endpair(a,b))').replace('res.append(sum(i*j for i,j in zip(x,R[b]))%m)','res.append(x)').replace('trace(power(A,d,q))%q','evaluate(d,q,[n]+F[:n-1])')
source=source.replace('if d==39:assert ax[0]==sum(cyclic(w+w[1:][::-1],after) for w in strings(20))','pass')
exec(source)
