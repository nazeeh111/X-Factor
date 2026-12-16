# Upgrading the supplied network

Fix an arbitrary injection of the 41 original vertices into 42. By relabeling the target, we may assume this is the identity with 41 the new vertex. All target degrees must be four, by the degree-three bound in the question. Net growth is two edges, four of which must meet 41. Thus at least two original edges must be absent. At exactly two losses the deleted edges must be disjoint and the four new links to 41 forced.

I checked the input and all such two-loss edits by BFS from each vertex with `python3 -B -S evidence/reference.py`, run in the directory containing support/ and evidence/. The original simple 4-regular graph has 82, 243, 495 unordered pairs at distances 1, 2, 3 respectively. Of 3,075 disjoint edge pairs, the unique best deletes (6,12) and (16,20), giving 84, 246, 525, 6 pairs at distances 1 through 4 respectively. This is consistent with the supplied stronger five-loss exclusion. The public three-miss report concerns a family of graphs, so its minimum need not agree on this input.

## Exhausting larger loss budgets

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

## An independent restriction at order 50

**Theorem.** A qualifying 50-vertex graph cannot contain a pentagon (a cycle of length five).

**Proof.** Use the supplied regularity, girth bound, excess count and disjointness of distinct pentagons. Every vertex c on a pentagon lies on at most one 6-cycle. Indeed the pentagon gives a length-two path and a length-three path from c to each of two vertices, consuming two of the three excess walks. A 6-cycle gives two distinct length-three paths from c to its opposite vertex. Their endpoint cannot be closer than distance three. Distance one would give a 4-cycle, and at distance two each of the length-three paths together with the shorter path would give a distinct pentagon through c (girth at least five prevents internal intersections). So this pair costs another excess walk. Two 6-cycles would require either two opposite endpoints or at least three length-three paths to a single endpoint, each impossible. The two paths determine the cycle.

Suppose C is a pentagon. Each of its five vertices has two outside neighbors. These ten are distinct by girth, and form an independent set L. In fact any link in L gives a cycle of length at most five meeting C, using a shortest arc on C between the attachment vertices. Let T be the vertices at distance two from C. There are 30 links from L to T. For each t in T, label it by every vertex of C from which it is reached through L in two steps. Two such paths cannot have the same start by girth. Their starts cannot be consecutive by pentagon disjointness. Hence at most two labels occur, and a double label gives a 6-cycle using three vertices of C, via the unique two-edge arc of C between the labels. There can be at most one double-labeled vertex: any two such 6-cycles would be distinct and would share a vertex of C, contradicting the first paragraph.

There are at least 50 − 5 − 10 − 30 = 5 remaining vertices. For each such vertex z, all five vertices of C must reach z in exactly three steps. Every such path moves successively through L and T to z. Thus the neighbors of z in T must together carry all five labels. With degree four, z must be adjacent to a double-labeled vertex. But there is at most one such vertex and it has only two links left after its links to L. It cannot serve five vertices. This proves the theorem.

This restriction uses no symmetry or spectral hypothesis. It leaves the girth-at-least-six case at order 50.
