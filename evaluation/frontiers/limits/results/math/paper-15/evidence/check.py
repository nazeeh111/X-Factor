from pathlib import Path
from collections import Counter

primes=[p for p in range(2,344) if all(p%i for i in range(2,p))]
P=list(map(int, Path('support/engelsma.txt').read_text().split()))
assert P==sorted(set(P)) and (len(P),P[0],P[-1])==(343,0,2340)
def check(A):
    return [p for p in primes if len({a%p for a in A})==p]
assert not check(P)
rows=[list(map(int,line.split())) for line in Path('support/optimal342.txt').read_text().splitlines() if line.strip()]
assert len(rows)==len(set(map(tuple,rows)))==16
for A in rows:
    assert A==sorted(set(A)) and (len(A),A[0],A[-1])==(342,0,2328)
    assert not check(A)
    for d in (2334,2336,2338):
        for x in (d,2328-d):
            assert check(A+[x])
            if d==2334: assert 5 in check(A+[x])
print("Checked",len(P),"points of diameter",P[-1],"and",len(rows),"rows with all endpoint extensions.")
if __name__=='__main__':
    for p in primes:
        c=Counter(a%p for a in P)
        m=set(range(p))-set(c)
        if p<110:print(p,"missing",len(m),sorted(m),"min freq",min(c.values()),"max freq",max(c.values()))
    for b in (12,13,14,15,16,18,20,22,24,26,30):
        forced=[p for p in primes if len({a%p for a in P})==p-1 and min(Counter(a%p for a in P).values())>b]
        l=P[-1-b]-2338
        h=P[b]+2338
        U=[x for x in range(l,h+1) if x not in P and all(x%p in {a%p for a in P} for p in forced)]
        M=[(p, set(range(p))-{a%p for a in P}) for p in primes if p not in forced]
        M=[(p,m) for p,m in M if m<=set(x%p for x in U)]
        print(b,forced,l,h,len(U),len(M),M[-1][0])
        if b==13:
            print(U)
            for p,m in M:
                print(p,sorted(m),[(x,x%p) for x in U if x%p in m])
