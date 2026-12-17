# Checks, provenance and cost

The [proof](PROOF.md) uses the exclusions already established through [cube221](../cube221/PROOF.md), as well as the 56 + 55 construction and local support arguments in [cube220](../cube220/PROOF.md). It does not use the numerical result of cube220. The new run changes the edge floor, the first-face partition and the allowed endpoint and small-component counts. It adds the choice among tied minima, the equal-parity condition on the two endpoints and a stronger bound on the edges away from crossing labels.

The [replay](replay.py) verifies the SHA-256 values of the three reused cube221 headers and [support.hpp](../cube220/support.hpp). The first-face catalogue is generated from scratch, sorted by first size, edge count and mask, and verified before the join. Its SHA-256 is

    7efa6d25b635a62d531d7d8f0fd273382d2399a21f5fa2315e083dec8dcc8c01

## Positive and negative controls

The [control record](controls.log) includes arithmetic checks, a local C++ comparison under the undefined-behaviour sanitizer and an optimized comparison that adds actual path projections.

* [reductions.py](reductions.py) enumerates the distributions of the four excess steps over nine directions at a minimum of 24. It retains the 450 patterns with at least one odd count. Among 115,200 combinations with excluded sets of at most four directions, every combination leaves a minimum available, with only one available in 630 cases. The test verifies the layer-size consequence as well. Exactly 817 admissible scalar triples use the 56 side first and 465 use the 55 side first. There are 9,611 checks of the partial width bound. The minimum edge counts on a leading 28-face remain 18 on 56 and 16 on 55.
* [controls.cpp](controls.cpp) repeats the [earlier local reference checks](../cube220/CONTROLS.md) against the updated search. The disjoint-set oracle agrees on all 14,911 forests among the 65,536 masks of a 4-cube. The search recovers 5,361 exact least splits, rejects 3,704 lowered quotas and agrees on 480,869 threshold questions with 83,834 positives. Direct submask enumeration checks all 393,216 local score entries and all 65,536 high-face cardinalities. There are 32,842 index and update comparisons and 89,466 low-edge charge checks. An independent enumeration of 458,752 free subsets of twelve 7-cube masks agrees at 275 feasible and 388 infeasible thresholds.
* For the new incidence bounds the checker uses every legal 4-cube split and every superset of the final free positions inside the initial free mask. It counts edges by label pairs. In 89,662 comparisons, the inequality using one parity twice improves the symmetric inequality 25,527 times. The smaller upper bound is attained by a positive number of edges in 16,476 cases.
* Two additional local 111-vertex fixtures have exactly 98 edges and the same leading 56-face. One has a small component and one has none. The checker first accepts each with the ordinary local quota. With the tight-case condition on, it preserves the latter and rejects the former. These fixtures need not extend to a 9-cube path. The run also retains the unequal 28 + 27 split and the 103-edge shortened product from the preceding controls.
* After validating all pairs of vertices of the [191-edge sequence](../cube/controls.py), the checker takes a sample of even-length contiguous subpaths of at least 130 edges. For every minimum outer cut, least inner split and both orientations of the nonempty tested layers, it uses the actual opposite-face size. All 2,042 fixed projections pass, including 994 with both global endpoints on the selected side and 113 with both in the first 7-face. Each invokes the weighted and high-face tests. Requiring an extra internal edge or 129 vertices in the opposite 7-face fails for every case.

The [interval replay](interval.log) tests the twenty rows 226,536 through 226,555 across the first group boundary. The [audit](audit.py) checks the [digests](SHA256SUMS), successful computation records, ordered group sizes, totals and verdict. It rejects using the interval for a complete result, omitted groups, truncations, an altered verdict, a false coverage label and trailing text. These are checks of the saved records. The two proof programs were run in sequence using the generated catalogue. The full replay regenerates it. The controls do not constitute a second exhaustive search.

## Independent count of the 6-face classes

[roots.py](roots.py) checks the primary source digest and replaces its entry point in memory with an exporter for the 6-cube classes. It reads the pinned small-cube header from the supplied directory. The separate [checker](roots.cpp) uses no solver headers. It checks every representative for degree, cycles, size and edge count using a disjoint-set traversal. It tries all permutations preserving the sorted direction counts and all 64 translations. A nonminimal or duplicate mask fails. These conditions make the represented orbits disjoint. Dividing 46,080 by the number of fixing transformations gives each orbit size.

To count the labelled forests directly, the checker starts with all 4-cube masks and constructs every 5-face of sizes 12 to 16 by ordered joins. In the 5-face chosen first it traverses the orbit generated by bit flips and adjacent coordinate swaps. Each joined forest contributes the full orbit size of that first side because all partner orientations are retained. The contribution is doubled for unequal sizes to include both orders. Size 28 uses the same floor of 16 edges as the main calculation.

| Vertices | Classes | Labelled forests |
| --- | ---: | ---: |
| 28 | 19,774 | 763,493,040 |
| 29 | 1,939 | 58,909,760 |
| 30 | 198 | 3,340,064 |
| 31 | 18 | 142,528 |
| 32 | 6 | 4,454 |

The [two counts](roots.log) agree separately in all 57 nonempty size and edge groups and in the empty groups. Thus every required 6-face orbit occurs among the 21,935 supplied representatives. Injecting a duplicate and a nonminimal translated representative caused rejection. The check including compilation used 14.288 CPU seconds and 54.387 elapsed seconds, with a peak of 343,670,784 bytes. This checks the 6-face inputs independently. The subsequent full 7-face generation is still part of the primary implementation.

## Rechecking all first masks with at least 51 edges

The [wider search](widened.cpp) takes all 958 such first masks in the verified catalogue and uses the earlier [cube221 join](../cube221/join.hpp) unchanged. It sends all widths from zero through 13 to that join. It keeps the edge orientation caps, allows two small components even at 98 edges, and omits the support, incidence and opposite-face bounds introduced after cube221. It still uses the older weighted face restriction and the same exterior test.

The [three groups](widened.log) sent 6,081,999 candidates to the exterior check, including 985 at 98 edges. The corresponding main groups sent 5,197,344. There were zero survivors in the wider run. This tests the effect of the added restrictions on those groups. The first masks and several underlying routines are shared, so it does not independently verify catalogue coverage. With the verified catalogue supplied, the rerun including compilation took 125.277 CPU seconds and 529.730 elapsed seconds with a peak of 136,249,344 bytes.

## Resource records

[resources.jsonl](resources.jsonl) starts with the packaging and audit of the preceding 220 result. It includes the new diagnostic sampling, catalogue and join, compilation, fixture discovery, controls, interval replay and subsequent cross-checks. The original 221 work had used 966.207 CPU seconds and the 220 extension used 1,042.187 more through its interval check. This stage used 1,744.532 seconds, bringing the total through the independent 6-face count to 3,752.926. This excludes the earlier finite premises.

Two diagnostic commands sampled the earlier 220 catalogue to compare pruning rules. Those samples helped choose the added incidence test and endpoint enumeration. Neither provided coverage. A separate local search supplied the two fixed 98-edge control masks. The checks validate their graph properties directly. Historical diagnostic names in the resource file describe cost only. Reproduction of the result requires only the released sources and verified headers.
