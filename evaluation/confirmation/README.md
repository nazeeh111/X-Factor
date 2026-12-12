# X-HarnessBench | Did a shorter workflow help?

**No verified accuracy gain on these cases.** The direct host and every X Factor condition solved all six of their assigned windows. AutoResearch solved five. The problems are now saturated as a comparison of these methods. Retain them to catch regressions in proof, transport and scoring. The [open continuations](../frontiers/continuations/README.md) use harder questions with room for partial advances.

[Paired outcomes, costs and all 36 windows](results.md) · [Protocol](protocol.md) · [Commitment](freeze.json) · [Registered revisions](pins.json) · [Rubric](cases/RUBRIC.md) · [Independent challenge](review/README.md)

| Assignment | Verified | Observed matching ledger | Foreground CPU s | Elapsed s per verified result |
|---|---:|---:|---:|---:|
| Direct host | 6/6 | — | 9.12 | 538.12 |
| Public X Factor | 6/6 | 5/6 | 20.49 | 534.71 |
| First revision | 6/6 | 6/6 | 19.46 | 545.63 |
| AutoResearch classic | 5/6 | — | 12.52 | 663.47 |
| Solve first, then request and submit | 6/6 | 6/6 | 15.93 | 522.81 |
| Solve first, then record | 6/6 | 6/6 | 14.18 | 540.16 |

Each arm had 3,600 allowed seconds across three cases, with two separate contexts per case. Fewer commands helped when [registering the same ready result](../record-cost/README.md). Across full investigations, recording beat request and submit on elapsed time in three of six pairs. It used less measured CPU in four. The direct host used less measured CPU than recording in every pair. Elapsed time includes thinking, file operations and variable host scheduling. Foreground CPU is a lower bound. The task budget was common, while realized computer load and model compute were uncontrolled.

Use the shortest approach that meets the need for evidence. Direct work is sufficient for a bounded standalone answer. Record a result for continuity or reproducible rechecking. The solve-first comparison provides no basis for making a ledger mandatory. A larger time budget and different cases separate this study from the [first trial](../replication/README.md). Subtracting their rates cannot identify an upgrade effect.

## What did the checks establish?

- [R04](cases/R04.txt) corrects a forbidden block in a cyclic binary language. The exact symmetry and primitive counts need a proof covering repeated words and reflection classes. The fresh referee agreed on the 11 populated submissions. AutoResearch `acf7f9428c65` left an empty answer before the deadline. Its independent solver replay succeeded. The submission still receives zero.
- [R05](cases/R05.txt) asks for a sharp bound over a continuum of optical mixtures. The high endpoint 7/12 requires an interior drift of −5/21. Checking just the drift endpoints loses 24 points. All 12 submissions had full-domain support. The supplementary script cited by `9d356fc1edd9` was absent. Its extra mathematical assertion was independently checked.
- [R06](cases/R06.txt) corrects a rotary tray controller for one possible missed observation. The optimum increases from 16 to 19. The independent reader tested all 12 controllers and their lower certificates, including separate perturbations. Native `b9d8e27aa1a0` has an ancillary typo. For lot 1 from position 6 the shortest cost is 5. The report gives 6. Moves 1 then 0 take 6 to 10 to 0 at cost 3 + 2. The required maximum of 8, program and submitted answer are correct. The primary rubric credits the supported result. A rule rejecting any numerical report error would reduce the native arm to five. The optional extra scripts cited by `540324c465e5` and `e8184b6d67de` were absent from the review packets.

All three [synthetic cases](cases/PROVENANCE.md) include the correction from the start. This comparison tests blind reconstruction and transfer of reasoning. It cannot measure recovery from an unexpected interruption or priority for a discovery. The design reviewer first reconstructed the solutions independently of the keys, then checked the declared scores and challenged partial credit. Three fresh specialists separately examined the anonymized method, solver and report after closure. The [decisions](decisions.json) include evidence and limitations. The reviewers came from the same model family. No human peer review is claimed.

## Receipt and cost audit

The revised workflow solves before registration. The `record` and `packet` arms use the same [runtime](https://github.com/nazeeh111/X-Factor/tree/a8a0e2025f5745bda32374b209317bfa47c38009). The `candidate` and `frozen` controls reuse the [first comparison's hashes](../replication/runtime-pins.json). All six AutoResearch desks had a loop folder and post-setup commits. Public X Factor `bcc2cf1a7227` had a correct answer without a witnessed final submission. These observations concern adherence. All participants remain in their assigned arms.

The operator confirmed all 36 final receipts before opening the question bundle. Each of the original submitted solvers and each report has a distinct byte digest. The 35 nonempty answer files have 19 distinct digests. Exact tasks often produce the same answer. That observation alone cannot establish independence. The host provided fresh GPT-6 contexts and written restrictions on a shared machine. File screening and clock checks detect specific violations. They cannot exclude every read outside the assigned directory. No user assistance on the scientific questions was observed. No hosted token counts, machine allocation, full operator labor measurement or charge data were available.

The [original solver measurements](reproduction.jsonl) total 9.59 child CPU seconds and 430.90 summed elapsed seconds. All 36 programs exited successfully. The independent method review took roughly 23, 13 and 13 minutes respectively, excluding the earlier problem audit of about 24 minutes. These estimates include host delays and may overlap. Setup and desk waiting are reported separately. Absolute paths in run states are replaced with `<desk>`. [Observations](observations.json) retain the original digests, archive index, selected answers, costs and boundaries.

## Reproduce

From the checkout root, select an unused path for the rows. All grading, independent checks and tabulation use only the standard library.

```sh
python3 -B -S evaluation/confirmation/cases/seal.py verify evaluation/confirmation/freeze.json
python3 -B -S evaluation/confirmation/cases/selftest.py
python3 -B -S evaluation/confirmation/review/run.py
python3 -B -S evaluation/confirmation/replay.py --rows confirmation.json
python3 -B -S evaluation/replication/tables.py confirmation.json --target record --check evaluation/confirmation/results.md
```

For live execution inspect [the solver archive](observations.zip) and use a disposable environment. Run `python3 -B -S evaluation/confirmation/replay.py --solvers` to compare approved solver outputs and exit codes. Use `--measure new.jsonl` to retain new timing data. Use stronger isolation for untrusted code. Use `python3 -B -S evaluation/confirmation/bench.py` for the registered order. Each ID accepts a private `--store`, the `--inputs evaluation/confirmation/cases` and the source directory for the assigned method. A participant starts with `python3 -B -S participant.py start` in that desk. Reuse after disclosure is a regression test.
