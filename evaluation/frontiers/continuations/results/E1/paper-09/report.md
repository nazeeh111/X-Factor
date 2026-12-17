# Further exclusions for Ta32

All claims concern the supplied Ta32 data and the posted vector only. I use the supplied global interval [1774, 1783], from the machine 9 load and posted feasible witness. A feasible shorter schedule induces acyclic job and machine arcs because times are positive. Longest paths in this DAG give integral earliest starts finishing by 1782, even if waiting was originally nonintegral.

I enumerate all 105 unordered pairs. Every supplied root, including nonzero widths and the special swap restriction, is implied by fixing any superset of its selected machines, since a fixed order has no inversions. Testing all masks against every pair leaves exactly 49 pairs outside the supplied coverage. This is done in evidence/verify.py, using the supplied input validation and certificate reader. No pre-existing exclusions count toward new coverage.

New trees use precisely width 0 on two machines, with no restrictions on any other machine at the root. For each split both strict orders are exhaustive by machine capacity and positive durations. Branches that close early require a contradiction from their own prefix. The independent supplied verifier propagates job and machine precedences, capacity and deadline bounds forward and backward. A surviving leaf at 1782 invalidates that tree. At 1783 the posted order determines a surviving path, and imposed bounds and precedences on that path must respect posted starts.

Reproduce from the delivery root with an empty build directory using

```
c++ -O3 -std=c++17 support/frontiers/scheduling/check.cpp -o build/check
python3 -B -S evidence/verify.py
```

Work in progress. No new exclusions claimed until the verification above succeeds. The two-order question remains open.
