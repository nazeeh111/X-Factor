# The pentagon case at order 50

**Theorem.** Any qualifying graph on 50 vertices has girth at least six.

Assume a qualifying graph of order 50 contains a pentagon C. Use the stated premises of 4-regularity, girth at least five, three excess nonbacktracking walks at each vertex and vertex-disjointness of distinct pentagons.

Every vertex of C belongs to at most one hexagon. Indeed, among walks of at most three steps from that vertex the pentagon uses two excess units, one each for the two other vertices at cyclic distance two. A hexagon through the vertex gives two distinct three-step walks to the opposite vertex. They cannot both be among the walks already accounted for, since the pentagon supplies at most one three-step walk per endpoint. With only one excess unit remaining, at most one endpoint can admit this pair of three-step walks and there can be only two such walks to that endpoint. They determine the hexagon.

Let X be the vertices at distance one from C, Y those at distance two and Z the rest. The 10 edges leaving C lead to 10 distinct vertices of X, each joined to just one vertex of C. A second attachment would make a triangle or square. Label each x in X by its attachment on C. No two vertices of X are adjacent. Their edge together with the two attachment edges and a shortest arc of C would make a triangle, square, or a second pentagon intersecting C.

There are therefore 30 edges from X to Y. In particular |Y| ≤ 30, so |Z| ≥ 5. If a vertex y in Y has two neighbors in X their labels must be distinct and nonadjacent on C, since equal labels would give a square and adjacent ones a second intersecting pentagon. Three pairwise nonadjacent labels on C are impossible. A vertex y with two neighbors in X lies on a hexagon through the three vertices of the length-two arc between their labels. Two different such y would give distinct hexagons, each containing three vertices of C and hence sharing a vertex of C. This contradicts the bound of one hexagon there. Thus at most one y has two neighbors in X.

Every z in Z must reach **each** of the five vertices of C in exactly three steps. Such a path necessarily runs z–y–x–c with y in Y and x in X. If every Y-neighbor of z had a single X-neighbor, at most four labels would be reachable. Consequently every z must be adjacent to the one possible double attachment y. That y has at most two available links after its links to X, insufficient for at least five vertices of Z. This proves the theorem.

# Editing the supplied 41-node graph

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

**Every qualifying 42-node upgrade loses at least seven supplied links.** Exhaustion through six gave the following counts. The first numeric column counts distinct deletion sets. The later columns count visits, with possible repetition. The full record is in evidence/upgrade.log.

| k | deletion sets | after immediate filter | capacity checks | new vertex reaches all | qualifying |
|---:|---:|---:|---:|---:|---:|
|2|3,321|10|5|0|0|
|3|88,560|342|90|0|0|
|4|1,749,060|19,930|9,460|4|0|
|5|27,285,336|780,948|743,302|336|0|
|6|350,161,812|22,040,769|79,741,511|8,046|0|

This independently agrees with the supplied exclusion through five and extends it by one. The reference graph has unordered pair counts 82, 243, 495 at distances one, two, three respectively and is the largest qualifying graph obtained here. The tests per original edge have frequency distribution 2:5, 3:32, 4:28, 5:4, 6:12, 8:1. The pruned search does not optimize the number of distant pairs in a failing graph.
