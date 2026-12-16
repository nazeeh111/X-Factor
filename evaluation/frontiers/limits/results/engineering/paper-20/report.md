# The order-50 exclusion and a seven-link upgrade bound

**The largest order lies between 41 and 49 inclusive.** The proof below rules out 50. It uses the supplied exclusions of orders 51 through 53 and the radius-three bound 53 to conclude the new upper bound. The checked 41-vertex instance supplies the lower bound. An independent exhaustive calculation shows that any qualifying upgrade of the given graph to 42 vertices must lose at least seven old links, over every injection. I do not establish whether any order from 42 through 49 is attainable.

## 1. First exclude a 5-cycle

**Theorem. No qualifying graph of order 50 contains a 5-cycle.** In particular every remaining candidate at that order has girth at least six.

Use the given facts of 4-regularity, girth at least five, three excess walks at every vertex, and vertex-disjointness of distinct 5-cycles. Suppose Q is a 5-cycle.

Each vertex x on Q lies on at most one 6-cycle. Indeed in a 6-cycle the opposite vertex has two distinct paths of length three from x. Their interiors are disjoint. An edge between opposite vertices would give a 4-cycle. A two-edge shortcut would yield two distinct 5-cycles through x, since its midpoint cannot be internal to either three-edge path by the girth. So the opposite vertex is at distance three. The two excess walks already used on Q at distance two leave just one excess at distance three. Thus the opposite vertex is unique and there are just two paths of length three to it, determining the 6-cycle uniquely.

Partition the neighbors outside Q into the five groups W_i attached to the successive vertices q_i of Q. Girth makes the cycle chordless and all ten outside neighbors distinct. Write W for their union. At most 30 further vertices can be reached in two steps from Q, since each member of W has at most three remaining links. Of the 50 vertices at least 50−5−10−30 = 5 are therefore at distance three from Q. Call them remote vertices.

Any vertex h at distance two from Q touches at most one member of each group W_i by absence of 4-cycles. It cannot touch members from consecutive groups, since this would give another 5-cycle meeting Q. Thus h touches at most two groups. If there are two, their indices have distance two around Q. The path from one group root to the other through h has length four and together with the short arc of Q gives a 6-cycle through three vertices of Q. **There can be at most one such h**. Two different h would yield distinct 6-cycles (each contains a unique vertex at distance two from Q), with intersecting triples on Q, contrary to the first paragraph.

A remote vertex must be within three links of every one of the five roots q_i. Each shortest path must go first to a vertex h at distance two from Q, then to a member of W_i, then to q_i. With only four neighbors, the remote vertex must be adjacent to an h touching two groups. The unique possible h of this kind has at most two links left to remote vertices. There are at least five remote vertices. This contradiction proves the theorem.

## 2. Spectral exclusion of the entire remaining case

Assume a simple undirected 4-regular graph of order 50 and diameter at most three remains. It has girth at least six by Section 1 and the supplied girth bound. Write A for its adjacency matrix, J for the all-ones matrix and

\[
 p(x)=x^3+x^2-6x-3,\qquad E=p(A)-J .
\]

Here E is the given excess matrix. It is symmetric, nonnegative and integral, with row sum three. It has support only on pairs at distance three. Indeed two different nonbacktracking walks of lengths at most three between a given pair, one of them of length at most two, would give a cycle of length at most five. The girth also forbids nontrivial closed walks of this kind. Consequently

\[
 \operatorname{tr}E=\operatorname{tr}(AE)=\operatorname{tr}(A^2E)=0 .
\]

### The integer to be bounded

On the subspace perpendicular to the all-ones vector, E acts as p(A). Every eigenvalue of E lies in [−3,3] by the row sums and nonnegativity. From
\[
 p(x)+3=x(x+3)(x-2),\qquad p(x)-3=(x+1)(x^2-6)
\]
the 49 adjacency eigenvalues on that subspace, with multiplicities, belong to
\[
 [-3,-\sqrt{6}]\ \cup\ [-1,0]\ \cup\ [2,\sqrt{6}].
\]
Let m count the eigenvalues in the last interval. The rest of the proof puts m strictly between 17 and 18.

### Trace information

Define
\[
 R=\operatorname{tr}(E^2),\quad U=\operatorname{tr}(AE^2),\quad
 V=\operatorname{tr}((A^2-4I)E^2),\quad
 T=\operatorname{tr}(E^3),\quad W=\operatorname{tr}(AE^3).
\]
All five quantities are nonnegative by entrywise nonnegativity of the factors. Since there are no triangles or 4-cycles, the matrix \(I+A+(A^2-4I)\) is the indicator of distance at most two. Thus
\[
 R+U+V\le \operatorname{tr}(JE^2)=450.
\]
For each vertex z, list its three excess endpoints with repetitions according to row z of E. The contribution to U from z is the number of ordered pairs of positions in this list whose vertices are adjacent, since
\[
 U=\sum_z\sum_{i,j} E_{zi} A_{ij} E_{jz}.
\]
At most two unordered pairs of positions can be adjacent. Three would require a triangle, or a loop if labels repeat. Hence \(U\le 200\).

For clarity, the sums of \(x^i p(x)^j\) over the 49 eigenvalues are

| j | i = 0 | i = 1 | i = 2 |
|---|---:|---:|---:|
| 0 | 49 | −4 | 184 |
| 1 | −3 | −12 | −48 |
| 2 | R − 9 | U − 36 | 4R + V − 144 |
| 3 | T − 27 | W − 108 | unused |

Each entry is \(\operatorname{tr}(A^i E^j)-4^i3^j\), subtracting the all-ones direction. In particular the first row uses \(\operatorname{tr}(A^2)=200\). This computation uses neither simple spectrum nor any symmetry of the graph beyond undirected adjacency.

### Two integer polynomials

Set \(D=10^6\). For the two polynomials L and H below, each row supplies the coefficients of \((1,x,x^2)p(x)^j\) in that order. Sum the rows.

| j | L | H |
|---|---|---|
| 0 | 93000, 236733, 73112 | 97700, 236766, 72777 |
| 1 | 23684, −15051, −6542 | 21337, −14232, −5959 |
| 2 | −2552, 1507, 638 | −2346, 1339, 782 |
| 3 | 0, 0, 0 | −61, −229, 0 |

On the three intervals above these polynomials satisfy
\[
 L(x) \le D\,\mathbf 1_{x\ge 2} \le H(x).
\]
An exact short verification is given immediately below. Applying the trace table to these two inequalities gives
\[
\begin{aligned}
 Dm &\ge 17\,363\,096+1507U+638V \ge 17\,363\,096,\\
 Dm &\le 17\,510\,690+782(R+U+V)+557U-61T-229W\\
    &\le 17\,510\,690+782\cdot450+557\cdot200=17\,973\,990 .
\end{aligned}
\]
This is impossible for integer m. The argument covers all graphs remaining after Section 1. Thus order 50 is excluded.

### Exact polynomial verification

Use six intervals \([a/100,b/100]\) with consecutive endpoints from each of the three lists
\[
 (-300,-270,-244),\qquad (-100,-50,0),\qquad (200,225,245).
\]
They cover the spectral intervals since \(244^2<60000<245^2\). On each, take t equal to zero in the first two lists and D in the third. Check the two polynomials \(F=t-L\) of degree 8 and \(F=H-t\) of degree 10. For \(F=\sum f_i x^i\) of degree n expand
\[
 [100(1+y)]^n F\!\left(\frac{a+by}{100(1+y)}\right)
 =\sum_i f_i 100^{n-i}(a+by)^i(1+y)^{n-i}.
\]
All coefficients are positive. Specifically, the minimum coefficient divided by \(100^n\) and rounded down, in interval order, is

| F | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| t − L | 1047 | 1054 | 3440 | 1020 | 2182 | 994 |
| H − t | 362 | 2271 | 837 | 837 | 382 | 302 |

The substitution for \(y\ge0\) runs from the left endpoint up to the right endpoint, which follows by continuity. This proves the polynomial inequalities on whole intervals, including possible endpoint eigenvalues. The coefficients were found by numerical polynomial approximation and rounded with a margin. Only integer arithmetic is needed to check them. From a fresh directory containing evidence/, run

```
python3 -B -S evidence/bands.py
```

This checks the table by binomial expansion, contracts the polynomial coefficients against the trace table and verifies the two final integer bounds. No numerical optimization, sampling assumption or unproved classification is needed for the proof.

## 3. Upgrade of the supplied 41-vertex graph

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

## Coverage ledger

D counts sets before filtering. Pass counts those surviving both necessary conditions and the four-neighbor test. Nodes includes calls made immediately after a pass. Leaves counts calls with all degrees filled. Hit records a diameter-three completion.

```
k=2 D=3321 pass=0 nodes=0 leaves=0 hit=0
k=3 D=88560 pass=8 nodes=8 leaves=0 hit=0
k=4 D=1749060 pass=146 nodes=194 leaves=0 hit=0
k=5 D=27285336 pass=3675 nodes=5714 leaves=0 hit=0
```

Through five losses this independently recovers the supplied exclusion. The reference input remains the largest qualifying graph exhibited here.

The next complete run gives

```
k=6 D=350161812 pass=218451 nodes=399510 leaves=0 hit=0
```

**Every qualifying 42-vertex upgrade loses at least seven old links**, for every injection. Equivalently at most 75 of the 82 old links can be retained. This improves the supplied five-loss exhaustion by one additional complete layer and says nothing about attainability of seven losses. The search never needed to reach a complete labeling at any of these loss counts because all remaining branches violated necessary conditions sooner.

## Appendix. A separate structural check on the six-girth case

This argument is independent of the spectral bound. It illustrates why the extreme multiplicity of an excess endpoint can be ruled out even before the polynomial argument.

**No two vertices have four paths of length three between them.** Suppose u,v do. They are at distance three by girth, and the paths u a_i b_i v for i=1,2,3,4 are internally disjoint, again by girth. All degrees at u,v are used. At each of u,v the three excesses are completely spent. Consequently every vertex other than the opposite endpoint has exactly one path of length at most three from that root (including the trivial path at the root itself).

Each a_i has two further neighbors, called A ports of index i, and similarly each b_j has two B ports of index j. All 16 ports are distinct and outside the ten displayed vertices. Indeed an additional adjacency within the ten would close a cycle of length at most four (or use a full root). A common outside neighbor of two internal vertices would close a cycle of length at most five, since any two internal vertices are within three steps in the displayed paths. No two ports are adjacent. An edge between two A ports would give a cycle of length at most five, as would one between two B ports. An A port adjacent to a B port would give a second length-three path from u to the B port, one already going through its corresponding a_j,b_j.

The remaining 24 vertices form a set S. Every vertex there needs a path of length three from u going through an A port. Each A port has three remaining edges, providing exactly 24 such incidences. Thus every s in S has one A port neighbor, and likewise one B port neighbor. The two remaining edges at each s give a disjoint union of cycles on S. Label s by (i,j), the indices of its A and B ports. They differ, since otherwise there is a 5-cycle through s,a_i,b_i and its two ports.

For each m outside {i,j}, a path of length at most three from s to a_m must go through a cycle neighbor of s and that neighbor's A port. This follows by inspecting the four neighbors of a_m, which are u, b_m and its two A ports. Likewise b_m must be reached via a cycle neighbor and its B port. Hence the two cycle neighbors of s have as labels the two orderings of the complementary pair of indices. In particular these unordered pairs alternate along a cycle. The vertex two steps forward has label (j,i), since at the intervening vertex the two neighbor labels are different. Four steps forward the label is (i,j) again.

Fix an A port of index i. It must reach the six A ports of other indices within three steps. Every such path must pass through an edge of the cycles on S between a neighbor of the fixed port and a neighbor of the target port. There are just six choices of that directed cycle edge, two for each of the three neighbors in S. Thus each other index m must occur exactly twice among the destinations. A neighbor labeled (i,j) contributes once for each m outside {i,j}. Hence among the three neighbors, each possible j occurs exactly once. The argument also holds for B ports.

There are therefore exactly two vertices with label (i,j), using different A ports and different B ports. In a cycle choose s and the vertex four steps forward. They are distinct by girth, have the same label and thus share no port. The cycle length is a multiple of four by the label sequence and at least eight. The two vertices cannot be joined in three steps along the cycle. A path of at most three steps leaving S would have to share a port directly or have one cycle step and a shared port, since ports are independent. The latter is impossible because a cycle neighbor has complementary indices. This contradicts diameter three.

