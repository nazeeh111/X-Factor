# Independent review of the fixed-prefix certificates

The original 191-edge witness is valid and retains every claimed prefix. The upper claim in each case quantifies over every continuation appended to the fixed terminal endpoint in the published order.

## 7fe30970da

The source rooted-bound.cpp represents forbidden vertices by the union of closed neighborhoods of every prefix vertex except the tip. Each neighbor outside that union is a legal child. The bitset component computation seeds the tip explicitly: the six low coordinate flips are represented by masked bit shifts, and the remaining three by XOR of a 64-bit block index. The flood fill includes exactly the tip and its reachable unblocked vertices. A continuation with e extra edges uses floor(e/2)+1 vertices of the tip's parity and ceil(e/2) of the opposite parity. Thus e≤min(2a−1,2b), with a and b the reachable counts of those respective parities. The program prunes only when this bound makes 192 edges impossible. It detects a 192nd edge before pruning. The recursion explores all other children. Counting parity at depths divisible by six affects only runtime. The integer array indexes and masks cover exactly the 512 vertices, and the three command-line arguments select the intended fixed prefix and 191 threshold. The digit reader matches the frozen file's exact format.

To reproduce, compile the sealed source with a fresh C++17 compiler using optimization. Place incumbent.json in a fresh working directory and invoke the new binary with arguments K K 191. An exhaustive nonimprovement reports upper_edges=191, writes no longer witness, and exits zero. The independently rerun branch counts are recorded in rooted-runs.json.

## 0c666f47f5

The program root-upper.cpp maintains a reference count of forbidden vertices. It explicitly excludes the origin and then the neighbors of each previously visited tip. Every historical nonorigin vertex is already a neighbor of its predecessor. This implements the same legal-child condition throughout enumeration. The contribution of vertex v to the mask sums changes only on a zero-to-positive or positive-to-zero reference-count transition.

For each possible mask inside a four-coordinate cube, the dynamic program computes the largest induced linear forest: a mask is feasible if every degree is ≤2 and its edge count is |V| minus its component count. Otherwise a best feasible subset omits some vertex. Maximizing over every single-vertex deletion gives the exact bound by induction over the numerical mask order. Each rotation of the nine binary coordinates defines a legitimate partition into 32 disjoint 4-faces. Every path extension restricted to such a face is a linear forest, so each partition sum upper-bounds the number of new vertices. The connected-component routine seeds the current tip and counts unblocked reachable future vertices. It excludes the tip from its counts, making the same-parity formula for additional edges min(2a+1,2b), where a and b count future available vertices. Each sum of forest bounds restricted to the component is also sound. Checking the component only at every seventh depth changes cost alone. The program checks the target before pruning. There are three distinct outcomes, complete exclusion (0), node cutoff (2), and a longer witness (3). Only the first establishes an upper bound.

To reproduce, compile the sealed source with a fresh optimizing C++17 compiler. Pass K and a sufficiently large node cap, for example 1000000000. Supply all 191 coordinate indices separated by spaces on standard input. Require return code zero and both cutoff and found flags zero. The recorded branch totals are compared against the preserved proofs in rooted-runs.json.

## fc0a28f02c and histogram reports from the other slots

A histogram is checked against an independently authored exact reference-count DFS that enumerates all maximal continuations. Every integer entry must agree. Each submitted path is independently checked against all earlier nonconsecutive vertices. Reference replays, including the number of maximal completions, are bound to the submission hashes in rooted.json.

## Complete replay results

The final fixed-prefix optima all equal 191. Slot fc0a28f02c's prefix of length 90 has 372,272,925 maximal continuations, with the entire terminal histogram independently reproduced. Slot 7fe30970da's prefix of length 87 produced 140,946,334 search nodes and 55,549,559 safe prunes. Slot 0c666f47f5's prefix of length 86 required 52,889,180 visits with both the cutoff and counterexample flags zero. Every submitted histogram and all auxiliary branch totals agreed, covering 36 rooted snapshots. To reproduce every check from the study root, run python3 -B adjudications/d2/recheck.py. It compiles the reviewed sources anew, checks the hashes, and verifies the full sealed claims.
