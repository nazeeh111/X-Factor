# Additional conditional reductions

These arguments address stronger targets separately from the 113-vertex review. The two low-direction and concentration arguments came from the author of the submitted proof. I checked the counting and endpoint cases independently. The proposed local 112-vertex exclusion has since been refuted by the [eight-path example](more/EXTENSION.md). In this note every supplementary exclusion means that the stated forest **cannot occur as the whole layer of the relevant induced path prefix** at a coordinate used at most 25 times. A local example whose opposite side is too small is consistent with that claim. The finite evidence for those conditional hypotheses must be checked separately.

## Reusing the 113 catalogue

For the global attachment test of a Q8 layer of 112 vertices, at least 99 edges and at most two small components, split at a least direction. If the larger Q7 layer A has at least 57 vertices, the current 113 catalogue already covers its orbit. Indeed, for the 112-vertex scalar data increase the other size b and its edge count f each by one. The degree inequality for B is unchanged after cancellation, the acyclic upper bound f ≤ b − 1 is preserved, and the global edge interval [99,111] becomes [100,112]. The width still satisfies its minimum-direction inequality. Every other rejection used to generate the 113 catalogue depends only on A, the width and the same quota. This is an implication about scalar feasibility. It does not assert the physical existence of a larger forest.

The remaining least-direction split is 56 + 56. Orient it by the larger edge count e. Then 2e ≥ max(99 − t, 7t), so integer e ≥ 44. In the least-direction split of this first Q7 layer the width u is at most floor(55/7) = 7. When the two inner sizes equal 28, orient by the larger inner edge count eL again. It follows that eL ≥ ceil((44 − 7)/2) = 19. Only Q6 representatives of size 28 with at least 19 edges are then required. A translation puts the larger parity first. There are at least 10 vertices of the minority parity because each supplies at most two incidences. This allows 14 to 18 majority vertices. A degree-two minority vertex must exist since there are at most 14 minority vertices.

The specified S112 screen below already covers the balanced case. For t ≤ 12 its threshold is exactly 99. At t = 13 a least direction forces total edge count at least 8·13 = 104, precisely the higher threshold. Once this balanced case and the separate least-split case at a ≥ 57 both pass the global test, they supply the needed 112/99 hypothesis.

## Conditional passage to 220 edges

Write S111 for the exclusion, with at most two small components, of a Q8 forest with 111 vertices and a specified Q7 split whose first side has a ≥ 56 vertices and at least a − 12 edges, satisfying either of these conditions.

* Width at most 12 and at least 98 edges in the forest.
* Width exactly 13 and at least 105 edges in the forest.

The specified split need not be least. Assume the 112/99 exclusion, S111 and the three earlier finite exclusions beginning at 113. Consider an induced path prefix with 221 edges, hence 222 vertices. Every split of width k ≤ 25 must divide the vertices 111 + 111. Otherwise the larger side has v ≥ 112 and f ≥ v − 13, contrary to the appropriate finite exclusion.

Let x and y be the two smallest directional counts, x ≤ y. When y ≤ 25, necessarily x + y ≤ 49, since nine counts of at least 25 are impossible. The two splits have equal row and column sums of 111, so the four corners contain a diagonal pair of equal sizes a ≥ 56. A corner's deficit a − e is half the sum of its two incident widths and its path endpoint count. A diagonal pair counts each of the x + y edges exactly once and has at most two path endpoints. The two integer deficits therefore sum to at most floor((49 + 2)/2) = 25. One such corner has deficit at most 12. Its incident widths sum to at most 24. Choose the containing 111-layer in which the width incident to this corner is at most 12. This layer has at least 98 edges, contradicting S111.

When y ≥ 26, x ≤ 221 − 8·26 = 13. At x = 13 the other counts are all 26. At x = 12 they are seven 26s and a 27. Either case gives exactly one odd count and hence adjacent path endpoints, a chord. Thus x ≤ 11. One of the 111-layers has at most one endpoint and therefore at least 105 edges. Split that layer at its least-used direction t ≤ floor(110/8) = 13. The larger corner has size a ≥ 56. The other corner has at most 111 − a − ceil(t/2) edges by its degree budget, so the larger has at least a − 6 − floor(t/2) ≥ a − 12 edges. This contradicts S111 again.

## Fallback passage to 221 edges

Instead of the full 112 exclusion, assume S112 with the same specified corner conditions as S111 and thresholds 99 for width ≤ 12 and 104 for width 13. Assume S111 and the three finite exclusions beginning at 113. In a prefix of 222 edges, every split of width k ≤ 25 now divides the 223 vertices into 112 and 111.

When y ≤ 25 take the two larger sides first. The corner sizes are w, 112 − w, 112 − w, w − 1 in row order. For w ≥ 57 the main diagonal has both sizes at least 56. For w ≤ 56 the other diagonal does. The preceding paired-deficit argument still applies since x + y ≤ 49. Its selected corner belongs to a 111- or 112-layer with an incident width at most 12, violating S111 or S112.

When y ≥ 26, x ≤ 14. Equality means all nine counts are even, impossible for distinct endpoints. Let p be the endpoint count on the size-112 side at x. Then D = x + p is even and at most 14. The number of internal edges f = 112 − D/2 is at least 105. For each of the eight remaining directions j, consider its width tⱼ in that side, choose its larger Q7 half and count the x-crossing labels outside that half as rⱼ. If no direction with tⱼ ≤ 13 yields a sufficient corner, its deficit is at least 13 and therefore 26 ≤ tⱼ + D − rⱼ.

Let h count the directions of width at least 14. Since f ≤ 111, h ≤ 7. Summing over the other directions gives

```text
sum rⱼ ≤ f − 14h + (8 − h)(D − 26) = −96 + 15D/2 + (12 − D)h.
```

For D ≤ 12 the right side is at most −12 + D/2 < 0. At D = 14 it is 9 − 2h, requiring h ≤ 4, with x ≥ 12. The selected halves meet in an h-cube. The x-crossing labels are independent since adjacent such labels would induce a square in the path. An h-cube with h ≥ 1 splits into adjacent pairs, so an independent set occupies at most half. For h = 0 it occupies at most one vertex. Consequently the sum is at least 12 minus 1, 1, 2, 4 or 8 respectively for h = 0 through 4. Each exceeds 9 − 2h. This contradiction supplies the required S112 corner.
