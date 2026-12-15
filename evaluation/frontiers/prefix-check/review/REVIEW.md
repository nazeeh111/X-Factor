# Does the 220-edge prefix test imply a 219-edge upper bound?

**Yes, conditionally.** I found no invalidating step in the portions reviewed. The conclusion for the binary nine-cube needs the earlier forest bounds, correct exhaustive execution and exclusion of every survivor. The packet alone shows no completed run. The exact maximum remains open. I verified the [191-edge path of Orland et al., Appendix E](https://arxiv.org/pdf/2607.15270v3) by checking every vertex pair.

## Mathematical checks

Every induced path of at least 220 edges gives a 221-vertex prefix. At a least-used cut of width x ≤ 24, a layer with p endpoints has (x+p)/2 runs. Interior runs of order one retrace an edge and those of order two force a square. The larger layer therefore has v ≥ 111 vertices, E ≥ v−13 edges and at most two small components. The four Q8 premises in `METHODS.md` lines 7–12 force orders 111 and 110. At E=98 both endpoints lie in the larger layer S and x=24.

For the second cut, the corner edge sum is at least max(98−t,7t) ≥ 86. The 44+42 boundary fits. In the unbalanced case increasing the mate's order and edge count by two preserves its degree slack for the earlier input filters. The actual mate search uses the original order. Each canonical key is an isometric image, so equal keys can merge only equivalent inputs when the other layers transform with them.

Project both layers onto Q8. Their intersection K is independent since adjacent duplicates force a square. Each isolate crosses and consumes one endpoint. With S at bit zero, common endpoint sign s and projected parity sum f, degree sums give 2f(S)=f(K)+ps and 2f(T)=f(K)−(2−p)s. This agrees with `complete.py` lines 68–87. Each K site has at most one T slot. Any untouched T component needs a route through a single contact. Binary branching ends with a check of the full induced graph.

## Findings

* **Essential evidence.** The 283 planned intervals partition 6,182,936 indices. `replay.py` lines 59–85 expect 101 jobs at the packaged checkpoint. Receipts and generated inputs are outside the review packet. Confirm all ranges against regenerated catalogues and run exact continuation on every residual with no witnesses. `resume.py` lines 169–175 check the matching routine's input count. Any separate claim of exclusion by matching needs zero retained cases.
* **Minor citation issue.** The diagonal screen in `METHODS.md` line 95 also uses a Q7 bound. [Orland et al., Appendix D.1–2](https://arxiv.org/pdf/2607.15270v3) suffice. With at most eight components the listed maxima imply order ≤56. For nine through twelve they give at most 48 edges.
* **Independence is limited.** Both direct solvers share much of their logic. Row and crossing searches use the same attachment code. Both Python checks read the same masks. Independent replication would also need separate checks of the catalogues and earlier exclusions.

## Challenges

* All 11,484 scalar second-cut cases fit. `relax.py` gives a width table satisfying the tested degree, parity and published Q7 bounds for all 36 pairs of coordinates at 220 edges. It makes no assertion of geometric realizability.
* I generated 349,760 even Q5 paths through a fixed cut up to reversal. Across 101 first-layer forest orbits, the exact solver matched all 384 positive placements in 1,252 queries. Both Python routines accepted 250 Q9 segment cases from the Orland example shared with the packet and 18 cuts of [Wynn's distinct 190-edge path](https://arxiv.org/pdf/1201.1647). The exact solver rejected all 16 deliberately misidentified minima.
* I built 24 order-111 forests with E=98 and two same-colour isolates. Both C++ searches recovered the requested mate in restricted witness mode for all three tied minimum directions. In all 72 cases, 24 crossings and 44 untouched labels bound the opposite order by 24+24+44=92. Both C++ screens gave at most 84 and both Python routines rejected every case.
* All 65,792 small directional caps were safe. A separate subset transform matched all 2,031,616 four-face occupancy entries in `occstrong.hpp` with at most two independent anchors. Four simultaneous inequalities survived 2,335 local omission tests. Attachment routines agreed on 413 further inputs.

I traced `generate.cpp`, `balanced.cpp`, `parity.cpp`, `dense14.hpp`, `basis.hpp`, `make55.hpp`, `cross.hpp`, `strong.hpp`, `fastrow.cpp`, `fasttiles.hpp` and their geometric filters. I checked `screen.hpp`, `extension.hpp`, `bit_extension.hpp`, `complete.py`, `contact_control.py`, `jobs.json`, `audit.py`, `resume.py`, `replay.py` and the lineage. I did not regenerate catalogues, exhaust the row products, run production jobs, verify archived results, reproduce earlier Q7 or Q8 exclusions or formalize the proof.

The forest split appears in [Orland et al.](https://arxiv.org/pdf/2607.15270v3). [Kunt et al.](https://arxiv.org/pdf/2611.25268) do not give 219. A [December 10 certificate](https://raw.githubusercontent.com/daniel-munro/leaps-in-bounds/main/certificates/snake-in-the-box/snake-in-the-box-9-upper-247.yml) states 247. I found no prior implication of 219. Priority is uncertain. I did not replay Lean or obtain the [Hashimoto preprint](https://doi.org/10.5281/zenodo.24916160).

## Reproduce

All 45 files matched Stack+ packet `a9a7caa38b934587f04a4bbf8d6f1fea46a129af8324f945e4146a2d6ea34563`. Run each script here with `python3 -B -S`, in order.

| Script | Measured log |
| --- | --- |
| probes.py | probes.txt |
| boundary.py | boundary.txt |
| build.py | measured.txt |
| wynn.py | wynn.txt |
| relax.py | relax.txt |

The driver needs C++17 and unsigned 128-bit integers. An earlier run passed the assertions but macOS denied deletion of an empty temporary directory (`screen.txt`). The revised driver uses temporary files and exited successfully.
