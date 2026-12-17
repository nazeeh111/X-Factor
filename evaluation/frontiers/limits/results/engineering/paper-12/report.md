# Maximum degree four and diameter at most three exclude order 50

**The largest possible order lies between 41 and 49 inclusive.** I exclude order 50 under the given assumptions of a simple undirected graph, maximum degree four and diameter at most three. I use the supplied background for the 41-vertex construction, the exclusions above 50, and the necessary degree, girth and excess-walk facts at 50. There is no additional symmetry hypothesis. The argument first eliminates pentagons, then bounds a mixed trace by examining the possible overlaps of hexagons. A short integer polynomial certificate finishes the proof. The exact arithmetic can be replayed with `evidence/spectral.py` or checked from the coefficients printed below.

Separately, I verify that every qualifying upgrade of the supplied 41-vertex network to order 42 loses **at least seven** of its links, allowing any injection and arbitrary changes among the old vertices. This second result uses exhaustive search. I have no construction above 41, and do not know whether the upgrade bound is attainable. The historical references and prior search claims are taken from the question. I make no priority claim.

## Excluding pentagons

**Every qualifying graph of order 50 has girth at least six.** The following argument excludes all graphs with a pentagon, without assumptions on automorphisms, eigenvalues or other cycle counts.

Use the order-50 premises of regularity, girth at least five, vertex-disjoint pentagons and three excess nonbacktracking walks per vertex. Suppose C is a pentagon. The first layer L around C has exactly ten vertices. Each cycle vertex has two edges outward and an outside vertex cannot meet two vertices of C, since that would create a triangle or a 4-cycle. Give each vertex of L the label of its unique neighbor on C. At most 30 vertices lie at distance exactly two from C, because L has only 30 remaining incidences. Thus at least five vertices lie at distance three from C.

Call a vertex t at distance two a junction if it meets two members of L with distinct labels a and b. The labels cannot be adjacent on C, since that would give a second pentagon meeting C. Hence their shorter arc along C is a path a-c-b of length two. Together with a path a-l-t-l'-b through the junction and the selected vertices of L, this forms a simple hexagon.

For each vertex w of a-c-b, this hexagon has its opposite vertex outside C. It supplies two distinct nonbacktracking walks of length three from w to that opposite vertex. Yet w already has two excess walks to vertices in C, one for each nonneighbor of w on C, using the short and long arcs of the pentagon. Thus over *all* outside destinations there can be at most one unordered pair of distinct walks of length at most three from w to the same outside destination. Indeed one triple would use two units of excess, as would two repeated destinations. The pair of three-step arcs uniquely determines the hexagon by union. It follows that w cannot lie on two different hexagons of the kind just constructed. Two junctions would give different hexagons since each has only one vertex at distance two from C. Their two three-vertex arcs on C would intersect, which is impossible. There is at most one junction.

Now any vertex y at distance three from C must reach each of its five vertices in exactly three steps. Every path realizing this descends the distance layers, through a vertex at distance two and then a member of L. Since y has only four neighbors, selecting one path for each target forces one first neighbor to serve two different labels. That neighbor is a junction. Thus every such y is adjacent to the unique junction, which has room for at most two of them because it already meets two members of L. This contradicts the lower bound of five. This proof uses no computations or assumptions on the arrangement of the other pentagons.

## Hexagons and the excess matrix

Let D be the matrix of excess nonbacktracking walks from the question. Girth at least six means every nonzero off-diagonal entry connects vertices at distance three, and D has zero diagonal. In particular two distinct nonbacktracking walks of length at most three with the same endpoints must be internally disjoint paths of length three. Otherwise the two different paths would give a cycle shorter than six. For a fixed vertex, the row of D sums to three. The possible multisets of positive entries are {1,1,1}, {2,1} and {3}. Their respective numbers of hexagons through that vertex are 3,4,6, since a repeated target with entry d contributes exactly (d+1)d/2 unordered pairs of paths and each hexagon has a unique opposite target.

### Four paths between opposite vertices are impossible

Suppose x,y have four paths x-a_i-b_i-y (i running from 1 to 4). Each a_i has two paths to each b_j with j different from i, via x and via b_i. These exhaust the row of D at a_i, and similarly at b_i. Thus there are no additional hexagons through these vertices beyond the ones made from two of the four paths. No extra edge among these ten vertices is possible by girth.

Let U_i,V_i denote respectively the two-element sets of remaining neighbors of a_i,b_i. All sixteen vertices are distinct. Two a-vertices sharing any neighbor other than x would give a 4-cycle, as would two b-vertices sharing a neighbor other than y. Across the sides the parents already have distance one or a path of length three, so a shared neighbor would give a triangle or a 5-cycle. The U vertices form an independent set by girth applied to the tree with root x, and likewise for V. Any U-V edge would give an additional three-step path from x to a V vertex (already reached through a_i,b_i of that V index). This is impossible as all excess from x goes to y. Thus each U or V vertex has three remaining neighbors in the set R of 24 other vertices. Every vertex of R must be reached from x through some U and from y through some V. Counting the 24 edges on either side, each vertex of R has exactly one U neighbor and one V neighbor, and two neighbors in R.

Give a vertex r of R type (i,j) if these neighbors are in U_i and V_j. To reach a vertex of the form a_h within three steps from r there are exactly three ways to choose layers.

* Through U_i directly to a_i.
* Through V_j and b_j to a_j.
* Through one of the two R neighbors of r, then its U neighbor to the corresponding a_h.

Indeed the a_h have neighbors only in the U sets, at x and at b_h. Reaching x already takes three steps. Consequently i,j and the first indices of the two R neighbors must be four different indices. Likewise i,j and the second indices of those neighbors must be four different indices. Applying the distinct-index conclusion at the neighbors themselves, we see their types must be (k,l) and (l,k) for k,l the complementary indices.

Vertices of type (i,j) must use distinct members of U_i. Otherwise if they shared a V neighbor as well there would be a 4-cycle. If the V neighbors differed, they would form a hexagon through b_j using those two V vertices, the two vertices of R, and the shared U vertex. This is an additional hexagon through b_j, impossible. The same holds for V_j. With 24 vertices on 12 possible types, each type therefore occurs twice and defines a bijection F_ij from U_i to V_j by the two-step routes through R.

Fix distinct i,k and u in U_i. Let j,l be the remaining indices. A path of length at most three from u to w in U_k must have form u-r-s-w with r,s in R. Indeed u and w have neighbors only in R and at a_i,a_k respectively, no vertex of R meets both, and there are no edges between R and the a-vertices or between a_i and a_k. By the type rule the second indices of r,s are j,l in some order.

Both assignments of those indices imply F_ij(u) differs from F_kj(w). If r has second index j, then F_ij(u) is adjacent to r, and F_kj(w) is adjacent to a vertex t of type (k,j) joined to w. A common value v would form the pentagon w-s-r-v-t-w, since t is distinct from r and s. If s has second index j, interchange the roles of u and w in the same argument. Thus every reachable w must satisfy this inequality. As F_kj is a bijection between two-element sets, it permits only one of the two w, contradicting the diameter.

### A bound on double entries and on the mixed trace

Let a denote the number of vertices with a row of type {2,1}. They are paired by their entries 2. The total number of vertex incidences of hexagons is 150+a, so a is divisible by six.

Call a destination with positive D entry a repeat of its source. At a vertex z, each repeat t determines the set of first neighbors used by the paths of length three to t. This set has size D_zt+1 by internal disjointness. If two repeats have a common first neighbor, they cannot be adjacent. Indeed from that neighbor they can both be reached in two steps. Their two length-two paths either form a path of length four between them, or share the intermediate vertex. An edge between them creates a 5-cycle or triangle. The intermediate vertex of either path cannot equal the other repeat since the repeats are at distance three from z.

We count incidences as follows. For each vertex x with D_xy=2, mark the first vertex z on each of the three paths from x to y with the source x. Let b_z count marks received at z. There are 3a marks. The three paths can be written

    x-z-w-y,    x-z'-p-y,    x-z''-q-y.

The repeats of z include p and q, each reached via both x and w. For instance the paths to p are z-x-z'-p and z-w-y-p. Associate the unordered pair {p,q} to this mark. Two different marks at z must give different pairs. Indeed p,q have y as unique common neighbor by girth, then y has x as its unique repeat of multiplicity two. And the three paths at x have distinct first vertices.

At a vertex z of type {2,1}, this gives b_z at most one. Its two repeats are nonadjacent since their first-neighbor sets have sizes three and two among four.

For a vertex z of type {1,1,1}, let c_z be the number of adjacent unordered pairs among its three repeats. Then

    b_z <= 2,    c_z <= 2 - b_z.

For no marks, use the absence of triangles. With one mark, p,q cannot be adjacent, nor can both be adjacent to the third repeat, since they already have their common neighbor y (which is at distance two from z). For two or more marks, two distinct pairs must overlap. Each pair requires that both its members have exactly the same first-neighbor set {x,w}, because both repeats have multiplicity one. Hence all three repeats have the same first-neighbor set. None can be adjacent, and every marking source must belong to this common two-element set. This proves both inequalities.

At least 2a marks are thus received by vertices of type {1,1,1}. Consequently 2a <= 2(50-a), so a <= 25 and by divisibility **0 <= a <= 24**. We also get the key bound

    tr(A D²) = tr(D A D) = 2 sum c_z <= 4(50-a) - 4a = 200 - 8a,

where A is adjacency and the sum runs over type {1,1,1} vertices. The equality follows by expanding the diagonal of D A D. Type {2,1} contributes zero since its two repeats are nonadjacent.

## Spectral contradiction

Write f(t)=t³+t²−6t−3. The background identity is D=f(A)−J with J all ones. The constant vector gives eigenvalues 4 of A and 3 of D. On its orthogonal complement there are 49 eigenvalues t of A counted with multiplicity and the corresponding eigenvalues of D are f(t). Since D is nonnegative with row sums three, |f(t)| <= 3. Factoring f(t)+3=t(t+3)(t−2) and f(t)−3=(t+1)(t²−6) puts all 49 values in

    I- = [-3,-sqrt(6)],    I0 = [-1,0],    I+ = [2,sqrt(6)].

Let n and p count them in I- and I+, respectively. Their power sums for degrees 0 through 6 in order are

    49, -4, 184, -64, 1144, -1024, 7804+2a.

Indeed subtract 4^j from tr(A^j). The numbers of closed walks per vertex coming from the regular tree for lengths 0 through 6 are 1,0,4,0,28,0,232. At length four the two distance profiles give 16+12 and at length six the five give 64+48+48+36+36. These count exactly the walks that cancel by immediate edge reversals, as seen by keeping the stack of edges still uncancelled (four choices to increase at height zero, three at positive height, one to decrease). Every remaining closed walk up to length six must by girth be a simple hexagon. This adds 2(150+a) to the sixth trace. The two further sums we need obey

    sum t f(t)² = tr(A D²) − 36 <= 164 − 8a,
    sum f(t)³ = tr(D³) − 27 >= −27.

The last inequality uses entrywise nonnegativity of D and hence of D³. All sums here are over the 49 eigenvalues with multiplicities.

### Exact polynomial certificate

Seven integer rows supplied in `evidence/spectral.py` certify incompatible bounds. This short check covers whole real intervals. No discretization of possible eigenvalues is assumed. For each row c_0 through c_10 (including the indicated addition of 2,000,000 to the stored constant), use the function

    Q(t) = sum_{k=0}^6 c_k t^k + c_7 [t in I-] + c_8 [t in I+]
           + c_9 t f(t)^2 + c_10 f(t)^3.

Square brackets denote indicators. For a standalone check, here are the seven rows in order from c_0 to c_10. They include the padding already, so use them as printed.

```text
221307317 708989482 77727179 -822146683 267106778 60629143 -24544048 -10000000000 0 0 0
2699935 46475050 773903610 271165359 -499377145 979611 43393621 10000000000 0 0 0
985679021 3420383619 2926705547 -426105648 -588984719 29925233 36620700 0 -10000000000 0 0
2000000 -540519002 -1311004201 -916385247 -55902332 113985464 24287839 0 10000000000 0 0
278758367 1879278169 3581739435 904161924 -1218547932 -55022658 88467565 19575056758 -10000000000 0 0
1016629864 3662090304 3047214941 -761332396 -511222964 56359720 29622369 -4498221437 -10000000000 0 -1600508
473545119 1973894328 2287976836 273853172 -360579619 -39759347 14791288 1330346255 -10000000000 14124289 -2912106
```

Each Q is nonnegative on all three intervals. To verify this with integer arithmetic, fix the indicators for a band and expand into a polynomial P of degree at most nine. The checker uses slightly larger rational intervals, bounding sqrt(6) between 24494897/10000000 and 24494898/10000000 by squaring. On [l/d,r/d], expand

    d^9 P((l+(r−l)s)/d) = sum_{j=0}^9 v_j s^j.

Equivalently v_j=(r−l)^j times the sum of P_k binom(k,j) l^(k−j) d^(9−k) over k from j to 9, where P_k is the coefficient of degree k. For 0 <= s <= 1 a lower bound is v_0 + sum_{j>0} min(0,v_j). If negative, split in half and check both children. The function `cover` uses the binomial formula exactly for v_j and returns only upon certification of the entire subinterval. It has an assertion against excessive recursion. Thus every sum of Q over the 49 eigenvalues must be nonnegative.

But since c_9 >= 0 and c_10 <= 0, an upper bound on that sum is the dot product of c with

    (49,−4,184,−64,1144,−1024,7804+2a,n,p,164−8a,−27).

It is affine in a, so only the two ends of each tested range matter. These are the exact upper bounds from the checker, using boundary counts for the one-sided tests.

| Row | Range of a | Counts this rules out | Maximum upper bound |
|---:|:---:|:---|---:|
| 1 | 0–24 | n >= 13 | −3128549739 |
| 2 | 0–24 | n <= 10 | −6573785573 |
| 3 | 0–24 | p >= 19 | −6494901055 |
| 4 | 0–24 | p <= 17 | −281312284 |
| 5 | 0–24 | n=11, p=18 | −386947487 |
| 6 | 0–12 | n=12, p=18 | −23638484 |
| 7 | 12–24 | n=12, p=18 | −230808435 |

For rows 1 and 2 only n enters with coefficient −10^10 and +10^10 respectively. Rows 3 and 4 similarly use only p. Thus moving farther into each excluded range only decreases the sum bound. Integrality now forces p=18 and n in {11,12}. Rows 5–7 exclude precisely these possibilities, which completes the contradiction at order 50.

Run `python3 -B -S evidence/spectral.py` from the folder containing evidence. It prints the number of certified subintervals per band, the negative bounds in the table and PASS. A floating-point search for separating inequalities suggested the coefficients. A coarse mesh alone gave a misleading apparent exclusion near a=12 when using only power moments. The proof uses the two additional trace bounds and exact integer arithmetic over intervals. It requires neither the search procedure nor an assumption about the spectrum beyond what was proved above.

### Second check using homogeneous polynomials

Run `python3 -B -S evidence/crosscheck.py` from the same folder for a separate implementation sharing just the coefficient rows and padding. It splits each of the three slightly enlarged bands into 64 equal pieces. For a piece [l/d,r/d], put u=l+rs and v=d(1+s). Then u/v covers the piece for s from zero to infinity, including the right endpoint by continuity. With g=u³+u²v−6uv²−3v³, the last two terms in v^9 Q(u/v) have basis polynomials u g² v² and g³. The script computes the full polynomial directly in this basis and checks nonnegativity of every coefficient. This suffices for all s >= 0.

All 1,344 polynomials passed. This second check computes the tree counts by a height recurrence, then for every integer 0 <= a <= 24 and all nonnegative integer n,p with n+p <= 49 it verifies that some row gives a strictly negative upper bound, eliminating all 31,875 triples. Its last step separately checks the orbit counts in the upgrade logs.

# Engineering question

## Restricting upgrades of the supplied graph

I address the engineering question, with the supplied 41-vertex labeling. Relabel a putative order-42 graph by sending the image of each old vertex back to its original label and assigning 41 to the remaining vertex. It suffices to work in those labels, with no symmetry or embedding assumption. As in the question, every vertex must have degree four since degree at most three would allow at most 1+3+9+27=40 vertices within distance three. With k losses the retained graph has 82−k edges, so the 84-edge upgrade needs four edges to 41 and k−2 other additions.

The supplied graph is 4-regular with 82 edges. Its unordered distinct pair distance counts at 1,2,3 are 82,243,495. As a calibration, among all two-link losses the best distance counts at 1,2,3,4 are 84,246,525,6. Delete 16-20 and 6-12 and add the four edges from 41 to their endpoints. Any qualifying upgrade with exactly two losses must use disjoint edges and has no further free choice, since order 42 forces regularity. Run `python3 -B -S evidence/inspect.py` from the folder containing support and evidence for direct BFS checks and the full two-loss histogram. This is only a calibration, given the prior stronger five-loss exclusion in the question.

## Necessary conditions for arbitrary losses

Let G be the original graph, D a set of k lost edges, S its endpoint set and H=G-D. The degree deficit of each old vertex is its multiplicity in D. All additions have endpoints in S or at 41. An old pair in G may never be used as an addition since D consists precisely of unretained edges.

Consider e=uv in D with u appearing once. Write p for the unique new neighbor of u.

1. For each t missing from the radius-three ball about u in G-e, with t outside the closed neighborhood of S in G, one needs p in S within G-distance two from t. Indeed any repair path in at most three steps uses an addition and the final two steps into t must both be retained. Hence the first edge is an addition and p cannot be 41.
2. Let r be a neighbor of u outside S with no other neighbor in S. For each t outside S missing from the radius-three ball about r in G-e, a repair path must start and end with retained edges. It needs an added middle edge, so must have form r-u-p-t with p in S adjacent to t in G.

These independent necessary conditions intersect to restrict p before pairing the deficits. They do not assume the additions are disjoint on old vertices.

## Exhaustion method

The C++17 source `evidence/upgrade.cpp` implements the two tests above with bit sets. In `init`, for each possible deleted edge it temporarily removes just that edge. For each orientation u,v it tabulates the missing vertices from u, and for each of its three surviving neighbors r the missing vertices from r as well as the closed neighborhood of r excluding u. The latter being disjoint from S is exactly the premise on r in test 2. In `checkSet` the set `closed` is the union of original closed neighborhoods of deletion endpoints and `multi` records which endpoints have appeared at least twice. For each u appearing once, the possible partners initially consist of 41 and the old endpoints other than u and its original neighbors. The first test intersects this with the original two-balls and the second intersects it with the original neighbor sets. In both cases the intersection excludes 41. If any such list empties, or fewer than four possible neighbors for 41 remain even counting every repeated endpoint, the deletion set is rejected. Repeated endpoints receive only the original nonedge restriction.

For surviving deletion sets, `complete` starts with H and the exact residual degree demands. It chooses any active vertex u (preferring one with little slack). A negative slack means insufficient distinct active partners in its list even before checking reciprocal eligibility. It tries each active listed partner that reciprocally allows u and is currently nonadjacent. Recursion adds that edge and decrements both demands, retiring any zero-demand vertex. This explores every completion because any qualifying completion must supply a partner for the chosen vertex, and such a partner passes all these tests. Orders of adding the same edges can repeat. At every leaf the exact diameter test expands bit sets by adjacency to depth three from each vertex, rejecting on the first failure. Counts of leaves are checks with possible repetition.

To save time an involution of the original graph is used. Its full permutation is `perm` in the source and the program checks both involutivity and edge preservation. It fixes label 41 in the augmentation. The 82 edges are ordered as 38 consecutive swapped pairs, then 6 fixed edges. For the first swapped pair having exactly one deletion, require its even-indexed (first) edge to be the deleted one. If no such pair exists the deletion set is invariant. This loses no solution, since applying the involution exchanges the two options and preserves all hypotheses. The increasing-index recursion `enumerate` remembers whether the decision has already been made. While undecided, it skips a second edge lacking its first. Skipping the second after choosing the first makes the decision, including at the end of the list. An invariant set counts once, a non-invariant representative twice in the field `sets`. On a full run the program checks the total against the binomial coefficient. Representatives can independently be counted as half the sum of that coefficient and the coefficient of z^k in (1+z²)^38 (1+z)^6.

Run from a directory containing support/ports.txt and the evidence files, with assertions enabled.

```sh
c++ -O3 -std=c++17 evidence/upgrade.cpp -o upgrade
./upgrade 6
```

A full search without a witness ends in a COMPLETE line covering [0,82). A witness would instead cause immediate output of FOUND and the final graph. The optional range arguments allow dividing the search by minimum selected edge index after symmetry reduction. The optional CPU cap, if reached, prints INCOMPLETE.

## Scope of the upgrade bound

The output for k=6 is in `evidence/k6.log`. The conclusion is universal over injections and does not assert the existence of a 42-vertex graph.

The full run completed, with 350,161,812 deletion sets accounted for by 175,090,682 representatives. Of those representatives 109,549 passed the two path tests and neighbor count for 41. There were 19,669,448 recursive pairing calls and 7,379,992 complete pairing checks. No qualifying graph survived. **Every qualifying upgrade loses at least seven old links**, or equivalently retains at most 75.

## Replay of smaller loss counts

For every k from 2 through 5 the same executable also completed a full run (replace 6 in the invocation by k). The results reproduce the stated prior exclusion and make the upgrade calculation independent of it. Fewer than two losses are impossible because the four new incidences at old vertices must each use a released stub.

| k | Deletion sets | Representatives | Passed preliminary tests | Pairing calls | Final checks |
|---:|---:|---:|---:|---:|---:|
| 2 | 3321 | 1687 | 0 | 0 | 0 |
| 3 | 88560 | 44404 | 5 | 57 | 0 |
| 4 | 1749060 | 875174 | 80 | 2869 | 952 |
| 5 | 27285336 | 13645160 | 1873 | 185968 | 66174 |
| 6 | 350161812 | 175090682 | 109549 | 19669448 | 7379992 |

The six-miss two-loss example above is for the supplied graph. The public three-miss report concerned a family and is not used here. The necessary tests discard many graphs that fail the diameter condition, so the larger searches prove exclusion only and do not optimize the number of missed pairs among failures.
