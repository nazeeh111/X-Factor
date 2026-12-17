from collections import Counter,deque
from itertools import combinations
E=[tuple(map(int,s.split())) for s in open("support/ports.txt")]
V=range(41)
assert len(E)==len(set(E))==82 and all(0<=u<v<41 for u,v in E)
def matrix(L):
    N=[set() for x in V]
    for u,v in L:
        N[u].add(v)
        N[v].add(u)
    M=[]
    for s in V:
        D=[99]*41
        D[s]=0
        Q=deque([s])
        while Q:
            x=Q.popleft()
            for y in N[x]:
                if D[y]==99:
                    D[y]=D[x]+1
                    Q.append(y)
        M.append(D)
    return N,M
N,M=matrix(E)
assert set(map(len,N))=={4}
dist=Counter(M[i][j] for i,j in combinations(V,2))
print("reference unordered distances",sorted(dist.items()))
assert max(dist)==3
stats=Counter()
profiles=[]
for k,(u,v) in enumerate(E):
    _,B=matrix(E[:k]+E[k+1:])
    lost=[(a,b) for a,b in combinations(V,2) if B[a][b]>3]
    stats[len(lost)]+=1
    profiles.append(len(lost))
print("one loss inaccessible pairs",sorted(stats.items()))
print("vertex signatures", Counter(tuple(sorted(profiles[k] for k,e in enumerate(E) if v in e)) for v in V))
