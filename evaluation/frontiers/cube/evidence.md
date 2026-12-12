# Evidence and limits

**Scope.** Open research on the unrestricted binary 9-cube, started from X Factor tree `acb4f27ec631327ca10757656aad77df94c99d76`. Length counts edges. The investigator knew the previous review finding and had access to the literature. Nothing here earns timed or blinded investigator credit.

## What was already known

- [Orland et al., arXiv:2607.15270v3, Appendix D](https://arxiv.org/html/2607.15270v3#A4) introduce the induced-linear-forest search and split along a least-used direction for their 7-cube classification. Their table implies at most 48 edges for a forest with at least 57 vertices. The checker rederives that specific implication from scratch. It does not repeat their full table or rely on their CP-SAT results.
- Another 247-edge upper bound was already present in the [Leaps in Bounds table](https://leapsinbounds.org/constants/snake-in-the-box-9/) on the December 12, 2026 UTC lookup. The [December 10 certificate](https://github.com/daniel-munro/leaps-in-bounds/blob/main/certificates/snake-in-the-box/snake-in-the-box-9-upper-247.yml) and [Lean source](https://github.com/daniel-munro/leaps-in-bounds/blob/main/formal/LeapsInBounds/Proofs/ShellLPBounds.lean) use a complement-shell argument. I inspected the source without running Lean. The table also reports a December 7 bound of 248 from [Hashimoto](https://doi.org/10.5281/zenodo.24916160), whose full record I could not retrieve.
- The project's [earlier post-trial 247 argument](../../discovery-and-transfer/discovery/literature-bound.md) is a different deduction from Orland's table. The present work builds on its face-counting idea. The [191-edge example in Appendix E](https://arxiv.org/html/2607.15270v3#A5) supplies an input for the independent controls.
- I also checked [Taylor's construction](https://arxiv.org/html/2609.27483v1), [Kunt, Koch and Park on integer programming](https://arxiv.org/html/2611.25268v1), and [Tapadia, Theorem 4.2](https://periodicos.uem.br/ojs/index.php/BSocParanMat/article/download/84976/751375163903). Tapadia's product of bag count and largest bag size already covers all 512 vertices, so that estimate does not imply this result. Searches on snakepits, induced linear forests, complement shells and 9-cube upper bounds found no source giving the present bound. Coverage is incomplete and priority is unestablished.

## Short deduction before the computation

The following argument alone gives 245 using the published dense 7-cube cap. Take a prefix with 246 edges and 247 vertices. For every coordinate the denser 8-layer has at least 124 vertices, so each of its 16 facets has at least 60 by the half-size bound. Each facet has at most 48 edges by the table. Each layer edge lies in seven facets, giving at most `floor(16·48/7) = 109` layer edges. The degree sum now forces at least `2·124−2−2·109 = 28` path edges in that coordinate. Nine times 28 exceeds 246. This was an intermediate deduction in the present investigation.

A separate [review deduction](review/literature-244.md) excludes 245 edges using the same seven-cube table. For the marginal calculations, run `python3 -B -S evaluation/frontiers/cube/review/deficits.py`. It enumerates all admissible low splits, checks the forced pair populations and verifies the five-coordinate obstruction. Relaxing the local cap by one destroys the unique pair population. These finite checks depend on the mathematical reduction and on the table. The independent search recomputes the dense cap.

## Replay and controls

Follow the [proof and compile instructions](README.md), then run

```sh
python3 evaluation/frontiers/cube/controls.py
```

The original single-threaded C++17 replay used `-O3 -Wall -Wextra -Werror`, exited zero and took about 20 seconds of user CPU on the investigation host. Elapsed times can vary with load. The following are intermediate counts for comparison. No count is an input or stopping criterion.

| Occupied vertices of A | 7-face candidates before symmetry | After symmetry | Widths tested | Residual searches entered |
|---:|---:|---:|---:|---:|
| 64 | 2 | 2 | 1 | 0 |
| 63 | 48 | 6 | 1 | 0 |
| 62 | 574 | 58 | 10 | 0 |
| 61 | 2,659 | 226 | 41 | 0 |
| 60 | 16,435 | 1,883 | 686 | 12 |
| 59 | 38,130 | 7,452 | 13,808 | 2,004 |
| 58 | 16,289 | 5,585 | 7,357 | 58,016 |

The separate [Python controls](controls.py) use explicit sets and connected components. They check the 191-edge path, every oriented cut of its 18 layers, and a 128-vertex, 96-edge induced forest with no isolates. They reject a chord, a repeated vertex and an invalid coordinate. All 14,911 labelled linear forests in the 4-cube pass the cut tests. Replacing `2t` by `t` in the bound on edges outside the free part fails on 2,640 labelled forests for one fixed oriented cut. The induced path `0,8,9,11` already witnesses failure. Split on the bit valued 8. The single crossing at label 0 leaves both opposite edges outside the free part.

As an additional check, a private copy of the last C++ stage with the edge target changed from 102 to 96 correctly stopped on the alternating product in `controls.py`. Splitting along coordinate 7 gives a first-layer mask with low and high decimal limbs `8397959262834553995,10048784810874997620`. Calling `Eight::run` on it after `init()` reported `surviving relaxation` at width zero. No search settings in the published verifier were changed.

## What failed and what remains

Simple facet averaging lost track of which directions a dense face uses. Direction counts alone left possible opposite faces. Charging contacts to their outside neighbors, then testing the remaining graph after a bounded number of omissions, removed those cases. An attempt to distinguish the direction inequality by dropping its crossing term produced no violation on 4-cube forests, so the negative control targets the separate factor of two above.

This is a finite calculation with an inspectable enumerator. The original controls test shared mathematical claims by another method. The subsequent [independent search](review/parity.cpp) uses a different 6-face generator and leaves out the small-face cuts. It confirmed the lemma, and the [comparison](review/compare.cpp) matched the 2,161 six-face and 15,212 seven-face classes used by the original search. A coding error or a flaw in the reduction remains a possible failure mode. Neither the exact maximum nor an extension of the 191-edge record follows.

## A test for the next threshold

To get 225 by the same reduction one would need to rule out an 8-cube forest with at least 114 vertices, at most two isolates and at least 101 edges. A 226-edge prefix would force such a forest. The current tests alone leave unresolved cases. **No 225 bound is claimed.** The next experiment focused on the balanced split with 57 vertices on each side. It did not exhaust the 114-vertex problem.

In a separate trial I revisited 21 selected first-layer masks, permitted only one uncovered isolate on that side and took the higher-edge layer first in a tie on vertices. This test visited 1,202,061 partial crossing sets and entered 53,944 residual searches in about 1.9 seconds of user CPU. It produced witnesses to the weakness of the relaxation even under that extra restriction. Attempts to enumerate unrestricted completions were interrupted without a verdict.

[boundary.py](boundary.py) encodes the first such case. Run `python3 -B evaluation/frontiers/cube/boundary.py`. Here `A` has 45 edges and `J` has 12 vertices. The outside neighborhood `N` has size 34, leaving a free set `U` of size 37. The budget for omitted vertices in `U` is four. Of the 74,519 subsets omitting at most four vertices, only one passes the degree and edge requirements.

For any proposed retained set `G` in `U`, the opposite layer needs exactly `57−|J|−|G|` vertices of `N`. A vertex there cannot be used if it has more than two neighbors in `J ∪ G` or has a neighbor of degree two in `G`. The surviving residual needs 12 contacts but has at most six eligible vertices. This rules out the fixed pair `A,J`.

The same script tests **all** crossing sets for this fixed first layer in a balanced least-used split with `edges(B)≤edges(A)` and up to two uncovered isolates. Here `101≤90+t` and `7t≤90` force width 11 or 12. Of 5,266 crossing sets that pass the neighborhood test, only the same residual survives the free-graph checks. The six-contact obstruction therefore excludes the whole fixed-layer case. This independent Python search takes about two seconds of user CPU.

For continuation, apply the contact test at every candidate residual, including smaller subsets when deletion budget remains. A failure for one residual is insufficient to reject its subsets. Other first layers, reversed edge order for the same layer, and unbalanced splits are outside this fixed-layer exclusion.
