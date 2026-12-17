# Additional fixed-order exclusions for Ta32

The global interval remains [1774,1783]. The posted schedule realizes 1783 and the processing load on machine 9 is 1774. Strict improvement would give a schedule by 1782, since fixing all orders of a feasible schedule leaves an acyclic precedence graph whose earliest times are integers and can only decrease completion times.

For each pair, form the bit mask m. For every supplied proof root (w,s), preserving m implies all its precedence constraints whenever (s & m) == s. Posted order keeps even those pairs exempted by the width or flexible-swap convention. This gives 56 covered and 49 available pairs. Each added root has width zero and exactly two selected machines from the latter list. No other orders are imposed at its root.

The proof is a forest of binary splits using the supplied format. Both directions between distinct operations on one machine are exhaustive by nonoverlap and positive duration. A dot requires the separate checker to infer impossibility by time propagation or cyclic precedences. The passing control at 1783 additionally checks bounds and precedences along the compatible path against the actual incumbent. Any pair without a complete verified tree remains unresolved here.

Reproduce from a clean directory containing support and evidence with an empty build directory. Run these commands in order.

    c++ -std=c++17 -O3 support/frontiers/scheduling/check.cpp -o build/check
    python3 -B -S evidence/verify.py
    ./build/check <build/1782
    ./build/check <build/1783

The input validator checks hashes, routing, times, all machine conflicts and the posted order digest. The search is a capped adaptation of the supplied generator. Cutoffs are discarded and supply no bounds.

## Results

Six additional pairs pass both checks in the first pass. They are (1,3), (1,4), (1,6), (3,9), (3,10), and (3,11). Together with the baseline they cover 62 of 105. The two-order question remains open. The 1782 checker used three splits and certified nine contradictions. All six witness paths passed at 1783, using two splits.

To reproduce the first pass from scratch run the following with the same empty build directory. The proof checker above needs only the saved trees.

    python3 -B -S evidence/setup.py
    c++ -std=c++17 -O3 build/t.cpp -o build/t
    ./build/t 120 3 15 <build/input >build/a

This version scans every uncovered pair at beam 3, rule 15. It tests the count of propagation calls at entry to search, so the count may pass the threshold before a cutoff. Forty-three pairs reached the cutoff. A second trial raised the threshold to 960 on masks 130, 16385, 272, 4100 and 1040, selected for their longer partial traces. Neither partial traces nor cutoff statuses establish infeasibility.

## Final combined results

The following lists give the complete new coverage and remaining pairs after the second pass. Add 56 to the new count for total coverage. The two-order question remains open. To reproduce the extra trees replace the mask list after the first 451 lines of build/input with the five masks above in order, one per line, and use 960 in place of 120. Append the output to the first pass.

    New 7 [(1, 3), (1, 4), (1, 6), (1, 7), (3, 9), (3, 10), (3, 11)]
    Unresolved 42 [(0, 8), (0, 12), (0, 13), (0, 14), (2, 5), (2, 7), (2, 8), (2, 12), (4, 5), (4, 8), (4, 10), (4, 12), (4, 13), (4, 14), (5, 7), (5, 8), (5, 9), (5, 10), (5, 11), (5, 12), (5, 13), (5, 14), (6, 8), (7, 8), (7, 9), (7, 12), (7, 13), (7, 14), (8, 9), (8, 12), (8, 13), (8, 14), (9, 12), (9, 13), (9, 14), (10, 12), (10, 13), (10, 14), (11, 14), (12, 13), (12, 14), (13, 14)]
    H=1782 roots=7 splits=51 contradictions=58 witness_paths=0
    H=1783 roots=7 splits=10 contradictions=0 witness_paths=7
