# Independent review of the binary 9-cube upper bound

**Packet** `2e1a8d13133619f792843d606ee1fe35008cd9854d948dc6dc0d3a7bc42922c5`

This review concerns the fixed four-file packet. It does not certify later edits. The claim counts edges of an induced path on distinct binary vertices. Its negation has an induced prefix of 228 edges. Restricting the path to any face retains every cube edge among the surviving vertices and cannot create a cycle or a degree above two. All component counts include singleton vertices.

## Decision and issues

**The 227-edge upper bound survives the independent mathematical and computational challenge.** The original run and a separately implemented search both excluded a Q8 induced linear forest with at least 115 vertices, at most two isolates and at least 102 edges. The classification of broader snakepit optima is unnecessary. No correctness blocker emerged for the pinned claim. A valid counterexample under those three conditions, a lost orbit or extension, or a nonreproducible computation would reverse this assessment. This is a computer-assisted argument, without formal verification of the programs.

* **Comparative evidence, medium significance.** Lines 3–9 of [the supplied literature comparison](../../../discovery-and-transfer/discovery/literature-bound.md) prove the stated 247 bound. The same published premises also imply **244** by the [deficit argument](literature-244.md) derived during this review. Use that implication when quantifying an improvement over published local results. The numerical difference to 227 is 17 edges under this comparison. This finding affects the comparison and attribution, with no effect on the independent proof of the finite lemma. An independently checked derivation of the 244 consequence in the comparison, with its post-trial status identified, would close the issue.
* **Attribution, low significance.** The frozen [README lines 3 and 43–50](frozen.txt) correctly says published classifications are unnecessary as inputs. [Orland et al. v3, Definition 2 and Appendix D](https://arxiv.org/html/2607.15270v3#A4.SS1) already give the induced-forest setting, the least-used-coordinate split and the 7-dimensional information implying the 48-edge sublemma. They select a layer by edge count in their 53-edge exclusion, whereas the frozen computation selects by vertex count. A short citation identifying the common method and earlier implication would prevent readers from mistaking independent recomputation for priority. A stronger earlier theorem under the same quantifiers would change the novelty assessment.
* **Scope.** The checker certifies the 101-edge conclusion under both size and isolate restrictions. This review does not settle whether the isolate restriction can be removed. The [product construction in §7](https://arxiv.org/html/2607.15270v3#S7) gives a Q8 forest of 104 edges on 112 vertices and rules out the unqualified 101-edge bound. The proof gives no exact optimum, matching construction, or result about arbitrary paths that may have chords. It does not rely on the full list of 7-cube snakepit optima.

## Inputs and reproducibility

The release uses the same verifier and prior argument in place. The original review read the four inputs from `stack+ review show` with the packet ID above and the indicated `--file` path. [run.py](run.py) checks all four SHA-256 values before beginning. No live source tree file or published data is read by the two proof executables.

| Packet member | Local copy | SHA-256 |
| --- | --- | --- |
| Review requirements | [requirements.md](requirements.md) | 6f7b784741d611d2ddeadf9820e3c1d1e2899c7ded5a3c510cca0e92382469d3 |
| evaluation/frontiers/cube/README.md | [frozen.md](frozen.txt) | 30f80555b16a50f24f800f8ec5181783b8d74eccbd622c4b9e3ea6e8386a47bb |
| evaluation/frontiers/cube/verify.cpp | [frozen.cpp](../verify.cpp) | c1a22089aa94ddf2ef80413258fde8545d2690dda74559829d58b081638557cc |
| evaluation/discovery-and-transfer/discovery/literature-bound.md | [literature-bound.md](../../../discovery-and-transfer/discovery/literature-bound.md) | fbb50da9179c23869c4561ea745d331a5e5c9cc8c3c5988dec3867c88a4320f2 |

Run from this directory using POSIX Python 3.10 or later and a 64-bit C++17 compiler with unsigned 128-bit integers.

```sh
python3 run.py
```

Stages run serially. `reference` builds the unmodified source. `local` challenges low-dimensional predicates. `parity` computes the alternative proof from scratch and exports its common classes. Only `compare` reads that export, recomputes the submitted first phase and compares complete sets of canonical masks. The `ubsan` stage rebuilds the frozen checker at `-O2` with undefined-behaviour checks and compares its output byte for byte to the reference run. To reproduce just the independent proof, compile `c++ -std=c++17 -O3 parity.cpp -o parity` and run `./parity`. It needs no input file.

## Proof reconstruction and attempted falsification

**Prefix and isolates.** A prefix of 228 edges has 229 vertices. Some direction occurs at most 25 times. Its larger 8-face has at least 115 vertices. Each internal path vertex has two distinct incident directions, hence retains at least one neighbour after fixing one coordinate. Only the two endpoints could become isolates. If there are `h` path endpoints in the layer, its internal edge count `e` and crossing count `t` satisfy `2e+t=2v−h`. The worst allowed case gives `2e≥203`, hence `e≥102`. Reversal of the path, layer ties, and longer paths add no case. The proof needs the 8-cube exclusion for **all** forests meeting these premises.

**Small faces and symmetry.** [frozen.cpp](../verify.cpp) lines 31–62 build the simple cube adjacency and check degree before peeling path components. Starting at an endpoint leaves at most one next vertex. A cycle remains unseen by this traversal, so the residual check rejects it. Lines 101–122 take the maximum over all submasks of a complement by successively permitting each bit to be cleared. Direct enumeration of disjoint ordered pairs, including 192 negative-deficit cases in Q3, provides a separate test. The Q4 cap extends to every larger face by a partition into Q4s. For 29 or more vertices in Q6 one Q5 half has at least 15 and its opposite at least 13. Lines 124–162 retain every opposite orientation. The sorted permutation groups and Gray translations in lines 64–94 are genuine cube automorphisms. Each direction tie group is traversed by permutations and reset on exhaustion. Consecutive translations differ at the trailing-zero coordinate of the step. Missing transformations could leave duplicates, while an invalid identification could lose cases. The alternate check uses a different order and explicit translation table.

**Least-direction inequalities.** If the split has width `t`, its intersection is independent because two adjacent shared vertices form an induced square in the union. Each shared vertex can have at most one additional neighbour in either layer. Among parallel pairs in direction `i`, the occupied pairs of A number `a_i` and the empty pairs number `a_i+h` for half-size deficit `h`. Edges of the opposite layer inside the complement are bounded in each direction by the empty pairs. At most `t` further edges can touch the shared set. Adding these counts on any `r` directions gives `(r−1)t ≤ 2s+rh`. For three and four directions the checked disjoint-face inequality yields `(r−1)t ≤ 3s+2h` after summing over a partition. The smallest `r` direction counts give the most restrictive sum `s`. This uses no strict inequality between tied directions.

**Seven-dimensional exhaustion.** In lines 196–319 the larger Q6 half L contains at least 29 vertices for all sizes 57–64. At size `64−d`, writing `|L|=32−h` fixes the other size at `32−d+h`. The number of holes outside both is `d+u` for `u` crossings. Any selected subset of `m` crossings can retain at most `m` distinct external neighbours in the other layer. Replacing `u` by an upper bound only weakens the partial test. In `contacts`, a neighbour retained earlier forces the choice when shared. A vertex with two such forced neighbours invalidates the branch. Otherwise the code tries no surviving neighbour and each single choice. The subsequent deletion recursion distinguishes the first vertex removed from a forbidden star, so overlapping stars do not lose cases. Remaining deletions only decrease each directional edge count. The bound for smaller opposite halves is `v−1` with `v≥25`. The search floor is always at most 49, and lines 215–218 send every putative 49-edge case through the full forest test, including size 57. Thus no assumed 48-edge cap can suppress an exception to that same cap.

**Eight-dimensional screening.** Lines 181–194 use `7t ≤ e+b(t)` and `e+t+b(t) ≥ 102`. For opposite layers of at most 56 vertices both `f≤55` and `2f+t≤112` hold. Larger ones have the separately proved 48-edge bound. At deficit six the opposite has at least 57 vertices. The integer function `b(t)` decreases at most one per step, so checking the greatest admissible width for the target is safe. The loop with `t≤e` at lines 300–303 cannot miss a necessary floor. Combining the two inequalities with `b≤55` gives `8e≥714−440=274`, hence `e≥35`, while `e≤48` gives `t≤14`. The final stage iterates individual widths. The larger layer has at least 58 vertices in every 8-cube case.

**Last relaxation.** Lines 321–433 allow omission of at most two isolates from the shared set. Each omitted isolate remains isolated. This constraint needs no bound on the number of ordinary path endpoints. For partial crossings `M` of size `m`, at most `m` vertices in their external neighbourhood `N` can survive in the other layer, and there are at most `13+t` holes. The candidate filter at lines 378–379 is safe even for a vertex chosen later. The smaller set `M∪{x}` must itself satisfy that same inequality, independent of overlap with future neighbours. At full width every edge outside the free part touches an occupied vertex of N, giving at most `2t` such edges. The free set shrinks as crossings are added, so applying the direction and degree upper bounds early is conservative. Omissions from the free part number at most `13+2t−|N|`. The final star recursion allows cycles, drops additional restrictions, and raises an error on any surviving relaxation. Success only requires that every genuine counterexample would survive the tests.

**Arithmetic.** The 64-bit masks index 0–63 and unsigned 128-bit masks 0–127. Edge shifts reach 32 and 64 respectively, and placement at 64 is widened before shifting. Set-bit and Gray-step calls to the trailing-zero builtin have nonzero inputs. Negating low bits uses unsigned arithmetic. The largest small-table shift is `1<<16`. Nonnegative integral divisions implement the intended floors. Bounded sizes, sums and directions fit ordinary 32-bit integers. The signed Q6 join counter reaches 164,511 in this run and the larger counters use unsigned 64-bit storage. Counters do not govern completeness.

## Alternative proof and its independence

[parity.cpp](parity.cpp) was written for this review. It shares the problem reduction, the minimum-width split, the need to examine a denser half up to isometry, and the use of bit sets. It does not import code, input catalogues or computed masks from [frozen.cpp](../verify.cpp). The comparison utility is separate. A design error common to the reduction could affect both implementations. The arguments below matter even with matching output.

**Component test and catalogue.** The alternative traverses entire components and verifies the tree equation in each, along with the degree bound. It enumerates both colour classes of Q5 directly for a labelled-count check. Q5 is unnecessary for its Q6 generation. In Q6 flip a bit if necessary to put a majority in the even class. If no odd vertex is occupied, remove at most three vertices from the 32 even positions. Otherwise translate a maximum-degree occupied odd vertex to binary 1, using an even translation. Permute its neighbours into the first zero, one or two positions according to that degree. This fixes the six adjacent even slots. Grow the other even choices and drop any odd candidate exceeding the chosen maximum. Such degrees can only increase. Add admissible odd subsets containing the anchor, disallowing a third incident edge at any even vertex. A lower bound of 29 vertices, even majority, and the half-size cap end the recursion. All three odd degrees are covered. Canonicalisation orders axes by the absolute layer imbalance and then by edge count. It tries all remaining permutation ties, calculates translations in binary subset order, and retains the numerically largest mask.

**Second Q6 half.** For a 7-face choose a least-used cut and a larger Q6 half L. Enumerate its intersection with R among independent vertices of internal degree at most one. For each partial crossing set the number of positions available to R is at most the untouched complement size plus the number of chosen crossings plus the final crossing count. In the full run each width is also bounded using directional deficits against the actual complement. The pilot [seven.log](seven.log) omitted this last reduction at the Q6-to-Q7 join. In the full run start R with all allowable positions, fixing only the chosen crossings. At an overloaded vertex, either omit that vertex if optional or fix it and specify exactly which still optional neighbours survive. Retain at most one neighbour for shared positions and two elsewhere. This is a disjoint exhaustive case split. Without an overload, enumerate any remaining omissions by cardinality. Every retained complete union undergoes the separate component test. The edge floor is 49 at size 57, 42 at size 58 and 40 at sizes 59–64. No exception to the dense 7-cube lemma can fall below these floors.

**Widths.** The independent code tries 0 through 15 because a forest on at most 128 vertices has at most 127 edges. It directly enumerates every possible opposite-layer vertex count from `115−a` through `a`, and each edge count f from zero to one below that size. It tests incidence capacity and the dense 7-cube cap when applicable. At a given width the necessary floor for the dense layer is the minimum of `max(102−t−f, 7t−f)` over those choices. For each direction count how many more edges are needed after granting every edge of the actual complement. A total deficit above t is impossible since edges outside that complement meet a crossing. The small three- and four-face inequalities affect only the recorded comparison columns. They do not reject any live case in the independent search.

**Alternative final tests.** For a partial crossing set M, put `m=|M|`, `C=complement(A)`, `N=C∩neighbours(M)`, and `U=C∖N`. Let S consist of positions in N adjacent to exactly one member of M. If `r=|B∩N|`, these contacts use at least `2r−|S|` incidences at M, while at most m are available. Thus
`r≤min(m,floor((m+|S|)/2))`. The free part in U must have at least `115−|A|−t−r` vertices. This remains necessary for partial M since all t crossing positions have already been allowed in that count.

At most t edges in B meet any of the final crossings. Each additional B edge outside U must have an endpoint in N that has room for an edge inside C. Such a vertex must lie in S and have a neighbour in C. Every occupied vertex of S can contribute at most one such edge, so the total allowance outside U is
`t+min(m, |S∩{x with a neighbour in C}|)`. This also bounds the sum of per-direction deficits. For any degree-at-most-two subset of U, each edge contributes exactly one incidence to each parity class. Sum `min(degree_U,2)` separately on the two classes and use the smaller sum as an edge bound. At completed crossings, branch on a single undecided vertex of an overloaded closed neighbourhood, either deleting it or committing to retain it. A completely committed overload is impossible. Otherwise each branch decides one more position. When no overload remains, retaining the current set maximises both size and edge count. The solver intentionally permits cycles and omits other requirements. A survivor would be unresolved, even if it were spurious.

## Controls and diagnostic evidence

* [local.cpp](local.cpp) checks all Q4 masks against a separate union-find implementation. It exercises both orientations of all four splits on every valid mask. [local.log](local.log) records 119,288 oriented splits, 241,128 partial crossing subsets and 51,192 genuine least-direction cases meeting the isolate limit. It separately compares the binary residual test to every degree-bounded submask in a Q3 face, over all 29,952 combinations of carrier, minimum size and edge requirement. There are no disagreements. Cycles are allowed only in this residual test.
* Direct ordered disjoint-pair enumeration checks 5,357 cases in Q3 and 16,814,275 in Q4. There are 173 and 14,911 forest masks respectively. Negative-deficit Q3 cases are included. Explicit graph controls accept a path plus an isolate and reject a square, a three-leaf star, and a square plus an isolate.
* The independent Q5 counts at sizes 13–16 are 3,337,120, 637,440, 52,832 and 1,772. In Q6 the orbit counts at sizes 29–32 are 1,939, 198, 18 and 6. All four edge maxima are 24. These agree with the packet through a different enumeration.
* The independent pilot finished size 57 with 3,138,894 complete tests at the required edge floor and no valid counterexample. It originally ran before adding a direct whole-complement width bound to the Q6-to-Q7 join. Its relevant outputs can be regenerated by deleting only the `while(maxu>0)` reduction in a copy of [parity.cpp](parity.cpp). The delivered implementation performs the full verification without pilot outputs.

| Vertices in dense Q7 half | Classes without 3/4-face cuts | Classes after frozen screening | Frozen widths after isolate test |
| ---: | ---: | ---: | ---: |
| 64 | 2 | 2 | 1 |
| 63 | 7 | 6 | 1 |
| 62 | 68 | 58 | 10 |
| 61 | 549 | 226 | 41 |
| 60 | 4,258 | 1,883 | 686 |
| 59 | 18,938 | 7,452 | 13,808 |
| 58 | 11,943 | 5,585 | 7,357 |
| Total | 35,765 | 15,212 | 21,904 |

[reference.log](reference.log) records 50,219,045 crossing nodes, 4,480,095 completed sets and 60,032 residual tests in the submitted second phase. Those are counts within its search conventions. They are not counts of all labelled forests. At size 57 the code considers only exceptions to the 48-edge bound. The zero means none survived. It does not deny the existence of 57-vertex forests.

## External comparison

[Orland et al., Definition 2](https://arxiv.org/html/2607.15270v3#S3) explicitly include length-zero components. [Appendix D.1–D.2](https://arxiv.org/html/2607.15270v3#A4.SS1) gives the published 7-dimensional information used by the supplied historical argument. Its arithmetic is correct, with 144 faces and 28 appearances per edge. The [new 244 corollary](literature-244.md) uses only the overlapping 48-edge premise and the half-size bounds. The [record page](https://leapsinbounds.org/constants/snake-in-the-box-9/) listed 247 directly even though a search snippet still showed 248. I inspected the [December 10 certificate](https://github.com/daniel-munro/leaps-in-bounds/blob/main/certificates/snake-in-the-box/snake-in-the-box-9-upper-247.yml), [formal statement](https://github.com/daniel-munro/leaps-in-bounds/blob/main/formal/LeapsInBounds/Statements/SnakeInTheBox.lean#L32-L51) and [proof](https://github.com/daniel-munro/leaps-in-bounds/blob/main/formal/LeapsInBounds/Proofs/ShellLPBounds.lean#L276-L307). It targets 247 edges via complement-shell inequalities. I did not rebuild Lean. The separate [general MIP study, Table 2](https://arxiv.org/html/2612.04002v1#S5) reports 271 vertices as its best upper bound on this instance. I found no earlier theorem matching or improving 227 in the sources checked. The [Zenodo source for the older 248 listing](https://doi.org/10.5281/zenodo.24916160) was inaccessible here. These checks do not establish priority.

## Positive probes near the boundary

[The full independent run](parity.log) first checks complementary Q4 masks 7140 and 58395. Alternating them over four additional coordinates gives a Q8 forest with 128 vertices and 96 edges. For this fixed larger layer and zero width the solver accepts 96 and rejects 97. This checks a real forest and a one-edge perturbation.

The second probe uses the following occupied-position masks in the two Q7 layers. Bit zero corresponds to binary vertex zero.

```text
A = 1be4e41be41b1be4e41b1be41be4e403
B = e41b1be41be4c4131be4c413e40b2918
```

A direct eight-dimensional union-find check finds 118 vertices, 89 edges, one isolate and direction counts 30, 25, 28, 1, 2, 1, 1, 1. The larger 62-vertex layer occurs among the regenerated classes and width one occurs in its screen. The solver accepts the true crossing at binary position 13 for this positive case and rejects a request for 102 edges and at least 115 vertices with the same layer and width. This checks nonzero crossings all the way from catalogue inclusion to the residual solver.

## End-to-end coverage

The independently regenerated Q7 list contained 35,765 classes before reapplying the two omitted small-face cuts for comparison. The expanded second phase used all 35,765 classes and checked 75,641 candidate class and width pairs, counting failures of the isolate condition at entry. The stricter comparison count of 21,904 also applies the isolate count filter. A count of nodes or leaves has meaning only within its own traversal order and pruning tests.

| Dense side | Widths considered | Crossing nodes | Complete sets after cardinality tests | Residual tests | Binary residual nodes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 64 | 2 | 2 | 1 | 0 | 0 |
| 63 | 10 | 75 | 66 | 0 | 0 |
| 62 | 160 | 11,274 | 10,486 | 0 | 0 |
| 61 | 1,080 | 4,996,574 | 2,525,056 | 0 | 0 |
| 60 | 9,495 | 69,835,867 | 16,796,919 | 0 | 0 |
| 59 | 49,477 | 376,513,847 | 5,218,705 | 300 | 6,398 |
| 58 | 15,417 | 19,458,339 | 106,306 | 32,059 | 605,319 |
| Total | 75,641 | 470,815,978 | 24,657,539 | 32,359 | 611,717 |

No residual instance survived. The threshold is excluded because every valid forest determines a considered layer, width, independent crossing set and feasible residual subset. Full enumeration of all labelled Q8 forests is unnecessary. The [independent transcript](parity.log) and [timing](parity.time) record completion and exit code zero.

[compare.cpp](compare.cpp) imports the frozen implementation specifically for comparison, calls its first phase, and maps its representatives through the independently implemented normal form. Each resulting mask has to remove exactly one entry from the independent export, whose [digest](orbits.sha256) is preserved, and all sets have to be empty afterwards. [The exact comparison](compare.log) passed for all 2,161 Q6 orbits and 15,212 commonly screened Q7 orbits. Thus the comparison checked membership as well as counts. This export is diagnostic, with SHA-256 `868c7b5f59acd4f3fd36545460971783951c8184d64a80bb4c5ca25b5905da3b`. Neither proof trusts it as an input.

A third check, [audit_output.py](audit_output.py), uses Python integers and explicit adjacency sets. It rebuilds every exported graph, tests components, degrees, direction ordering and counts, and uses every direction subset of sizes two through seven to recompute the frozen width criteria. [The Python transcript](audit_output.log) confirms 17,373 valid representatives and all 21,904 width pairs. It is an additional output check. It cannot establish generator completeness by itself.

## Execution conditions

The assigned limit was 95 minutes, one CPU and 1 GB. Verification jobs ran serially on arm64 Darwin with Apple Clang 21.0.0, C++17 and native unsigned 128-bit integers. All search binaries are single-threaded. Timings exclude compilation. The resource figures from Python measure the peak among completed child processes, including compilation, so they are upper bounds for individual stages in the same invocation. The first reference run used the system time utility. Its optional clock-rate query was denied by the environment after the checker completed. The shell also rejected a data-segment limit, so the memory figures are measured usage rather than an enforced data-segment ceiling. Later runs use `resource.getrusage`.

| Run | Wall seconds | CPU seconds | Peak child RSS in bytes where measured |
| --- | ---: | ---: | ---: |
| [Frozen O3](reference.time) | 280.90 | 21.07 | unavailable |
| [Independent local controls](local.time) | 0.724 | 0.066 | 98,631,680 |
| [Independent complete proof](parity.time) | 655.813 | 34.014 | 112,623,616 |
| [Exact common class comparison](compare.time) | 338.807 | 17.185 | 113,868,800 |
| [Frozen UBSan](ubsan.time) | 611.191 | 23.575 | 116,867,072 |

The [UBSan transcript](ubsan.log) matches the original output byte for byte. The frozen source compiled with `-O2 -fsanitize=undefined -fno-sanitize-recover=undefined -fno-omit-frame-pointer` returned zero with no sanitizer diagnostic. This is a dynamic check on the executed code. The independent proof used O3, its own control runs and the Python audit. To verify the preserved inputs, programs and transcripts before rerunning, use `shasum -a 256 -c SHA256SUMS` from this directory. Wall times and memory figures vary on replay.
