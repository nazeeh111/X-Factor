# Three 9-cube upper bounds in Lean

| Stage | Edge ceiling | Mathematical input beyond the induced path |
| --- | ---: | --- |
| [Starting point](Table.lean) | 255 | None |
| [Consequence of the literature](Table.lean) | 247 | Sixteen seven-dimensional edge ceilings |
| [Later review](Cube244.lean) | 244 | The same sixteen ceilings, or just their 57-vertex implication |

Lean checks the three statements on **arbitrary ordered lists of vertices of the binary 9-cube**. [The separate statement check](AcceptTable.lean) uses Hamming distance one, filtered vertices and consecutive pairs. The length counts edges. [FourFace.lean](FourFace.lean) proves the half-size cap from the path definition. No external computation is needed for 255.

The two smaller numbers remain conditional on a seven-dimensional premise. [Orland et al., v3, Appendix D.1–D.2](https://arxiv.org/html/2607.15270v3#A4.SS1) report the maxima for induced linear forests with one through sixteen components. Inside a coordinate face, visits form runs. The component count is the number of visits minus the number of consecutive links. For one through seven components the reported edge ceilings are 50, 50, 50, 52, 51, 50 and 49. The next nine are 48. The first seven rows allow at most 56 vertices. At least seventeen components leave at most 47 edges because the face has at most 64 visits. Hence 57 visits force at most 48 edges. [Table.lean](Table.lean) derives this implication, including the nonzero-component case.

A different [finite calculation](../cube/README.md) and [second implementation](../cube/review/REVIEW.md) support the 57-vertex implication. Neither enumeration is certified by Lean here. The packet does not formalize the much larger searches at 221 or below. These deductions are post-run checks. [The six historical scores](../../prior-credit/README.md) retain their original times and baselines.

## Replay

Use Python 3.10 or later on a POSIX host with the [Lean 4.19.0 release](https://github.com/leanprover/lean4/releases/tag/v4.19.0). Only its standard library is needed. From the repository root run

```sh
python3 -IBS evaluation/frontiers/face-limits/replay.py
```

The runner verifies [source hashes](sources.sha256), builds all six files in a new directory with warnings fatal, checks the axiom reports and tests the effect of raising row eight from 48 to 49. This alteration admits the scalar values 57 vertices and 49 edges. Both the literal-row comparison and the boundary check must fail. No forest with those counts is asserted to exist. The wrapper uses `lean` from the search path or the Stack+ launcher if available. Use `--lean /absolute/path/to/lean` to choose an executable.

The first four modules are checked in [seven.log](seven.log). The two-premise snapshot is recorded separately in [release.sha256](release.sha256) and [release.log](release.log). The main theorem, four-face proof and acceptance theorems report only `propext` and `Quot.sound`. Controls include an induced path attaining eight visits in a translated 4-face, a simple path with nine visits and a chord, a repeated vertex, a square chord, duplicate fixed coordinates and disconnected visits.

## How many fixed pairs does the 247 argument need?

Suppose a path has N ≥ 248 edges. Fix two coordinates i and j. The other three cells can accommodate at most 192 vertices, so each of the four cells has at least 57. Each contains at most 48 edges. Writing uᵢ for uses of direction i, this yields N ≤ 192 + uᵢ + uⱼ.

The original argument used all 36 pairs. **Six fixed pairs suffice.** Take (0,1), (2,3), (4,5) twice each and (6,7), (7,8), (8,6) once each. Each direction has weight two. Summing gives 9N ≤ 1,728 + 2N, impossible for N ≥ 248. This is the certificate used in `Table.literature`.

Six is minimal if the only constraints used after fixing the pairs are these scalar inequalities, nonnegative integral counts and sum N. For five pairs, set N = 248. If a coordinate is unused by all pairs, give it count 23, another count 29 and the rest 28. Otherwise the five pairs consist of three disjoint edges and a two-edge path. Give the shared coordinate 33, its two neighbors 23 and 24, and all others 28. In either case the counts sum to 248, each chosen pair sums to at least 56, and two entries are odd. Any smaller family extends to five pairs. [A separate check](pairs.py) tests all 376,992 families. These vectors witness a limit of the scalar argument. They do not describe genuine paths. Additional geometric inequalities or adaptive choices change the question.

## A shorter route to 244

For a 4-face with no occupied edge, pairing along one free direction gives eight slots. Otherwise take the first occupied edge in path order. Its first vertex has only one neighbor there. Label this pair 0000 and 1000. Three other singletons are absent. Group the remaining eleven corners by the weight of their last three bits. Write *b* for occupied 1-prefixed weight-one corners, *c* and *d* for occupied 0- and 1-prefixed weight-two corners, and *t*, *u* for 0111 and 1111. Degree at 1000 gives *b* ≤ 1. Summing degree constraints at the B corners gives *b* + 2*d* ≤ 6, and at D gives *d* + *c* + 3*u* + 2*b* ≤ 9. Occupied 0111 forces *c* + *u* ≤ 2, and occupied 1111 forces *d* + *t* ≤ 2. These inequalities leave at most six of the eleven.

Take a hypothetical prefix with 245 edges. The direct 247 argument in [the archived review](../../discovery-and-transfer/discovery/literature-bound.md) stalls here because 246 − 3·64 = 54 falls below 57. Following [the earlier argument](../cube/review/literature-244.md), count inside 8-faces with at least 123 visits. Splitting in eight directions bounds internal edges by 109. Endpoint incidence and direction counts give at least seven coordinates used exactly 27 times. Relative to the initial endpoint, any two of them have cell counts 62, 61, 61, 62.

Subtract visits from half the face size. Deficits are nonnegative and additive through five fixed bits. Pair deficits are 2, 3, 3, 2. Along 000, 100, 110, 111 consecutive sums are 2, 3, 2, so the extreme deficits sum to one. Fix a pair. Among five other coordinates, three share a bit *x* whose constant triple has zero deficit. Both units of deficit at the pair *xx* must extend to the opposite bit on each of those three coordinates. That constant triple would have deficit at least two. This contradiction avoids constructing any joint distribution beyond five bits.

## Checks and timing

An early list-erasure argument introduced classical choice. A direct incidence sum removed that dependency. Splitting the four pair-count conclusions before arithmetic also kept the proofs constructive. The separate check catches the false shortcut of treating the filtered visits as a new connected path.

From task start at 11:47:06 UTC on 2026-12-14 through the final replay at 12:11:38 UTC, 24 minutes 32 seconds elapsed. `measure.py` logged 112.430 seconds of child CPU across development and replay via `getrusage`, including probes and failed checks. The final five commands used 18.987 child CPU seconds and 28.853 seconds of launcher time. `checks.tsv` records UTC completion, elapsed seconds, child CPU seconds, exit code and arguments. Timings exclude prior baselines, orchestration and uninstrumented shell work.

The subsequent table derivation first failed to synthesize a decision procedure for the empty list of pins. Unfolding the definition resolved it. A nine-pair cyclic proof also passed before reduction to six. [The local timing records](clocks.jsonl) include that attempt, a separate rebuild of the acceptance modules and an intentional negative check with the weakened eighth row. The [combined replay](complete.log) used 26.610 child CPU seconds and took 43.937 seconds elapsed on the shared Mac. These records omit some probes, toolchain setup, editing and reviewer inference.
