# Fixed pairs on Ta32

The posted schedule passes the input hashes and feasibility checks in `support/frontiers/scheduling/replay.py`. The best global upper bound available here is 1783. Machine 9 gives the lower bound 1774. The two-order question remains open.

## Comparison

I checked all 105 pairs against every root in `support/frontiers/scheduling/certificate.txt`. All widths enforce a subset of the posted precedences on the selected machines. This includes width −1, for which only certain adjacent pairs are optional. Hence a fixed pair implies any root whose selected machine mask is contained in that pair. There are 56 previously covered pairs, leaving 49. The comparison uses the supplied refutations as given. The following list gives each smaller machine ID and the larger IDs still open at baseline.

```
0    8 12 13 14
1    3 4 6 7
2    5 7 8 12
3    9 10 11
4    5 8 10 12 13 14
5    7 8 9 10 11 12 13 14
6    8
7    8 9 12 13 14
8    9 12 13 14
9    12 13 14
10   12 13 14
11   14
12   13 14
13   14
```

## Method

Any better schedule imposes total machine orders. Its job and machine arcs form an acyclic graph because every duration is positive. Earliest dispatch on that graph gives integral starts no later than in the schedule, so horizon 1782 suffices.

I adapted the supplied search to try width zero on each of those 49 pairs with a finite propagation-call cutoff, emitting trees only for completed exclusions. All other machines are free. Run `python3 -B -S evidence/prepare.py` to verify the posted data, reproduce the comparison and prepare input and C++ code. The solver heuristic is untrusted. Only trees rechecked at both horizons will count. No new exclusions are claimed in this initial comparison.
