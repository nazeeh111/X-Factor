"""Independent breadth-first checks and all degree-preserving two-loss insertions."""
from collections import Counter, deque
from itertools import combinations
from pathlib import Path

def check_graph(order, edges):
    adj = [set() for _ in range(order)]
    for a,b in edges:
        if not (0 <= a < b < order) or b in adj[a]:
            raise ValueError("bad edge", a, b)
        adj[a].add(b)
        adj[b].add(a)
    if any(len(row)!=4 for row in adj):
        raise ValueError("degrees")
    return adj

def distances(adj):
    hist = Counter()
    far = []
    for a in range(len(adj)):
        dist = {a:0}
        queue = deque([a])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        for b in range(a+1,len(adj)):
            d = dist.get(b, float("inf"))
            hist[d] += 1
            if d>3:
                far.append((a,b,d))
    return dict(sorted(hist.items())), far

def main():
    source = Path("support/ports.txt")
    edges = [tuple(sorted(map(int,line.split()))) for line in source.read_text().splitlines()]
    hist,far = distances(check_graph(41,edges))
    if far:
        raise ValueError("reference exceeds diameter three")
    print("Reference pair counts by distance",hist)
    valid = 0
    best = None
    ties = 0
    for e,f in combinations(edges,2):
        ends = set(e+f)
        if len(ends)!=4:
            continue
        trial = (set(edges)-{e,f}) | {(u,41) for u in ends}
        hist,far = distances(check_graph(42,trial))
        valid += 1
        if best is None or len(far)<best[0]:
            best = (len(far), e, f, hist, far)
            ties = 1
        elif len(far)==best[0]:
            ties += 1
    print("Two-loss regular insertions",valid)
    print("Minimum far pairs, deleted edges, distance counts, far pairs",best)
    print("Number attaining this minimum",ties)

if __name__ == "__main__":
    main()
