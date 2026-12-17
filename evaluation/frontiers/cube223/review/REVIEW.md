# Independent check of the 113-vertex exclusion

**Result.** The independent [catalogue](gen.log) and [opposite-layer calculation](full113.log) exclude an induced Q8 linear forest on 113 vertices with at least 100 edges and at most two components of order one or two. Conditional on the earlier 114- and 115-or-more calculations, this establishes **at most 223 edges** in an induced path of Q9. I found no material discrepancy with the submitted 113-vertex result. A separate [112-vertex example and extension test](more/EXTENSION.md) concern the limits of a stronger conjecture.

## Review contract

I verified and read Stack+ packet `70c40f4e3e20b501fb76ef6b855ec260e54f782a4b56c9c9b19e620f478b0327`. [The manifest](manifest.log) names the nine original inputs. The released copies use the paths in [the packet check](../controls.py). They are the requirements in `.validation/verify113.md`, the report, source, differential test and full log in `.validation/bound224/`, the earlier independent `cube/review/parity.cpp`, and the README, review and independent source under `cube225/`. The [integrity](verify.log), [initial drift](current.log) and [post-search drift](final-current.log) checks passed in the review workspace. I also read the earlier `evaluation/frontiers/cube225/review/independent.log`. The two compiled external source digests are in [imports.log](imports.log). I used the supplied verifier only in a small diagnostic. I did not rerun its full solver.

The target is the nonexistence of a set of 113 vertices in the binary eight-cube whose induced graph is a disjoint union of paths with at least 100 edges and at most two components of order one or two. An isolate counts as a path. A single qualifying pair of masks, checked by direct graph construction, refutes the target. Checking only one width, one orientation of the opposite layer, or an incomplete catalogue cannot establish it.

## Consequence for an induced path in the nine-cube

A path of length at least 224 edges has an induced 224-edge prefix. A direction with the fewest edges in that prefix occurs at most 24 times. In either layer of this split, vertices occur in runs along the prefix. A singleton internal run would immediately undo the cut flip. A two-vertex internal run would give two distinct opposite-layer vertices differing only in the intervening direction, forming a chord. A small component must therefore use a prefix endpoint. At most two occur across both layers.

The larger layer has v ≥ 113 vertices. Its f edges, p path endpoints and k crossing edges satisfy 2f + k = 2v − p, so f ≥ v − 13. For v = 113 the target excludes this. For v = 114 the previous bound is 100, and for v ≥ 115 it is 101. Those two earlier results require at most two isolates, which the run argument implies. Conditional on all three exclusions the unrestricted upper bound is **223 edges**. This review treats the previous two exclusions as premises. It does not settle the optimum or external priority.

## Audit of the submitted tests

* At a least-width split of the Q8 forest identify the two layers with subsets A and B of one Q7. Write a ≥ b for their sizes, e and f for their edge counts and J for their intersection of size t. Acyclicity gives t ≤ 14. Also e + f ≥ 7t, e + f + t ≥ 100 and 2f + t ≤ 2b. At a fixed e the upper bound b − max(1,ceil(t/2)) drops by at most one per increment of t. As a result the largest permitted width maximizes the relaxed total. The submitted larger-layer filter can use it. The lower bound 2(100 − e − b) follows immediately.
* In [the pinned source](../verify.cpp) at lines 258–279 and 574–580 the component count in A equals the number of isolates plus half the number of degree-one vertices with a degree-one neighbour. Any such component untouched by J remains small. Adjacent vertices of J would form a square, so at most one endpoint of a two-vertex component belongs to J. Once the two chosen colours are checked for adjacency the coverage count is exact.
* Lines 394–431 and 600–630 implement bounds for partially chosen crossings. Write H for the complement of A, C for B intersect H, and R = max(100 − e − 2t,6t − e). Since at most t edges within B meet J, C needs at least R edges. A partial crossing set of one colour, of size m, can retain at most m contacts in the opposite colour and at most floor((m + w)/2) if w of its external neighbours are singly touched. This counts incidences already committed. An upper bound v on the retained C vertices of that colour gives R ≤ 2v − m because the remaining crossings of that colour supply at most t − m more B incidences. Independently the untouched vertices can contribute at most the sum of their H degrees truncated to two. Each retained contact contributing a C edge must be singly touched and have a neighbour in H. These inequalities survive future choices. The suffix minimum on required capacity includes the actual eventual crossing count, and the opposite bucket maximum can only overstate available support. The argument needs no monotonicity of the calculated bounds on later branches.
* Lines 537–561 charge omissions from the free part against the excess of the two capacities over b − t. A retained vertex isolated in H and untouched by J really is isolated in the full graph. Such vertices and untouched small components of A use disjoint positions. Each B edge outside the retained free graph either touches J or consumes a free slot at a singly touched contact. This accounts for both the total and each directional deficit.
* Lines 471–530 branch on a star that must lose a vertex, then continue trying optional omissions after all degrees fit. This last step matters since deleting a free vertex can make new contacts possible. For the final contact test each retained single requires a distinct crossing source and each other contact requires two slots. The final component traversal counts edges of the induced union across both sides.

The prior 227 and 225 calculations supply the layered reductions, parity arguments, capacity tests and earlier contact search. The four-face complement profile is the C1 paper 15 contribution identified in the evidence. Its use in the 225 calculation, the 113-vertex exclusion and this review are later work. I assign no further priority.

## Independent larger-layer catalogue

[generate.cpp](generate.cpp) uses the earlier independent parity generator through Q6. It does not call its Q7 or Q8 search. Exhausting Q4 gives a vertex cap of eight. Partitioning into parallel Q4 faces gives the corresponding half-size bounds in each higher dimension. For Q6 the parity generator takes an even majority by translation, includes the case with no odd vertex, and otherwise roots a maximum-degree odd vertex at label 1. A coordinate permutation followed by a translation preserving parity can send any prescribed incident directions to those used at the root. Even-set enumeration removes odd vertices once their allowed degree would be exceeded. Subsequent odd choices test the degrees of their even neighbours and the complete graph. All stored Q6 representatives are images under coordinate permutations and bit flips.

For every a from 57 through 64 the generator loops directly over all integer e, f and t with b = 113 − a, acyclic layer caps, the two degree budgets, 100 ≤ e + f + t ≤ 112 and e + f ≥ 7t. The resulting e floors are 38 through 45 respectively. Split A again on a least-used direction, with larger Q6 layer L and smaller one K. The size of L is at least 29. Every orientation of K is still permitted after reducing L. At width u the sum of the two internal edge counts is at least 6u. For each remaining direction the full complement of L can contribute all its edges plus a share of at most u edges touching the intersection. Summing positive directional deficits bounds u.

For a partial intersection of size m the K vertices away from the intersection are either untouched or neighbours of one of those m labels. At most m neighbours survive. At most the eventual width many intersection vertices can be used. These counts justify the early size rejection. Each complete intersection fixes the shared labels. At an overloaded vertex the algorithm either omits it or fixes its entire surviving neighbourhood, subject to the remaining capacity. The latter is one at a shared label. Once all degrees fit it explicitly removes every permissible set of excess vertices. It rechecks the graph, directions and size at completed masks.

For any r axes let s be their edge count in A. At least r t edges in the full forest use these axes. Of the corresponding B edges at most t touch J. Bound the remaining edges by taking, separately on each colour of H, the sum of H degrees in those axes truncated to two, then the smaller sum D. Thus (r − 1)t ≤ s + D. We apply this to the three to seven least-used axes and also test total directional shortfall against H. This avoids the submitted small-face inequalities and exact four-face profile. Orienting each coordinate by the two side sizes, edge counts and isolate counts, then sorting coordinates and swapping bit positions, gives a partial symmetry reduction. Tied signatures can leave duplicate orbits. Only identical transformed masks merge.

## Independent opposite-layer search

[partner.cpp](partner.cpp) encodes a Q7 vertex by its parity and its index divided by two, rounded down. The bit of weight one is determined by those data. Across colours direction zero preserves the index and directions 1 through 6 toggle one index bit. All singleton images and all directional neighbours are checked at startup.

For each width the code computes F = max(100 − e − t,7t − e,0), the required B edges. It builds separate lists of crossing subsets, including every possible omission of zero to two A isolates per side. For a partial one-colour choice with m labels, let D be the number of **distinct selected crossings** adjacent to at least one singly touched vertex of H. Among retained contacts at most D are singles. Each other contact costs at least two of the m crossing slots. The contact limit q is floor((m + D)/2). Similarly let D' count distinct sources for singles of positive H degree. Those contacts contribute at most D' edges of C. Neither calculation assumes that a future crossing choice keeps the same single contacts. It uses only incidences already present. This applies the distinct-source principle early, before the free graph is fixed.

Write U for untouched H vertices of the opposite colour. Then p = |U| + q bounds that colour's C vertices. We use F − t ≤ 2p − m and F − t ≤ D' + the truncated degree sum on U, minimized over widths while extending partial choices. For the second list, an eventual partner has at most t_max − m crossings. The largest first-list capacity anywhere in that prefix plus t_max gives a safe relaxed allowance. At an actual pair the code retests both budgets at the precise width, rejects adjacent shared vertices and verifies the required small-component coverage. It omits the submitted free-isolate test.

In the paired untouched graph let G be the retained part. The total number of B edges outside G is at most both t + D'₀ + D'₁ and 2(q₀ + q₁), since every such edge touches a contact. These upper bounds apply to summed directional deficits too. The colour with k crossing labels needs at least ceil((F − k)/2) non-crossings in B. Subtract the corresponding contact limit to obtain an additional lower bound on its vertices of G.

The recursion decides an overloaded vertex and all its neighbours in one branch, or deletes that vertex. It continues with arbitrary deletions when degree feasible. On an exact free set the search filters contacts by forced degrees, counts distinct sources separately for each colour and adds actual contacts while maintaining degree masks. It counts final directions and checks the complete union by disjoint sets on the original labels. A single qualifying forest stops the run and prints both masks. No logged count controls pruning.

## Limits

The two searches share the mathematical layer reduction, minimum-width strategy, parity partition, endpoint constraints, incidence accounting, unsigned machine-word operations and host. The independent generator shares the earlier parity source and the conceptual Q7 pivot rule. Its opposite-layer code uses the same graph structure as the submitted version. This is computational corroboration by a fresh reader from the same model family. No formal verification or external review is implied.

## Supplementary cuts used in the complete search

The unaccelerated [opposite solver](partner.cpp) runs against sizes 64 through 58 as a comparison. The complete run uses [fast_partner.cpp](fast_partner.cpp), generated by [accelerate.py](accelerate.py) from the same source, with the following additional necessary tests. Both versions use the same larger-layer catalogue.

* [axes.hpp](axes.hpp) examines all 35 triples and 35 quadruples of axes. On each corresponding parallel face, partition the induced complement H into connected components. In a component with v vertices, any induced subforest has at most v − 1 edges. If the component is not a path it must lose at least one vertex, leaving at most v − 2 edges. Also bound the edges by the H degree sum truncated to two in each of the two colours of the component. Sum the minimum of these three bounds over all components and all faces to obtain D for that set of r directions. Then (r − 1)t ≤ s + D as in the catalogue. No submask table of exact forest optima enters this search. The earlier four-face complement principle is shared with C1.
* For the four least-used directions in A, apply the same expenditure argument to a partial one-colour crossing choice. The opposite colour of untouched H vertices supplies at most the sum of its H degrees in these directions truncated to two. Any edge of C in the selected directions using a currently touched vertex of that colour requires a single contact with a neighbour in H along a selected direction. Such contacts require distinct selected crossings. The sum of those two capacities upper-bounds the corresponding C edges. The resulting width cap applies to every extension. For the smaller controls use min(4,n) axes in an n-dimensional layer.

On the identical first 100,000 size-58 representatives the [original traversal](size58.log) examined 423,108 widths and 515,823,722 pairs in 11.379 process CPU seconds. The [accelerated pilot](fast-pilot.log) examined 150,784 widths and 28,539,688 pairs in about 1.62 CPU seconds. These are diagnostics comparing the two tests together.

## Attempts to break the pruning

[The small oracle](check.cpp) compares a traversal of every numeric Q4 mask with disjoint sets in the main solver. There are 14,911 forests. It then tests all 5,361 true least splits with at most two small components at their exact masks, rejects one fewer allowed small component in the 3,704 applicable cases and checks 88,033 thresholds over all nonempty subsets of widths zero through three, with 17,968 positives. It verifies 44,448 partial crossing choices. Charging only one B edge outside the free graph per crossing, an intentionally wrong stronger rule, fails on 2,640 genuine examples. The four larger fixtures from the packet are recovered exactly at 91, 88, 85 and 95 edges. They fail at one extra edge for that mask, and every opposite mask of their size and width fails at 100. The earlier fixed 114-vertex boundary also fails at 101 on widths 11 and 12. See [baseline](controls.log) and [accelerated controls](fast-controls.log).

[The diagnostic](stress.cpp) uses the submitted opposite-layer solver only under its control-only switch. From the 14,911 labelled Q4 forests in numeric order it takes every 61st as the first layer and every one as a possible second layer. A direct union-find graph oracle inspects all 3,653,195 pairs. The baseline and submitted solvers agree with the oracle on 91,876 width-interval threshold tests, including 25,726 positives. Both recover 10,419 sampled fixed pairs and reject an extra edge at the same masks. The [run](stress.log) used the undefined-behaviour sanitizer.

The improved distinct-source bound was never strictly stronger than the original contact bound in the Q4 audit, so a separate test is important. The Q6 labels giving masks A = 2825082889 and B = 118764233 in Q5 have direction counts (4,3,4,3,3,3) and two small components. At the last split J = {0,3,12}. Crossing 0 has no singly touched neighbour in H. Only two distinct crossing sources can therefore provide singles, even though the earlier count of individual neighbours permits three contacts. The new bound gives two, and both contacts occur. Both programs recover this exact solution at its true threshold.

[The projection diagnostic](projection.cpp) checked every submask of every Q3 and Q4 mask, independently computing actual optima by graph inspection. The component upper bound is always safe. It overestimates the actual maximum on 9 Q3 masks and 27,085 Q4 masks. On the earlier C1 example this component screen alone permits width 12, illustrating the difference from exact maximization. Direct axis labelling agreed on 8,820 additional extraction tests across dimensions 3 through 7. I also rechecked the 191-edge construction from `evaluation/frontiers/cube/controls.py`, its 18 layers and all 144 lower splits, with two exact recoveries. See [projection.log](projection.log).

## Finite result

[The readback](validation.log) checked all eight input digests, binary file counts and lengths, coverage of each complete interval and the zero exit of every logged 113 process. No data from the submitted enumeration were used as search inputs.

| Vertices in A | Catalogue masks | Masks after static width tests | Surviving widths | Crossing pair visits | Complete opposite-mask attempts |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 64, 63, 62 | 0 | 0 | 0 | 0 | 0 |
| 61 | 6 | 5 | 5 | 0 | 0 |
| 60 | 619 | 384 | 450 | 24,838 | 0 |
| 59 | 16,315 | 8,558 | 13,330 | 989,534 | 0 |
| 58 | 281,937 | 221,339 | 410,069 | 74,832,016 | 0 |
| 57 | 4,208,966 | 2,570,923 | 6,555,938 | 2,189,317,520 | 695,409 |
| Total | 4,507,843 | 2,801,209 | 6,979,792 | 2,265,163,908 | 695,409 |

No complete opposite mask passed both the total-edge and minimum-direction requirements. Consequently the final union check was unnecessary on the exclusion branch. The positive controls exercise it. Differences in representative counts from the submitted verifier are expected because the larger-layer filters and symmetry keys differ.

The single-threaded generator used 39.98888 CPU seconds, 1,398.411 elapsed seconds and a peak resident set of 270,319,616 bytes. The full search used 120.86036 CPU seconds, 3,287.432 elapsed seconds and a peak resident set of 6,914,048 bytes. Their combined CPU cost was 160.84924 seconds. Including compilation, checks, the one pilot and the unaccelerated comparison, the 18 entries for the 113-vertex calculation in the [process ledger](cost.jsonl) total 250.42235 CPU seconds. These are process timings on a shared Apple arm64 machine with Apple Clang 21.0.0. The ledger also contains separate later investigations. [validate.py](validate.py) identifies the relevant entries explicitly.

## Additional validation

[The catalogue readback](inspect_catalogue.cpp) imports no generator code and uses disjoint sets over ordinary labels. It confirmed file order, exact sizes, the forest condition, directional sorting and scalar eligibility for all 4,507,843 masks in the [catalogue](catalogue.sha256). The first-layer catalogue permits 17,652,095 scalar layer-width pairs before the additional projection tests. The [readback](inspect.log) also checked the scalar containment described in [further.md](further.md) on every archived mask. The additional mathematical reductions in that note are conditional and separate from the 113 calculation.

The [accelerated differential diagnostic](fast-stress.log) passed the same Q5 and Q6 comparisons under the undefined-behaviour sanitizer. This checks the implementation used for all sizes as well as the baseline. The two programs in the comparison share the input examples, while the reference oracle directly inspects the full graph. No submitted full calculation was invoked.

## Replay from the repository root

Use a new work directory for the locally generated binary files. The source is C++17 with unsigned 128-bit support. The producer and consumer must use the same integer representation and byte order. The supplied catalogue digests are from Apple arm64. The published header `packed.hpp` includes the reviewed verifier by relative path. In the original diagnostic it was a byte-identical local copy. The already generated accelerated sources suffice for replay. The optional source transformation can be inspected separately.

```sh
src="$PWD/evaluation/frontiers/cube223/review"
inc="$PWD/evaluation/frontiers/cube/review"
work="$(mktemp -d)"
cd "$work"
c++ -std=c++17 -O3 -I "$inc" "$src/generate.cpp" -o generate
c++ -std=c++17 -O3 "$src/fast_check.cpp" -o fast_check
./generate
./fast_check
./fast_check 64 57
```

The first command below checks the catalogue emitted by the preceding run against the saved digests on a compatible machine. The subsequent checks are diagnostic. The last one compiles the submitted verifier with its full-search main function disabled and compares small opposite-layer calls.

```sh
shasum -a 256 -c "$src/catalogue.sha256"
c++ -std=c++17 -O3 "$src/inspect_catalogue.cpp" -o inspect_catalogue
./inspect_catalogue
c++ -std=c++17 -O3 "$src/projection.cpp" -o projection
./projection
c++ -std=c++17 -O3 "$src/check.cpp" -o check
./check
./check 64 58
c++ -std=c++17 -O2 -fsanitize=undefined -fno-sanitize-recover=all "$src/fast_stress.cpp" -o fast_stress
./fast_stress
```

The accelerated opposite-layer implementation is shared across the eight sizes. In the actual run the separate unaccelerated comparison covered [64 through 59](high.log) and [58](size58.log). The latter examined 1,157,349 widths and 1,536,769,401 crossing pairs. The degree-feasible free branch considered 53,657 sets and reached 264 complete opposite-mask attempts. None met the final directional and edge requirements. The baseline does not use either additional projection test.
