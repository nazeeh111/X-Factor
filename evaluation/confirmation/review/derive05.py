"""Independent R05 check. Basic feasible measures and exact primal-dual checks."""
from fractions import Fraction as Q
from pathlib import Path
from math import comb,lcm
from itertools import combinations
import json
data=json.loads(next(x for x in (Path(__file__).parent/'../confirmation/R05.txt').read_text().splitlines() if x.startswith('{"bands"')))
mu=data['original'][1]
def central(m):return [sum(comb(i,j)*m[j]*(-mu)**(i-j) for j in range(i+1)) for i in range(len(m))]
a,b=[central([Q(x,data['divisor']) for x in r]) for r in zip(*data['corrected'])]
old=central(data['original'])
v=old[2]
gap=a[4]-v*v-abs(b[4])
print(a,b,old,gap)
assert gap-max((a[3]+z*b[3])**2/v for z in [-1,1])>0
def solve(A,Y):
    B=[[Q(x) for x in r]+[Q(y)] for r,y in zip(A,Y)]
    for i in range(len(B)):
        j=next((j for j in range(i,len(B)) if B[j][i]),None)
        if j is None:return
        B[i],B[j]=B[j],B[i]
        B[i]=[x/B[i][i] for x in B[i]]
        for j in range(len(B)):
            if j!=i and B[j][i]:
                B[j]=[x-y*B[j][i] for x,y in zip(B[j],B[i])]
    return [r[-1] for r in B]
def measures(nodes):
    for z0 in (None,-1,1):
        for s in combinations(nodes,4 if z0 is None else 5):
            W=solve([[x**i for x in s]+([-b[i]] if z0 is None else []) for i in range(5)],[a[i]+(z0 or 0)*b[i] for i in range(5)])
            if W:
                z=W.pop() if z0 is None else Q(z0)
                if min(W)>=0 and abs(z)<=1:
                    H=sum(w for x,w in zip(s,W) if x>0)
                    yield H,z,s,W
def dual(s,z,interior=()):
    rows=[[x**i for i in range(5)] for x in s]
    rhs=[int(x>0) for x in s]
    for x in interior:
        rows.append([0]+[i*x**(i-1) for i in range(1,5)])
        rhs.append(0)
    if len(rows)==4 and abs(z)<1:rows.append(b);rhs.append(0)
    if len(rows)==5:return solve(rows,rhs)
def rational(x):return [x.numerator,x.denominator]
def integral(C):
    D=lcm(*(x.denominator for x in C))
    return [int(x*D) for x in C]+[D]
def ordinary(C):
    return [sum(C[i]*comb(i,j)*(-mu)**(i-j) for i in range(j,5)) for j in range(5)]
if __name__=='__main__':
    nodes=list(range(-6,-1))+list(range(2,7))
    ms=list(measures(nodes))
    for side in (min,max):
        for filt in (False,True):
            H,z,s,W=side(m for m in ms if not filt or abs(m[1])==1)
            print(side.__name__,filt,H,float(H),z,s,W)
            for mid in [[],[x for x in s if abs(x) not in (2,6)]]:
                C=dual(s,z,mid)
                if C:print('candidate',C,integral(ordinary(C)),sum(x*y for x,y in zip(C,b)))
