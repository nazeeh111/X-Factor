# Tracing long chains of checked claims

The old reader called **a valid 1,200th claim stale** on four of four tests. It ran out of call stack before reading a single evidence file. The revised reader followed every link and checked all three input files on all four. This is a test of evidence handling using constructed ledgers. It supplies no estimate of a model's ability to solve a 1,200-step research problem.

## Paired measurements

The same process built an immutable set of small integer certificates for each workload before starting its timer. Each reader used its own fresh interpreter. Four pairs used old then new, new then old, new then old, old then new. The test requires matching input history hashes across methods, exact counts of current or blocked claims and an unchanged history upon completion. A sentinel verifier fails if accidentally invoked by a read. No model calls or solver computations were charged to the reader.

| Operation | Reads, old → new | Median CPU seconds, old → new | Median elapsed seconds, old → new |
| --- | ---: | ---: | ---: |
| Inspect final receipt, 1,200 claims | 0 → 3 | 0.01465 failed → 0.04392 | 0.10685 failed → 1.35406 |
| Trace 256 linked claims | 3 → 3 | 0.04954 → 0.02103 | 1.79808 → 0.75466 |
| Trace after changing the first input | 2 → 2 | 0.27499 → 0.01040 | 8.60633 → 0.42080 |
| Retest an unchanged chain of 96 | 480 → 6 | 0.31752 → 0.01436 | 5.95037 → 0.42321 |
| Retest an unchanged binary tree of 96 | 479 → 6 | 0.17217 → 0.01102 | 3.73022 → 0.01938 |

The revised implementation used less CPU and elapsed time on every pair of workloads where both readers succeeded. Absolute elapsed times reflect substantial competing load. The long receipt takes more work than its failed counterpart. The source-change case must identify exactly one stale measurement and 255 blocked consequences. Both retests must skip the verifier and include a full final trace. Preparation, interpreter startup, printing and review are outside the measured function. [Every observation](observations.jsonl) · [Inputs and measurements](worker.py)

## Mechanism and limits

A depth-first walk uses an explicit stack. Each link must point strictly backward. Only the current branch inherits a failure, so another claim can still use a healthy sibling. One inspection reuses checked digests, including failed dependencies, for one ledger at a time. An appended recheck resets file and verdict caches before the next decision. The actual checker still reads inputs afresh. A final trace is independent of the retest pass. No extra state survives the command. A concurrent writer can change a file during or after any inspection. A read does not lock other tools' data.

Tests include a forward link, a corrupted claim, two ledgers sharing request IDs, a verifier changing a second input and a healthy sibling of a failed claim. The [real corrected measurements](../retest/README.md) test the case where verifier work is necessary. The [read-only search](../retest/recall.py) checks that a new researcher sees the replacement and still finds the warning.

## Replay

Run the archived arithmetic, then measure against [the previous reader](https://github.com/nazeeh111/X-Factor/tree/cac95fbb55eb386bb0bf2b385c41cb7c3d5e7efe) in a full Git checkout. Use ordinary Python with its default recursion limit. A future runtime with a higher limit may invalidate the historical failure control.

```sh
python3 -B -S evaluation/lineage-cost/compare.py
python3 -B -S evaluation/lineage-cost/compare.py --measure new-run.jsonl
python3 -B -S -m unittest discover -s tests -p test_long_history.py
```
