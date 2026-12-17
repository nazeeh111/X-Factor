# Choosing what belongs in one check

[Replication on three new subjects](../repair-transfer/README.md) covers the same decisions, a mid-run interruption and a complete repeat.

A missing calibration file should withdraw every result that uses it. It should leave unrelated results readable. We tested three ways to register the same 20 quantities in each of [three investigations](../repair/cases/brief.md). The proposer and the checker use [separate calculations](../repair/README.md#what-was-blind). The answers and the graphs were public before this experiment.

**Group results when the same evidence supports them and they can be withdrawn together.** This saved 105 of 159 correction checks compared with checking each quantity separately. It preserved the same 39 unaffected values across nine simultaneous edits and 102 across twelve missing inputs. Every layout recovered the exact final values. If one bad value must leave its neighbors usable, keep separate checks.

For a one-off calculation with no later use, running the two calculations directly was the fastest measured option. It took **0.319 CPU seconds in total** for the nine corrections. It produces no persistent record of which evidence supports which claim.

## What changed

In [Inputs](layout.py) a quantity inherits the union of its own sources and those of every prerequisite. Two quantities go together only when those sets agree. An edge between distinct groups then strictly increases the source set. Each group names the actual input files it reads and the earlier certificates it uses. The [verifier](check.py) checks all quantities within a group in dependency order, including the exact questions and units. It uses the checked statements of earlier groups as premises. An investigation might need separate checkers or assumptions even when source files coincide.

In **Each** the same calculations get a certificate apiece. In **One** they all share a single certificate. The controller kept the old ledger on both routes. Reuse read the current claims, rechecked affected claims and rebuilt missing ones. Fresh started another ledger. The two methods paid for two consistent final reads. Here are the totals for the correction, nine completions in each row.

| Layout | Route | Calls to checker | Quantities proposed | CPU s | Wall s | Output bytes | Output tokens | Ledger bytes | CPU s per result |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Each | Reuse | 159 | 126 | 35.35 | 478.63 | 835,467 | 207,970 | 417,889 | 3.93 |
| Each | Fresh | 180 | 180 | 39.30 | 515.34 | 676,887 | 187,524 | 469,045 | 4.37 |
| Inputs | Reuse | 54 | 141 | 11.31 | 141.45 | 254,838 | 70,665 | 169,350 | 1.26 |
| Inputs | Fresh | 48 | 180 | 10.57 | 145.73 | 178,413 | 51,600 | 186,836 | 1.17 |
| One | Reuse | 18 | 180 | 4.20 | 61.21 | 138,102 | 37,372 | 114,145 | 0.47 |
| One | Fresh | 9 | 180 | 2.45 | 38.71 | 93,267 | 24,583 | 115,710 | 0.27 |

Inputs with reuse passed the [preset requirements](protocol.md) for an optional example. Against Each with reuse, all nine paired differences favored Inputs on check count (10–13 fewer), CPU (2.05–3.57 s less) and bytes returned (55,103–75,212 fewer). **It also needed 1–2 more newly proposed quantities in every pair.** Across the same layout, Inputs with reuse cost more CPU than Fresh on six pairs and returned more bytes on all nine. One with reuse lost on all nine pairs for both CPU and output. Each saved CPU in eight pairs, but increased returned bytes in nine. The engineering case benefited most from keeping the old work. The [report](report.py) gives all fields, losses and paired ranges.

## Where grouping loses precision

For each layout the guards checked 240 exact quantities over four versions of the inputs. They rejected all 5,184 altered packets across the three layouts. For the single-value error in each possible position, the checker must also withhold correct quantities in the same certificate. Counts below sum across positions, with repeated quantities counted again for each hypothetical error. File outages instead remove all dependents of one source, then restore the original bytes. The prior history had to survive each outage unchanged.

| Layout | Valid quantities withheld in 240 single errors | Unaffected values available across outages | Altered packets rejected |
| --- | ---: | ---: | ---: |
| Each | 0 | 102/102 | 2,472 |
| Inputs | 944 | 102/102 | 1,476 |
| One | 4,560 | 0/102 | 1,236 |

The records contain the initial build and whole trial as well as the correction. Initial CPU for reuse / fresh was 39.07 / 38.82 s for Each, 10.55 / 10.57 s for Inputs and 2.41 / 2.47 s for One. Command handling runs in one Python process and launches a new verifier process for every certificate. CPU includes the children. Wall times reflect a busy shared Mac. Storage counts logical bytes under the run directories including previous ledgers. Output tokens count each JSON reply separately with `o200k_base` (tiktoken 0.14.0). Counting is outside the correction interval and inside whole-trial cost. This used zero model calls. No claim about priority, human effort, provider cost or generalization follows from three repeated graphs.

## Reproduce

From the repository root, read the archived measurements without invoking a verifier.

```sh
(cd evaluation/granularity && shasum -a 256 -c results.sha256)
python3 -IBS evaluation/granularity/report.py
python3 -IBS evaluation/granularity/adverse.py
```

To repeat the timings, use Python 3.11 or newer and the [frozen snapshot](https://github.com/nazeeh111/X-Factor/tree/02fdbb6e2cadb65ad25ad44ec3afd8973d60ec25). Keep the new output separate from the archive.

```sh
root="$PWD"
work="$(mktemp -d)"
git archive 02fdbb6e2cadb65ad25ad44ec3afd8973d60ec25 | tar -xC "$work"
(
  set -e
  cd "$work"
  shasum -a 256 -c evaluation/granularity/runtime.sha256
  python3 -IBS evaluation/granularity/guards.py
  python3 -IBS evaluation/granularity/guards.py --outages
  python3 -IBS evaluation/granularity/driver.py "$work/repeat.jsonl"
)
python3 -IBS "$root/evaluation/granularity/report.py" "$work/repeat.jsonl"
```

For optional token counts, use `python3 -IB` with tiktoken installed and add `--tokens` to the driver. The raw [order](order.json), [guard results](controls.jsonl), [outages](outages.jsonl) and [start and end records](trials.jsonl) are separate. Report replay checks the archived guards, independently recomputes effects and expected counts, and compares final digests with both answer files. A recorded failure remains in the denominator and blocks the comparison decision. The guards must be rerun to exercise the checker itself.
