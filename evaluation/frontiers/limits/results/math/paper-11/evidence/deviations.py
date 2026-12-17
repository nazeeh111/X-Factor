"""Test a proposed cap on the number of small primes whose old omitted class is occupied."""
from pathlib import Path
from itertools import combinations
import sys
P=[int(x)//2 for x in Path("support/engelsma.txt").read_text().split()]
B,lim=int(sys.argv[1]),int(sys.argv[2])
last=int(sys.argv[3]) if len(sys.argv)>3 else 1171
primes=[q for q in range(3,114) if all(q%i for i in range(2,q))]
R=sum(1<<x for x in P)
full=(1<<(last+1))-1
classes={}
for q in primes:
    F=set(range(q))-{x%q for x in P}
    assert len(F)==1
    f=F.pop()
    classes[q]=[sum(1<<v for v in range(r,last+1,q)) for r in [f]+[s for s in range(q) if s!=f]]
def dfs(U,C,k):
    if U.bit_count()<343 or (U&~R).bit_count()<=B:return False
    if k==len(C):return True
    return any(dfs(U&~m,C,k+1) for m in classes[C[k]][1:])
for h in range(lim+1):
    found=[]
    count=0
    for C in combinations(primes,h):
        U=full
        for q in primes:
            if q not in C:U&=~classes[q][0]
        count+=1
        if dfs(U,C,0):found.append(C)
    print("changed",h,"tested",count,"possible",len(found),found[:25])
