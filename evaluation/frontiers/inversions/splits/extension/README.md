# A stricter test of the Ta32 schedule

Every improvement on the supplied 1783 schedule must reverse at least **37** job pairs summed over the fifteen machines. This is a restriction on *where to look*. It gives no improved makespan and no proof that a shorter schedule exists. Priority has not been established.

The [earlier independent argument](../argument.md) and its four [checked movement counts](../../../ta32/README.md) apply unchanged. With at most 36 reversed pairs, any one machine can use at most 36 − 22 = 14. The calculation now covers that fourteenth level. The certificate branches on counts or start times. A branch is a pair of complementary inequalities. Every leaf has to be contradictory under the separate time-reversed calculation. The [checker](../check.cpp) takes the same file format and its only edit is to allow budget 36. The generator's higher limit of a million time splits affects whether a tree can be completed, never whether a leaf is accepted.

## Would an earlier time cut help?

The [question](question.md) was whether nearby profiles could share a time cut. Compare the earlier rule (0) with taking a cut once the remaining unallocated cost is at most 1, 2 or 4 after the first two cost thresholds. Attempt at most one such early cut on a path. Use 45 child CPU seconds per method at 30 and 315 at 32. Keep the full cost of generating and verifying a tree. The times below are seconds per method for these two steps together on a shared Mac.

| Rule | Nodes at 30 | CPU at 30 | Nodes at 32 | CPU at 32 |
| --- | ---: | ---: | ---: | ---: |
| 0 | 13,895 | 31.308 | 64,867 | 183.138 |
| 1 | 13,897 | 30.992 | 65,127 | 186.730 |
| 2 | 14,383 | 32.096 | 68,261 | 181.766 |
| 4 | 14,015 | 31.204 | 67,757 | 184.054 |

The alternative rules increased tree size in every trial. No rule used less CPU at both budgets. Each was tried once at each budget, and the small timing differences could be noise. The default matched both archived certificates byte for byte. The [decision before the next run](advance.md) was to keep it.

At budget 36 the unchanged split rule took **1,782.635 CPU seconds** to generate the tree (96,303,078 calls), then **1,218.677** to verify it (87,945,194 calls). Together these used 3,001.311 of the allocated 5,500 CPU seconds and 3,945.861 elapsed seconds. There were 1,068,007 contradictions, zero unresolved or redundant leaves, and maximum depth 55. The two builds, eight screen pairs and final pair used 3,866.310 child CPU seconds and 6,369.789 elapsed seconds summed over the commands. All 20 exited successfully. This excludes earlier research, subsequent replays, orchestration, model use and human effort.

## Replay

From this directory, with Python and a C++17 compiler, first check the archived [measurements](times.jsonl) against [program output](results.json) and count the split types. The second command checks the actual contradictions. Establish the [input and premises](../README.md#checking-the-premises) separately.

```sh
python3 -IBS audit.py
python3 -IBS ../replay.py 36
```

For byte comparison, append `--regenerate` to the second command. The uncompressed [tree](36.tree.gz) has SHA-256 `54208e6ba99c1cf0a245268e910da5e06488d7715a937867421f14c94c288a79`. To repeat all nine experiments on a POSIX host, start from this directory. The [source transformations](variants.py) require the original files by digest. Keep the output directory for inspection. Reaching a machine-dependent limit can leave an incomplete experiment. Require all nine “Closed” lines and inspect the exit status of every child in `times.jsonl`.

```sh
d=$(mktemp -d)
cp ../bound.cpp ../check.cpp ../input.txt variants.py experiment.py "$d/"
cd "$d"
python3 -IBS variants.py
python3 -IBS experiment.py build
python3 -IBS experiment.py 30 first 45 0 1 2 4
python3 -IBS experiment.py 32 second 315 4 2 1 0
python3 -IBS experiment.py 36 next 5500 0
```
