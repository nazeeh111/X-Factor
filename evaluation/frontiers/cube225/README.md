# Testing the 225-edge upper bound in the binary 9-cube

**Computer-assisted claim.** Every induced path in the binary 9-cube has at most 225 edges. The known 191-edge construction and this exclusion do not determine the optimum. This is post-window research. The blinded investigators had the earlier [227 proof](../cube/README.md) as starting material. None receives credit for this later enumeration.

[Independent proof and limits](review/REVIEW.md) · [Primary log](search.log) · [Alternative enumeration](review/independent.log) · [Small exhaustive controls](review/differential.log)

## What changed

The [original trial](../../discovery-and-transfer/discovery/literature-bound.md) began at 255. The reduction to 247 came from literature after the trial. The later [244 deduction](../cube/review/literature-244.md) uses the seven-cube table from [Orland et al.](https://arxiv.org/html/2607.15270v3#A4.SS1). The 227 proof excludes larger sides. Its size threshold leaves an untested case at 114 vertices. A [specific obstruction](../cube/boundary.py) illustrates why the previous screens were insufficient. A timed investigator using the direct host found a sharper four-face test on the small example. The enumeration here uses that test together with a separate search over the remaining contacts. These steps require more than substituting the old table. We did not find a stronger published restriction in the checked sources. The [public bound index](https://leapsinbounds.org/constants/snake-in-the-box-9/) is useful for finding competitors but cannot establish priority.

## Reduction

An induced linear forest is an induced subgraph all of whose components are paths, allowing isolates. The earlier proof establishes that one in the 8-cube on at least 115 vertices with at most two isolates has at most 101 edges. Here is the additional statement needed.

**Lemma.** On exactly 114 vertices with at most two isolates, an induced linear forest in the 8-cube has at most **100** edges.

Take the first 226 edges of any longer path, so there are 227 vertices. A least-used coordinate occurs at most 25 times. One of the two 8-layers has at least 114 vertices. Only a path endpoint can be isolated in that layer, since an internal vertex cannot flip the same coordinate twice consecutively. For v occupied vertices, f layer edges and k transverse edges, the layer degree sum gives 2f+k ≥ 2v−2. If v ≥ 115 this gives f ≥ 102, excluded by the earlier result. If v = 114 it gives f ≥ 101, excluded by the new lemma.

## Enumerating the first layer

Suppose the lemma fails. Split the forest at any least-used direction. Identify the layers with the same 7-cube and call their occupied sets A and B. Orient so A is no smaller, breaking vertex ties by larger edge count in A. Write a = 64−d for the size of A, b = 50+d for the size of B, e and f for their internal edge counts, and t for the number of crossings. Then 0 ≤ d ≤ 7. Each of the other seven directions is used at least t times. Thus

```text
7t ≤ e+f                     e+f+t ≥ 101
f ≤ b−max(1,ceil(t/2))       if b = 57, also f ≤ min(48,e).
```

The first bound on f follows from acyclicity and the degree sum in B. Every induced 7-cube linear forest on at least 57 vertices has at most 48 edges. As in [the earlier argument](../cube/README.md), we verify this first. The half-size bound follows by exhausting all induced linear forests on 4-cubes and partitioning into such faces.

[verify.cpp](verify.cpp) retains the earlier 4-, 5- and 6-cube generation and the least-direction decomposition of 7-cube layers. It exhausts all 7-cube cases with at least 49 edges even if they cannot contribute to the new target. For fewer edges the changed size and tie rules above are used. At a fixed e, the admissible upper bound on f is nonincreasing in t and drops by at most one per step, so testing the largest otherwise permitted t suffices for the total-edge test. For a possible case t ≤ (48+55)/7 < 15 and e ≥ 101−55−14 = 32, so limiting the initial width loop to t ≤ e loses nothing. Normalization permutes and translates only the first layer. The opposite layer retains every orientation. Directions in the normal form are sorted by count.

For counts aᵢ in A and any r directions with sum s, the earlier necessary inequalities (r−1)t ≤ 2s+rd and, for r = 3,4, (r−1)t ≤ 3s+2d still apply. We additionally use the [profile cut in C1 paper 15](../continuations/results/C1/paper-15/report.md) on the four smallest directions. For each of the eight parallel 4-faces F, let g(F) be the maximum induced linear forest edge count on any subset of F outside A. Then

```text
3t ≤ a₀+a₁+a₂+a₃ + sum_F g(F).
```

Indeed at most t edges in B touch a crossing. Every other edge along these directions belongs to one of those face complements. The code tabulates each maximum by deleting one vertex at a time from a mask that is not a forest. A valid induced mask realizes its own maximum. This refinement was incorporated after the timed trials. The earlier fixed-layer relaxation alone did not suffice.

## A two-colour join

Let H be the complement of A among the 128 labels and J = A ∩ B. Every crossing label has at most one neighbour within A, and J is independent since an adjacent pair would give a cycle. At most two isolated labels in A can be omitted from J. The search allows every such omission.

Split J by the parity of the binary label. Neighbours of the two parts have **opposite** parities and hence are disjoint. Consider one part j of size m and its neighbours N in H. All of N are in the other colour. A retained contact is a vertex of N in B. Write w for the number of vertices in N with exactly one neighbour in j. At most

```text
c = min(m, floor((m+w)/2))
```

contacts can be retained on this side. Each takes at least one incidence, at most w take just one, and together they take at most m since every crossing has at most one neighbour within B. The cost |N|−c lower bounds omissions from H. It is additive across the two choices of j. The exact number of omissions from H is 128−114+t = 14+t.

Set F = max(101−e−t,7t−e), so B needs at least F edges. In the opposite colour let h be the number of available H labels and k = t−m the number of crossings of that colour. Every B edge uses one vertex of that colour. The k crossing vertices each have only one place left for an edge. Thus at least ceil((F+k)/2) such vertices must be in B, giving

```text
|N|−c ≤ h+k−ceil((F+k)/2).
```

The first colour's choices are stored by m, omitted isolates and cost. The second side streams choices and joins only compatible bins, including the test that no edge runs between the two parts of J. During subset generation N can only grow. To prune a partial set, replace c by the final size m, use the best possible partner cost when available, and **maximize** the allowed neighbourhood over all final sizes at least the current size. The code stores those upper bounds in `cut`. The maximum allows for a decreasing cost as more labels are added. No assumption of monotone cost is needed.

## Residual test

Now N denotes the union of both external neighbourhoods. Set U = H minus N, and G = U ∩ B. After reserving the mandatory contact omissions, the remaining budget bounds |U minus G|. Every isolated H vertex in U must be omitted or consume one of the two allowed isolates, together with those already missed in A.

At most t edges of B meet J. Every B edge outside G that does not meet J touches a contact with exactly one crossing neighbour and at least one H neighbour. Each such contact can contribute at most one more edge. In each colour the number of these contacts is bounded by the smaller of m and the number of such usable singles in N. Add these two bounds to t to get L. For each direction i let uᵢ count its edges in U. The deficiencies max(0,t−aᵢ−uᵢ) must sum to at most L.

We now need at least F−L edges in G. On each colour separately, the sum of degrees in the remaining free set truncated at two bounds those edges from above. If a three-leaf star remains, at least one of its four vertices must be deleted. Branch on the first such deletion, forbidding earlier alternatives in that call. When none remains, test the present G and also enumerate all permitted subsets as long as there is budget left. Failing the test on a superset does not in general justify rejecting its subsets.

At an exact candidate G we need b−t−|G| contacts. A contact cannot have more than two neighbours in G ∪ J or touch a vertex already of degree two in G. For the remaining eligible contacts, bound the number of singles that can be taken by the number of distinct crossings they can touch. Apply the same incidence bound as above to this reduced supply. In addition to the edges of G each retained contact can contribute at most two edges. Candidates passing these necessary tests are treated as unresolved. The proof succeeds only if none remains.

## Replay

From the repository root use a 64-bit GCC or Clang with unsigned 128-bit integers. The program reads no files. Rebuild the [previous case at 115 vertices](../cube/README.md) as well when checking the unrestricted path bound.

```sh
python3 -B -S evaluation/frontiers/cube225/controls.py
mkdir -p .validation/cube225
c++ -std=c++17 -O3 evaluation/frontiers/cube225/verify.cpp -o .validation/cube225/verify
.validation/cube225/verify
```

The positive test reduces the [earlier 118-vertex control](../cube/review/parity.cpp) by removing vertices 136, 10, 14 and 15 in that order. The resulting 114 vertices span 86 edges, including one across the split. The search must leave a candidate at those relaxed thresholds. The negative control requires the contact test to reject the surviving free set from the [previous fixed-layer experiment](../cube/boundary.py). Counts serve for comparison only. They are never inputs to a proof.

## Independent comparison

The submitted program processed 352,469 combinations of layers and widths after the face test. Without that test the corresponding count was 437,949. The alternative program skipped both the scalar screens and the new profile cut. It examined 447,392 classes and 1,314,780 widths, explicitly branching on contacts, and excluded them all. Projecting its broader input back onto our screens also reproduced the smaller count. Neither code takes these counts as input. The checked first run used 41.4 CPU seconds and 1,646.03 elapsed seconds. The alternative used 86.05 CPU seconds and 1,374.506 elapsed seconds on a shared host. These timings do not isolate the effect of a single cut.

Use `R=evaluation/frontiers/cube225/review` and follow the [separate replay](review/REVIEW.md#replay) for the second 114 search, the earlier lemma and the controls. The implementations use different generators and opposite-layer searches. They share a mathematical reduction and integer representation assumptions. Both assume a correctly functioning compiler and hardware. This is computational review by a fresh investigator from the same model family. A formal proof and external review remain open.
