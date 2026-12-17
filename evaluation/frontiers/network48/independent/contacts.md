# A leaf-distance test for four and five cross edges

This is an independent post-trial investigation. Assume a simple 4-regular graph of order 48, girth at least six and diameter at most three. The [repeat argument](repeats.md) forces an edge on four or five six-cycles. We examine **any** such edge. The test allows arbitrary multiplicities of paths between vertices.

## Fixed data

Write the edge as uv, with three other neighbors on each side, called parents. Each parent has three leaf neighbors. Call the leaves on the two sides A and B, grouped by parent. By girth the 18 leaves are distinct and the only possible additional edges within these 26 vertices run from A to B. Each such cross edge gives one six-cycle using uv, and conversely.

Call the 22 remaining vertices C. Distance to u and v forces each to touch both A and B. It touches at most one leaf of a given group by girth. With q cross edges each side supplies 27−q leaf incidences to C. At q=5 every C vertex touches one leaf per side and has two remaining neighbors in C. Call this ordinary. At q=4 there are two possibilities.

* There is one isolated C vertex touching two leaves per side. The other 21 are ordinary.
* Two C vertices P and Q have respective leaf counts (2,1) and (1,2) on the two sides, and thus one neighbor each in C. The other 20 are ordinary.

Make a bipartite graph H on the leaves. Every direct cross edge is marked. Each C vertex contributes all pairs of its A and B neighbors as unmarked edges. No pair occurs twice, since that would give a triangle or quadrangle. Every A leaf must appear opposite every B **group** at least once. Indeed, to get to a B parent in three steps an A leaf needs a direct edge to a leaf of that group or a common C neighbor with a leaf of the group. There is no shorter route through v or the A parent. Interchange the sides for the reverse requirement. Group the edges of H into the nine blocks defined by one group on each side.

## Exhaustion of incidence patterns

Number groups on each side 0,1,2 and internal leaf positions in each group 0,1,2. A perfect matching in a block is a permutation taking row positions to column positions.

**Five marks.** Every leaf has degree three in H. The group requirement forces all nine blocks to be perfect matchings. After choosing a row and column as the first, label the leaves of the first row at will. Align each column using its matching to the first row, then align each remaining row by the first column. Only four permutations remain free. Two of the five marks have a common row by pigeonhole. Call that row the first and one of the two marked columns the first. Put the first marked leaf at internal position 0. The second mark can be in the same column at position 1, in another column at position 0, or in another column at position 1. Choose column 1 for the other column when needed. This uses exactly the previously free choice of labels. The program tries all three choices and puts three additional marks anywhere among the remaining 25 positions. There are 6^4 × 3 × C(25,3) = 8,942,400 inputs, allowing repetitions.

**Isolate.** Only its four leaf neighbors have degree four in H, two in distinct rows and two in distinct columns. Each of these leaves has one duplicated opposite group. Counting entries of a block by its rows and by its columns shows that the two blocks of size four match the exceptional rows to the exceptional columns bijectively. Name these blocks (0,0) and (1,1), with the exceptional leaves at position 0. Delete from each of those blocks the edge of the isolate between the exceptional leaves. They become perfect matchings, each avoiding position 0 to 0. The isolate's other two edges give position 0 to 0 in (0,1) and (1,0).

Label the other positions of row 0 and column 0 so that block (0,0) swaps positions 0 and 1. Align (0,1), (1,0), (0,2), (2,0) as identity. The first two preserve the required exceptional positions. Try all permutations on the remaining four blocks subject to the avoidance in (1,1). Of the 27 matching edges, two belong to the isolate. Among the other 25 select four marks. This gives 4 × 6^3 × C(25,4) = 10,929,600 inputs.

**Two ends.** Let a be the unique A neighbor of Q and b the unique B neighbor of P. Only a and b have degree four in H. Put them in row 0 and column 0 at internal position 0. Counting entries both ways shows that (0,0) alone has size four, with degree pattern (2,1,1) on each side. Up to permuting the remaining two positions on either side, the possible lists of position pairs are

* (0,0), (0,1), (1,0), (2,2) if ab is present
* (0,1), (0,2), (1,0), (2,0) otherwise.

Align the four blocks (0,1), (0,2), (1,0), (2,0) as identity, with all four remaining permutations free. P has two A neighbors matched to b in distinct groups. Their possibilities are X, the two outer groups, Y, a non-a neighbor in row 0 and one outer group, or Z, a and one outer group. For Y use position 1 of row 0. It is forced in the first list and the two choices are interchangeable in the second. A single outer group can be named 1 by swapping rows 1 and 2. Q has the analogous choices among columns, independently. Interchanging the two sides swaps the two types. With ab present use XX, XY, XZ, YY and YZ. ZZ would repeat ab. With ab absent use XX, XY and YY. All four edges supplied by P and Q are now prescribed. Select four marks among the remaining 24 entries. The total is 8 × 6^4 × C(24,4) = 110,170,368 inputs.

## Necessary distance tests

Form the static graph G with all edges except those inside C. All static distances used by the programs are computed on this graph, including routes through sibling leaves. Number the leaves 0 through 17, parents 18 through 23, roots 24 and 25, and C vertices 26 through 47. The label of z in C consists of all its attached leaves and its colors are their parent groups.

Any route of length at most three from a leaf i to another leaf using a new edge has exactly the form i–z–w–j. Any route of length at most three from z in C to a parent using a new edge must go through its new C neighbor and a leaf of the specified group. Thus all leaf targets beyond static distance three must be supplied by new edges between the respective C-neighbor sets. Missing parents at z must be represented among colors of its C neighbors.

A candidate new edge zw requires static distance at least five. Two neighbors w and x of z require static distance at least four from each other. A shorter static path would give a cycle of length at most five. The latter path could not pass through z given the first test.

With two ends, try P and Q joined, or select one ordinary neighbor for each independently, including the possibility of the same neighbor. Require static distance at least five for those new edges and coverage of each end's missing parents. Two safe early screens in `four.cpp` avoid useless choices.

* If P and Q are joined, their colors must be disjoint. In the separate case each requires at most one missing parent on each side, since an ordinary neighbor supplies only one per side. P already has two A colors and Q two B colors.
* For each leaf i let t be the sum of the degrees inside C of the C vertices touching i. There are t opportunities to supply a new leaf on each side. On the A side at most one opportunity can give an extra leaf, via P whose only C neighbor must then touch i. If there are t+1 missing A leaves, both P's A leaves must be missing and the neighbor of P must touch every i making this demand. More than t+1 is impossible. The same argument uses Q on the B side. With an isolate no such extra is possible, and it must already reach all parents.

Subtract supplies of fixed end edges and their used opportunities. For each leaf i, let R_i be its remaining missing leaves and t_i the number of remaining opportunities. All remaining edges can have only ordinary ends. Each side of R_i must therefore have size at most t_i.

For each ordinary z separately, try its k remaining neighbors, where k is 0, 1 or 2. Use the static distance tests above and require coverage of its missing parents, counting already fixed end neighbors. For every leaf i of z remove the candidate neighbors' leaf labels from R_i. Each side must have at most t_i−k entries left. If there is no local choice, discard the configuration.

Finally retain a possible remaining edge zw only if it occurs in a local choice at both z and w. For every i take the union of labels available across those edges from the ordinary vertices touching i. If that optimistic union misses a member of R_i there is no completion. Every graph under the assumptions must survive each test. An empty set of survivors suffices for exclusion.

## Reproduction and controls

From the repository root, run `python3 -IBS evaluation/frontiers/network48/independent/replay.py`. No input from the [first enumeration](../argument.md) is used. An independent [permutation test](symmetry.py) covers all 36 pairs in a shared row, 2,304 boundary choices for the isolate and 109 ways to form two ends. It recovers three types, four remaining choices in the isolate's block (1,1), and eight types, respectively. The initial group reductions and free interior permutations rely on the written argument.

[Five marks](five.cpp) gives 8,942,400 inputs. Of those, 3,697,476 pass the leaf capacities. All 579 that admit local choices fail the mutual union test. Dropping that last test would leave candidates.

[Four marks](four.cpp) gives 11,232 incidence patterns and 121,099,968 choices of marks. The parent test retains 49,933,584, and the early capacity test retains 7,752,456. There are 1,359,409 ways to choose between an isolate, joined ends and separate ends before assigning specific neighbors. An input with both end arrangements counts twice. The program checks 1,607,155 explicit assignments, including isolates. Of these, 511,016 pass the residual capacity test. None permits the required local choices at every ordinary vertex.

The output of the four-mark program is cumulative. Each line reports the last family, the number of permutation combinations tried there, process CPU seconds and the counters. The nine counts in order are incidence patterns, mark choices, parent passes, early capacity passes, viable modes, explicit assignments, residual capacity passes, local passes and union passes. The totals include repeats under symmetry.

## Earlier attempts and limitations

The first argument that all five cross edges form a matching failed. A leaf can travel through its parent and then a sibling carrying a direct mark to the target. A similar shortcut for the isolate overlooked a route through the isolate, its other leaf on the same side and a direct mark. The static graph includes both paths.

Initially the two checkers used the [four-path exclusion](../four-paths.md), which limits every leaf to two direct marks. That series left 548 candidates before the final union at five marks. At four marks, 509,848 residual assignments reached the local tests. Both runs finished with zero survivors. The versions here also allow three marks at a leaf. This removes dependence on the disputed step in the [earlier review](../paths/REVIEW.md). [Costs and failures](../costs.md)

Combined with [the necessity of four or five](repeats.md), this supplies a second computer-assisted exclusion at order 48. It assumes the shared short-cycle reductions. The upper orders are addressed by the [first program](../argument.md) and the [earlier review](../../limits/prior/engineering/REVIEW.md).
