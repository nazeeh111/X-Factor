# Rechecking three unfamiliar calculations

**Checking quantities together when they share all the same inputs passed on a second set of subjects.** Restrict that choice to results that can be withdrawn together. **Checking a single requested conclusion missed its output target again.** Keep full rechecking as the default.

The [protocol](protocol.md), [task requirements](author.md), scoring code and schedules were fixed in [9b2f85a](https://github.com/nazeeh111/Project-Z/commit/9b2f85a035d5a902a383906ae312ebf76a3a2f19) before the tasks were written. We [sealed the author's submission](https://github.com/nazeeh111/Project-Z/commit/e9ffecf4870c19a99abf26266404c9d072630459) before comparing it with a fresh reader who received only the [brief](cases/brief.md), [inputs](cases/inputs.json) and replication instructions. Their [first calculation](cases/review.md) and [independent solution](replication/review.md) agreed on **240/240 exact answers**. Each method runs on constructed data. The comparisons measure the cost of keeping results usable when evidence changes. No model generated answers during timing.

The questions cover spanning trees, an optical detector schedule and cutting book jackets. Correcting two inputs together changed 11, 15 and 9 of the 20 answers respectively. Unchanged answers can still need a new justification. All routes keep the old history. Fresh builds a second run. The prior [development cases](../repair/README.md) stay separate.

## Keeping the entire investigation current

All 54 corrections passed. Each row totals nine runs, three orders on each subject. CPU includes child processes. Output counts the returned JSON bytes. The last column includes building the initial run and the measurement driver's overhead.

| Certificate layout | Route | Checks | Values proposed | Output bytes | Ledger bytes | Edit CPU s | Elapsed s | CPU s per correction | Whole trial CPU s |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Each quantity | Reuse | 174 | 117 | 785,151 | 418,148 | 39.29 | 824.76 | 4.37 | 82.16 |
| Each quantity | Fresh | 180 | 180 | 666,888 | 461,491 | 40.02 | 782.01 | 4.45 | 79.78 |
| Same inputs | Reuse | 81 | 147 | 409,206 | 234,497 | 22.20 | 781.05 | 2.47 | 43.64 |
| Same inputs | Fresh | 87 | 180 | 293,019 | 262,012 | 22.12 | 559.06 | 2.46 | 43.57 |
| One certificate | Reuse | 18 | 180 | 137,520 | 115,031 | 7.04 | 203.94 | 0.78 | 11.42 |
| One certificate | Fresh | 9 | 180 | 91,242 | 115,020 | 4.97 | 153.13 | 0.55 | 9.28 |

With reuse, grouping by input set saved **53.4% of checks, 43.5% of CPU and 47.9% of output** compared with individual checks. It required 30 more proposed values. CPU fell on eight pairs and rose on one. Within this layout, reuse took slightly more CPU in total than starting fresh and returned more bytes in all nine pairs. Running the two calculations directly took 3.05 CPU seconds for all nine corrections and produced no persistent claims.

| Layout | Unaffected values immediately available during outages | Altered certificates rejected | Good values withheld across 240 individual mistakes |
|---|---:|---:|---:|
| Each quantity | 206/206 | 2,316/2,316 | 0 |
| Same inputs | 206/206 | 1,728/1,728 | 368 |
| One certificate | 0/206 | 1,236/1,236 | 4,560 |

These are [controlled errors](measurements/controls.jsonl) and [missing files](measurements/outages.jsonl). Each error is introduced separately. Checking one certificate for everything is cheap if the entire answer is disposable. One missing file made even the unaffected results unavailable in this layout.

## Answering one question and finishing later

All 72 assignments in the complete run passed both stages. Each row covers 24 requests. Whole retests all affected claims, Target only those needed now, and Fresh rebuilds the requested proof. All three pay for their final confirmation in their own scope. The solver resets again before restoring the rest of the investigation. The final column includes that work, integrity checks and an additional diagnostic read in the other scope.

| Route | Immediate checks | Output bytes | CPU s | Elapsed s | CPU s per answer | Later checks | Later CPU s | Full CPU s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Whole | 386 | 709,122 | 87.04 | 1,630.54 | 3.63 | 86 | 24.81 | 112.20 |
| Target | 238 | 595,226 | 56.26 | 1,072.72 | 2.34 | 234 | 57.37 | 114.00 |
| Fresh | 244 | 699,952 | 59.39 | 1,157.91 | 2.47 | 236 | 61.42 | 121.15 |

Target saved 38.3% of checks and **16.06% of output** against Whole with incremental requests. The rule required at least 25% on both. Holding the final read focused in both arms reduces the output saving to 8.75%. Reconstructing full requests with each arm's own confirmation gives 11.13%. Reconciliation uses 472 checks for each reuse route. Target moved work to later.

Against Fresh, Target used less immediate CPU on 20 pairs but took longer on 14 and returned more bytes on ten. On the two value corrections alone it sent 483,702 bytes against Fresh's 349,978. The benefit was largest after changes to formatting only. This agrees with the direction of the [earlier cost study](../on-demand/README.md#follow-up-with-incremental-requests).

**Interruption and cost.** The [first run](measurements/interrupted.jsonl) has 42 completed assignments, 14 per arm, and a start with no end for slot 43 (Fresh). The host session stopped. The first 42 answers passed the same checks. Their 133.35 CPU seconds and 850.41 elapsed seconds, plus setup of 10.61 CPU and 102.25 elapsed, are additional costs. Slot 43's cost is unknown. The complete [new run](measurements/wire.jsonl) restarted at slot one with setup of 9.26 CPU and 49.38 elapsed seconds. Counting both starts and charging completed work against the 72 complete-run results gives a lower bound of **6.95 CPU seconds per fully recovered answer**, including the diagnostic reads. We never pool the two runs to meet a threshold.

The [54 grouping trials](measurements/trials.jsonl) used 269.85 CPU seconds in total, plus 5.80 for controls including direct calculations and 27.26 for outages. These and the request timings come from a busy shared Mac. Repeats share the same three graphs and wall times are variable. No inference charges were incurred in the timed calculations. Task creation, blind replication, design, human effort and provider costs are outside these measurements. No token estimates are inferred from JSON bytes.

## What happens when the exact input returns?

A separate reviewer changed a sensor calibration from 4 to 6 mV against a raw signal of 41 mV. The old value of 37 mV disappeared from the current findings. After restoring 4 mV, both claims became current again but the run still offered the investigator another research round. Only a full audit restored completion.

The [regression](../../tests/test_lineage.py) now restores the original status through a three-claim chain with **one verifier call**, preserving all three submissions and the remaining budget. The sensor replay agreed across all nine stages after the fix. A replacement premise carrying an illumination condition kept the answer conditional. A later dispute blocked it. This fixes a recovery error separately from the cost comparisons above.

## Replay

Run the archive checks from the repository root with Python 3.11 or later. They use the original graders and seals. They do not execute either solver. The last command optionally repeats the actual measurements in a new directory using the [frozen runtime](runtime.sha256). It needs the Git history through [fec5f37](https://github.com/nazeeh111/Project-Z/commit/fec5f37567c06e4a7bbaf2a28c9e4ea044df9d08).

```sh
python3 -IBS evaluation/repair-transfer/replay.py
work=$(mktemp -d)
python3 -IBS evaluation/repair-transfer/replay.py --measure "$work/results"
```
