# What does a checked ledger entry cost?

Use direct verification when one check is enough. For an answer that needs a persistent record, [`--record`](../../CLI.md#record-a-result-you-already-have) avoids one command and one model-facing packet.

| Route | Measured wall seconds | CPU seconds | First packet bytes | Processes | Resumable |
|---|---:|---:|---:|---:|---|
| Direct verifier | 3.02 | 0.109 | 0 | 1 | No |
| Record a result | 15.90 | 0.545 | 0 | 2 | Yes |
| Request then submit | 24.08 | 0.784 | 4,076 | 3 | Yes |

Each cell is a median across nine observations. For the ledger routes, all nine comparisons favored recording on CPU, and seven of nine on elapsed time. The median paired savings were 0.249 CPU seconds and 8.35 elapsed seconds. Absolute latency on this shared host is variable, including Python startup. Do not extrapolate these timings to model calls or to another machine.

These are **exposed positive controls** from [the correction trial](../replication/). Each script submits the exact custodian answer for one initial problem. Three cases, three repetitions and three rotating orders yield 27 observations. No inference or new scientific work occurs. Both ledger routes must retain exactly one attempt with the same certificate, checker statement, registered file set and budget. The checker deliberately grants only a partial result for matching the numerical reference. The direct control keeps no run history.

Run from this directory with Python 3.10+ on POSIX. The second and third commands repeat the experiment under current conditions.

```sh
python3 -B -S score.py
python3 -B -S compare.py --output local.jsonl
python3 -B -S score.py local.jsonl
```

[Measurements](observations.jsonl) · [Failure, recovery and stale evidence tests](../../tests/test_record.py)
