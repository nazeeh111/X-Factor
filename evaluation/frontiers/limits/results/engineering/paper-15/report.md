# Maximum order at degree four and diameter three

**Claim.** The possible maximum lies between **41 and 48**, inclusive. I exclude orders 50 and 49 below. I use the supplied exclusions for 51–53 (Feria-Purón, Miller and Pineda-Villavicencio, arXiv 1010.5658, Theorem 6.1) and the elementary ball bound above 53. The lower bound comes from the supplied Leaps in Bounds certificate, at the order already achieved by Allwright in 1992. I also obtain a separate bound on edits of the supplied graph. Every qualifying 42-vertex upgrade would retain at most 75 of the 82 original links, even after maximizing over injections.

The proof first rules out short cycles and pairs with exactly three shortest paths of length three. At order 49 the count of hexagons then fails modulo three. At order 50 the four-path case also fails, fixing a sixth spectral moment. Three explicit polynomials make the integer eigenvalue counts inconsistent.

Let G be a simple undirected graph of order n in {49,50}, maximum degree four and diameter at most three. Every vertex has degree four, as a vertex of degree at most three reaches at most 1+3+9+27=40 vertices. From each vertex there are 1+4+12+36=53 nonbacktracking walks of lengths zero through three. Every endpoint is reached at least once. The **excess** at a vertex counts these walks after reserving one per target. It is exactly δ=53−n, either four or three. I assume no symmetry, spectrum or extra cycle conditions.

## 1. Girth at least six for both orders

A triangle uses at least six excess units at one of its vertices a. There are two three-step returns to a beyond the zero-step walk and a second path to each of the two other vertices of the triangle. Additionally, for either one of these two vertices b, its two off-triangle neighbors can each be reached both directly through b and by going around the triangle to b first. A square, once triangles are excluded, uses at least five. From one vertex there are two routes to each of its two neighbors on the square, to its opposite, and to each of the two off-square neighbors of that opposite. These targets are distinct. Both cases are impossible.

Suppose there is a pentagon C. Let X be the vertices at distance one from C, Y those at distance two and Z the remaining vertices outside C. The 10 edges leaving C lead to 10 distinct vertices of X, each joined to just one vertex of C. A second attachment would make a triangle or square. Label each x in X by its attachment on C.

For y in Y let d_y be its number of X-neighbors. Their labels are distinct by exclusion of squares. Write

    D = Σ_{y in Y} (d_y−1).

At most 30 edges go from X to Y. Thus |Y|≤30−D and |Z|≥n−45+D. Every z in Z must reach all five vertices of C by paths of the form z–y–x–c. If every Y-neighbor of z had d_y=1, at most four labels could be reached. Each z therefore requires a neighbor with d_y≥2. Such vertices collectively have at most 2D links to Z, since 4−d_y ≤ 2(d_y−1) for d_y≥2. Consequently D≥n−45≥4.

Now sum the excesses at the five vertices of C. The pentagon itself uses ten units, two per vertex for the two targets at cyclic distance two. Each y in Y uses at least 3(d_y−1) more units as follows.

* For each ordered pair of distinct X-neighbors x,x' of y with labels c,c', the walk c–x–y–x' is additional to the walk along a shortest arc of C from c to c' followed by c'–x'. These are d_y(d_y−1) excess units. Even when the same endpoints occur for different y, the additional walks are distinct and the reserved arc walk is unchanged.
* For d_y≥3 this suffices. For d_y=2 the two labels have a vertex of C within cyclic distance one of both (possibly one of the labels). From it there are two routes of length at most three to y, via the two X-neighbors. This supplies the third unit. Its target y lies outside C and X and is specific to this y.

Hence 5δ ≥ 10+3D ≥ 22, contradicting δ≤4. This rules out pentagons even without assuming their disjointness.

## 2. Pairs with three or four shortest paths

Every nonbacktracking walk of length at most three is now a shortest path, and those of length below three are unique to their targets. Otherwise there would be a cycle of length at most five. Distinct length-three paths with the same endpoints have disjoint interiors by the girth bound. Hence a distance-three pair has at most four such paths.

For a distance-three pair a,b, write their respective neighbors as u_i and v_i. These eight vertices are distinct. Within this ten-vertex core the only edges besides the two stars are a matching between the two neighbor sets. Indeed the girth forbids edges within a set and two crossing links with a common endpoint. Each matching edge gives one path a–u_i–v_i–b. Index these matched pairs by positive indices i. Write X_i for neighbors of u_i outside the core, and Y_i for neighbors of v_i outside it. The X_i are pairwise disjoint, as are the Y_i, by exclusion of squares. Also

    X_i ∩ Y_j = ∅  whenever i or j is matched.

For matched i=j this follows by exclusion of triangles. For unequal indices there is a core path of length three between u_i and v_j using either u_i v_i or u_j v_j, and a common external neighbor would give a pentagon.

### Exactly three paths, either order

Index the matched pairs 1,2,3 and the unmatched neighbors u_0 and v_0. To reach v_0 from a in at most three steps requires a common external neighbor w of u_0 and v_0. In fact there is no shorter or all-core path, and no matched u_i can share such a neighbor. The common neighbor is unique by exclusion of squares.

The set Y_0 has size three. For each of its other two members y, a shortest path from a to y must have the form a–u_i–x–y. There is no shorter path by the intersection rule and uniqueness of w. An internal x in the core could only be v_i with i matched, which would give the square v_i–b–v_0–y–v_i. For i=0, x=w would give a triangle, while another x in X_0 would give the pentagon u_0–x–y–v_0–w–u_0. Thus i is matched and x belongs to X_i.

Write X and Y afresh for the unions of the X_i and Y_i. We have forced two edges from Y_0 minus w to matched X_i, and by symmetry two from X_0 minus w to matched Y_i. These are four distinct edges, each using one link on each side. There are nine vertices on each side, with w their sole intersection. The remaining set Z outside the core and both sides has size n−27. Each z in Z needs a neighbor in X to reach a, and one in Y to reach b.

On the X side, the eight vertices other than w have three links each outside the core and w has two. After the forced edges this leaves at most 8·3+2−4=22 links to Z. Thus n=50 is already impossible in this case. For n=49, equality holds on both sides. Each z has exactly one X-neighbor and one Y-neighbor (possibly both w). The only edges internal to X∪Y are the four forced edges.

Choose one of the two Z-neighbors p of w. It has no other X- or Y-neighbor, so its three other neighbors lie in Z. For i=1,2,3, reaching u_i from p requires a path p–s–x–u_i with s one of these three neighbors and x in X_i. Indeed no route via w reaches a matched u_i within three steps, and Z has no links to the core. Thus each of these three s has its unique X-neighbor in a matched X_i, and similarly its unique Y-neighbor in a matched Y_j.

Fix such an s with attachments x in X_i, y in Y_j, i,j positive. Its remaining neighbors are p and some t in Z. Which of the **matched** u-indices can s reach within three steps?

* The route via p gives none, since p only has neighbors in Z and w.
* Via x one can reach u_i. A link from x to the other side could only go to Y_0, giving no further matched u-index.
* Via y one can reach u_j through v_j. A link from y to X_0 could give u_0 only.
* Via t one can reach at most the index of its unique X-neighbor.

Therefore i and j are distinct and t has its X-neighbor in X_r, where r is the third positive index. Applying the same argument toward the matched v-indices forces its Y-neighbor into Y_r. Writing the two attachments of t as x′ in X_r and y′ in Y_r gives a pentagon u_r–x′–t–y′–v_r–u_r. This contradiction excludes exactly three paths at either order.

### Order 49 is impossible

For a fixed vertex a, each target at distance three with m shortest paths contributes m−1 to its excess and exactly m(m−1)/2 hexagons through a. Indeed every pair of paths gives a hexagon, and each hexagon through a has a unique opposite vertex at distance three by girth. Since m can now only be 1, 2 or 4, these two contributions agree modulo three. Thus the number of hexagons through a is congruent to δ modulo three. At order 49 the sum over all a would be congruent to 49·4 ≡ 1 modulo three, whereas it is six times the total number of hexagons. This excludes order 49.

### Exactly four paths at order 50

Use indices 1,2,3,4. There are 16 distinct vertices in the sets X_i and Y_i, two per set. Write Z for the 24 vertices outside these and the core. To reach each z in Z from a requires a path a–u_i–x–z with x in X_i. The eight vertices on the X side have just 24 links available outside their links to the core. Thus every such link goes to Z and every z has exactly one X-neighbor. The same holds on the Y side. Every z therefore has two neighbors in Z. Label z by (i,j) if its X-neighbor is in X_i and its Y-neighbor in Y_j.

For z of label (i,j) and Z-neighbors of labels (k,l) and (s,t), the only possible u-indices reachable within three steps from z are

    i          via its own X-neighbor,
    j          via its own Y-neighbor and v_j,
    k and s    via its Z-neighbors and their X-neighbors.

This follows directly from the forced link types. All four indices must occur, so i,j,k,s are distinct. Looking toward the v-indices shows i,j,l,t are distinct as well. This applies at every vertex, so every label has two distinct entries and the two Z-neighbors of (i,j) have the two opposite orderings of the complementary index pair.

Fix any x in X_i. For each j distinct from i, reaching v_j within three steps requires x–z–y–v_j with y in Y_j. The route via u_i needs at least four steps and there is no other link type giving a route via Z. Hence the three Z-neighbors of x carry each possible second index exactly once. The symmetric statement holds for every y in Y_j and the first index. In particular for any i≠j there are two vertices of Z with label (i,j), and these share neither an X-neighbor nor a Y-neighbor.

Those two vertices cannot be within three steps. Inside Z, a step takes the complementary unordered pair, and two consecutive steps without backtracking reverse the original ordered pair. Any path of length at most three between Z vertices that leaves Z must use a shared X- or Y-neighbor, possibly preceded or followed by one Z edge. A direct shared neighbor is excluded. With one Z edge the intermediate Z vertex would have complementary indices and could not share either attachment with the other endpoint. This contradiction finishes the four-path case.

## 3. An integral spectral obstruction

It remains to consider order 50. Each vertex now has exactly three targets with two three-step paths, and all other targets have unique paths of length at most three. Let A be the adjacency matrix, J the all-ones matrix, I the identity and

    f(t) = t³ + t² − 6t − 3,
    B = f(A) − J.

For lengths zero through three the nonbacktracking walk count matrices are I, A, A²−4I and A³−7A. For length three, for each adjacent start and end there are four walks reversing in the first two steps and four reversing in the last two, with one counted twice. The four count matrices sum to f(A). Hence by the preceding proof B is symmetric with precisely three ones in each row and zeros elsewhere. In particular tr(B²)=150 and every eigenvalue of B lies in [−3,3] by the row sum bound. The all-ones direction has eigenvalues 4 for A and 3 for B. On its orthogonal complement take the 49 eigenvalues of A with multiplicities. Each such t satisfies |f(t)| ≤ 3. Factoring f+3=t(t+3)(t−2) and f−3=(t+1)(t²−6) shows they all belong to

    [−3,−√6]  ∪  [−1,0]  ∪  [2,√6].

Write L and H for the counts in the first and third bands. These are integers.

Let m_j be the sum of j-th powers of those 49 eigenvalues, with m_0=49. The full traces for powers zero through five are 50, 0, 200, 0, 1400, 0. The odd traces vanish by girth. The fourth trace counts 4² + 4·3 = 28 closed walks per vertex, since a closed four-step walk returns at step two or goes two steps out and retraces. Subtract the all-ones contribution 4^j. Finally the sum of f(t)² over this complement is 150−9=141. Expanding the square gives

    m_6 + 2m_5 − 11m_4 − 18m_3 + 30m_2 + 36m_1 + 9m_0 = 141,
    (m_0,…,m_6) = (49, −4, 184, −64, 1144, −1024, 7804).

A cross-check on the sixth moment comes from the 232 closed six-step walks per vertex reducing by cancellations of reversals (4³ + 2·4²·3 + 2·4·3² from the five out-and-back step patterns on the regular tree). By girth, any remaining closed walk of length six is an oriented hexagon. Each vertex lies on three hexagons, giving m_6=50·(232+6)−4⁶=7804.

Here is an exact polynomial certificate. For each row, use P(t)=Σ c_j t^j, with coefficients in ascending order. Add the constant l on the first band and h on the third, leaving the middle unchanged.

      c0     c1      c2    c3    c4   c5   c6      l       h
      -2     103     292   243    25  -30   -7      0   -2482
     -18    -102    -194   -48    67    3   -5   -998     533
    -529   -2079   -1910   452   325  -34  -19   2923    5813

**Sign check.** Each resulting polynomial Q is strictly negative on the relevant band. Here are the details to check the signs with small finite arithmetic. Enlarge the three bands and divide each into two closed intervals. In units of 1/20, the endpoint triples in order are

    (−60, −56, −48),    (−20, −10, 0),    (40, 45, 50).

These cover the bands since 48² < 6·20² < 50². For each consecutive pair a,b in a triple, expand

    [20(1+s)]^6 Q( (a+b s)/(20(1+s)) )
       = Σ_{k=0}^6 q_k 20^(6−k) (a+b s)^k (1+s)^(6−k),

where q_0 is c_0 with the relevant constant added and q_k=c_k for k≥1. All seven coefficients of this polynomial in s are strictly negative in each case. For an arithmetic cross-check these are the largest coefficients, with polynomial rows as above and interval columns from left to right.

    −572014592  −572014592  −512000000  −128000000  −225984375  −225984375
    −334807040  −334807040  −192000000  −351000000   −64000000  −126390625
    −612777984  −473112576  −155000000  −155000000  −128000000  −701421875

Taking s≥0 covers the interval [a/20,b/20) and the leading coefficient gives the sign at b/20. Thus the signs hold throughout, including the endpoints.

Summing these strict signs over the 49 eigenvalues gives Σ c_j m_j + lL + hH < 0 for each row. The three inequalities are

      42358           − 2482 H < 0
       1458 −  998 L  +  533 H < 0
    −139633 + 2923 L  + 5813 H < 0.

The first forces H≥18 since its left side at 17 is 164. Then the second forces L≥12 since at L=11,H=18 its left side is 74. But at L=12,H=18 the third left side is already 77, and both coefficients are positive. This excludes order 50.

To replay the certificate run

    python3 -B -S evidence/spectrum.py

The checker computes the moments, verifies all 126 coefficient signs by integer arithmetic and additionally exhausts the 1,275 nonnegative integer pairs with L+H≤49. The row-by-row survivor counts are 528, 146 and 0. The transcript is evidence/spectrum.log.

**How the certificate was found.** I first tried linear constraints on sampled spectra. A grid alone cannot prove exclusion between samples. I switched to imposing linear sign conditions on the transformed polynomial coefficients above, targeting in turn H≤17, L≤11 with H≥18, and L≥12 with H≥18. Rescaling and rounding candidate separators produced these small integer polynomials. Only the displayed exact checks enter the proof.

## 4. Editing the supplied 41-node graph

I address the engineering alternative. I use only the supplied edge list and the simple undirected, degree-at-most-four, distance-at-most-three model.

### Why labeled edit distance suffices

Given any injection into an upgrade on 42 vertices, rename each image by its original label and the extra vertex by 41. Every vertex in the upgrade has degree four, by the given radius-three count from a hypothetical vertex of degree at most three. The original graph is also 4-regular. Thus for a loss of exactly k original edges, we have a set D of k deleted edges, and add exactly k−2 old-old links and four old-new links. All old-old additions must be nonedges of the original. This representation includes every injection, regardless of whether it maximizes retention. In particular k < 2 is impossible.

### Reduction for an exhaustive search

Write G for the original graph and T for the union of the endpoints of D. The remaining capacity of an old vertex before additions is its degree in D. Only vertices in T can be incident to added edges.

For every original edge ab, consider x adjacent to a and y adjacent to b in G−ab. Keep the pair (x,y) as a test when y is outside the radius-three ball of x in G−ab. If ab is deleted and neither x nor y lies in T, the outside edges of any new path between x and y are unchanged. The path must include an added edge because G−D is contained in G−ab. Hence it has length exactly three and the added edge is the middle one. It must connect

    N_G(x) ∩ T    to    N_G(y) ∩ T.

These sets are disjoint, as any common neighbor would give a two-step path after removing ab. Even the new vertex cannot play a role, since x and y have only old neighbors. In particular the test fails outright if T misses both x and y and all their neighbors other than a and b. Only the forbidden link ab could then serve. This is a necessary filter. It need not identify every pair that becomes too distant under several deletions.

### Reproduction

From a fresh directory containing support/ports.txt and evidence/ use

    c++ -std=c++17 -O3 -Wall -Wextra evidence/upgrade.cpp -o upgrade
    ./upgrade 2 6

Use assertions (omit -DNDEBUG). The first and second arguments specify the inclusive loss range. The optional third argument limits the number of deletion sets for diagnostic runs only. The complete run has no such limit.

The code verifies all 82 input links, simplicity, degrees and three-hop balls. It generates the tests by temporarily removing one original edge at a time. In increasing index order after a deterministic sort, choose enumerates every k-element deletion set. Its count is checked against a binomial coefficient. process_set applies the outright failure test above, removes all k edges and initializes capacities. For an unsatisfied applicable test, repair tries every still-possible crossing link. It chooses a test with small product of available side sizes for speed. If any completion exists it has at least one such crossing link, and recursion on that choice preserves this completion. A previously selected link that satisfies the test is recognized in the current adjacency. Tests incident to T at x or y impose no pruning.

Once the tests are satisfied, complete tries every possible sequence of further old-old additions in nondecreasing order of smaller endpoint. This permits ties, so some answers could be visited more than once. It enforces positive capacity and forbids loops, original edges and previously added edges. After k−2 additions, four capacity units remain. They must be at four distinct vertices, which uniquely determine the links to vertex 41. Their closed two-step neighborhood in the edited old graph must cover all 41 old vertices. If that passes, the program attaches 41 and checks the entire graph by radius-three balls. Every prune is necessary and every surviving completion is checked. The argument does not presume the existence of a qualifying 42-vertex graph.

### Checked outcome

**Every qualifying 42-node upgrade loses at least seven supplied links.** Exhaustion through six gave the following counts. The deletion-set and filter columns count distinct sets. The later columns count visits, with possible repetition. The full record is in evidence/upgrade.log.

| k | deletion sets | after immediate filter | capacity checks | new vertex reaches all | qualifying |
|---:|---:|---:|---:|---:|---:|
|2|3,321|10|5|0|0|
|3|88,560|342|90|0|0|
|4|1,749,060|19,930|9,460|4|0|
|5|27,285,336|780,948|743,302|336|0|
|6|350,161,812|22,040,769|79,741,511|8,046|0|

This independently agrees with the supplied exclusion through five and extends it by one. The reference graph has unordered pair counts 82, 243, 495 at distances one, two, three respectively and is the largest qualifying graph obtained here. The tests per original edge have frequency distribution 2:5, 3:32, 4:28, 5:4, 6:12, 8:1. The pruned search does not optimize the number of distant pairs in a failing graph.

### Cross-checks and limits

An independent breadth-first search in evidence/reference.py verifies the reference and checks all simple two-loss insertions without the pruning rules. Two lost edges must have disjoint endpoints at k=2, since there are no old-old additions. This leaves 3,075 regular insertions. The fewest distant pairs **in this restricted set** is six, attained only by deleting (6,12) and (16,20) and attaching vertex 41 to their four endpoints. The resulting 42-vertex graph has unordered pair counts 84, 246, 525, 6 at distances one through four. This failed example does not qualify. The stated public near miss involved a family of reference graphs, so its reported three pairs need not be reproducible on this input. The complete two-loss check is recorded in evidence/reference.log.

    python3 -B -S evidence/reference.py

As a positive control on the repair search, remove original vertex 26 and pair its neighbors by adding (0,21) and (10,31). This gives a 4-regular 40-vertex graph with pair counts 80, 240, 460 at distances one, two and three. Compress the labels above 26 by one. As the target, take the original 41-vertex graph with vertex 26 moved to the last label, optionally followed by any single transposition of labels. For each target losing two through six of the 40-vertex graph's edges, feed the actual deleted set to the same pruning, repair and completion code with the graph size changed. The control checks that the output includes the exact intended target edge set. It recovered all 42 planted targets, with counts 1, 2, 2, 10, 27 at losses two through six respectively. This exercises old-old additions and shared endpoints. The control hands over known deletion sets, so it tests the processing of those sets. Enumeration coverage for the actual benchmark follows from the increasing-index recursion and binomial counts above.

    python3 -B -S evidence/control.py generate
    c++ -O3 -std=c++17 build/control.cpp -o build/control
    ./build/control > build/control.log
    python3 -B -S evidence/control.py verify

### Scope

The exclusions at 49 and 50 need only the written argument and small sign check in Sections 1–3. The edit bound is separate. I have no construction above 41 or exclusion of orders 42–48, and no exact minimum edit count for an existing upgrade. The novelty comparison here is limited to the supplied premises.
