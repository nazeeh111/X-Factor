# Local exclusion for the next 343-term tuple

## Statement and scope

This is an overlap calculation. It does not by itself settle whether the interval for H(343) can be shortened. The calculations below test all placements and either orientation of the published tuple, with no assumption that a hypothetical improvement lies in a particular residue pattern.

## Initial evidence and assumptions

Let P be the sorted contents of support/engelsma.txt. Direct reduction modulo every prime through 343 suffices, as larger primes have more residues than entries. The input test in evidence/inputs.py also checks the supplied optimal342.txt rows and both endpoint extensions at 2334, 2336 and 2338. These finite checks can verify the given examples but cannot certify the completeness of the list. The overlap argument does not assume that completeness, the lower bounds for H, or the pretrial replacement computation.

## Proof by exhaustion

Write K for the deletion budget. Suppose a 343-element admissible T of diameter at most 2338 meets a translate or reflected translate of P in at least 343−K entries. Apply the inverse isometry to T. We now count directly against P, without imposing an orientation on T. There is a common entry and admissibility modulo 2 gives all entries even. Both the number of P entries deleted and the number of new entries added equal a common integer at most K. Index P starting at 0.

The minimum a of T must satisfy

    P[342−K] − 2338 ≤ a ≤ P[K].

Indeed T contains one of the first K+1 entries of P and one of its last K+1. For each even a in that range use the full closed interval [a,a+2338], permitting smaller diameters automatically. Mark every P entry outside it as forced deleted. A window with more than K such deletions can be discarded.

For a tested prime p choose one residue r omitted by T. A column (p,r) requires deleting every entry of P congruent to r and forbids any new entry congruent to r. Discard each column costing more than K deletions from P, even before adding any other constraints. If a prime has only one remaining column, its omitted class is forced and is empty on P by admissibility of P. Test a against these forced classes and filter the pool of new entries for its window by them. The pool starts as **all** even integers of the window outside P. This is the only way in which fixed small-prime information is used.

For each remaining prime through the chosen split point, P has a unique empty class, checked by assertion. Call that its default. Enumerate a subset S of these primes whose chosen class is nondefault, and one surviving nondefault column for each such prime. The routine dfs visits a choice by appending changed primes in strictly increasing index order, testing each visited node as a full choice with defaults elsewhere. Its mask D is the union of the required P deletions, independent of the window. A branch with |D|>K can never become feasible.

For each pool entry record the set of primes through the split (apart from the forced primes) whose defaults would forbid it. This set must be contained in S. For each S and window cache the smaller of K and the number of pool entries passing that test. This cap bounds total deletions because replacements must come from the pool. Discard a window if its forced deletions already exceed this cap. Test the others in decreasing order of cap, stopping once it falls below |D|. Reject also if the union of D with the window's forced deletions exceeds the cap. Remove from the pool all entries forbidden by the chosen nondefault columns. Write E for the surviving pool, and update D to include the window deletions. Require |D|≤|E| throughout.

For the remaining tested primes, check branches over their columns. If some column needs no further deletion from P and hits no entry of E, it suffices to take it. Otherwise try every surviving column, enlarging D by its P hits and shrinking E by its hits on E. Reject when |D|>K or |D|>|E|. With |D|=K=|E|, any column making a change gives an immediate rejection. Every step preserves all genuine solutions or a choice of omitted classes representing them. Primes beyond the tested cutoff can only restrict solutions further. A leaf passing all tests would be reported as POTENTIAL and halt the program. Exhaustion with no such leaf proves that at least K+1 replacements are necessary.

## Reproduction

From a fresh directory with the supplied support/ and evidence/ folders, keep assertions enabled.

    mkdir -p build
    python3 -B -S evidence/inputs.py
    c++ -std=c++17 -O3 evidence/overlap.cpp -o build/overlap

The program arguments are K, the split point, the prime cutoff and a CPU timeout in seconds. An INCOMPLETE result proves no exclusion.

## Completed run

**Every admissible improvement requires at least 14 replacements**, simultaneously over all placements and reflections of P. The excluded range of replacement counts in this run is exactly 0 through 13 inclusive. This goes one step beyond the stated pretrial bound. No witness at the next count is implied.

The input checks passed for the 343 distinct entries at diameter 2340 and all 68 relevant primes. The sixteen 342-entry rows were distinct, admissible, and closed under reflection, and every tested endpoint extension failed.

    ./build/overlap 13 83 139 300

The possible minimum lies between −94 and 74. The forced primes are 2 through 19, and 29 windows pass the initial filters. The following are the completion counts, in order for the low-prime DFS, distinct masks S, window cap tests, pool filtering trials, calls from low to high search, and total high search calls including recursion.

    nodes 6981649 subsets 608 tests 134419811 trials 473584 leaves 216238 highnodes 297093
    EXCLUDED

The actual run used a 10-second CPU guard, which did not trigger. The replay command gives a slow machine additional time. A preliminary count of low-prime branches alone gave 6,981,649 nodes, without any exclusion claim from that count.

## Stronger exclusion

**The bound improves to r(T) ≥ 15.** Repeating the calculation with K=14 and a different split fully excludes 0 through 14 replacements. The minimum range is −104 through 78, with 31 windows after filtering. Primes through 19 are still forced. The argument and code above are unchanged. The actual CPU guard was 15 seconds.

    ./build/overlap 14 79 139 300
    nodes 5482548 subsets 485 tests 142850426 trials 2346551 leaves 1415338 highnodes 1812645
    EXCLUDED
