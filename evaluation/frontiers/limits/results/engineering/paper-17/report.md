# Order 50 requires girth six, and an upgrade requires at least seven lost links

I address the engineering alternative on the supplied graph. The independent verifier in `evidence/base.py` reads all 82 edges, checks simplicity and regularity and finds 82, 243 and 495 unordered pairs at distances one, two and three respectively. The supplied pretrial bound of six losses is a premise. Here is a further test for exhausting the possible upgrades.

## Reduction

Relabel the image of each old vertex with its old label and call the remaining vertex 41. This covers every injection, even when there are many for the same graph. The degree-three ball bound of 40 forces regularity at order 42. Fix the exact deleted subset D of old edges, of size k. Start from the remaining edges with an isolated vertex 41. Complete its four slots and the 2k old slots by adding k+2 edges. Exclude every old edge, including deleted ones, from the addition choices. In particular all four edges incident with 41 and k−2 new old-to-old edges must be added. The assignment of those four neighbors is free.

In any partial completion, call a vertex with a free slot deficient. If two full vertices u,v are further apart than three, a future path between them of length at most three must have **exactly** three edges. Its outside edges are present already. The middle edge must be new, joining a deficient neighbor of u to a deficient neighbor of v. This gives two exact pruning rules.

* For each original edge xy in D, consider neighbors u of x other than y and v of y other than x further apart than three after removing just xy. If the endpoints of D miss the set obtained from the union of the closed old neighborhoods of u,v by dropping x,y, completion is impossible. Indeed u,v are distinct from x,y and would both be full, with their only possible deficient neighbors x,y. The edge xy is forbidden.
* During completion, for each distant pair of full vertices, test for any available joining edge as above. If one side has just one deficient neighbor x with just one slot, its partner must be in the opposite neighborhood. This can be intersected over any number of distant partners of the same full vertex. A singleton forces the edge. Otherwise branch on all remaining choices for that slot, or on all legal partners of any deficient vertex. If a vertex has fewer available partners than slots, reject. Every branch reduces the number of free slots, and every feasible completion follows at least one branch. Different orders of filling multiple slots may count the same graph repeatedly. Finally check all pairs explicitly.

The supplied permutation in `evidence/exhaust.cpp` is checked to be an involutory automorphism. Therefore it suffices to test one of each pair of related deleted subsets. This uses symmetry only of the input, imposing none on the completion.

Run `python3 -B -S evidence/base.py` from a directory containing `support/ports.txt` and the evidence directory. Compile with `c++ -std=c++17 -O3 evidence/exhaust.cpp -o exhaust` with assertions active. The three arguments to `./exhaust` are k and a half-open range of first edge indices, with 0 82 for a complete pass. Counts follow below.

A first direct run at k=6 with first edge index zero tested 24,831,424 canonical subsets. Of these 1,619,445 passed the first pruning rule and none yielded any solution. This partial count alone does not exhaust six losses. To check coverage for a full run independently, `base.py` computes the exact number of orbits from the fixed edges and interchanged pairs. It also exhausts the two-loss case directly by breadth first searches.

## Separate theoretical result

The self-contained proof in [pentagon.md](evidence/pentagon.md) excludes every order-50 graph containing a pentagon under the given premises. It uses only the supplied sphere and girth information, pentagon disjointness, and two-layer incidence counting. It does not depend on the upgrade computation.

## Full six-loss result

A complete run on the supplied input with arguments `6 0 82` returned the following.

```
6 0 82 sets 176590850 tested 175090682 gated 11022452 leaves 19 solutions 0
8 11022452 forced 8706698
7 8885877 forced 3371330
6 3444176 forced 772901
5 780476 forced 125487
4 126280 forced 7947
3 8247 forced 816
2 834 forced 81
1 81 forced 19
0 19 forced 0
```

The first count is how many tuples were reached before the final symmetry test, after partial symmetry pruning. The count after the full symmetry test is 175,090,682. Each subset is generated in strictly increasing order, at most once. For each selected index q whose image r is missing, the final loop in `del` considers the two indices q,r. Their union over such q is precisely the symmetric difference of the subset and its image, since the permutation is an involution. The test keeps the set containing the least differing index, and keeps invariant sets. Therefore no two tested sets are in the same orbit. Comparing the count against the independently computed orbit count certifies full coverage even without relying on the earlier prefix pruning. For clarity, that shortcut skips when a new edge forces a smaller unselected image j than every currently selected smaller member of an unmatched orbit. The variable sym tracks the least selected q with image r>q still missing, or 82 if none.

The gated count is how many subsets passed the static first rule. The lines below give remaining-edge count, calls at that depth and number of early forced branches. Only 19 calls reached a full graph to check by expansion through three steps. None passed. The other branches end by proved necessary conditions.

Together with the supplied premise excluding all losses through five, this proves **every qualifying order-42 upgrade loses at least seven old links**, over every injection. The independent runs below also reproduce the earlier exclusion. The bound does not assert existence at order 42. No claim about losses seven and above follows.

### Independent counts and earlier cases

The six fixed edges are 0–10, 0–26, 10–26, 12–20, 22–37 and 29–32. The other 76 edges form 38 exchanged pairs. Thus the fixed k-subsets are counted by the coefficient of t^k in (1+t)^6 (1+t²)^38, since an exchanged pair is either entirely present or entirely absent. Average this number with the binomial coefficient C(82,k) to get the number of orbits. The complete runs, including a fresh reproduction through five, gave the following.

| k | Subsets | Invariant | Tested orbits | Passed static rule | Final checks | Valid |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 3321 | 53 | 1687 | 7 | 0 | 0 |
| 3 | 88560 | 248 | 44404 | 186 | 0 | 0 |
| 4 | 1749060 | 1288 | 875174 | 10033 | 0 | 0 |
| 5 | 27285336 | 4984 | 13645160 | 390883 | 6 | 0 |
| 6 | 350161812 | 19552 | 175090682 | 11022452 | 19 | 0 |

Replay each row with `./exhaust k 0 82` replacing k by the row number. Fewer than two losses cannot provide four old slots. These runs therefore also establish the seven-loss bound without using the pretrial computation.

The independent direct two-loss check finds the unique best pair of deleted edges on this input to be 6–12 and 16–20. Add vertex 41 adjacent to 6, 12, 16, 20. The order-42 distances one through four occur 84, 246, 525 and 6 times. The distance-four pairs are (10,12), (12,14), (10,20), (20,30), (0,41), (26,41). This failed candidate is the best in that direct two-loss scan only. The public three-pair lead concerned a wider family. The larger-loss pruned searches certify infeasibility and do not optimize the number of distance violations. The best verified qualifying order here remains 41.

## What remains

Girth above six would make all 53 nonbacktracking walks from a single root have distinct endpoints. Thus girth six is the only remaining case at order 50. A spectral approach using the commuting row-sum-three matrix gave the necessary nonprincipal condition |λ³ + λ² − 6λ − 3| ≤ 3 by the row-sum bound, but I found no contradiction for the girth-six case. The overall interval 41 through 50 remains open here.

The following proof is reproduced in full so the theoretical conclusion can be checked independently.
# Exclusion of order 50 when there is a pentagon

Assume a simple graph of order 50 with maximum degree four and diameter at most three. By the given premises it is four-regular with girth at least five and distinct pentagons are vertex-disjoint. Suppose C is a pentagon.

Call the neighbors outside C of a vertex i of C the set B_i. The five sets are disjoint pairs by girth, and each of their ten vertices belongs to just one pair. Call their union B and the remaining 35 vertices T. No edge lies inside B. Indeed an edge within a pair makes a triangle, an edge between pairs based at consecutive vertices makes a quadrangle, and an edge between pairs based two steps apart makes a different pentagon meeting C. A vertex t of T cannot have two neighbors in a single pair by girth, or neighbors in two consecutive pairs because this gives a different pentagon meeting C. Thus t has at most two neighbors in B, since an independent subset of a pentagon has size at most two.

A t with two neighbors in B yields a hexagon H(t). Follow the two edges to its neighbors, their edges to their bases on C, and the two-edge arc on C between the bases. This hexagon contains three vertices of C. For **each** of these three, the opposite vertex on H(t) lies outside C, and the two halves of the hexagon are distinct nonbacktracking walks of length three to that opposite vertex.

Through any vertex c of C there can be at most one such H(t). Indeed the 53 nonbacktracking walks from c of lengths zero through three cover all 50 vertices, with three excess occurrences. The two vertices two steps away on C each account for at least one excess occurrence via the two arcs. Among targets outside C this leaves at most one repeated target, with at most two walks ending there. Every H(t) through c must use that same pair of walks from c, whose union determines the entire hexagon. Different t give different hexagons since t is the only T-vertex on H(t). As any two three-element subsets of C intersect, there is at most one t with two neighbors in B.

Now the ten vertices of B send 30 edges to T. At least five of the 35 vertices of T have no neighbor in B. Each such vertex v must connect to all five vertices i of C by paths of length at most three. Every path achieving this must have the form v–u–b–i with u in T and b in B_i. This follows from v having no neighbor in B or C and no neighbor at distance one from C. The four neighbors u of v must therefore collectively meet all five pairs through their B-neighbors. At least one of the four has two neighbors in B. Yet the unique possible such u has at most two neighbors in T, and cannot be adjacent to five different vertices v. Contradiction.

Consequently the entire pentagon case is excluded with no assumption on automorphisms or on other cycle counts. Any order-50 example must have girth at least six.
