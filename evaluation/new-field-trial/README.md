# Interrupted two-model research comparison

Strong direct research, frozen X Factor, and the candidate **tied on every preregistered scientific endpoint in both phases**. All three recovered every plan value, the four intervention decisions, and the three bulletin judgments. All reproduced the starting results before applying either correction and supplied quantitative explanations. The exact grader found zero wrong or missing registered answers, and review found no material scientific errors in the reports. The preregistered scientific-advantage rule was unmet. [Protocol](PROTOCOL.md) · [Dispatch](DISPATCH.md) · [Grades](grades.json)

The timing correction changes the habitat recommendation from H4 to H0. The conductance correction changes the hydraulic recommendation from Q6 to Q3. Q6's score remains 11.611853131690 because its explicit replacement sets AD to 7 in both models. Five competitors improve past it, moving it from first to sixth. [Exact findings](FINDINGS.md) · [Delayed bulletin](BULLETIN.md)

## Time to publish

All times below are seconds. The first complete seal measures when all registered answers were first available in an accepted snapshot. The final seal includes the finished report and its supporting work.

| Method | Phase 1 first complete | Phase 1 final | Phase 2 first complete | Phase 2 final | Both phases first complete, summed | Both phases final, summed | Metered CPU, summed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Strong direct | 84.226 | 84.226 | 106.361 | 106.361 | 190.587 | 190.587 | 0.4607 |
| Frozen X Factor | 33.087 | 84.463 | 59.286 | 69.203 | 92.373 | 153.666 | 0.1661 |
| Candidate X Factor | 45.494 | 152.974 | 38.905 | 107.119 | 84.399 | 260.093 | 3.5194 |

The candidate had the earliest first complete return checkpoint and the longest summed time to final seals. Direct published one checkpoint per phase, with the final report already included. Differences in checkpoint cadence, staggered dispatch, and one investigator per arm per phase limit interpretation of the timing. First access through last seal, including orchestration gaps, took approximately 214 seconds for direct, 288 for frozen, and 394 for candidate. Those gaps came from slot availability and the preregistered handoff order. CPU totals cover metered local child processes only. The host supplied no investigator token counts. Each desk used the inherited caller model and tools, with one active compute worker and no separately billed inference. All six sessions sealed on time with no user questions or intervening corrections beyond the scheduled bulletin. [Checkpoint receipts and CPU logs](records) · [Pinned builds](assignment.json)

## What the workflows did

- **Direct** had the same scientific data and local tooling, including permission to write verifiers, control cases and persistent evidence. Its return investigator reused the carried rational solver, reproduced the original exact tables and used a separate transient-state habitat computation and hydraulic Jacobi iteration. The latter agreed on scores within 1.63e-12. [Direct report](records/U65/2/REPORT.md)
- **Frozen** reused its exact solver and diagnostic routines. Its return checked integer propagation with different calendar indexing and exact edge-flux balance. It recorded both findings in the native run without a configured verifier. [Frozen report](records/B79/2/REPORT.md)
- **Candidate** reused exact code and checked the baseline against the inherited native certificate. It independently checked the amended tables with integer mass propagation and weighted forest enumeration. Its first complete return checkpoint already contained the corrected answer and executable replay, before a linked amended native run appeared. The final run linked the previously checked attempt to the revised scope and verified the result with four registered controls. The controls rejected an unshifted habitat table, a stale rank claim, and an incorrect rescaling of Q6's invariant score. Phase one also passed four native controls. The recorded verified amendment and controlled rejection are software mechanisms. The observed earlier return checkpoint preceded the amendment and cannot be attributed to that later mechanism. [Candidate report](records/S24/2/REPORT.md) · [Checkpoint order](records/S24/2/checkpoint-history.json) · [Linked amendment](records/S24/2/amendment-link.json)

The trial uses two synthetic cases and one matched triplet per phase. Both problems reached the endpoint ceiling. The evidence supports recovery of the correct scientific decisions under this interruption and distinguishes automatic verifier use from standalone verification. It does not establish that the candidate produces better scientific results or faster final work across other investigations.

## Replay

Run from the repository root with Python 3.10+ and the standard library.

```sh
python3 -B evaluation/new-field-trial/replay.py
```

The [first-complete archive](early-checkpoints/manifest.json) separately preserves the actual earliest complete numerical answer for each arm and phase, with its original receipt and answer/report digest commitments unchanged. Its scientific code comes from that same sealed snapshot; identical files refer to the final archive by digest. All six early answers and their contemporaneous code replay successfully. Frozen and candidate phase one had no report at that checkpoint; the other four had a report. These checks establish numerical completeness and runnable scientific support, not final-report completeness or a causal timing advantage. Native run state, submission wrappers and other excluded files are listed as omissions; this archive does not replay early native acceptance. Digests newly recorded for support code identify the retained snapshot files and are not preregistered commitments. Run this check alone with:

```sh
python3 -B evaluation/new-field-trial/replay_early.py
```

The frozen checkout had the same tracked tree as [the prior public release](https://github.com/nazeeh111/X-Factor/commit/81be9457d232c2f18618d2c8e0fd7de3b159e8b3). The default command rebuilds the exact keys independently, regenerates all six scientific submissions from their retained code in fresh temporary desks, and compares against the archived grades. It needs no Git revision lookup. Add `--native-controls` to replay its two registered control suites. These controls exercise the current checkout. The [dispatch runtime](https://github.com/nazeeh111/X-Factor/tree/45fef7e96c6bfeaa657dfe7e4381d8e22ce9542a/evaluation/new-field-trial) remains in the historical revision. From this directory, `shasum -a 256 -c preregistered.sha256` verifies the preregistered material. The published native states and amendment packets use a `<checkout>/` marker in place of absolute paths. The publication manifest preserves the sealed SHA-256 of each changed file and the SHA-256 of its portable derivative. The raw originals remain only in the local ignored desks. The default replay checks the derivative hashes, the retained checkpoint commitments, and the scientific results. Phase-two desk transport itself relocated the previous desk prefix in one native state file per native arm. [Archive](records) · [Publication manifest](publication.json) · [Grader](oracle.py) · [Independent cross-check](crosscheck.py)
