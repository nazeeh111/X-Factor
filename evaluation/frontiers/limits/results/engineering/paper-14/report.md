# Restricting upgrades of the supplied graph

I address the engineering question, with the supplied 41-vertex labeling. Relabel a putative order-42 graph by sending the image of each old vertex back to its original label and assigning 41 to the remaining vertex. Thus it suffices to retain old edges in those labels, with no symmetry or embedding assumption.

The supplied graph is 4-regular with 82 edges. Its unordered distinct pair distance counts at 1,2,3 are 82,243,495. As a calibration, among all two-link losses the best distance counts at 1,2,3,4 are 84,246,525,6. Delete 16-20 and 6-12 and add the four edges from 41 to their endpoints. Every such upgrade at two losses must use disjoint edges and has no further free choice because 42 vertices forces regularity. Run `python3 -B -S evidence/inspect.py` from the folder containing support and evidence for direct BFS checks and the full two-loss histogram. This is only a calibration, given the prior stronger five-loss exclusion in the question.

## Necessary conditions for arbitrary losses

Let G be the original graph, D a set of k lost edges, S its endpoint set and H=G-D. The degree deficit of each old vertex is its multiplicity in D. All additions have endpoints in S or at 41. An old pair in G may never be used as an addition since D consists precisely of unretained edges.

Consider e=uv in D with u appearing once. Write p for the unique new neighbor of u.

1. For each t missing from the radius-three ball about u in G-e, with t outside the closed neighborhood of S in G, one needs p in S within G-distance two from t. Indeed any repair path in at most three steps uses an addition and the final two steps into t must both be retained. Hence the first edge is an addition and p cannot be 41.
2. Let r be an unchanged neighbor of u with no other neighbor in S. For each t outside S missing from the radius-three ball about r in G-e, a repair path must start and end with retained edges. It needs an added middle edge, so must have form r-u-p-t with p in S adjacent to t in G.

These independent necessary conditions intersect to restrict p before pairing the deficits. They do not assume the additions are disjoint on old vertices.
