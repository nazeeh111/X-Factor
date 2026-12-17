# Short repairs of the 41-vertex fabric

## Reference and first search

I use the supplied simple graph G with exactly the labels in support/ports.txt. The breadth-first checks in evidence/reference.py count unordered pairs at distances 1, 2 and 3 as 82, 243 and 495. The file has 41 vertices, all of degree four. For an upgrade with two lost edges, both losses must be disjoint, and the only additions join the four resulting endpoints to vertex 41. I checked all 3,075 possibilities. The best loses (6,12) and (16,20). Its unordered distance counts at 1 through 4 are 84, 246, 525 and 6. The six exceptions are (10,12), (12,14), (10,20), (20,30), (0,41) and (26,41). Thus this limited search produces a near miss on the supplied graph. The prior lead in the question concerns a larger family of inputs.

## Exhaustive method for more losses

Fix **any** injection into a qualifying 42-vertex graph. Relabel the image by the supplied labels and the remaining vertex by z=41. Because degree at most three at a root would allow only 40 vertices in its three-ball, every vertex has degree four. Let D be exactly the set of lost edges in G, with k=|D|. Start with G minus D and an isolated z. Only z and X, the set of distinct endpoints of D, have free degree. Every addition must have both endpoints there. Forbid all edges of G, including the losses, as additions. This is exact because the loss set is defined by the final graph. Exactly k+2 additions are needed. In particular four distinct vertices of X need a link to z, so k starts at two.

The C++ computation (evidence/upgrade.cpp) generates increasing lists of k distinct edge indices. It counts every list and checks against the binomial coefficient. No assumption of a matching or a symmetry of G is used.

### Necessary conditions before adding edges

Use closed neighborhoods in G. Let R be the union of the closed neighborhoods of all endpoint occurrences in D. Let C consist of vertices lying in at least two such neighborhoods, counting repeated occurrences of the same endpoint. For an individual edge with ends u,v the union and intersection are stored. When including this edge in a prefix, add to C its intersection and the intersection of its union with the previous R. The set of vertices losing at least two links is maintained separately.

Consider each oriented loss uv for which u loses just one link. Put F=G-uv. The unique addition incident with u, say ub, is constrained as follows.

* For each x adjacent to u in F with x outside C, take every y adjacent to v in F with distance from x greater than three in F and y outside X. Both x and y are fixed vertices with no additions, and u is the sole neighbor of x in X. A path of length at most three would have to use an addition, since the retained graph is contained in F. The two end edges must be retained, so the middle edge must be ub with b in X adjacent to y in G. Intersect these requirements over all such x and y.
* For every old vertex t outside R at distance greater than three from u in F, a new path of length at most three from u to t must start with an addition. Indeed the last two edges, when present, must be retained since neither t nor any of its old neighbors has a free degree. Thus b belongs to X and is in the old closed two-ball of t.

When either rule imposes a requirement, b cannot be z and must belong to X outside the old closed neighborhood of u. An empty intersection excludes D. The number of distinct endpoints remaining eligible for z must be at least four. Ignoring additional constraints for multiple losses at a vertex weakens these tests safely.

### Completion proof

In a partial graph H including z let Y be the vertices still below degree four. If Y is empty, directly test every radius-three ball. Otherwise set d(x) to the distance in H from x to Y, capped at three. For each pair x,y at distance greater than three in H a successful path would need at least one further edge. Its prefix before the first further edge and suffix after the last have lengths at least d(x) and d(y). Thus a sum greater than two excludes a completion. At sum two exactly one new edge must join closest vertices of Y for the two endpoints. The code checks these pairs from an endpoint with positive d, which always exists when the sum is at least two. It forms distance-two balls explicitly and obtains distance-three balls by one more neighborhood union.

For a sum-two constraint, enumerate every allowed link between those closest sets, excluding loops, existing links and edges of G. An empty list eliminates the branch. Branch on a smallest such list when present. Otherwise take the first vertex in Y and try every allowed incident link into Y. All successful completions contain a link from the chosen list in either case. Adding that link reduces total free degree by two. Recursion therefore covers every completion, possibly with repeats. A positive leaf would stop the search and print the full graph.

### Reproduction

From a fresh directory with support/ and evidence/ use one thread and ordinary C++17 and Python 3.

```
mkdir -p build
python3 -B -S evidence/reference.py
c++ -O3 -std=c++17 evidence/upgrade.cpp -o build/upgrade
./build/upgrade 2 6 < support/ports.txt
```
