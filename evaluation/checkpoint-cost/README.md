# What does it cost to save the same run?

The revised writer used **24.6% fewer bytes** across 59 archived checkpoints. It saved 15.6% on five further field records and 31.4% on one constructed chain of 1,200 findings. The reader recovered every JSON value and type. Existing files stay unchanged when read. New commits use compact UTF-8 JSON, including the old evidence and failed attempts.

[Reproduce the comparison](compare.py) · [Measured observations](observations.jsonl) · [Boundary and interrupted-write tests](../../tests/test_checkpoint_encoding.py)

| Workload | Encoding | Total bytes | Write CPU ms | Write wall ms | Traced peak bytes |
| --- | --- | ---: | ---: | ---: | ---: |
| 59 archived | Original indentation | 923,833 | 64.98 | 68.20 | 177,061 |
|  | Compact stream | 696,647 | 58.74 | 63.60 | 177,866 |
|  | Whole buffer | 696,647 | 41.92 | 46.79 | 172,701 |
|  | Revised | 696,647 | 39.67 | 41.91 | 172,845 |
| 1,200 links | Original indentation | 905,018 | 54.71 | 230.98 | 183,158 |
|  | Compact stream | 620,524 | 45.58 | 250.79 | 182,118 |
|  | Whole buffer | 620,524 | 7.18 | 7.99 | 1,375,015 |
|  | Revised | 620,524 | 8.17 | 29.89 | 167,505 |
| 5 field records | Original indentation | 78,547 | 6.23 | 6.48 | 170,158 |
|  | Compact stream | 66,321 | 5.51 | 5.81 | 169,989 |
|  | Whole buffer | 66,321 | 4.17 | 4.86 | 171,139 |
|  | Revised | 66,321 | 4.19 | 4.34 | 171,203 |

The whole buffer used the least CPU on the long chain and held a second serialization in memory. The revised writer encodes long top-level arrays in groups of 32 entries, keeping the library's escaping and number representation. A single large entry can still dominate memory. On small objects this uses the same compact encoder as the whole buffer. The file is less convenient to inspect directly. Use `python3 -m json.tool` to display a checkpoint.

Each profile writes a new private file, synchronizes it, replaces the preceding checkpoint and synchronizes the directory. Each trial reads back the file, compares types and contents, and hashes the exact bytes outside the timed interval. The previous writer could leave a temporary file behind on replacement failure. The new writer cleans up that case. Tests inject an interrupted replacement and late invalid values. We did not test sudden power loss.

The 59 inputs come from the anonymized [correction](../replication/README.md), [confirmation](../confirmation/README.md) and [publication](../paper-transfer/README.md) archives. The [long chain](../lineage-cost/worker.py) has normalized workspace and interpreter names. A [three-way pilot](pilot-three.jsonl) motivated testing array chunks in a [second pilot](pilot-four.jsonl). The last comparison includes the production writer and all five [additional field checkpoints](../new-field-trial/). No verifier or archived solver runs. The timings cover re-encoding existing records. They exclude the research that produced them.

Four rotations give every method each position once. Each time is the median for one pass over all records in the row. Peak Python allocations come from a separate `tracemalloc` pass on the largest item in each group. They exclude existing state and native allocations. Scheduling and filesystem delays varied sharply on this shared Darwin arm64 host. The bytes and the semantic checks are more portable than the timing ratios.

From the repository root use Python 3.10 or later and a fresh path for new observations.

```sh
python3 -IBS evaluation/checkpoint-cost/compare.py
python3 -IBS evaluation/checkpoint-cost/compare.py --measure /tmp/xf-checkpoint.jsonl
```

## Validating long handoffs

One correction can include 256 KiB of UTF-8 text. The revised reader checks the Unicode control ranges directly, preserving tabs, CR and LF. [Eight pairs per sample](notes.jsonl) on the same machine gave the following medians in CPU milliseconds. Version 0 is the earlier character loop and version 1 is the revised validator.

| Input near the size limit | Earlier | Revised | Decision |
|---|---:|---:|---|
| Repeated ASCII text | 32.382 | 1.712 | Accept |
| Repeated multilingual text | 28.733 | 1.458 | Accept |
| Final byte is DEL | 30.791 | 1.726 | Reject |

All 24 comparisons agreed on the returned bytes or rejection. A [separate test](../../tests/test_user_context.py) checks the selected character set against every code point in the interpreter's Unicode database. Run `python3 -IBS evaluation/checkpoint-cost/notes.py` for fresh measurements. This isolates validation on repeated strings. Process startup, reading files, saving a note, opening model context and any downstream use are outside the timer.
