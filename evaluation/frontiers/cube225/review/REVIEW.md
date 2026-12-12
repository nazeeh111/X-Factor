# Independent review of the 114-vertex exclusion

**Result.** The [independent calculation](independent.log) excluded every candidate for 114 vertices, at least 101 edges and at most two isolates. A fresh [replay of the earlier exclusion](earlier.log) also succeeded. Together these support the computer-assisted upper bound of **225 edges** for every induced path in the binary 9-cube. These calculations place the optimum in the inclusive interval 191–225.

I checked the fixed packet `68e5658c495ce1c15b41e3e47ea214ed60a19b27f67cdb7594acd6e11d84f847`. Its integrity check passed before inspection and after the completed run, with no stale inputs. The claim under review is that **every induced linear forest in Q8 with exactly 114 vertices and at most two isolated vertices has at most 100 edges**. A second lemma, for 115 or more vertices, is necessary for the unrestricted path consequence.

## What the path argument needs

An induced path with at least 226 edges contains an induced prefix with exactly 226 edges. A direction used least often has multiplicity k at most 25. The denser of its two 8-layers has v at least 114. An internal path vertex uses two distinct incident directions, so every isolate in the layer must be one of the two path endpoints. Every transverse edge contributes once to the sum of the degrees in the original path over that layer. If f is its internal edge count, then

```text
2f + k ≥ 2v − 2.
```

This forces f ≥ 101 for v = 114, and f ≥ 102 for v ≥ 115. The latter case uses the earlier 227 proof's finite lemma. Together the two exclusions give **at most 225 edges**. The argument allows both endpoints in the same layer, covers all ties for minimum multiplicity and assumes no symmetry of the path. I replayed the earlier independent proof from source. Its output matched the archived transcript byte for byte, excluding the new timing line. I also verified the supplied 191-edge sequence with the earlier Python path routine. All 18 of its 8-layers satisfy the required component and isolate conditions.

## Checks on the submitted proof

For the 114-vertex lemma take a least-used direction of a hypothetical Q8 counterexample and identify its layers A and B with a common Q7. Let e and f now count their internal edges. Put J = A ∩ B and t = |J|. Two adjacent labels of J would make a square. Every crossing uses one degree slot in each layer, so a crossing label can have at most one neighbour within A and at most one within B. An isolate of A outside J stays isolated in Q8. These facts justify the choice of crossing candidates and the limit of two missed isolates.

1. **Width and edge screens.** The Q4 half-size cap applies by partition into parallel 4-faces. Put a = 64−d and b = 50+d for the sizes of the two Q7 layers, with a ≥ b. When a = b = 57, putting the higher edge count first gives f ≤ e, and the separately verified Q7 bound gives f ≤ 48. At smaller b, acyclicity gives f ≤ b−1 and incidence capacity gives 2f+t ≤ 2b. For each t the inequalities 7t ≤ e+f and e+f+t ≥ 101 are necessary. The upper bound for f drops by at most one per additional crossing. The largest permitted t therefore maximizes the relaxed total. The loop stopping at t = e is safe since f ≤ 55 and e ≤ 48 force t ≤ 14, and then e ≥ 32. All possible violations of the auxiliary 48-edge bound enter the independent search before this screen.
2. **Face profile.** On any four axes, the B edges avoiding shared labels form linear forests on subsets of the eight corresponding complement faces. At most t other B edges touch shared labels. This proves the profile inequality with no orientation restriction. Deleting vertices cannot increase an induced edge count, which justifies stopping the recurrence at a valid forest. I enumerated every submask directly on the C1 paper 15 example. At width 12 the right side is 10 + 23 = 33 against 36 required. The independent exclusion below does not use this rule.
3. **Two colours.** For m crossings of one colour, let w count external neighbours adjacent to just one of those crossings. If r neighbours survive, their incidences use at least 2r−w and at most m slots. Thus r ≤ min(m, floor((m+w)/2)). Neighbourhoods for opposite colours lie on opposite sides of the bipartition. Their compulsory omissions add. An opposite colour with k crossings and q total B vertices must supply every B edge, hence 2q−k ≥ F for any necessary edge floor F. This gives the stated per-colour bound. The program takes the maximum allowed neighbourhood over all final m extending the current one. Only the neighbourhood itself must be monotone. The first-side minimum cost used by the second side may include incompatible partners, which only weakens the rejection.
4. **Free vertices and contacts.** Once both crossing sets are fixed, any vertex isolated in the complement and outside the crossing neighbourhood stays isolated if kept. Every B edge beyond the free induced graph and avoiding crossings uses at least one contact. Such a contact has one crossing neighbour and can have at most one further neighbour. The allowance in each colour is bounded by m and by the number of these singly touched vertices having a complement neighbour. This bounds both missing directional counts and the missing total. The two truncated degree sums each upper-bound free edges even before deletions. A forbidden star must lose at least one of its vertices. Branching on the first permitted deletion covers each possibility. In a graph without an overload, further deletions can open up contacts. The submitted recursion still tests those deletions.
5. **Last test.** With the free set fixed, a contact touching a saturated vertex or already seeing three required vertices is impossible. Among contacts adjacent to just one crossing, the number selected is at most the number of distinct available crossing neighbours. Each other contact uses two crossing slots. This yields the last incidence inequality. The submitted program reports a failure for every unresolved relaxation. The proof does not require sufficiency of any of these tests.

The earlier 227 computation supplies the old finite lemma and many ingredients, including the least-direction reductions and the independent auditor's partial contact and parity capacity inequalities. The four-face profile comes from C1 paper 15. Its witness demonstrates a strict exclusion. The enumeration establishing the new conclusion is subsequent work. I make no priority determination.

## Separate calculation

The [independent checker](independent.cpp) imports the earlier independent `cube/review/parity.cpp` with its main disabled. That source constructs Q6 representatives by anchoring a maximum-degree odd vertex, builds Q7 layers through overload decisions, and checks the tree equation on each entire component. I reviewed those routines against the changed size and edge ranges. No submitted verifier, saved class list or log is an input.

For each size a and width 0 through 15, I loop directly over possible e and f, respecting the two incidence bounds, both acyclic edge caps, the tie convention and both total inequalities. The resulting Q7 floors, in order from 57 through 64 vertices, are 45, 39, 40, 41, 42, 43, 44, 45. A forest on 114 vertices has at most 113 edges, so a least direction appears at most 14 times. The extra width in the loop is harmless. The Q7 generator still tests all cases with at least 49 edges, before filtering layers by the eight-dimensional requirements. Its live width test grants every edge of the actual complement and charges at most t remaining edges to the crossings. The inherited columns named `frozen_screen` and `frozen_classes` are diagnostics for old scalar small-face cuts. Neither restricts the independent search.

Write H for the complement of A. If C = B ∩ H then

```text
edges(C) ≥ R(t) = max(101−e−2t, 6t−e).
```

Indeed B needs at least max(101−e−t,7t−e) edges, and at most t touch crossings. I use the **minimum** of R over surviving widths while growing each partial one-colour set of m crossings. Every edge of C has one endpoint in the opposite colour. The untouched H vertices in that colour can contribute at most the sum of their H degrees truncated at two. At most m already touched vertices can survive since each uses a slot at a selected crossing. Each has room for at most one edge in C. I grant m incidences to them without distinguishing single and multiple contacts. This incidence test remains valid for partial choices since it only uses constraints already imposed. If p bounds the number of retained H vertices of that colour, its other vertices in B are at most t−m crossings with one slot each. Hence 2p ≥ R(t)+m.

The code encodes each parity by the low six bits of a vertex. For fixed parity the seventh bit is determined. Neighbours across the bipartition are obtained by changing one low bit or by leaving all low bits unchanged. I form independent lists of crossing choices for both colours once for the entire range of widths. In each list the bound p is simply the number of untouched H positions of the opposite colour plus m. Descending order permits stopping a pair scan as soon as the two bounds sum to less than b−t. The remaining checks require at most two missed A isolates and no adjacency between the two crossing sets.

For the combined crossing set J, write U for the H positions outside its neighbourhood. At most t contacts can be retained. Every edge of B outside its free subgraph touches a contact, so I grant 2t such edges, also in the directional deficit test. The free graph therefore needs at least b−2t vertices and R(t)−t edges. I search it with binary inclusion and exclusion of one undecided vertex. A fixed overloaded vertex with all its remaining neighbours also fixed rules out that branch. Otherwise I can decide its status or the status of an undecided neighbour. Once there is no overload, the algorithm tries the present set, then considers further omissions by the same binary procedure. Keeping a vertex can cause the current superset to be tried more than once.

For a fixed free set, the checker actually adds contacts until B reaches the exact size. Each addition enforces both its own degree and those of all retained neighbours, including transverse incidence at J. All later tests on B check its total edge count, seven directional requirements and connected components. I do not need to rule out cycles through both layers or count all isolates of the union. Any survivor would make the calculation inconclusive. This avoids the submitted cost tables, exact four-face cut, sharpened contact budget, isolation test in H and final eligible-supply test as proof dependencies.

The complete run covered 447,392 Q7 classes and 1,314,780 class and width pairs, including immediate isolate rejections. Of 569,049,219 paired crossing choices entering the direction test, 466,438,877 reached the binary recursion. Its 822,393,691 calls led to 5,362,308 invocations of contact filling and 31,324,140 total calls in that recursion. No candidate survived. These are counts of calls in this implementation and can include repeated supersets. The full run regenerated the Q7 catalogue and matched every Q7 summary row from the separate pilot.

## Discriminating checks

* A union-find pass tests all 65,536 Q4 masks against the component traversal. Across the 14,911 valid masks, one fixed labelled split covers both orientations and every direction by relabelling. It checks 44,448 partial sets on individual colours directly against the submitted incidence bounds. The actual opposite-layer recursion, restricted to a Q3 face, accepts each of 6,399 least-direction splits with at most two isolates at its true edge count and with the actual opposite mask required. Charging only one edge per crossing outside the free part loses 2,640 genuine split examples.
* All three 114-vertex controls are checked as full Q8 induced graphs by union-find. The search must recover the **specified opposite mask** at its real total. It must then reject 101 even with all opposite masks allowed for that layer and width. One control uses the supplied 86-edge example. Removing labels 0, 1, 18, 34, 139 and adding labels 2, 10, 14, 15, 163 yields 89 edges with one crossing at label 13. The direction counts are 29, 26, 26, 1, 2, 2, 2, 1. The third control has 92 edges. Alternating disjoint Q6 masks 7595436866968905878 and 10850739854311461225 over the last two coordinates gives Q6 faces with 29 vertices and 22 edges, or 28 vertices and 24 edges. The resulting Q8 forest has no isolates and minimum width zero.
* On the supplied 57-vertex boundary layer the new solver excludes both widths 11 and 12. It also separately tries filling the specific 33-vertex free set with 12 contacts chosen among the 34 external neighbours. The solver reaches actual contact assignments in this test. The checks separate rejection at the last stage from early filtering of the entire input.

The separate [differential test](differential.cpp) goes beyond positive examples. For every Q3 input forest A and every Q3 forest B, it directly tests the conditions of the final relaxation. These include independence and degrees at crossings, minimum direction and missed isolates in A. It keeps the largest edge count by opposite size and width. For every nonempty subset of widths 0 through 3 and every opposite size it tests the last feasible threshold and the next one, or zero if there is no feasible choice. The addressable Q3 face has only eight positions. All 29,929 forest pairs were checked, of which 7,653 passed the joint constraints. The 32,843 queries included 9,488 positives. There were no discrepancies under the undefined-behaviour sanitizer. A further genuine control exercises both crossing colours simultaneously. Restrict the supplied 191-edge path to bit 5 equal to one, using zero-based indices. Split on the highest remaining bit and put the layer with that bit set first. Both layers have 50 vertices, their union has 95 edges, and the crossing labels 66 and 76 have opposite parities. The solver recovers the exact second mask.

## Projection back to the submitted screens

The [profile diagnostic](profiles.cpp) is separate from the independent search. For each layer it tests all four-axis sets attaining the smallest sum of direction counts. Every complement-face maximum is computed by explicitly enumerating all submasks. For 3,529 class and width pairs a tie straddles the profile cutoff. On those inputs the diagnostic tries every edge-sorted permutation and every translation by explicit xor to recover the four axes chosen by the submitted normal form. This distinction changes runtime counts. Any fixed tie choice gives a necessary inequality.

| A vertices | Independent classes | Classes after scalar cuts | Independent widths | Widths after scalar cuts and isolates | Selected profile widths |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 64 | 0 | 0 | 0 | 0 | 0 |
| 63 | 0 | 0 | 0 | 0 | 0 |
| 62 | 3 | 3 | 6 | 0 | 0 |
| 61 | 66 | 13 | 93 | 3 | 3 |
| 60 | 1,827 | 572 | 3,323 | 416 | 409 |
| 59 | 18,938 | 7,452 | 49,475 | 13,806 | 12,783 |
| 58 | 425,541 | 191,613 | 1,259,487 | 422,325 | 338,319 |
| 57 | 1,017 | 514 | 2,396 | 1,399 | 955 |
| Total | 447,392 | 200,167 | 1,314,780 | 437,949 | 352,469 |

These classes count the first layers left by specific screens. They do not count all Q7 forests. The four-face profile removes 85,480 class and width pairs after the scalar and isolate screens. This projection predicts counts. The independent exclusion does not rely on matching them.

## Limits

The reductions, the least-used direction strategy, the parity split, the 2t relaxation and mathematical properties of induced forests are shared. This is a second finite calculation, with some common mathematical assumptions. It is independent of the submitted implementation and uses an earlier alternative generator. Neither program is a formal proof. Both trust the compiler, hardware and exactness of unsigned bit operations. In the independent code all bit positions fit the chosen word, calls counting trailing zeros have nonempty input, and the full Q7 universe is handled without a shift by 128. Counts are diagnostics and do not set any search bounds. The separate 115-or-more lemma remains necessary.

## Replay

From the repository root, set `R` to the directory containing this report and use a 64-bit C++17 compiler with unsigned 128-bit support. The main checker and the two optional diagnostics each read source files only at compilation. The last program checks the earlier lemma for at least 115 vertices.

```sh
mkdir -p .validation/check225
I=evaluation/frontiers/cube/review
c++ -O3 -std=c++17 -I "$I" "$R/independent.cpp" -o .validation/check225/independent
.validation/check225/independent
c++ -O2 -std=c++17 -fsanitize=undefined -fno-sanitize-recover=undefined -I "$I" "$R/differential.cpp" -o .validation/check225/differential
.validation/check225/differential
c++ -O3 -std=c++17 -I "$I" "$R/profiles.cpp" -o .validation/check225/profiles
.validation/check225/profiles
c++ -O3 -std=c++17 "$I/parity.cpp" -o .validation/check225/earlier
.validation/check225/earlier
```

The checked `cube225/verify.cpp` has SHA-256 `72b5da08a63e4c462cd3bcbcd18657ab414d08db44a1a9783a19c49f5c00895c`. The earlier independent `cube/review/parity.cpp` has SHA-256 `3385e1c41aee08de344d7f6bcf8173a1978fb9643ea8d6150361d275d9e5062f`.

I used Apple Clang 21.0.0 on arm64 Darwin. All runs were single threaded. The timings exclude compilation. CPU time is the sum of child user and system time. Peak RSS is in bytes on this host. High machine contention stretched elapsed times. The profile diagnostic consumed a locally exported copy of the pilot catalogue for timing here. The replay above regenerates the catalogue in memory before the same diagnostic. The exclusion regenerates all of its own inputs independently.

| Run | CPU seconds | Elapsed seconds | Peak RSS in bytes |
| --- | ---: | ---: | ---: |
| [Independent Q7 pilot](pilot.log) | 48.931 | 1,309.333 | 23,183,360 |
| [Projection on pilot classes](profiles.log) | 0.775 | 17.157 | 23,986,176 |
| [Small exhaustive comparison under UBSan](differential.log) | 0.075 | 1.171 | 12,320,768 |
| [Earlier independent 115-or-more proof](earlier.log) | 32.360 | 486.214 | 3,211,264 |
| [Complete independent 114-vertex proof](independent.log) | 86.050 | 1,374.506 | 30,818,304 |
