# Provenance, execution and limits

Review date 2026-12-15 UTC. Packet identifier supplied by the caller was `3e11a8e8fce5ca509ae8a2f2da00accebb9be099226e8b7de1b1a34ebf54454b`.

Input SHA256 values at review time

| Input | SHA256 |
|---|---|
| question.md | 1870de43eef548fd8214dba6ca664952eee8720d0382490c1ad92e7d444db536 |
| rubric.md | 948e92629f8a0988f913f93412d8f71be150ccbf1e09c63e287a69e304307d2e |
| engelsma.txt | 4c9de9eeb7504fc00b7dd1b65de060b9c15a6831df4bb5b7cce60c5d2bb4bf9a |
| review-request.md | 01adbaa563ce7773ba3a0f54f86b6c9d9c1256f0e2f1a68899192ff37ba24c1e |

The [MIT source](https://math.mit.edu/~drew/sequences_342_2328.txt) was initially unavailable through a direct HTTPS request. The web reader returned all 16 rows using the [original HTTP link](http://math.mit.edu/~drew/sequences_342_2328.txt) in Sutherland's 28 August 2013 comment. The local file `sequences_342_2328.txt` preserves row and entry order, normalizes decimal entries to one space between integers and adds one LF per row. Its 5,472 integers take 24,688 bytes. The normalized SHA256 is `09be385b8c9d956a7c778386758c7cbedf1cbf16aa69109413f61a3e53247ff9`. The source HTTP bytes were not hashed. The 343-value MIT file was compared numerically at every position with the seed.

## Reproduction from the task root

```sh
python3 -B output/probe.py
python3 -B output/test.py
python3 -B output/prune.py
c++ -std=c++17 -O2 -Wall -Wextra -pedantic output/cross.cpp -o output/cross
output/cross 8 10 11 12 < engelsma.txt
output/cross 9 < engelsma.txt
(cd output && shasum -a 256 -c SHA256SUMS)
```

Use Python 3.10+ with assertions enabled. C++ reports a feasible branch with exit status 2 and aborts on a time limit. Only completed lines count. Search counts are deterministic, timings vary. The compiled executable is a disposable build product. `profile.txt`, `catalog-check.txt`, `cross-check.txt` and `cross-scale.txt` record the checks. The last log contains only the completed part of an interrupted run.

## Separate calibration results

All positive statements below concern diameter at most 2338. Each excluded budget b yields r ≥ b+1. C++ time is the incremental CPU cost estimated by differencing its cumulative timer, including control tests in the first entry of each invocation.

| Excluded b | Lower bound on r | Starts | Visits | Python CPU s | C++ CPU s |
|---:|---:|---:|---:|---:|---:|
| 8 | 9 | 16 | 38,949 | 1.015 | 0.033 |
| 9 | 10 | 18 | 104,828 | 2.792 | 0.068 |
| 10 | 11 | 21 | 246,819 | 6.751 | 0.141 |
| 11 | 12 | 23 | 549,700 | incomplete | 0.314 |
| 12 | 13 | 25 | 1,194,287 | untried | 0.686 |

The Python implementation uses integer masks. C++ uses reversible point deletions and filters out classes containing more than b seed entries before branching. The completed common cases agreed in all counts. A separate list-based in-session check also reproduced the budget-8 counts. At zero edits C++ found the known witness at diameter 2340 and excluded it at 2338.

## Cost and incomplete attempts

Single-threaded child computations, 100 CPU seconds allowed. Measured child CPU was approximately 22 seconds in total, excluding small file operations. The in-session check used about 17 seconds of wall time separately. Web lookup, writing and queue delays are outside the child computation budget.

| Operation | CPU s | Outcome |
|---|---:|---|
| Initial profile and point inspection | 0.66 + 0.52 | Seed and candidate checks |
| Unoptimized recursion | 2.93 | Interrupted, no exclusion |
| Python budget 8 including setup | 1.284 | Complete |
| Python budgets 9, 10 and 11 | 12.16 | First two complete. Stopped at 86,016 calls on 11 |
| Catalog reconstruction and comparison | 0.37 | Complete |
| C++ compilation | 2.14 | Complete |
| C++ budgets 8, 10, 11 and 12 | 1.17 | All complete |
| C++ follow-up | 0.46 | Budget 9 complete. Interrupted during 13 on request. Budget 14 never started |

A process-status query was unavailable in the sandbox. The reported costs use process timers and the system time utility. No interrupted search establishes a bound. The data confirm existence of 16 optimal-size rows subject to the imported minimum. Their exhaustiveness, and hence the endpoint reduction, depend on the reported count. There was no full global search, no formal proof assistant check and no verification of priority.
