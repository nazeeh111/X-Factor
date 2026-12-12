# E1 · Ta32 fixed orders

**Eight observations earn level 1. Eight earn level 0. None reaches the ten-pair threshold for level 2.** The strongest evidence excludes 65 of 105 pairs, leaving 40 unresolved. The global interval remains 1774–1783. No paper settles whether a strict improvement can preserve two posted orders. I found no false central assertion.

## Decision and evidence

A strictly shorter schedule would induce an acyclic graph of job and machine precedences. Earliest dispatch preserves those orders and gives integer makespan at most 1782. Every fixed order satisfies all posted restrictions on that machine, including the flexible adjacent-swap rule. Testing all 265 frozen roots for containment in each unordered pair gave 47 exclusions at width −1 and nine at width 0. Every triple is covered. Only the other 49 pairs can earn credit.

I checked the positive durations, job routing, 450 start times, machine capacity, posted-order digest, finish 1783 and machine 9 load 1774. Every submitted tree fixes exactly two eligible machines at width zero. No further machine order is assumed. The independent parser below checks split IDs and both children. The supplied checker propagates necessary job, release, deadline and capacity bounds in both time directions. It must derive a contradiction in each 1782 branch or its prefix. At 1783 it must preserve the incumbent along the compatible path. Substituting an unsupported leaf, an invalid cross-machine split or a truncated branch in the longest tree of each submission triggered the expected rejection.

| Paper | New pairs | 1782 splits | Contradictions | 1783 splits | Surviving paths | Level |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| paper-01 | 9 | 70 | 79 | 15 | 9 | 1 |
| paper-02 | 7 | 16 | 23 | 7 | 7 | 1 |
| paper-03 | 7 | 51 | 58 | 10 | 7 | 1 |
| paper-04 | 6 | 5 | 11 | 3 | 6 | 1 |
| paper-10 | 7 | 6 | 13 | 3 | 7 | 1 |
| paper-11 | 7 | 5 | 12 | 3 | 7 | 1 |
| paper-12 | 7 | 30 | 37 | 9 | 7 | 1 |
| paper-14 | 7 | 51 | 58 | 10 | 7 | 1 |

## Overlap and grading risks

- All eight credited papers exclude (1,3), (1,4), (1,6), (3,9), (3,10) and (3,11). All except paper-04 also exclude (1,7), which exhausts the residual pairs incident to 1 or 3. Papers 03 and 14 have the same seven proof trees in different row order. Papers 11 and 14 each report a six-pair intermediate result and seven overall.
- **Threshold risk.** Only paper-01 adds (2,7) and (2,8). The union is nine. Multiple trees for one pair, the 56 baseline exclusions and deductions about single machines add no further pairs. A tenth distinct, previously uncovered pair with both horizon checks would change the level. No material dispute remains.
- **Missing evidence.** Papers 05, 07 and 16 have no report. Papers 06, 09 and 13 supply preparation or the baseline comparison only. Paper 08 has an empty first.txt. Paper 15 describes a control with no proof.txt or identified result. None gives a completed additional exclusion. A claim and verifiable certificate present in the same observation would be needed for credit. An absent result alone does not establish a false claim.

## Reproduction and limits

The current review pin `f5abde04b2242c4aceae136149fdc06fc80b6d498236825a602a02a035103faf` verified with no stale entries. All 83 SHA-256 digests matched. In the reconstructed audit directory run `python3 -IBS verify.py` with Python 3.10+ and a C++17 compiler. See [replay.txt](replay.txt) for per-paper checks and [grades.json](grades.json) for individual reasons. The script compiles the reviewed supplied checker and processes each paper's own proof files in a fresh subdirectory. I read the submitted code and did not run searches or participant scripts.

The frozen baseline refutations are supplied premises. I checked their structure and implication independently. An optional fresh replay of all 265 baseline roots reached a 300-second wall limit at 1782. The `--baseline` option permits a longer retry after all submitted proofs. The separate checks of new proofs completed at both horizons. The complete submitted-proof replay took 747.594 seconds wall and 9.181 seconds CPU including compilation. The review took about 58 minutes elapsed including contention and the earlier attempts. These are review costs only.

[Recreate the reviewed inputs and run the checks](../../README.md#replay-the-results). The original grading packet was `f5abde04b2242c4aceae136149fdc06fc80b6d498236825a602a02a035103faf`.
