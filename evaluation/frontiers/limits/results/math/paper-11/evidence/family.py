"""Directly check the alignment of the 342-term rows and a small-prime consequence."""
from pathlib import Path

def ints(s):
    return set(map(int,s.split()))
P=ints(Path("support/engelsma.txt").read_text())
rows=[ints(s) for s in Path("support/optimal342.txt").read_text().splitlines() if s.strip()]
assert len(rows)==16 and len(P)==343
def align(A):
    assert len(A)==342 and all(x%2==0 for x in A)
    choices=({x+2 for x in A},{2330-x for x in A})
    return max(choices,key=lambda C:len(P&C))
Q=[align(A) for A in rows]
assert len({tuple(sorted(A)) for A in Q})==8
costs=[len(A-P) for A in Q]
print("row distances from P",costs,"maximum",max(costs))
union=P.union(*Q)
print("union size",len(union),"extra",sorted(union-P))
R={x//2 for x in P}
for qmax in [43,47,53]:
    U=set(range(0,1172))
    F=[]
    for q in range(3,qmax+1):
        if any(q%i==0 for i in range(2,q)):continue
        f=set(range(q))-{x%q for x in R}
        assert len(f)==1
        r=f.pop()
        F.append((q,r))
        U={x for x in U if x%q!=r}
    assert {x//2 for x in union}<=U
    print("primes through",qmax,"extra in [0,1171]",len(U-R),"extra in [4,1171]",len((U-R)&set(range(4,1172))))
    print("half residues",F)
    print("normalized diameter 2334 omissions",[(q,2*(1171-r)%q) for q,r in F])
    assert {4,6,1170,1171}<=U
