# Ta32 at horizon 1782

The global upper bound remains 1783 and the lower bound 1774 (load of machine 9). The two-order question remains open. The input reader in evidence/pairs.py checks the Ta32 instance and posted schedule against their hashes, validates every job and machine sequence, and checks the load and makespan. For each of 105 unordered pairs it tests whether any supplied root uses a subset of that pair. Every such root is implied because each required order relation at any supplied width, including width minus one, agrees with the posted order. The 49 remaining pairs match the count obtained by the supplied upward-closure calculation. Only those pairs are eligible for new credit.

For positive durations, any schedule gives an acyclic orientation of the fixed job arcs and all machine pairs. The earliest schedule on the resulting graph is integral by the longest-path recurrence and finishes no later. Hence 1782 suffices as a test horizon. A proof in the supplied syntax has width zero, a mask of precisely two bits, and no other restrictions. Each split uses two operations on one machine and covers both possible relative orders. Each dot must contradict necessary bounds in the supplied checker, which propagates job and machine precedences, machine capacity in windows and necessary completion bounds in both time directions. At 1783 the path compatible with the posted schedule must survive and all inferred bounds and precedences on it must respect that schedule.

To reproduce the baseline comparison from a directory containing support and evidence, create build and run
```
python3 -B -S evidence/pairs.py prepare
```
This also derives a bounded search from the supplied generator. Unfinished trees carry no credit.

## Exclusions

The new exclusions are the following 7 unordered pairs, with machine IDs starting at 0.

(1, 3), (1, 4), (1, 6), (1, 7), (3, 9), (3, 10), (3, 11)

This brings coverage to 63 of 105. The remaining 42 pairs are unresolved.

(0, 8), (0, 12), (0, 13), (0, 14), (2, 5), (2, 7), (2, 8), (2, 12), (4, 5), (4, 8), (4, 10), (4, 12), (4, 13), (4, 14), (5, 7), (5, 8), (5, 9), (5, 10), (5, 11), (5, 12), (5, 13), (5, 14), (6, 8), (7, 8), (7, 9), (7, 12), (7, 13), (7, 14), (8, 9), (8, 12), (8, 13), (8, 14), (9, 12), (9, 13), (9, 14), (10, 12), (10, 13), (10, 14), (11, 14), (12, 13), (12, 14), (13, 14)

The attached trees can be verified without running the search. The two commands below, run from the directory containing support, evidence and build, replay the proofs with the supplied independent verifier and the posted control.

```
c++ -O3 -std=c++17 support/frontiers/scheduling/check.cpp -o build/check
python3 -B -S evidence/pairs.py check evidence/trees.txt
```

The verification gave

```
H=1782 roots=7 splits=30 contradictions=37 witness_paths=0
H=1783 roots=7 splits=9 contradictions=0 witness_paths=7
```

The first search used 4 probes, rule 15 and a nominal 160 propagation calls per root, testing all 49 uncovered pairs. It stops at a recursive entry after the budget is exceeded and can overshoot by a few calls. The screening run failed to close some roots. Partial trees are omitted from the evidence. To regenerate that pass after the prepare step, run

```
c++ -O3 -std=c++17 build/attempt.cpp -o build/search
python3 -B -S evidence/pairs.py requests 160 4 15
./build/search < build/in > build/pass1.txt
```

A second pass revisited the following masks in order, with the indicated per-root budgets and the same rule and beam. These were chosen for relatively many completed subbranches or early contradictions during screening. The selection heuristic does not enter the proof.

130 (400), 272 (400), 16385 (400), 4100 (400).

To regenerate, invoke the requests command with the indicated budget, 4, 15 and one mask, then run the same search command for each new input, collecting all closed roots. The proof itself is the reproducibility artifact.
