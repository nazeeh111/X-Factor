# Ta32 fixed pairs at 1782

The verification script in evidence/package.py computes the eligible masks directly from every supplied certificate line, including flexible orders. For a fixed pair mask m, any line whose mask h satisfies (h & m) == h already excludes that pair since each restricted order is allowed to be the posted one. This leaves exactly 49 masks. Durations are positive, so any strict improvement admits an earliest integral schedule at horizon 1782 via its acyclic job and machine orders.

I searched these masks using bounded runs of the supplied propagation and branching generator. A cutoff yields no proof. For every successful mask a width-zero certificate records same-machine splits recursively in preorder, both orientations, with dots for contradictions. The independent supplied checker rederives contradictions at 1782 and checks the path compatible with the posted witness at 1783. All other machines remain unrestricted apart from ordinary job-shop constraints.

To reproduce the mathematical check from this directory with Python 3.10+ and C++17, run

```
mkdir -p build
c++ -O3 -std=c++17 support/frontiers/scheduling/check.cpp -o build/check
python3 -B -S evidence/package.py check
```

The script verifies the witness timing, routing and machine capacities, identifies the uncovered pairs by inclusion, converts split IDs from machine and job to job and routing position, and passes both horizons to the checker. Flexible swap masks in the new verification input are zero because width zero never consults them. The checker uses the propagation rules proved in the supplied scheduling README. The beam and rule columns of the search are irrelevant to the proof.

The global upper bound remains 1783, witnessed by the supplied schedule, with lower bound 1774 from machine 9. The two-order question remains open. Failed bounded searches have no bearing on feasibility. Only the listed pairs earn additional coverage.

The six additional unordered pairs are (1,3), (1,4), (1,6), (3,9), (3,10), (3,11). Their masks are respectively 10, 18, 66, 520, 1032, 2056. This gives 62 covered among 105 and 43 unresolved. The first pass tried beam 1 and rule 15 from search.cpp, aborting a case on entering the recursive search with more than 100 calls. The certificate itself is sufficient for independent reproduction without that search.

In the six-case check H=1782 produced 5 splits and 11 contradictions. At H=1783 the checker visited 3 splits and reached all 6 witness leaves without a contradiction.

Additional limited searches using beam 5 with rule 15 on 20 masks, beam 3 with rule 1 on 12 masks and beam 1 with rule 1 on 10 masks did not produce any further trees. There was no attempt to infer feasibility from those cutoffs.
