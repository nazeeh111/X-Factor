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
