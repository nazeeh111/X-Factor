# Further exclusions for Ta32

All claims concern the supplied Ta32 data and the posted vector only. I use the supplied global interval [1774, 1783], from the machine 9 load and posted feasible witness. A feasible shorter schedule induces acyclic job and machine arcs because times are positive. Longest paths in this DAG give integral earliest starts finishing by 1782, even if waiting was originally nonintegral.

I enumerate all 105 unordered pairs. Every supplied root, including nonzero widths and the special swap restriction, is implied by fixing any superset of its selected machines, since a fixed order has no inversions. Testing all masks against every pair leaves exactly 49 pairs outside the supplied coverage. This is done in evidence/verify.py, using the supplied input validation and certificate reader. No pre-existing exclusions count toward new coverage.

New trees use precisely width 0 on two machines, with no restrictions on any other machine at the root. For each split both strict orders are exhaustive by machine capacity and positive durations. Branches that close early require a contradiction from their own prefix. The independent supplied verifier propagates job and machine precedences, capacity and deadline bounds forward and backward. A surviving leaf at 1782 invalidates that tree. At 1783 the posted order determines a surviving path, and imposed bounds and precedences on that path must respect posted starts.

Reproduce from the delivery root with an empty build directory using

```
c++ -O3 -std=c++17 support/frontiers/scheduling/check.cpp -o build/check
python3 -B -S evidence/verify.py
```



Search adapts the baseline generator with a finite cutoff, continuing after each cutoff. A timeout or failure to certify contributes nothing. For the first pass I used beam 2 and rule 15 and a cutoff after 150 propagation calls at recursive entry. To reconstruct that search run

```
python3 -B -S evidence/verify.py prepare
python3 -B -S evidence/search.py
c++ -std=c++17 -O3 build/finder.cpp -o build/find
./build/find 150 < build/input > build/round1
```

The delivered trees in evidence/added.txt are the proof objects. Independently checking a given tree does not depend on regeneration, tie-breaking or the search limits.


## Verified result

I verified 7 additional fixed pairs, bringing the total to 63 of 105. The following zero-based pairs admit no schedule strictly below 1783 retaining both posted orders. Since the posted schedule is feasible, the optimum under each of these restrictions is exactly 1783.

(1, 3), (1, 4), (1, 6), (1, 7), (3, 9), (3, 10), (3, 11).

The 42 remaining pairs are unresolved in this accounting.

(0, 8), (0, 12), (0, 13), (0, 14), (2, 5), (2, 7), (2, 8), (2, 12), (4, 5), (4, 8), (4, 10), (4, 12), (4, 13), (4, 14), (5, 7), (5, 8), (5, 9), (5, 10), (5, 11), (5, 12), (5, 13), (5, 14), (6, 8), (7, 8), (7, 9), (7, 12), (7, 13), (7, 14), (8, 9), (8, 12), (8, 13), (8, 14), (9, 12), (9, 13), (9, 14), (10, 12), (10, 13), (10, 14), (11, 14), (12, 13), (12, 14), (13, 14).

Both the horizon 1782 refutations and horizon 1783 feasible paths passed the supplied checker. On the longest tree, replacing the whole tree by a leaf, inserting a split across machines, and truncating the last node each caused the expected rejection. No shorter global witness was found. The global upper bound remains 1783. The general two-order question remains open.

I also retried masks 130, 320, 18432, 132, 8193, 4100 and 260 at beam 10, rule 15, cutoff 200. For this pass use the same first 451 lines of build/input, followed by one line per mask with fields 0, mask, 10, 15 and run build/find 200. Only completed refutations enter the certificate. The optional-swap mask values are ignored by the checker on width 0, so all fifteen values are set to zero.
