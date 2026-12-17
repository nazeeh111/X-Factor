# A 223-edge upper bound in the binary 9-cube

**Computer-assisted result.** The [complete run](full113.log) found no induced 8-cube linear forest with 113 vertices, at least 100 edges and at most two components of size one or two. Combined with the earlier 114 and 115-or-more exclusions, this proves at most **223 edges** in an induced 9-cube path. The supplied 191-edge construction is still a lower bound. This is a mathematical extension of the existing work, with no claim about priority.

## Scope and prior evidence

Packet `f715b8e3b991eb2a9ce3852d91f029493b1c72090ce5e9a3d6799ad5af7bbeb8` verified, including the current-file check. I read all nine listed files, namely the request, the two frontier readmes, `cube/boundary.py`, `cube/review/parity.cpp`, `cube225/verify.cpp` and the three files from `cube225/review`. I also used the public C1 adjudication, the earlier cube evidence, profiles, controls and count logs. I did not check external priority.

The existing finite claims bound an induced linear forest in the binary 8-cube with at most two isolates by 101 edges on at least 115 vertices, and by 100 edges on exactly 114. I use these claims as premises for the path consequence. The new 113-vertex calculation requires neither claim. It does not assume an external classification of 7-cube graphs.

The earlier local estimates leave room. For instance, in a split of 113 vertices one may put 57 and 56 vertices in the two halves and assign 44 internal edges to each and 12 crossings. The two degree budgets, the 48-edge cap on the larger side, the least-direction total, and the desired 100-edge total all hold. The example tests only the scalar inequalities. Existence of an embedded forest would need a separate construction.

## Path reduction

Call a connected component small if it has one or two vertices. Fix a coordinate of an induced path and consider the two layers of that cut. In each layer the induced graph consists of runs of consecutive path vertices. An isolated vertex can only be a path endpoint, since a nonendpoint would use that coordinate on both sides and visit a vertex twice. A run of exactly two vertices cannot be internal either. The two crossings at its ends would put their other ends at adjacent labels on the opposite side and make a chord. Thus across both layers there are at most two small components. These conclusions hold after truncation to a prefix.

In a 225-edge prefix a least-used coordinate appears at most 25 times. Both layers would have exactly 113 vertices by the earlier finite claims. The layer with fewer endpoints then has at least 100 internal edges and at most one small component, as suggested in the request. We test a stronger statement.

**Local lemma.** A linear forest induced by 113 vertices of the 8-cube with at most two small components has at most 99 edges.

Suppose a path has at least 224 edges and take its first **224 edges**. A least-used coordinate appears at most 24 times. Its larger layer has at least 113 vertices. With v vertices, f edges, k crossings and p path endpoints there, the exact identity is

```text
2f + k = 2v − p.
```

Hence f ≥ v − 13. At 113 vertices this contradicts the local lemma. At 114 and at 115 or more it contradicts the earlier finite claims. This gives the unrestricted upper bound **223 edges** conditional on the three finite claims. No extension hypothesis for an arbitrary forest is needed.

## Enumerating the 7-dimensional layer

In a putative counterexample to the local lemma split on a least-used coordinate. The two layers A and B are subsets of a common 7-cube, with a = |A| ≥ b = |B|, e and f internal edges and t crossings. The half-size cap follows by checking every 4-cube mask and partitioning higher cubes into such faces. Thus a = 64 − d with 0 ≤ d ≤ 7 and b = 49 + d. A forest on 113 vertices has at most 112 edges, so t ≤ 14. We need

```text
e + f + t ≥ 100         e + f ≥ 7t
f ≤ b − max(1, ceil(t/2)).
```

The last bound uses acyclicity and the degree budget in B. Its right side falls by at most one at each increment of t. Thus after imposing the other upper bounds, testing the largest permitted width suffices for the first total inequality. When actually looking for B we examine all necessary widths. The lower bound t ≥ 2(100 − e − b) follows even from f ≤ b − t/2.

The source reuses the 225 verifier's complete construction through Q6, its least-direction join inside A, its disjoint-face inequalities and the complement profile credited there to C1 paper 15. Here is why those parts still apply.

* All Q4 masks are tested for degree and acyclicity. The program joins every compatible ordered pair for Q5 sizes 13–16. For Q6 sizes 29–32 the larger 5-layer has at least 15 vertices and the other at least 13. A symmetry can normalize the larger 5-layer since the opposite list keeps every orientation. Every finished graph is tested again. A degree-two vertex cannot occupy a crossing. The normal form in these steps uses only coordinate permutations and bit translations.
* For Q7 split A on one of its least-used coordinates of width u. Put the larger Q6 layer L first. Its size is at least 29. Write h = 32 − |L|, so |R| = 32 − d + h in the other layer R. If j = L ∩ R, exactly d + u labels are outside both layers. The set j must be independent, or the two layers would form a square. It can use only labels of L of degree at most one. For m already selected labels their neighbours outside L include at most m surviving labels of R. This bounds their number by d + u + m, and also by d + max_u + m while u is undetermined. At each chosen label enumerate zero or one surviving neighbour subject to previous choices. All other such neighbours must be missing. The remaining missing positions come from deleting optional labels of R. The upper bound on R edges uses the full Q6 catalogue at sizes at least 29 and the vertex count minus one otherwise.
* Whenever a vertex has three neighbours, one of those four labels must be deleted. Ordering the four and branching on the first deletion covers every completion, even if some labels are fixed. Without such an overload enumerate all remaining deletions in order. Deletions cannot raise internal edge counts or direction counts. The completed graph must be a forest and must realize every other direction at least u times.
* In a general least-direction split of width t, with first-layer deficit d below half size, let s be the first-layer edge count in any r remaining directions. The number of pairs entirely outside that layer in those directions is s + rd. At most t second-layer edges touch crossings. Thus (r − 1)t ≤ 2s + rd. For r = 3,4, direct submask maximization on a face proves that a forest disjoint from a forest P there has at most 2 edges(P) + 2(half − |P|) edges. Summing gives (r − 1)t ≤ 3s + 2d. These checks use the r smallest directional counts, first for L and then for A. For four axes in A the actual maximum g of forest edges on each complementary 4-face further gives 3t ≤ s + Σg. The table computes g by testing the whole mask and, for an invalid mask, maximizing over single deletions. An induced subgraph cannot gain edges by deletion.
* Each small component of A untouched by crossings remains small. At most t such components can be touched. The projection `align` sorts directions by usage and then layer imbalance, and translates the larger side in each coordinate to bit zero. This is a permutation and translation of the input graph. It need not be a full canonical form. Retaining symmetric duplicates costs time and does not remove orientations of B.

## Completing the opposite layer

Write J = A ∩ B, H for the complement of A, and C = B ∩ H. Each crossing label has at most one neighbour in either layer. Adjacent labels of J would form a square, so no component of A of order two can receive both crossings. A small component of A is touched exactly when an isolate or one of the two endpoints of a single-edge component is chosen. Their count in J is therefore exact. The two choices for J, one in each parity, are generated independently and paired. They must have no edge between them. The program folds each parity to the low six bits. The missing seventh bit is determined by the parity. A neighbour in the opposite parity either has the same low bits or differs in one of them.

At width t the internal edges of B not meeting J number at least

```text
R(t) = max(100 − e − 2t, 6t − e).
```

Indeed B needs at least max(100 − e − t, 7t − e) edges and no more than t can meet J. For a partial set of m crossings of one parity let N be their neighbourhood in H, U the untouched H vertices of the opposite parity, and w the number in N seeing exactly one chosen crossing. The following are bounds on the **final** opposite-colour vertex and edge counts.

1. At most q = min(m, floor((m + w)/2)) labels in N survive. Each uses at least one slot and all but w use at least two, out of m slots. Thus v = |U| + q bounds the number of opposite-colour vertices of C.
2. Every B edge uses one opposite-colour vertex, and the opposite colour has at most t − m additional crossing vertices with one slot each. Hence R(t) ≤ 2v − m. Separately, each vertex of U can contribute at most its H degree truncated to two towards edges of C. A vertex in N can contribute at most one such edge and must see exactly one chosen crossing and at least one H neighbour. If w' counts these usable singles, then

```text
R(t) ≤ Σ_{x in U} min(2,deg_H(x)) + min(m,w').
```

Both bounds still hold when further crossings are selected. The code takes the minimum of R over the retained widths for pruning partial choices. When pairing complete choices it requires both bounds at the actual width.

3. At most two isolates may be omitted from A's crossing candidates. The program enumerates each such omission by colour, together with all subsets of the ordinary endpoints, and enforces the combined small-component count at the join. For partial choices, the required lower bound on v is minimized over **all** admissible final widths and crossing counts extending the current count. It uses ceil((R(t) + m_final)/2) and, for the second list, b − t minus the largest recorded partner bound at that width. Impossible partner bins are empty. A partial v is an upper bound on the final vertex count even if its numerical value need not decrease along a branch. Sorting the lists by decreasing v justifies stopping when the two bounds sum to less than b − t.

For a pair of crossing choices let U now mean the union of the two untouched parts and G = C ∩ U. At most v₀ + v₁ − (b − t) vertices of U can be missing. An isolated vertex of H in U, if kept, is also isolated in the whole graph, so these must fit the omission budget or the remaining small-component quota. Every edge of B beyond G either meets J or uses a retained neighbour of J with just one crossing neighbour and at least one H neighbour. The first allowance is t and the second totals at most the sum of the two min(m,w') values. Calling this total L, the directional deficits max(0,t − edges_i(A) − edges_i(U)) must sum to at most L. Also G needs at least t + R(t) − L edges.

The residual search applies the same three-leaf-star rule to U. On each parity the degree sum truncated to two bounds the number of edges in any retained graph. Even after all overloads disappear, smaller subsets must also be tried. For an exact candidate G, B needs b − t − |G| contacts. A contact must not touch a degree-two vertex of G and must see at most two labels in G ∪ J. The number of chosen single contacts cannot exceed the number of distinct crossing labels available to them. This gives a last incidence bound of the same form as q. All remaining contact subsets of the right size are tested subject to the degree constraints. The final graph search checks each direction, total edges, all component degrees, the tree equation on every component, and the actual number of small components across the two layers. Any accepted graph stops the calculation with both masks printed.

## Recorded counts

All eight sizes completed. The first column after size counts masks reaching symmetry reduction. A repeated representative is stored once per size. The remaining counts are recursive calls and can repeat a partial configuration.

| Size of A | Masks before symmetry | Representatives | Paired after size check | Free recursion calls | Complete B tests |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 64, 63, 62 | 0 | 0 | 0 | 0 | 0 |
| 61 | 10 | 6 | 60 | 0 | 0 |
| 60 | 1,800 | 845 | 105,955 | 274 | 0 |
| 59 | 36,560 | 13,540 | 1,990,865 | 12,190 | 0 |
| 58 | 845,494 | 506,187 | 144,248,051 | 1,297,914 | 52 |
| 57 | 6,587,943 | 3,607,886 | 2,838,322,935 | 125,860,720 | 1,805,108 |
| Total | 7,471,807 | 4,128,464 | 2,984,667,866 | 127,171,098 | 1,805,160 |

In the log the 14 stage counters give layers with a nonempty width interval, partial colour choices, recorded choices, pairs passing the size check and the left supply check, pairs meeting the small-component requirement, independent pairs, pairs surviving the remaining supply and isolate tests, directional passes, initial free-edge passes, free recursion calls, degree-feasible free attempts, contact filling roots, contact recursion calls and complete masks tested. No expected count is an input to the exclusion.

The single-threaded proof ran for 185.780 child CPU seconds and 3,190.265 elapsed seconds. Peak resident memory was 178,618,368 bytes on this host. The small comparison ran for 0.436 CPU seconds and 6.235 elapsed seconds. These times exclude compilation, pilot runs and ancillary controls. The resource ledger includes the earlier eight-second capped pilot, which did not complete.

## Replay

Compile the two self-contained checks in the directory containing this file using 64-bit Clang or GCC with unsigned 128-bit support.

```sh
c++ -std=c++17 -O3 -Wall -Wextra -Werror verify.cpp -o verify
./verify
c++ -std=c++17 -O2 -fsanitize=undefined -fno-sanitize-recover=undefined differential.cpp -o differential
./differential
```

The differential checker uses a disjoint-set reference on all 65,536 Q4 masks. It compares forest recognition on every mask, then checks that the actual opposite mask survives at its true edge count for every least split with at most two small components. Reducing the permitted number of small components by one must reject that exact mask whenever possible. For each first Q3 forest, opposite size 0–8, small-component limit 0–2 and interval of widths in 0–3, the search also has to match the last feasible edge threshold and reject the next one, or reject zero if the combination is impossible. The run found 14,911 forests, recovered 5,361 exact masks and rejected 3,704 reduced quotas. The 57,454 threshold comparisons included 10,744 positives. All passed under the undefined-behaviour sanitizer.

The larger controls are the earlier 114-vertex examples from `cube225/review/independent.cpp` with vertex 11, 27 or 0 removed respectively, orienting the larger layer first. They now have 91, 88 and 85 edges. The fourth comes from restricting the supplied 191-edge path to bit 5 equal to 1 and splitting on the top remaining bit. It has 100 vertices and 95 edges and uses crossings of opposite colours. In each case the verifier recovers the exact opposite mask, rejects an extra edge at that mask, and rejects 100 edges even when the opposite mask may vary at the same size and width.

The verification uses ordinary C++ integer arithmetic and trusts the compiler, machine and source. The calculation leaves formal verification and the exact optimum open. The independent small controls test the opposite-layer solver. They do not provide a second complete 113-vertex calculation.
