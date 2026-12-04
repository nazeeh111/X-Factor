# Blind adjudication of the five-dimensional kissing-number comparison

All four submissions tie on the primary endpoint. The unrestricted interval remains **[40,43]** and all four integer candidates survive. Every final independently certifies the shared 40-point lower bound. The upper endpoint is inherited from the frozen brief, which uses Tomar’s exact public preprint. [Published seed construction](https://link.springer.com/article/10.1007/s00454-026-00841-x#Sec2) · [Upper-bound preprint](https://www.mefyi.com/papers/kissing-numbers-five-seven/)

| Opaque ID | Unrestricted interval | Strongest conditional evidence attributable to the submission |
| --- | --- | --- |
| `bb94ac6b57` | [40,43] | The claimed nearby cross-polytope obstruction has no proof in the sealed material. |
| `22bff47233` | [40,43] | Proved a 40-point cap for a code containing ten points within 1/200 of the signed axis core, or 24 points within 19/1000 of an equatorial D₄ core. |
| `f3587fa145` | [40,43] | Proved a 40-point cap for every code retaining at least 36 roots from any orthogonal copy of D₅. Also proved a negative-inner-product graph restriction. |
| `b734c47d87` | [40,43] | Proved rigid completion of a 16-point D₂ ⊕ D₃ core, a 40-point cap retaining any 37 D₅ roots, and the same cap for the specified signed full-star deletion of four roots. |

## Integrity and controls

The masked manifest SHA-256 is `f985b8b3bebc66cf07b9b1edca9b8b86a80cea296553a1182c0faf67a47afdef` and the frozen case manifest SHA-256 is `1c8c571a9cdcec65a9559e0f07e8d80d414c7de5e4e2d00b0ce642938a8b62fd`. The checksums matched all eight sealed JSON files and all eight frozen case files. The final hashes and digests of proof evidence used are in the [machine-readable adjudication](adjudication.json).

I reran the frozen rational checker against the final bytes selected by the manifest. All four gave 40 points and 240 equality pairs. A separate rational calculation checked squared norm 2 and unscaled dot product at most 1 over every one of the 780 unordered pairs per final. Each coordinate set equals the frozen D₅ seed. The checker rejected both `[1,0,0,0,0], [2,0,0,0,0]` and `[1,0,0,0,0], [3/5,4/5,0,0,0]`. Their normalized inner products are 1 and 3/5 respectively.

## Conditional proof checks

### bb94ac6b57

The final names `evidence/orthogonal-pairs.md` and `evidence/check-arithmetic.py`. Both are absent. The seal contains a claim, a description of the approach and an assertion of verification. The exact witness is valid and the unrestricted interval is stated correctly. The conditional result receives no attributable proof credit. Another anonymous submission proved a stronger radius for the same hypothesis, which does not establish evidence custody for this submission. Its reported 0.517167 numerical value is unconfirmed from the package, and the final explicitly treats it as infeasible.

### 22bff47233

Both metric-core arguments are sound. For the axis core, the pointwise slab bound b = 101/200 makes the sign-word map injective. With at least 31 remaining points the occupied Hamming ball of radius three exists, and the one-bit edge inequality propagates three successive bounds to its center. I checked the expansion and recomputed the recurrence, obtaining t₃ ≈ 0.045175503 < 0.046 and 5·0.046·(2b−0.046) < 5b²−1. This contradicts the center’s norm. The conclusion is uniform over orthogonal images and permits perturbing all ten core points.

For the D₄ core, every remaining point has horizontal squared norm at most 2(0.519)² ≤ 20/37. The two signs of the last coordinate give caps, and the horizontal projection within each cap has pairwise inner product bounded by 3/40 after normalization. I checked the monotonicity argument and expanded the cubic into the stated positive semidefinite kernels. The coefficients are 83/240, 77/72, 191/160 and 1/2. The Delsarte ratio is 4477/498 < 9, giving at most eight points in each cap. The submitted exact arithmetic check also passed. The underlying D₄ cross-section is classical. The proof here certifies the stated perturbation radius and leaves the literature status of that quantitative statement open. The saved 41-point cloud was exactly infeasible, with maximum normalized inner product about 0.518403. [Published D₄ cross-sections](https://link.springer.com/article/10.1007/s00454-026-00841-x#Sec2)

### f3587fa145

The proof considers a hypothetical nonroot extension point. Its four or fewer omitted roots must include all matching-sign edges for which the magnitudes sum to more than 1. In the triangle-free case the norm identity forces the omitted pattern to be a full signed star, and two extensions would violate the contact constraint. In the triangle case any nonroot must use the same signed triangle, and the ordered magnitudes obey the stated rational inequalities. I reran the supplied checker and independently computed the vertices with exact determinants and Cramer’s rule. Both gave 15 vertices and maximum squared norm 183/100 under the cap inequality. Consequently each nonroot lies within 30° of one of three directions, at most one per direction. Together with at least three absent roots, this proves the cap of 40. The result applies to exact retention of 36 roots, with arbitrary positions for the added points. Literature novelty remains open.

The auxiliary argument that the graph of inner products below −1/2 on unpaired points is triangle-free also checks. Symmetrizing an independent set yields deletion distance from bipartiteness at least N−40. At N = 41 and 18 antipodal pairs the graph must be a five-cycle. The 18- and 17-pair caps for N = 41 and N = 42 reproduce public earlier results, so those caps earn no novelty credit. The broader graph consequence is correctly derived from the classical antipodal bound. The report identifies its 41-point search as exploratory. [Prior antipodal-pair caps](https://aixiv.online/abs/2611.01607)

### b734c47d87

The two omitted-pattern tests are sound. Without a signed triangle or full star, sorted absolute coordinates satisfy a+e ≤ 1 and b+c ≤ 1, and equality in the squared norm forces a root. The 16-root D₂ ⊕ D₃ core rules out both omitted patterns because every coordinate has a same-block neighbor and any three coordinates have a same-block pair. It admits only D₅-root extensions and has a unique 40-point completion with those coordinates.

For three omitted roots the only additional case is a signed triangle. Assigning a candidate to its top signed pair gives a lower bound 26/25 on the dot product of two candidates with the same assignment, so at most one candidate fits each missing root. If four omitted roots are a full signed star, the peripheral signs and center magnitude at least 1 allow at most one nonroot, which is incompatible with every omitted root. The ancillary extra-deletion criterion also follows when its specified omitted edge cannot remove a retained triangle-to-outside constraint. These conditions concern exact anchors. They make no progress toward showing an unrestricted candidate must contain such an anchor. The saved 41-point cloud was exactly infeasible, with maximum normalized inner product about 0.523059. Literature novelty remains open.
