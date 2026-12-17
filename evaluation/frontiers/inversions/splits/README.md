# How far must a strict improvement move?

For the supplied Ta32 witness of makespan 1783, **any schedule with
makespan at most 1782 must reverse at least 37 pairs of operations across the machine orders**,
conditional on the four movement counts granted by the problem statement.
The count sums reversed job pairs over the fifteen machines. It measures
distance from these particular machine orders. The search establishes
neither the best possible makespan nor the existence of an improvement.
No improving schedule was found.

## Checking the premises

The [Ta32 proof](../../ta32/README.md) derives the four movement counts from the supplied instance and witness. The reviewer who produced the split certificate received those counts as hypotheses. The repository checks them separately. From the repository root use

```sh
python3 -IBS evaluation/frontiers/ta32/verify.py --prior --secondary
python3 -IBS evaluation/frontiers/inversions/replay.py --sanitize
python3 -IBS evaluation/frontiers/inversions/splits/replay.py 36
```

The first command rechecks all 105 machine pairs and the width exclusions at the improvement horizon, with controls at 1783. The second also rebuilds the exact input below from [the original files](../../../field-research/ta32/). In a separate rerun these checks used 151.24 and 11.48 child CPU seconds. The reverse-time checker for budget 35 used 716.50 CPU seconds. [Testing four split rules](extension/README.md) led to the budget-36 tree. The checker used another 1,218.68 CPU seconds for that proof. The two programs at budget 34 also regenerated the entire earlier certificate byte for byte in 775.05 CPU seconds including builds and controls and 2,549.04 seconds elapsed. The checker used 348.024 CPU seconds. Regeneration used 420.191. The [earlier direct program](../profiles/README.md) uses order splits at fixed profiles and produced no survivors through 33.

The included `input.txt` is a byte-for-byte copy of the supplied instance.
The replay checks its SHA-256 digest before applying the problem-specific
premises. Each group of fifteen rows describes one job. Each row contains
the zero-based machine number, duration and incumbent start.

The proof covers every cost from zero through 36. It uses exact
one-machine calculations, propagates their consequences down and up job
chains, and partitions the remaining integer cost intervals. If a fixed
cost profile still has locally feasible choices, the search can partition
integer start times too. The saved split tree is checked by a second
implementation using reversed time, different inversion accounting and a
separate budget calculation.

## Replay

Use Python 3.8 or later and a C++17 compiler with 32-bit or wider integers. The programs run on one
thread and use only standard libraries. Run from this directory.

```sh
python3 replay.py 28 --regenerate
python3 replay.py 36
```

The first command is a short end-to-end check. The second verifies the
strongest saved tree. Add `--regenerate` to generate that tree again and
compare all its bytes. The checker itself needs only the split decisions,
the supplied counts and the original instance. The scripts create
temporary files in a system scratch directory. A successful replay returns status zero.

For a manual replay at 35 with the original source files, first establish the exact
input identity and witness properties. The four premises apply only to
this instance at the improvement horizon.

```sh
python3 orders.py input.txt
c++ -std=c++17 -O3 check.cpp -o check
./check input.txt 35 35.tree
```

To generate the earlier tree with the original search, run the following commands. For budget 36 use [the extended sources](extension/README.md#replay).

```sh
c++ -std=c++17 -O3 bound.cpp -o bound
./bound input.txt 35 regenerated.tree
./check input.txt 35 regenerated.tree
```

An unresolved leaf makes the generator return status 2. A truncated tree,
missing proof or unresolved marker is never accepted by the checker.

## Results

| Total through | Nodes | Closed leaves | Profiles requiring time splits | Time splits | Most time splits on one path |
| ---: | ---: | ---: | ---: | ---: | ---: |
| [28](28.tree) | 1,981 | 991 | 0 | 0 | 0 |
| [29](29.tree) | 5,269 | 2,635 | 0 | 0 | 0 |
| [30](30.tree) | 13,895 | 6,948 | 0 | 0 | 0 |
| [31](31.tree) | 32,065 | 16,033 | 0 | 0 | 0 |
| [32](32.tree) | 64,867 | 32,434 | 12 | 22 | 6 |
| [34](34.tree) | 276,075 | 138,038 | 2,774 | 7,433 | 12 |
| [35](35.tree) | 711,681 | 355,841 | 19,463 | 57,601 | 15 |
| [36](extension/36.tree.gz) | 2,136,013 | 1,068,007 | 104,369 | 332,370 | 16 |

All listed trees have zero unresolved leaves. In the budget-34 tree,
130,604 splits branch on inversion counts and 7,433 branch on individual
start times. The certificate occupies 465,999 bytes in plain text.
The second checker independently discharged all 138,038 leaves.

The budget-35 tree has 298,239 inversion splits and 57,601 time splits.
Its maximum depth is 51.
Its 1,466,803 bytes suffice to check all 355,841 contradictions, with
zero redundant branches. It covers every smaller total including 33.
The budget-36 proof adds another level to the local cost calculation.
It contains 735,636 inversion splits and 332,370 time splits.
The 500,177-byte compressed tree expands to 5,499,057 bytes.
The reverse-time verifier closed every leaf with zero redundant branches.
The shorter trees provide separate replays of the earlier bounds.

The proof, including the cardinality premise and every pruning rule, is
in [argument.md](argument.md). The tests, unsuccessful explorations and
limitations are described in [limits.md](limits.md). Measured times and
compute accounting are in [timing.md](timing.md).
