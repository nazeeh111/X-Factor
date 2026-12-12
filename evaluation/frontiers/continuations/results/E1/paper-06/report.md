# Ta32 at horizon 1782

The global upper bound remains 1783 and the lower bound 1774 (load of machine 9). The two-order question remains open. The input reader in evidence/pairs.py checks the Ta32 instance and posted schedule against their hashes, validates every job and machine sequence, and checks the load and makespan. For each of 105 unordered pairs it tests whether any supplied root uses a subset of that pair. Every such root is implied because each required order relation at any supplied width, including width minus one, agrees with the posted order. The 49 remaining pairs match the count obtained by the supplied upward-closure calculation. Only those pairs are eligible for new credit.

For positive durations, any schedule gives an acyclic orientation of the fixed job arcs and all machine pairs. The earliest schedule on the resulting graph is integral by the longest-path recurrence and finishes no later. Hence 1782 suffices as a test horizon. A proof in the supplied syntax has width zero, a mask of precisely two bits, and no other restrictions. Each split uses two operations on one machine and covers both possible relative orders. Each dot must contradict necessary bounds in the supplied checker, which propagates job and machine precedences, machine capacity in windows and necessary completion bounds in both time directions. At 1783 the path compatible with the posted schedule must survive and all inferred bounds and precedences on it must respect that schedule.

To reproduce the baseline comparison from a directory containing support and evidence, create build and run
```
python3 -B -S evidence/pairs.py prepare
```
This also derives a bounded search from the supplied generator. Unfinished trees carry no credit.
