# Four links and three hops: excluding order 50

**Claims.** The largest order is between **41 and 49** inclusive, using the given exclusions at 51 through 53. Separately, every 42-vertex upgrade of the supplied labeled network loses at least **seven** original links under every injection. The upgrade bound does not assume that such a graph exists. No construction above 41 is claimed.

The upper-bound argument uses only the supplied premises and a short rational polynomial certificate. The much larger rewiring enumeration is independent of that argument. The supplied 41-vertex graph, the upper exclusions credited in the question to Feria-Purón, Miller and Pineda-Villavicencio, and the pretrial exhaustion through five losses are prior evidence. These results are compared to the specified background only. Broader priority has not been assessed.

## Plan for order 50

Assume a simple undirected graph of order 50, maximum degree four and diameter at most three. It is regular of degree four and has girth at least five by the given observations. At each vertex there are 53 nonbacktracking walks of lengths zero through three, yielding only three excess occurrences of endpoints. We first eliminate pentagons. Then we prove that no endpoint occurs three or more times. This last step is essential for the exact quadratic trace used below. We finish by showing that the counts of adjacency eigenvalues in two of the allowed intervals cannot both be integers.

## Order 50 cannot have a pentagon

Assume a graph of order 50 with maximum degree four and diameter at most three. Use the given regularity, girth at least five and vertex-disjointness of distinct pentagons. Suppose C is a pentagon.

**A vertex on C lies on at most one simple six-cycle.** Count the 53 nonbacktracking walks of lengths zero through three from the vertex, including the trivial walk. All 50 endpoints occur. Two endpoints already have two walks each along C of lengths two and three. After reserving one walk for every endpoint (the length-two walk for each of these two) and those two extra length-three walks, exactly one walk remains. Thus there is at most one unordered pair of distinct length-three walks ending together. This holds even if the remaining walk joins a previously doubled endpoint. Each simple six-cycle through the source gives a distinct such pair, by splitting at its antipode.

The ten exits X, the two neighbors off C of each of its five vertices, are all distinct and each has exactly one neighbor on C. Otherwise there is a triangle or quadrilateral. No two exits are adjacent, because this would give a triangle, quadrilateral, or another pentagon meeting C. Write Z for the remaining 35 vertices. Each exit sends three edges into Z.

Consider any two exits sharing a vertex z of Z. Their attachment sites on C must be distinct and nonadjacent. Equal sites give a quadrilateral and neighboring sites give another pentagon meeting C. There are at most two pairwise nonadjacent sites in C. Hence z can see at most two exits. If there are two, the two-edge arc on C between the sites completes a six-cycle through three vertices of C, the two exits and z. Two different such vertices z would yield distinct six-cycles sharing a vertex on C, since two three-element subsets of the five sites intersect. The preceding observation forbids this. There is therefore at most one z incident to two exits.

At least five vertices w of Z have no exit neighbor, since there are only thirty exit-to-Z links. Each w has to be within three of each site on C. Any such path must be w,z,x,c with z in Z, x an exit and c its unique site. Hence the at most four neighbors z of w must between them reach exits at all five sites. Some neighbor z must see two exits. This would force the single possible double-exit vertex to be adjacent to at least five different vertices w, exceeding degree four (indeed it has only two free links).

This contradiction excludes all pentagon cases with no symmetry or spectral assumption. We now assume girth at least six.

## Four parallel length-three paths are impossible

Assume the same order, degree and diameter, with girth at least six. No two vertices can be joined by four distinct length-three paths. Indeed any length-three path is geodesic since a shorter route would create a cycle of length at most five. Such paths have distinct first and distinct last internal vertices, or there is a quadrilateral. The internal vertices at different distances from the source cannot coincide either. In particular there are at most four paths. For contradiction suppose there are four and denote them by x,a_i,b_i,y for i=1,...,4. These ten vertices induce just the indicated edges since any two are within three in this subgraph. Their outside neighbors form disjoint two-element sets A_i at a_i and B_i at b_i. A common outside neighbor would make a cycle of length at most five. Write R for the remaining 24 vertices.

Every r in R needs a neighbor among the A_i to reach x, and one among the B_i to reach y. Each such distance-three path from x has to use an A_i as its second vertex after x, since the other possible second vertices b_i have no neighbors in R. The same holds for y with B_i. There are exactly 24 available links on each side, from eight outside vertices with three slots each. Hence all these links are used, each r has precisely one of each type, and it has two further neighbors within R. Write (i,j) for its pair of indices. We have i ≠ j since otherwise r, its two outside neighbors, a_i and b_i form a pentagon.

For a fixed r of type (i,j), let k,l be the two other indices. To reach a_k and a_l in at most three, r needs R neighbors with first indices k and l. Indeed routes via x need at least four steps, and among the ten core vertices only a_i and b_j are within two of r. The only other possible penultimate vertices are in A_k and A_l, accessible within two only via R neighbors. Applying the same argument to b_k and b_l forces the two R neighbors to have types (k,l) and (l,k). In particular the types along any walk through R alternate between the complementary unordered pairs. In two successive steps without retracing, the starting type becomes its reversal. Indeed an intermediate vertex of type (k,l) has one neighbor of each type (i,j) and (j,i).

Of the two vertices in A_k, r reaches one via its R neighbor of first index k. To reach the other in at most three it must use a path through its B_j neighbor and a different R vertex with first index k. To see this, the penultimate vertex cannot be a_k since this has distance three from r. It must be an R vertex of first index k within two of r. No R vertex reached by two steps inside R has first index k. Two steps through the A_i neighbor also cannot give first index k. This proves the assertion. Likewise l must be a first index of another R vertex sharing the B_j neighbor. Thus the three R neighbors of that B_j vertex have different first indices. Symmetrically the three at each A_i vertex have different second indices.

There are 24 vertices r and only 12 ordered types. Two distinct vertices of the same type cannot share an A or B neighbor by the preceding paragraph. They cannot be within three steps inside R by the type rule. A path between them of length three leaving R would have to include one shared-neighbor step of length two through an A or B vertex, preserving one index, and one R edge, changing to indices disjoint from both. There are no edges within the union of the A and B sets. Such a path cannot end at the same type. This contradicts the diameter bound.

## Exactly three paths are also impossible

Suppose x and y have exactly three length-three paths in girth at least six. Again write them as x,a_i,b_i,y. Let alpha and beta be the remaining neighbors at x and y. Write A_i and B_i for the two outside neighbors at a_i and b_i. The eight path vertices induce only the path edges. As before, all fourteen immediate outside vertices are distinct. Each has only one neighbor in the eight. The edge alpha-beta is absent, or there would be four paths.

Let U and V be the three further neighbors of alpha and beta respectively, excluding x and y. They all lie beyond these eight plus fourteen vertices. In fact alpha has distance at most four to any A_i or B_i via x and the path vertices, so adjacency is forbidden by girth. The same holds for beta.

To reach beta from x in at most three, the penultimate vertex must be in V (going via y would take four steps). The distance-two layer from x consists of the b_i, the A_i and U. Thus U and V meet at some z. They cannot have two common vertices by girth. There is no edge from U minus z to V minus z since it would close a pentagon via alpha,z,beta. Nor can a member of U minus z be adjacent to z since they share alpha.

Both vertices u of U minus z must reach y in three. Neither lies in its first two layers. The second layer of y consists of the a_i, the B_i and V. Such a u cannot be adjacent to an a_i, whose whole neighbor list is already specified. Nor can it be adjacent to V, as just shown. Thus each of these two vertices must be adjacent to some B_i vertex t. This gives two extra length-three walks from x, namely x,alpha,u,t, since there is already a walk x,a_i,b_i,t to each such t. Even if their endpoints coincide the two extra walks are different. The three walks to y already cost two excess units, so now the excess is at least four. This contradicts the permitted three.

Consequently in girth at least six all repeated pairs are joined by precisely two length-three paths. A nonbacktracking walk of length at most three is a simple path by girth, and one of length at most two cannot share its endpoint with any other such walk of length at most three, since their union would contain a cycle of length at most five. The excess matrix B is therefore a simple cubic adjacency matrix.

## The spectral contradiction

Let A denote the adjacency matrix, J the all-ones matrix, and put

    f(x) = x³ + x² − 6x − 3,       B = f(A) − J.

This uses the walk-count identity from the question. The preceding argument gives B symmetric with exactly three entries equal to one in each row and the other entries zero. Thus tr(B²)=150. On the constants B acts as multiplication by 3, and on their orthogonal complement B acts as f(A). For any eigenvalue x of A on this 49-dimensional space we have |f(x)| ≤ 3 by the row-sum bound for B. Factoring f(x)+3 = x(x+3)(x−2) and f(x)−3 = (x+1)(x²−6) gives precisely the allowed intervals

    [−3, −√6],       [−1, 0],       [2, √6].

For any polynomial p write T(p) for the trace of p(A) on this space, summing p(x) with multiplicity. We have

    T(1), T(x), ..., T(x⁶) = 49, −4, 184, −64, 1144, −1024, 7804.

Indeed the full traces through degree five are 50, 0, 200, 0, 1400, 0. There are no odd closed walks up to length five. A row of A² has a diagonal 4 and twelve off-diagonal ones by girth, so the full fourth trace is 50(16+12). Subtract 4 to the corresponding power for the constant eigenvector. The degree-six value follows by expansion from T(f²)=150−9=141.

Let U and V be the counts with multiplicity in the leftmost and rightmost intervals. Write u and v for their indicator functions on the allowed spectrum. The following rational polynomials give three bounds. Every terminating decimal in this certificate denotes an exact rational number. For t equal to either of the specified numbers put

    d = 3t²+2t−6
    h = (1+3t)/d
    P_t(x) = [1−2h(x−t)] [x²+(1+t)x+t²+t−6]² / d²
    a = P_{−2.77338741165064}
    c = P_{ 2.25341803958785}
    L = c − .0038 f² − .00001
    M = a − .70 c − .0064 f² − .00001
    H = c + .53 a + .0038 f² + .00001.

The parameters t were chosen near the two outer roots of f. At an exact root the formula is a Hermite interpolation polynomial with derivative zero at all three roots and value one only at that selected root. This motivates approximating the indicators and using f² for the errors. No root approximation is needed as a premise.

The exact certificate in evidence/intervals.py proves, on all three allowed intervals,

    L ≤ v,          M ≤ u − .70 v,           v + .53 u ≤ H.

For clarity, its verification follows this finite rule. Enlarge the left interval to [−3,−2.449] and the right interval to [2,2.45], keeping u,v constant on each respective enlargement. For each difference right side minus left side, substitute x=l+(r−l)y on the interval [l,r]. If the resulting degree-at-most-six power coefficients are s_i, form

    b_j = sum over i=0,...,j of s_i binom(j,i)/binom(6,i),   j=0,...,6.

These are the Bernstein coefficients since each power y^i expands in the degree-six Bernstein basis with the displayed ratios by the binomial theorem. If all are nonnegative, the difference is nonnegative throughout by nonnegativity of the basis. Otherwise bisect and repeat on both halves. The check succeeds with counts of terminal subintervals (6,7,5), (5,6,7), (5,5,5) by interval and inequality respectively. It uses integer fractions throughout, with no grid inference. Direct traces from the same coefficients give

    17.048820 ≤ T(L) < 17.048821
    −1.446064 ≤ T(M) < −1.446063
    24.357594 ≤ T(H) < 24.357595.

Now V ≥ T(L) > 17 implies V ≥ 18. Hence U ≥ T(M)+.70 V > 11 implies U ≥ 12. But then V+.53 U ≥ 24.36 > T(H), a contradiction. This excludes the remaining case of order 50.

To check the polynomial part in a fresh directory run

```
python3 -B -S evidence/intervals.py
```

Use ordinary assertion-enabled Python 3. The saved output is evidence/intervals.log. The preceding combinatorial part is a written proof.

## Second certificate using only integers

For an alternative verification of the spectral step, one can use the following three coefficient rows, in order of increasing powers and divided by one billion. These are separate polynomials in place of L, M, H and obey the same three pointwise inequalities.

    L'    -927949   15263712   82933932 111330993  21649654 -13582696 -3800000
    M'  -41093880 -195120506 -259796930 -26155176  84639446    943523 -6400000
    H'   88593235  363977481  348064048 -84459852 -61879218   6681791  3800000

Their traces multiplied by one billion are 17048820467, −1446063280, 24357594575 respectively. To verify pointwise bounds, take the three polynomial differences v−L′, u−.70v−M′, H′−v−.53u multiplied by one billion. On each of the three enlarged intervals as above, divide into 256 equal subintervals. For each subinterval [a/D,b/D] with D=256000 and each difference polynomial Q with integral coefficients, expand

    [D(1+t)]⁶ Q((a+bt)/(D(1+t))).

All coefficients are strictly positive. In fact the minimum over all checks exceeds 2 × 10³⁶. This proves positivity for t ≥ 0 and hence throughout each subinterval by continuity. The calculation can be checked separately by

```
python3 -B -S evidence/integer.py
```

The exact minima and traces are in evidence/integer.log. This version uses a different polynomial evaluation and positivity check. It also accepts a known positive constant and detects a wrong upper bound obtained by reducing H′ by .00002 near a root in the middle interval. Either certificate suffices.

## Independent upgrade computation

The runs at two through five losses reproduce the supplied prior exclusion. The six-loss run extends it. In every row the number of loss sets equals the binomial coefficient for choosing k of the 82 links. The last two columns may count duplicate completions. The logs are evidence/lower.log and evidence/six.log.

| Lost links | All loss sets | Passing initial tests | Full graph checks | Successes |
|---:|---:|---:|---:|---:|
| 2 | 3,321 | 0 | 0 | 0 |
| 3 | 88,560 | 0 | 0 | 0 |
| 4 | 1,749,060 | 84 | 1,058 | 0 |
| 5 | 27,285,336 | 2,966 | 74,301 | 0 |
| 6 | 350,161,812 | 226,037 | 10,745,609 | 0 |

Fewer than two lost links cannot supply four free endpoints for the new vertex. Thus every qualifying upgrade, over all injections, loses at least seven links and retains at most 75.

The separate reference script checks 82 distinct undirected links, all degrees 4, and unordered distance counts 82, 243, 495 for distances 1, 2, 3. Single-link deletions leave between 10 and 29 unordered pairs farther apart than 3. This reproduces order 41, with no claim to improve on the Allwright size.

### Reduction

Relabel any injection to the identity and the new vertex to 41. Every qualifying graph is 4-regular by the radius-three bound of 40 from any vertex of degree at most three. For k links actually lost let D be their set, S their endpoint set, and d(v) the number lost at each vertex. Keep all old links outside D. We have to add a simple graph of new links, giving degree d(v) to each old vertex and degree 4 to the new one. No added link can be an original link, even one in D. Exactly k+2 links must be added, including k-2 between old vertices. Vertices of S can have arbitrary multiplicities d(v).

### Necessary tests

Use the original graph for neighborhoods N and closed radius-two balls B. For each original edge e compute every unordered pair x,y disconnected within three steps by deleting e alone. For any D containing e the retained graph still fails on each such pair. A final path of length at most three between them must use some new link.

* With x and y outside S their first and last links must be old. Thus there must be a new link between A = N(x) intersect S and C = N(y) intersect S. If one of these sets is a singleton, its vertex must acquire a neighbor in the other set.
* With x outside the closed neighborhood of S, the first two links must be old. Thus the third link must go from S intersect B(x) to y. Here y is necessarily in S. For the pair lost on deleting e alone some original short path uses e, so that e must be the last link on that path. The implementation thus handles this case among the pairs containing an endpoint of e.

For each forced vertex with d(v)=1 intersect the possible partners from every such test. Initially allow all other vertices of S plus vertex 41, excluding original neighbors. For d(v)>1 check only that each constraint admits a legal partner individually. Empty sets disprove a completion. Each forced vertex with d(v)=1 consumes one endpoint of a new old-to-old link, so reject if more than 2k-4 distinct such vertices are forced. The tests overestimate feasible choices, which is safe.

### Exhaustion and checks

In evidence/search.cpp the list of 82 edges is sorted by decreasing count of pairs lost. The outer loop and choose generate all strictly increasing index tuples of size k. For each survivor, `process` constructs the retained graph and residual degrees. All sets used for adjacency and reachability fit in 42 bits. In `branch`, S is replaced by the set of all vertices of positive residual degree, now including 41 when applicable. Choose a vertex minimizing the surplus of available partners over remaining degree. A negative surplus is impossible. Try every partner of positive remaining degree, excluding loops, initial edges, current edges and disallowed partners at either end. Subtract one degree at both ends, recurse, and undo. By induction every valid completion is represented since it must contain an allowed link on the selected vertex. Different orders of filling several slots can duplicate work. At depth k+2 all degrees are full by summation. Three successive expansions from each vertex by adjacency, keeping the existing set, must reach all 42. The leaf check may exit on the first failure.

### Reproduction

In a fresh directory with the supplied support and evidence directories, run

```
python3 -B -S evidence/reference.py
c++ -O3 -std=c++17 evidence/search.cpp -o search
./search 2
./search 3
./search 4
./search 5
./search 6
```

Optional further arguments select a half-open range of first indices. Without them the run covers every loss set.

## Limits of the results

The necessary tests alone failed to exclude many loss sets, hence the completion search. Its negative result at six does not rule out more extensive changes. No optimum cost or closest distance distribution for failed rewirings is inferred from the pruned enumeration. The qualifying order and distance distribution verified here are those of the 41-vertex input. The order-50 proof uses the exact row excess of three in several places and gives no exclusion at 49.
