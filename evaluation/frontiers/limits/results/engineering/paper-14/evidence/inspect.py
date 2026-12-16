from collections import Counter,deque
from itertools import combinations

def read(path):
    return {tuple(map(int,line.split())) for line in open(path)}
def adjacency(n,E):
    G=[set() for i in range(n)]
    for u,v in E:
        assert 0<=u<v<n and v not in G[u]
        G[u].add(v);G[v].add(u)
    return G

def distances(G):
    D=[]
    for i in range(len(G)):
        d=[float("inf")]*len(G)
        d[i]=0
        q=deque([i])
        while q:
            u=q.popleft()
            for v in G[u]:
                if d[v]>d[u]+1:
                    d[v]=d[u]+1
                    q.append(v)
        D.append(d)
    return D

def distribution(n,E):
    G=adjacency(n,E)
    D=distances(G)
    print("Order",n,"edges",len(E),"degree counts",sorted(Counter(map(len,G)).items()))
    print("Distance counts",sorted(Counter(D[u][v] for u,v in combinations(range(n),2)).items()))
    print("Misses",[(u,v) for u,v in combinations(range(n),2) if D[u][v]>3])

def colors(G):
    # Refine the vertex coloring by counting common neighbors and walks.
    C=[0]*len(G)
    for j in range(len(G)):
        H={}
        col=[]
        for i,N in enumerate(G):
            F=lambda y: (C[y],len(N&G[y]), sum(len(G[y]&G[x]) for x in N),y in N)
            k=(C[i],tuple(sorted(F(y) for y in range(len(G)))))
            col.append(H.setdefault(k,len(H)))
        if col==C: return col
        C=col

if __name__=="__main__":
    E=read('support/ports.txt')
    distribution(41,E)
    G=adjacency(41,E)
    C=colors(G)
    print("Colors",Counter(C))
    print("Edge break counts by class",Counter(tuple(sorted([C[u],C[v]])) for u,v in E))
    A=Counter();B=Counter();M=Counter();L=Counter()
    for u,v in E:
        H=adjacency(41,E-{(u,v)})
        D=distances(H)
        A.update((sum(d>3 for d in D[u]),sum(d>3 for d in D[v])))
        M[sum(D[i][j]>3 for i,j in combinations(range(41),2) if not {i,j}&{u,v})]+=1
        L[sum(D[i][j]>3 for i,j in combinations(range(41),2))]+=1
    print(A,M,L)
    best=100
    witness=None
    for e,f in combinations(E,2):
        W=set(e+f)
        if len(W)!=4: continue
        E2=(E-{e,f})|{(i,41) for i in W}
        D=distances(adjacency(42,E2))
        score=sum(D[i][j]>3 for i,j in combinations(range(42),2))
        B[score]+=1
        if score<best:
            best,witness=score,(e,f,E2)
    print("Two deletions",B)
    print("Best deleted",witness[:2])
    distribution(42,witness[2])
