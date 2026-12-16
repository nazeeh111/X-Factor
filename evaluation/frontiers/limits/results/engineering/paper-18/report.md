# Excluding 50 vertices under a three-hop limit

**Result.** The maximum order in the question lies between **41 and 49**, inclusive. I exclude order 50 by a short proof when a pentagon occurs and a finite enumeration otherwise. Separately, every qualifying upgrade of the supplied graph to order 42 loses **at least seven of its 82 links**, for every injection. Neither result assumes the existence of a qualifying 42-vertex graph.

I use the supplied premises that orders 51 through 53 are excluded, every qualifying graph at order 50 is 4-regular of girth at least five, and distinct pentagons there are vertex-disjoint. The radius-three count excludes larger orders and gives exactly three excess nonbacktracking walks per vertex at order 50. All graphs here are simple and undirected. The two computations below are independent. Their replay commands assume a working directory containing the supplied support/ and the submitted evidence/, with assertions enabled, Python 3 and a C++17 compiler supporting the usual population-count and count-trailing-zero builtins.

## Order 50 with a pentagon

**Theorem.** A qualifying 50-vertex graph cannot contain a pentagon (a cycle of length five).

**Proof.** Use the supplied regularity, girth bound, excess count and disjointness of distinct pentagons. Every vertex c on a pentagon lies on at most one 6-cycle. Indeed the pentagon gives a length-two path and a length-three path from c to each of two vertices, consuming two of the three excess walks. A 6-cycle gives two distinct length-three paths from c to its opposite vertex. Their endpoint cannot be closer than distance three. Distance one would give a 4-cycle, and at distance two each of the length-three paths together with the shorter path would give a distinct pentagon through c (girth at least five prevents internal intersections). So this pair costs another excess walk. Two 6-cycles would require either two opposite endpoints or at least three length-three paths to a single endpoint, each impossible. The two paths determine the cycle.

Suppose C is a pentagon. Each of its five vertices has two outside neighbors. These ten are distinct by girth, and form an independent set L. In fact any link in L gives a cycle of length at most five meeting C, using a shortest arc on C between the attachment vertices. Let T be the vertices at distance two from C. There are 30 links from L to T. For each t in T, label it by every vertex of C from which it is reached through L in two steps. Two such paths cannot have the same start by girth. Their starts cannot be consecutive by pentagon disjointness. Hence at most two labels occur, and a double label gives a 6-cycle using three vertices of C, via the unique two-edge arc of C between the labels. There can be at most one double-labeled vertex: any two such 6-cycles would be distinct and would share a vertex of C, contradicting the first paragraph.

There are at least 50 − 5 − 10 − 30 = 5 remaining vertices. For each such vertex z, all five vertices of C must reach z in exactly three steps. Every such path moves successively through L and T to z. Thus the neighbors of z in T must together carry all five labels. With degree four, z must be adjacent to a double-labeled vertex. But there is at most one such vertex and it has only two links left after its links to L. It cannot serve five vertices. This proves the theorem.

This restriction uses no symmetry or spectral hypothesis. It leaves the girth-at-least-six case at order 50.

## Order 50, girth at least six

The following reduction and exhaustive check address the remaining case. They do not require an automorphism or any condition on the spectrum.

### Choosing an edge and exposing two trees

At any vertex the 36 nonbacktracking walks of length three all end at distance three, by girth. There are 33 such endpoints since the first three layers, counting the root, have sizes 1, 4 and 12. If an endpoint occurs m times, every two of its paths give a 6-cycle through the root (their interiors are disjoint by girth). Such pairs count distinct cycles because each 6-cycle through the root has a unique opposite vertex and pair of paths. Since m choose 2 is at least m−1, there are at least three cycles through the root. Among its four incident edges some edge uv lies in at least two 6-cycles.

Grow the depth-two trees on the two sides of uv, omitting the edge uv in the growth. The six children of u and v will be called branches, with three on the left and three on the right. Their three children apiece are the 18 labels, nine per side in three groups of three. These 26 tree vertices (including the two roots) are distinct by girth. Any additional edge between them has to span tree distance at least five. The only possibility is a label on one side linked to a label on the other. Call such links crosses. Their number h is the number of 6-cycles through uv, so h is at least two.

The other 24 vertices form W. Each w in W must have a neighboring label on **each** side to reach the two roots within three steps. Indeed it has no root or branch neighbor, and a three-step path starting by crossing uv from one root would put it in the other tree. Each side sends 27−h edges into W, so h is at most three. Two labels of one group cannot be adjacent to the same w, since this gives a 4-cycle. It follows that the following three cases exhaust the possibilities.

* Case 0 has three crosses. Each w has one label per side. The graph on W is a disjoint union of cycles.
* Case 1 has two crosses. One vertex α has two left labels, one vertex β has two right labels, and α and β are distinct. The graph on W consists of a path from α to β and possibly cycles.
* Case 2 has two crosses and α = β. There is an isolated vertex in W with two labels on each side, and the rest are cycles.

All cycles in W have length at least six. The path can be a single edge.

### A small family of incidence matrices

Make a binary 9 by 9 matrix P of left versus right labels. Enter 1 if the labels are linked by a cross or have a common neighbor in W. All these entries are distinct since a repetition would give a triangle or 4-cycle. Every row hits each of the three column groups, and conversely. To see this, from a left label one must reach each right branch in at most three steps. The route via the right root is too long, so one must first reach a label of that group in at most two steps. This is possible only by a cross or a shared W neighbor.

View P as nine 3 by 3 blocks. Each label has three edges beyond its branch. Each contributes one entry in its row or column, with one extra if it reaches two opposite labels through a special W vertex. Hence the following normalizations use only relabeling.

* In case 0 the row and column sums are three. Every block is a permutation matrix. Number groups and positions within a group from 0 to 2. Make blocks in block row 0 and block column 0 identities. First arrange block (0,0), then freely renumber within each other group to arrange its block incident with group 0. There are at most 6⁴ choices left.
* In case 1 only the sole left label of β and sole right label of α have sum four. Put each at position 0 in group 0 on its side. Since each row and column reaches all three groups, a block has three entries, except for the unique extra entry in block (0,0). More explicitly, the excess above three per block is nonnegative, and the row-group and column-group totals of excess are both (1,0,0). Inside that block the row and column sums are (2,1,1). If the central entry (0,0) is absent, this forces two disjoint two-edge stars. If present, independently renumber positions 1 and 2 on each side so that the entries are (0,0), (0,1), (1,0), (2,2). Normalize the other blocks touching group 0 to identities as before. There are at most 2·6⁴ choices.
* In case 2 put the two exceptional labels on each side at position 0 in groups 0 and 1. Each exceptional label has sum four. The row-group and column-group totals of excess are both (1,1,0), so we can number the groups so the two blocks with four entries are (0,0) and (1,1). Both contain their central entry from the isolated vertex. Normalize these two blocks independently as in the preceding case. Blocks (0,1) and (1,0) are permutations fixing 0, with two choices each. Normalize blocks (0,2) and (2,0) to identities by renumbering within group 2 on each side. This leaves three freely chosen permutations and at most 4·6³ choices overall.

In cases 0 and 1 one can retain the least matrix under swaps of groups 1 and 2 independently on either side and transposition. All these operations preserve the indicated normalization. Transposition exchanges the roles of the two trees and of α and β when distinct. No such pruning is used in case 2.

Recover the possible fixed graphs K as follows. In case 1 choose any two entries in the exceptional column at left labels of distinct groups to give α its neighbors. Remove these entries. Choose any two remaining entries in the exceptional row at right labels of distinct groups to give β its neighbors and remove those entries. In case 2 remove the four entries representing the isolated vertex. From the remaining ones choose every possible h-subset as crosses. Each leftover entry represents one ordinary w with the two indicated neighbors. The order of these w's is immaterial. Keep all tree edges and the central edge. Only edges inside W are now unknown.

### Completing paths and cycles

Write Bᵢ(w) for the vertices at distance at most i from w in K, intersected with the set F of all 18 labels and six branches. For an edge wz inside W to be legal we require K-distance at least five, since otherwise the edge creates a cycle of length at most five. Exclude the isolated vertex from the legal partners and require sufficiently many legal partners for each vertex. In a component of W let T₁(w) and T₂(w) denote the first and second neighbors along its path or cycle (in both directions, where present). A necessary condition for every w is

    F = B₃(w) ∪ ⋃_{z ∈ T₁(w)} B₂(z) ∪ ⋃_{z ∈ T₂(w)} B₁(z).

In fact any path of at most three steps from w to F using edges inside W must use them at the start. To leave W and come back before using such an edge takes at least two steps, leaving no step to reach F. So the displayed right side is exactly the reachable part of F. In particular second neighbors can supply labels only, never branches.

The code generates the path first when present, starting at α and terminating at β. Otherwise it starts a cycle at the least unused vertex. It tries every legal unused next vertex, and also closes a cycle when the edge back to its start is legal, length is at least six and the second vertex is smaller than the last (orientation). It repeats on the unused vertices. Appending z fixes both first neighbors of the preceding vertex d, unless d is the cycle start. Any branches still missing at d must now be in B₂(z). It also fixes the two-step window at the vertex just before d if there are enough preceding vertices or the component is a path. Any targets still missing there must be in B₁(z). These are the early tests in `extend`. Every closed component is tested at all its vertices, wrapping the windows around cycles and truncating them at path ends. The isolated vertex, if present, must already reach F in K. No test assumes that the fixed graph already has the required diameter.

### Replay and coverage for girth six

```sh
c++ -std=c++17 -O3 evidence/six.cpp -o six
./six
```

Here is my output, with counters in program order. The vertices in the code are left labels 0–8, right labels 9–17, branches 18–23, W 24–47 and roots 48 and 49. The first two vertices in W represent α and β when distinct. The first alone represents the isolated vertex in case 2.

| Case | Matrices | Marked | Skeletons | Started | Extensions | Components | Full |
|---:|---:|---:|---:|---:|---:|---:|---:|
|0|201|201|587925|583803|12526536|546|0|
|1|402|9246|2551896|1612927|2093082|1067|0|
|2|864|864|259200|0|0|0|0|

Marked counts the choices after special vertices are identified. Skeletons counts all choices of crosses from 27, 24 and 25 entries respectively. Started counts the fixed graphs passing the initial legal-degree and isolated-vertex tests. Extensions counts calls on partial sequences. Components counts successful individual component closures, possibly several per fixed graph. Full counts decompositions covering all of W. The last column vanishes in every case. Consequently even this necessary set of distance conditions is impossible. No reliance on the final full-graph check in the code is needed.


### Independent counts and an isolated-vertex check

Here are ways to check the normalization and the first several counters without running the search.

* The free 2 by 2 array of permutation blocks in cases 0 and 1 is acted on by eight symmetries. For the four operations without transposition the fixed-array counts are 6⁴ for the identity and 6² for each of the other three. Transposition inverts each permutation as it moves it. Two of the remaining operations fix two positions and exchange the other two, giving 4²·6 each since there are four self-inverse permutations. The last two act by a single four-cycle, giving 6 each. The average is 201 orbits by the orbit-counting lemma. This applies separately to each of the two exceptional blocks of case 1.
* In case 1, before disallowing overlap, each special vertex has five possible pairs of entries, from four choices of labels with group multiplicities 2,1,1. If the entry at the exceptional row and column is present, two of the five choices on each side use it, so four joint choices must be removed. Otherwise no overlap is possible. This gives 201·(25+21) = 9246 markings. The three skeleton counts are therefore 201 times 27 choose 3, 9246 times 24 choose 2, and 864 times 25 choose 2.
* Case 2 is also impossible directly. The isolated vertex in W is adjacent to labels in groups 0 and 1 of each side. To reach all three left labels of group 2 within three steps, its two right neighbors can supply at most two, by their single entries each in the block row of group 2. A route through one of its two left neighbors to a different left group in two more steps would need either a common W neighbor or two crosses sharing a right endpoint. The isolated vertex itself is the only W vertex with two left labels, neither in group 2. Thus the two crosses must share a right endpoint. By symmetry they must also share a left endpoint, contradicting simplicity.

## Upgrading the supplied network

Fix an arbitrary injection of the 41 original vertices into 42. By relabeling the target, we may assume this is the identity with 41 the new vertex. All target degrees must be four, by the degree-three bound in the question. Net growth is two edges, four of which must meet 41. Thus at least two original edges must be absent. At exactly two losses the deleted edges must be disjoint and the four new links to 41 forced.

I checked the input and all such two-loss edits by BFS from each vertex with `python3 -B -S evidence/reference.py`, run in the directory containing support/ and evidence/. The original simple 4-regular graph has 82, 243, 495 unordered pairs at distances 1, 2, 3 respectively. Of 3,075 disjoint edge pairs, the unique best deletes (6,12) and (16,20), giving 84, 246, 525, 6 pairs at distances 1 through 4 respectively. This is consistent with the supplied stronger five-loss exclusion. The public three-miss report concerns a family of graphs, so its minimum need not agree on this input.

### Exhausting larger loss budgets

The certificate is a short exhaustive C++17 program in `evidence/loss.cpp`. Here and below, neighborhoods are open unless written as closed. Take any loss set D of k original edges in G. Write S for its endpoints and distinguish vertices of S incident to multiple losses from the others. All new edges must be between vertices of S and/or the new vertex X. No new edge may belong to G since D specifies the **exact** set lost.

### Local tests before completing D

For either orientation uv of a lost edge, suppose u has only one loss. It has only one new neighbor. Write F for G with only uv deleted. Every old path that survives all deletions is also in F.

* If z is outside the closed neighborhood of S in G and at distance greater than three from u in F, any final path of length at most three from u to z must have a new edge. Both z and all its neighbors are old vertices outside S, so the last two edges are old. Thus the new neighbor of u must be an old vertex in S at G-distance at most two from z.
* Take an F-neighbor a of u outside S whose only G-neighbor in S is u. For each F-neighbor b of v outside S with F-distance greater than three from a, a final path of length at most three from a to b must again have a new edge. As the ends are outside S, only the middle edge may be new. Thus u must connect to an old vertex in S adjacent to b in G.

The program intersects all these requirements on u with S minus the closed G-neighborhood of u. If any constraint applies, an empty intersection rejects D, and even with nonempty intersection u is unavailable to X. There must be at least four distinct possible neighbors of X. Multiply deficient vertices count as possible neighbors without these tests. In the code `far` lists the first type of requirements, `need` the second. Each direction stores masks for the three F-neighbors a, namely their closed G-neighborhoods minus u and their corresponding far-away b's. These are necessary tests only.

### Completion

Start with G minus D plus the isolated X. Unsaturated vertices are those with remaining degree to fill. If two saturated vertices are still at distance above three, their only possible repair uses one new middle edge joining unsaturated neighbors of the two. Branch over **all** such edges. If no such pair exists, choose any unsaturated vertex and branch over all possible unsaturated partners. Loops, duplicates and original edges are forbidden, and X needs distinct partners. Each step spends two available degree slots, so this recursion terminates. It includes every successful completion by induction, allowing duplicate visits. A fully saturated graph passes only if all its radius-three balls are full. Distances here are tested by expanding the closed ball one step at a time with bit sets.

### Coverage of deletion sets

The program verifies an explicit involutory automorphism of the labeled input (array `pi`). Order the edge list with exchanged pairs consecutive, then fixed edges last. Take increasing k-subsets and whenever there is a first exchanged pair represented by just one member, retain the subset selecting the first member. Applying the automorphism interchanges the two choices while preserving all feasibility conditions. The flag `tied` defers deciding a just-selected first member until the next index is known. Invariant sets have weight one and the other representatives weight two. The program checks the total against the binomial coefficient for each k.

### Replay and result

In the same directory as above, use the following commands with assertions enabled and a C++17 compiler supporting the usual count-trailing-zero and popcount builtins.

```sh
c++ -std=c++17 -O3 evidence/loss.cpp -o loss
./loss 6 < support/ports.txt
```

The exact counts are as follows. The last two columns count recursion entries including starts, and fully saturated visits, respectively. No successful leaf occurred. A successful leaf would print the graph and exit with code 1.

| k | Representatives | Weighted | Passed local tests | Calls | Leaves |
|---:|---:|---:|---:|---:|---:|
|2|1,687|3,321|0|0|0|
|3|44,404|88,560|5|10|0|
|4|875,174|1,749,060|80|401|0|
|5|13,645,160|27,285,336|1,873|8,369|10|
|6|175,090,682|350,161,812|109,549|578,593|32|

**Conclusion.** Every qualifying upgrade to 42 vertices loses at least seven of the original 82 edges, even with arbitrary relabeling and all rewiring among old vertices allowed. This improves the supplied exclusion by one loss. It establishes neither existence at order 42 nor sharpness of the edit bound. The search for larger k than two here targets diameter three only, so its pruning need not preserve the smallest number of violating pairs in a near miss.

## Overall result

**No simple undirected graph on 50 vertices with maximum degree four has diameter at most three.** The pentagon argument and the three-case enumeration cover all possibilities granted by the girth premise. Together with the supplied exclusions and checked lower example this narrows the range to **41 through 49**. I did not resolve the exact maximum or find a 42-vertex graph. The seven-loss result above is a separate universal constraint on any such upgrade.
