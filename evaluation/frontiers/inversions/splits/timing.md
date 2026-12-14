# Computation and replay record

Runs used Apple Clang 21.0.0 targeting arm64 with `-std=c++17 -O3` and
Python 3.14.7. All numerical programs are single-threaded. Commands ran
serially. The host was shared, so elapsed time substantially exceeded
process CPU time. Numbers below are seconds on this host.

| Total through | Generator calls | Generator CPU | Generator elapsed | Checker calls | Checker CPU |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 28 | 126,164 | 2.141 | 23.209 | 116,545 | 1.879 |
| 29 | 323,237 | 5.995 | 28.326 | 302,885 | 5.240 |
| 30 | 814,197 | 16.437 | 68.154 | 761,391 | 14.416 |
| 31 | 1,879,268 | 43.037 | 385.790 | 1,753,272 | 36.615 |
| 32 | 3,890,132 | 98.333 | 557.215 | 3,605,464 | 82.625 |
| 34 | 16,120,578 | 422.045 | 2,390.517 | 14,785,037 | 351.390 |
| 35 | 37,489,770 | 855.989 | 3,014.523 | 34,281,158 | 716.501 |

Calls count one-machine calculations. The two implementations use
different iteration orders. For each saved tree the checker discharged
every leaf without skipping descendants. The generator measurements use
individual command records. Checker CPU comes from the numerical checker's
own process clock and omits compilation and Python tests. For budget 34
the complete `python3 replay.py 34` command, including builds and controls,
used 357.037 CPU and 1,883.319 elapsed seconds. The shorter trees at 28,
31 and 32 were also regenerated and compared byte for byte with the final
generator. There is no separate search at 33. That total is included in
the budget-34 tree.

## Follow-up at 35

After the original investigation the same sources and data were used for
a new generation and verification. [Command records](commands-35.jsonl)
give user plus system CPU, elapsed seconds, and exit status. Here both
program times in the table use child CPU as measured by the wrapper.
The checker took 2,253.110 elapsed seconds. The two builds took 4.059 CPU
seconds in all. Including builds, the four commands took 1,576.548 CPU
seconds and 5,280.033 seconds elapsed. This is a post-run calculation
and is separate from the original work below.

## Original investigation through 34

The following accounting includes development and unsuccessful trials as
well as the runs above. A wrapper measured child user plus system CPU with
Python's `resource.getrusage(resource.RUSAGE_CHILDREN)` and elapsed time
around each command. A wrapped replay counts once and includes the child
compilers, tests, checker and optional regeneration. The rows here should
not be added to the table above.

| Activity | Timed commands | CPU seconds | Elapsed seconds |
| --- | ---: | ---: | ---: |
| Direct second implementation | 3 | 103.917 | 676.177 |
| Direct tree generation | 6 | 587.988 | 3453.211 |
| First replay with cleanup failure | 1 | 42.425 | 284.796 |
| Initial solvers and local probes | 8 | 54.985 | 411.249 |
| Order and representation comparisons | 8 | 17.282 | 110.512 |
| Other timed checks and preparation | 21 | 2.770 | 12.021 |
| Relaxed and stopped searches | 10 | 53.795 | 309.911 |
| Separate C++ builds | 14 | 30.638 | 178.398 |
| Successful replay commands including their builds and tests | 4 | 641.671 | 3003.864 |
| **Total** | **75** | **1535.473** | **8440.139** |

The total covers timed computational work. It excludes interactive editing,
reading, orchestration overhead, final document formatting and final hash
verification. The initial verification and later runs used the same
SHA-256-pinned instance. See [limits.md](limits.md) for what failed or
remained open in the preliminary variants.
