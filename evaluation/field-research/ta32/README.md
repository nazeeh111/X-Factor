# A benchmark that stays open after a schedule checks

This study reproduced the published schedule for Taillard's **ta32js**, a synthetic manufacturing benchmark with 30 jobs, 15 machines and 450 operations. Each operation occupies its machine for a fixed, uninterrupted duration. Each job follows its specified operation order and may wait between operations. The objective is the earliest time at which all jobs finish.

## Result

**The minimum makespan is in [1774, 1783].** All 30 operations on machine 9 take 1774 units in total, which gives a lower bound because the machine can serve only one operation at a time. The archived machine orders from Liu, Li and Gao give a schedule of 1783. A weighted precedence graph reconstructed its start times. A separate interval checker confirmed 420 job precedences and 6,525 pairs on shared machines, as well as the finish time. It rejected a machine overlap, a job order violation and a falsely claimed finish of 1782. [ScheduleOpt bounds](https://scheduleopt.github.io/benchmarks/jsplib) · [Optimizizer schedule](https://www.optimizizer.com/solution.php?UB=1783&name=ta32&problemclass=ta)

**There is no improvement within two adjacent swaps of the published machine orders.** The exhaustive experiment tested 95,250 nonidentity orders, counting both applications of overlapping swaps. It found 464 cycles, 94,786 feasible orders, 1,351 ties and zero improvements. Each list is evaluated with its earliest possible start times. Adjacent swaps generate exactly the corresponding distance-one and distance-two orders under the sum of the machines' Kendall distances.

**An improvement must change at least two machine orders.** The two-swap failure left open whether a larger permutation of one machine could help. Drop all sequencing constraints on that machine and keep the job precedences and the other 14 machine orders. Across all 15 choices, the retained constraints still force a 1783-unit path. For schedules changing exactly two machine orders, 99 of 105 pairs still force 1783. The six surviving pairs have these relaxed lower bounds.

| Machines, zero-based | Relaxed lower bound |
| --- | ---: |
| 3 and 5 | 1782 |
| 3 and 11 | 1782 |
| 4 and 10 | 1781 |
| 5 and 10 | 1782 |
| 6 and 10 | 1782 |
| 10 and 11 | 1779 |

The six pairs pass a necessary test. Checking those pairs at horizon 1782 with machine capacity restored would distinguish a strict improvement from a dead end in this restricted search. Settling the unrestricted problem requires a feasible schedule and an equal valid lower bound. Equivalently, once a schedule of length \(U\) is checked, show that horizon \(U-1\) is infeasible for the full instance. All durations are integers and each feasible machine ordering has an integer earliest-start schedule.

## Sources and scope

- The native run received only the linked ScheduleOpt README URL and used the hands-off learning setting. The reader opened the requested URL with its fragment and saw the canonical README. The Taillard table and machine-readable record both reported open bounds of 1774 and 1783 on 2026-12-03. The history names the original machine-load bound and dates the 1783 witness to 2026-06-22. [Pinned input](https://github.com/ScheduleOpt/benchmarks/blob/main/jobshop/README.md#best-known-solutions) · [Registry history](https://raw.githubusercontent.com/ScheduleOpt/benchmarks/main/jobshop/solutions/bks.json)
- Taillard published the benchmark family in 1993. Optimizizer independently lists the same numeric interval and credits the 1783 certificate to Qihao Liu, Xinyu Li and Liang Gao. The linked attribution lists their paper as forthcoming. [Original benchmark paper](https://doi.org/10.1016/0377-2217(93)90182-M) · [Optimizizer benchmark](https://www.optimizizer.com/TA.php) · [Witness attribution](https://www.optimizizer.com/infoUB.php?UB=1783&name=ta32&problemclass=ta)
- The 2026-12-03 search covered the two registries, exact-instance web and GitHub queries for ta32/ta32js and makespans below 1783, the full Liu, Li and Gao title, and relevant public preprints. It found the published witness and no stronger Ta32 result. Nearby Ta33 and Ta45 are closed and were excluded. The known interval is replication. The neighborhood counts and retained constraints are results of this computation on this witness. Search coverage is bounded and priority is unclaimed. [2025 bounds update](https://arxiv.org/abs/2504.16106v1) · [2026 agent study on other instances](https://arxiv.org/abs/2611.17682v1)

## Replay

Run `python3 -B replay.py` in this directory with Python 3.10 or later. The replay is offline and uses the standard library. The first full two-swap run took 9.529 seconds and the retained-arc pass took 0.025 seconds on Darwin arm64. Elapsed time from X Factor run creation to the full portfolio replay was 6 minutes 36 seconds. A quick replay skips the exhaustive swap enumeration with `python3 -B replay.py --quick`.

The first X Factor checkpoint recorded the live source assessment. The next two attempts checked the schedule and rechecked it after the two-swap search returned the same interval. The engine then emitted a reframe request for those two attempts. The host had already tried the first retained-arc test when the reframe arrived and used the packet to record and independently check the complete narrowed claim. The original run exhausted its four-attempt budget with a partial interval verdict. A separate accepted check covers the one- and two-machine restriction and a mutated bound was rejected. [Reframe request](reframe.json) · [Checker receipt](engine-result.json)

`ta32.txt` is a compact extract of the instance by Éric Taillard, distributed by Diego Olivier Fernandez Pons / ScheduleOpt JSPLib. Each job row records successive zero-based machine and duration pairs. The transformation drops redundant JSON metadata and writes the 450 pairs in job/step order. Source Git blob `3c4cacef24c050f5a284e44b03e8d3c4c5ca35c3`. This extract is under CC BY-SA 4.0. `witness.json` records calculated operation start times in job/step order from the credited, publicly posted 1783 machine sequence. [Source instance](https://github.com/ScheduleOpt/benchmarks/blob/main/jobshop/instances/json/ta32js.json) · [License](DATA-LICENSE.txt)

An independently implemented forward pass used the published start order and verified the incumbent, all 15 single-machine relaxations, and the same six surviving machine pairs. Run `python3 review.py` from this directory.
