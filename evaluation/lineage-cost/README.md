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

## Finding a corrected claim again

Returning the right statement is only part of recovery. A positive recheck could change, withdraw or later reinstate a statement. The previous reader pointed to its original attempt with no way to distinguish which recheck supplied the current result in the answer. The [corrected spectroscopy experiment](../retest/recall.py) now checks that the returned lead, trace and single-certificate receipt all name the same attempt, submitted request and exact index in the run's recheck list. A lead remains historical.

A separate [timed regression](revised.py) creates the recurrence above on disk and gives every claim two successful rechecks, in opposite orders. The last claim's second recheck is at position N+1. We searched the complete local ledger from a separate research question. Each reader also faced a changed first input. In [nine fresh processes](revised.jsonl) the older reader named the right statement on all nine intact queries and the recheck on none. Both updated variants returned both identifiers on every intact query. All variants withheld all downstream claims on all three stale queries each. The new identifiers cost 41–45 bytes per returned lead on these inputs with the path normalized to `project`. No extra data is stored on disk.

| Claims | Condition | Previous | Rebuild per hit | Reuse within a read |
| ---: | --- | ---: | ---: | ---: |
| 16 | Current | 0.0123 | 0.0045 | 0.0051 |
| 256 | Current | 0.0560 | 0.0500 | 0.0250 |
| 1,200 | Current | 0.9561 | 0.7008 | 0.1225 |
| 1,200 | Changed first input | 0.8683 | 0.5535 | 0.0452 |

These are median process CPU seconds across three rotating orders. Median elapsed time at 1,200 current claims went from 4.16 to 0.53 seconds on a busy host. Setup, imports before the call, the scientific calculations and downstream work are excluded. The first small query can include deferred imports. More indexing can hurt there. “Rebuild” uses the same changes as the selected code except that each attempt rebuilds its table of applicable checks. The selected reader constructs it once on demand, retaining it for one immutable ledger in one query. A later command starts fresh. The predecessor is [324d413](https://github.com/nazeeh111/X-Factor/tree/324d413b7392468c4bbef80068f4ec6d14ceb2fc). This artificial all-match stress case tests scaling and source identification. It says nothing about ranking accuracy on new questions.

```sh
python3 -IBS evaluation/lineage-cost/revised.py
python3 -IBS evaluation/lineage-cost/revised.py --measure times.jsonl
```

## A regression after the ranking change

[Linux verification](https://github.com/nazeeh111/X-Factor/actions/runs/49258172482/job/151545078311) exposed a different failure after the [ranking experiments](../recall/ranking/README.md). A query with only one distinguishing word returned three consecutive steps from the same run. At length 16 these were 16, 15 and 14. This broke the single-result contract and wasted space on intervening steps. The [new test](../../tests/test_history_rank.py) exercises the generic query, a request for a precise index and a comparison. The reader reserves extra slots for explicit comparisons, distinct assumptions, corrections or a question with additional terms.

After the repair the original test passed at 16, 256 and 1,200 and returned nothing after changing the seed. It still checks for exactly one lead when evidence is intact. The three earlier memory catalogues gave the same recommendations on all 169 queries as before this correction. The new [100-query test](../recall/continuity/protocol.md) uses its registered reader, pinned before the correction, so these older results cannot establish the effect on unseen queries.

## Replay

Run the archived arithmetic, then measure against [the previous reader](https://github.com/nazeeh111/X-Factor/tree/cac95fbb55eb386bb0bf2b385c41cb7c3d5e7efe) in a full Git checkout. Use ordinary Python with its default recursion limit. A future runtime with a higher limit may invalidate the historical failure control.

```sh
python3 -B -S evaluation/lineage-cost/compare.py
python3 -B -S evaluation/lineage-cost/compare.py --measure new-run.jsonl
python3 -B -S -m unittest discover -s tests -p test_long_history.py
```
