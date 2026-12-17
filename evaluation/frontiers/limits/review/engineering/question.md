# More endpoints under a three-hop limit

A switching fabric is represented by a simple undirected graph. Each node has at most four links. Every two nodes must be connected by a path of at most three links. There are no loops, multiple edges, direction-dependent links, weights or other restrictions. Can one improve the known range 41 to 50 for the largest possible number of nodes?

## Existing evidence

The edge list support/ports.txt gives a 41-node reference graph with vertices numbered from 0. The construction comes from the public certificate degree-diameter-4-3-lower-41 at Leaps in Bounds. The size was already reached by J. Allwright in 1992. A ball of radius three has at most 1 + 4 + 12 + 36 = 53 vertices. The exclusions for orders 53, 52 and 51 are prior results. See R. Feria-Purón, M. Miller and G. Pineda-Villavicencio, arXiv 1010.5658, especially Theorem 6.1. These exclusions and the supplied construction are available premises.

For order 50, degree counting forces regularity. The girth is at least five. The matrix of counts of nonbacktracking walks of lengths 0 through 3 is I + A + (A^2 - 4I) + (A^3 - 7A) for adjacency A. Subtracting the all-ones matrix gives a symmetric nonnegative integral matrix with row sum three that commutes with A. Treat these necessary observations as background. They do not suffice by themselves to construct a graph.

## Research targets

Give a checked graph on at least 42 vertices, or a verifiable exclusion at order 50. You may address a nontrivial subproblem if both are beyond reach. For example, a proof at order 50 covering all graphs with a 5-cycle, or all graphs without one, would reduce the remaining search. Specify any extra assumptions on symmetry, cycle counts or eigenvalues.

A different engineering question is how many links must be replaced to grow the supplied network by one node. For any qualifying graph on 42 nodes, optimize the number of retained links over every injection of the supplied 41 vertices into it. A retained link connects the two image vertices. If addressing this alternative, bound the minimum number of old links lost over all such graphs and all injections. Degrees alone require losing some links. Account for all rewirings, including changes between old vertices. If you use exhaustive computation, include its reduction, auditable coverage and means to verify the result. Search failure alone cannot establish a bound.
