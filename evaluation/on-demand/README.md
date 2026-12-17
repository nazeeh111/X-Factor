# What does it cost to check one result?

[Replication on three new subjects](../repair-transfer/README.md) covers the same decisions, a mid-run interruption and a complete repeat.

**Focusing on one result brought immediate verifier calls down from 342 to 180.** All 72 assignments returned the exact requested statement and every prerequisite. All 72 also recovered the full set afterward. The focused route returned 9.3% fewer bytes than full retesting, below the [25% requirement](protocol.md). This experiment alone failed the rule for keeping the option.

A revised observation can change the justification for an answer without changing its value. We tested that case and simultaneous value corrections using the [same three public investigations](../repair/README.md). In each 20-step investigation we asked about the first finding with a prerequisite, then about the final finding. Each request started from its own copy of the old investigation and an empty solver context. The two orders used different copies. The answers were known in advance.

## The request and the rest of the work

* **Whole** reran the affected checks in the entire investigation. It calculated replacements only where needed to answer the request.
* **Target** restricted the recheck to the requested attempt and its direct and indirect prerequisites.
* **Fresh** created a second investigation for those same quantities and retained the original.

All three used full continuing requests and confirmed the result with the **same focused final read**. This isolates the scheduling effect. A comparison with no focused read at all would also change the confirmation cost. After each request we discarded solver state again, checked the rest of the ledger and required two identical full reads. After a verdict changed, the original receipt had to remain unmodified.

| Route | Correct | Immediate checks | CPU s | Wall s | Bytes returned | CPU s per request | Later checks | Later CPU s | Combined CPU s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Whole | 24/24 | 342 | 75.10 | 1,099.50 | 799,824 | 3.13 | 110 | 27.36 | 102.46 |
| Target | 24/24 | 180 | 41.05 | 625.99 | 725,596 | 1.71 | 272 | 64.25 | 105.30 |
| Fresh | 24/24 | 180 | 42.10 | 623.63 | 1,144,342 | 1.75 | 300 | 71.67 | 113.78 |

Each batch of 24 requests received 180 verified quantities including prerequisites. Against Whole, Target made fewer verifier calls on 18 pairs and tied on six, used less CPU on 22 and more on two, and returned fewer bytes on 22 and more on two. Against Fresh, Target used less CPU on 14 pairs and more on ten. On total requests and later work combined, both recheck routes used 452 calls. The full fresh recovery needed 480.

| Intervention | Whole checks | Target checks | Fresh checks | Whole output bytes | Target output bytes | Fresh output bytes |
|---|---:|---:|---:|---:|---:|---:|
| Reformat all inputs | 240 | 90 | 90 | 149,352 | 88,474 | 572,180 |
| Correct two inputs | 102 | 90 | 90 | 650,472 | 637,122 | 572,162 |

**Value corrections dominate output.** Both reuse routes needed 58 replacement submissions, including exactly the same 22,162 submitted bytes. The small first requests used 34 versus 152 checks and 123,416 versus 176,852 output bytes for Target and Whole. For the last request, spanning 10–16 quantities, the comparison was 146 versus 190 checks and 602,180 versus 622,972 bytes. A first answer and the full recovery can favor different methods.

Initial setup for all three fields cost 13.23 CPU seconds, 190.68 elapsed seconds and 60 checks. The times in the first table include child CPU, exclude interpreter startup and use the request boundaries in the [driver](demand.py). Total times including the preservation checks outside those boundaries were 102.53, 105.37 and 113.85 CPU seconds respectively. The shared Mac was heavily loaded. Differences among the two repeat measurements and the two requests per investigation are correlated. There were no model calls. JSON output bytes do not identify inference tokens, human time or billing.

## Replay

The [second calculation](report.py) builds ancestor sets forwards and independently determines which old verdicts survive. It checks both reads against the answers from [two implementations](../repair/README.md#what-was-blind), both sets of verifier calls, all proposed counts and the full cost. The [negative controls](adverse.py) include an interrupted trial, a dropped check, a swapped assignment and the wrong final answer. Check the archived [147 records](trials.jsonl) from the repository root.

```sh
python3 -IBS evaluation/on-demand/report.py
python3 -IBS evaluation/on-demand/adverse.py
```

The SHA-256 of the raw record is `6b37a28c399d89f38550d8ef2189ecf0724f3c65e70880a2a7fde6087ca6805d`. To repeat with the original runtime and [order](order.json), use a checkout with the corresponding Git history.

```sh
work="$(mktemp -d)"
git archive d2783bb2bcaf8a4a69765ddf66e7c8aace4d694e | tar -xC "$work"
(
  set -e
  cd "$work"
  shasum -a 256 -c evaluation/on-demand/runtime.sha256
  python3 -IBS evaluation/on-demand/demand.py repeat.jsonl
)
python3 -IBS evaluation/on-demand/report.py "$work/repeat.jsonl"
```

The application tests also cover unavailable inputs, a shared or withdrawn premise, changed assumptions, conflicting references, rechecks of unchanged evidence, malformed or cyclic edges and a deep chain. Source comparisons outside the proof can still bear on the result. A shortened trace must retain them.

## Follow-up with incremental requests

The [second protocol](wire.md) held all 72 assignments fixed. The host used `--changes` and reconstructed each request before continuing. Each arm paid for its own final confirmation. After answering, we also obtained the other view of the same proof and required the extracted statements and their links to agree.

All 72 answers and all 72 full recoveries passed. The 47.4% reduction in immediate checks passed the check-count criterion. The **23.15%** byte reduction missed the other criterion again. The first comparison used a focused confirmation for both arms. At the same confirmation scope, changing the transport alone raised the measured byte saving to 13.14%.

| Immediate work | Whole | Target | Fresh |
|---|---:|---:|---:|
| Checker calls | 342 | 180 | 180 |
| CPU seconds | 67.50 | 36.43 | 38.41 |
| Elapsed seconds | 1,048.09 | 579.90 | 603.05 |
| Bytes returned | 638,238 | 490,516 | 494,754 |
| Later CPU seconds | 24.73 | 56.65 | 65.48 |
| CPU including later work and diagnostic | 92.50 | 93.40 | 104.18 |

For immediate CPU, Target won 20 pairs and lost four against Whole. It won 14 and lost ten against Fresh. On output it won 22 and lost two against Whole. Against Fresh it won twelve and lost twelve. Fresh had less to send after the two substantive edits, at 247,374 bytes versus 402,162 with Target. Target's largest savings against Whole came from edits to file formatting, at 88,354 versus 208,948 bytes. Both methods still have to recheck a changed file.

| Confirmation for Whole and Target | Incremental requests | Full requests, calculated from reconstructed messages |
|---|---:|---:|
| Full and focused respectively | 23.15% | 16.92% |
| Both focused | 13.14% | 9.28% |
| Both full | 21.34% | 15.60% |

Whole returned 140,200 bytes in retests, 159,722 in confirmation and 338,316 from the remaining commands. Target used 65,844, 86,226 and 338,446. Repeating the same input information on every continuing request would have added 234,840 bytes to each route. Keeping a complete investigation current cost nearly the same CPU on Whole and Target. These figures support separate reporting of a quick answer and complete recovery. We retain whole-ledger rechecking as the default.

The [raw log](wire.jsonl) has SHA-256 `58b7b4cc1eeccb03c5dbfb4a986b4a14dc061ade6fa78801c0fc4ce851c19029`. [Replay](traffic.py) checks the original answer digests, every checker invocation, the command totals and costs including the diagnostic read. The earlier [initial comparison](#the-request-and-the-rest-of-the-work) remains separate.

```sh
python3 -IBS evaluation/on-demand/traffic.py
work="$(mktemp -d)"
git archive f9f6eeaad75569aff62e3e0725ff9dd6ba67e531 | tar -xC "$work"
(
  set -e
  cd "$work"
  shasum -a 256 -c evaluation/on-demand/wire.sha256
  python3 -IBS evaluation/on-demand/wire.py repeat.jsonl
)
python3 -IBS evaluation/on-demand/traffic.py "$work/repeat.jsonl"
```
