# A 9-cube snake has at most 227 edges

**Computer-assisted bound, independently reproduced.** Every induced path in the binary 9-cube has at most 227 edges. This is a finite computer-assisted upper bound. The optimum is left open. The calculation uses no published classification as an input. See [evidence, controls and source history](evidence.md) for the separate 191-edge lower-bound check and the limits of this investigation.

The [referee report](review/REVIEW.md) describes an alternative parity-based enumeration and an exact comparison of the common symmetry classes. Reproduce both searches with `python3 -B -S evaluation/frontiers/cube/review/run.py`. This is computational evidence with a mathematical reduction. The programs have not been formally verified.

The use of induced linear forests and a least-used coordinate follows [Orland et al., Definition 2 and Appendix D](https://arxiv.org/html/2607.15270v3#A4.SS1). Their seven-cube table implies the local 48-edge cap below. The archived review used it to deduce 247. An independent referee derived [244](review/literature-244.md) during the present review. The 227 calculation adds an eight-dimensional exclusion. None of these deductions is credited to the earlier timed investigators. Priority remains unestablished.

## Reduction

Write a linear forest for a disjoint union of paths, allowing isolated vertices. Intersecting an induced path with any face gives an induced linear forest.

**Finite lemma.** An induced linear forest in the 8-cube with at least 115 vertices and at most two isolates has at most 101 edges.

Assume the lemma. A longer snake has an induced prefix with 228 edges and 229 vertices. One coordinate is used at most 25 times. The denser layer perpendicular to it has at least 115 vertices. At most two are isolates within the layer, since an internal path vertex has two distinct incident directions. If the layer contains `e` edges, the path degree sum there gives `2e + 25 ≥ 2·115 − 2`, so `e ≥ 102`. This contradicts the lemma.

## Checking the finite lemma

[verify.cpp](verify.cpp) recomputes everything with integers. The only input is the source. Use a 64-bit GCC or Clang supporting unsigned 128-bit integers and the popcount and trailing-zero builtins. From the project root run

```sh
mkdir -p .validation/cube
c++ -std=c++17 -O3 evaluation/frontiers/cube/verify.cpp -o .validation/cube/verify
.validation/cube/verify
```

Each bit of a mask represents one binary vertex. Adjacency means flipping one coordinate. The forest test rejects degrees above two, then peels paths from endpoints and rejects any leftover cycle. Direct examination of all 65,536 masks of the 4-cube bounds the size by eight, so partitioning into 4-faces proves the half-size bound in every dimension used below.

### Bounds for a cut

Split an induced linear forest along a least-used direction. Identify both layers with the same `n`-cube, calling their occupied sets `A,B`. Edges across the cut correspond exactly to `J = A ∩ B`. Put `t = |J|` and `h = 2^(n−1) − |A|`. Then `J` is independent since an adjacent pair would close a square. Every vertex in `J` has at most one neighbor within each layer.

If `a_i` edges of `A` use coordinate `i`, exactly `a_i+h` of the parallel pairs miss `A` completely. Hence `B` has at most `a_i+h` edges of that direction avoiding `J`. At most `t` edges of `B` over all directions meet `J`. Since every direction in the whole forest is used at least `t` times, taking any `r ≥ 2` directions with sum `s` of their `a_i` gives

```text
(r−1)t ≤ 2s + rh.
```

For `r = 3,4` the checker also uses `(r−1)t ≤ 3s + 2h`. To see this, in each corresponding `r`-face take the disjoint forests induced by `P=A` and `Q=B∖A` there. The checker verifies

```text
edges(Q) ≤ 2 edges(P) + 2 (2^(r−1) − |P|).
```

For each mask it finds the maximum number of edges in any valid submask by allowing each bit to be cleared in turn. This tests every possible disjoint pair, including cases where the parenthesis is negative. Sum over those parallel faces, then add at most `t` edges meeting `J`. Both rules are applied to the smallest direction counts, which give the smallest right sides. Independently, `nt ≤ edges(A)+edges(B)` by minimality of the split direction.

### Exhausting the 7-face candidates

Suppose the 8-cube lemma fails, and let `A` be the denser layer of its least-used split. Then `|A| ≥ 58`. The checker also establishes the auxiliary bound of 48 edges for **every** 7-cube induced linear forest on at least 57 vertices.

1. To generate such a 7-face, split it along its own least-used direction. Its denser 6-face `L` has at least 29 vertices. To generate `L`, one 5-face has at least 15 vertices and the other at least 13. Form the latter two lists by all compatible pairs of 4-face masks. In each join reduce only the denser side by symmetry, keeping all possible orientations on the opposite side. A common permutation or translation of both sides preserves the join. The normal form sorts directions by usage, tries permutations within ties, and traverses translations in Gray order.
2. For each 7-face deficit `d = 64−|A|` from 0 to 7, enumerate the opposite 6-face `R` by its intersection `j` with `L` and the missing positions `H` outside both. Thus `R = j ∪ (complement(L) ∖ H)` and `|H| = d + |j|`. Enumerate independent `j` among vertices of internal degree at most one in `L`. For each crossing choose zero or one surviving neighbor in the opposite layer. All other neighbors outside `L` must be holes. During partial selection, a set of `m` crossings can have at most `d+|j|+m` distinct neighbors outside `L`, since at most `m` such neighbors can survive. The final upper bound on `|j|` is safe here.
3. When a remaining vertex has three neighbors, at least one of those four vertices must be deleted. Branch on the first deletion in this set, respecting earlier choices. Otherwise enumerate all remaining deletions in order. Deleting vertices cannot raise any direction count or edge count. For a 6-face below 29 vertices, use the trivial vertex count minus one as an edge bound. Larger 6-faces were exhaustively generated. Check the final union for cycles and degrees.
4. All cases with at least 49 edges are tested, irrespective of their potential in dimension eight. None survives. This establishes the auxiliary bound before it is needed to exclude any 8-cube counterexample.

For the 8-cube split let `e=edges(A)`. The opposite layer has at least `115−|A|=51+d` vertices. If `d≥6`, it therefore has at most 48 edges. In general it has at most

```text
b(t) = max(48, min(55, 56−ceil(t/2))).
```

Indeed if it has at most 56 vertices it has at most 55 edges, and its degree sum plus the `t` crossings cannot exceed twice its size. Use `b(t)=48` for `d≥6`. Candidate widths satisfy `7t ≤ e+b(t)` and `e+t+b(t) ≥ 102`. Testing the largest permitted width for this last inequality suffices for screening since `t+b(t)` is nondecreasing. The final stage tries all permitted widths. A zero candidate count at size 57 refers to this screening, not to the existence of 7-faces of that size.

In `Seven::run`, the loop setting `eMin` tests widths only up to `e` when `e≤48`. This is safe at the stated target. Since `b(t)≤55`, any feasible width must satisfy `t≤floor((48+55)/7)=14`. Reaching 102 edges then requires `e≥102−55−14=33`, so `t>e` cannot occur in a counterexample. The separate search for `e≥49` bypasses this loop's screening.

### Testing a candidate against the opposite layer

The final stage needs only necessary conditions on `B`. Enumerate independent `J` of size `t` among vertices of degree zero or one in `A`. At most two isolates of `A` can be absent from `J`, since each omission remains isolated in the 8-cube.

For any partial set of `m` crossings let `N` be their distinct neighbors outside `A`. There are at most `13+t` positions missing from both layers, and at most `m` positions of `N` can belong to `B`. Therefore `|N| ≤ 13+t+m`. The same check applies to each proposed next crossing.

At completion put `U = complement(A ∪ N)`. The set `B∩U` misses at most `13+2t−|N|` vertices of `U`. Every other edge in `B` touches `B∩N`, since `J` is independent and its neighbors in `B` lie in `N`. Thus at most `2t` edges of `B` are outside its free part `B∩U`. This gives two tests, also valid during partial selection because the provisional `U` can only shrink.

- The total over directions of `max(0,t−a_i−edges_i(U))` must be at most `2t`.
- Half the sum over `U` of `min(2,degree_U)`, rounded down, plus `2t` must be at least `102−e−t`.

Finally branch on three-leaf stars in `U` within the omission budget, applying the second test after each deletion. Any degree-at-most-two subset satisfying it would stop the proof as unresolved. No case survives even this relaxation.
