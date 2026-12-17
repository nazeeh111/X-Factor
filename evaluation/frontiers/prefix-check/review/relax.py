"""A consistent table of scalar pairwise width tests. No actual hypercube path is inferred."""
from itertools import combinations,product
from collections import Counter
from time import process_time

# Endpoint words 0 and 15, both even. Every zero-side layer has 111 vertices,
# including 56 even vertices. Its one-side mate has 110, including 55 even.
x = (25,25,25,25,24,24,24,24,24)
L = (0,50,50,50,52,51,50,49,48)+(48,)*8  # Orland et al. v3, App. D.1
N = range(9)
T = [[0 if i==j else 12 for j in N] for i in N]
for i,j in ((0,1),(1,2),(2,3),(3,0),(0,2),(1,3)):
    T[i][j]=13
for j,tail in enumerate(((0,2),(1,3),(0,2),(1,3),(2,3)),4):
    for i in range(4):
        if i in tail: T[i][j]=13
        else: T[j][i]=13
for i in range(4):
    j=next(k for k in range(4,9) if T[i][k]==13)
    T[i][j]=11
assert sum(x)==220 and min(x)==24
assert all(sum(row)==98 for row in T)
print("Widths",x)
print("T[i,j] counts direction j in the zero side of cut i")
for row in T: print(*row)

def p(i,a):
    return sum((v>>i)&1==a for v in (0,15))

for i in N:
    assert 2*(111-98)==x[i]+p(i,0)
    assert 2*(110-(220-x[i]-98))==x[i]+p(i,1)
    assert sum(x[i]-T[j][i] for j in N if j!=i)%2==0

hist = Counter()
for i,j in combinations(N,2):
    # Counts in the four cells of the i,j split, indexed by (bit i,bit j).
    orders = {(0,0):56,(0,1):55,(1,0):55,(1,1):55}
    plus = {(0,0):28,(0,1):28,(1,0):28,(1,1):27}
    ends = Counter(((v>>i)&1,(v>>j)&1) for v in (0,15))
    wj = [T[i][j],x[j]-T[i][j]]
    wi = [T[j][i],x[i]-T[j][i]]
    # Signed counts of crossing endpoints on the zero side of each cut.
    r0 = wj[0]%2
    s0 = -ends[0,0]-r0
    r = [r0,2-p(j,0)-r0]
    s = [s0,2-p(i,0)-s0]
    for w,signed in zip(wj+wi,r+s):
        assert 0<=w<=55 and abs(signed)<=w and not (w-signed)%2
    edges = {}
    for a,b in product((0,1),repeat=2):
        v = orders[a,b]
        n = ends[a,b]+wj[a]+wi[b]
        assert n%2==0
        k = n//2
        e = v-k
        assert 1<=k<=16 and 0<=e<=L[k]
        assert 2*(2*plus[a,b]-v)==ends[a,b]+(-1)**b*r[a]+(-1)**a*s[b]
        assert v>=3*k # room for k components without any tiny ones
        edges[a,b]=e
        hist[k,e]+=1
    assert sum(edges.values())+x[i]+x[j]==220
    for z in (0,1):
        assert edges[z,0]+edges[z,1]+wj[z] == (98 if z==0 else 122-x[i])
        assert edges[0,z]+edges[1,z]+wi[z] == (98 if z==0 else 122-x[j])
print("All 36 pairs passed. Counts by (Q7 components,edges)",dict(sorted(hist.items())))
print("The tested scalar equalities and published Q7 caps alone admit this table.")
print("This is no claim of joint realizability or of a 220-edge path.")
print("CPU seconds",round(process_time(),4))
