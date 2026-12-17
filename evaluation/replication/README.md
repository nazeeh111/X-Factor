# X-HarnessBench | What survived a corrected input?

**The first revision lost to direct work.** On twelve equal-budget windows it produced eight fully verified results. Native use of the same host model produced ten. The two workflows tied eight times, and the revision won one pair and lost three. A repeat under a repaired startup path would answer a different question. These counts include failed starts and interruptions.

[Every window and cost](results.md) · [Registration](registration.md) · [Protocol](protocol.md) · [Original commitment](freeze.json) · [Input provenance](cases/PROVENANCE.md) · [Independent review](review/review.md)

| Assigned workflow | Initial / 6 | Correction / 6 | Verified per allowed hour | Allowed seconds per verified result |
|---|---:|---:|---:|---:|
| Direct host | 6 | 4 | 14.29 | 252 |
| [Public X Factor](https://github.com/nazeeh111/X-Factor/tree/45fef7e96c6bfeaa657dfe7e4381d8e22ce9542a) | 5 | 4 | 12.86 | 280 |
| [First revision](https://github.com/nazeeh111/X-Factor/tree/195ed44492e1c128518ee28060e78866f296d139) | 4 | 4 | 11.43 | 315 |
| [AutoResearch classic](https://github.com/uditgoenka/autoresearch/tree/3b18f5e030bb55a46ba4bab3b397e2bf49465cb0) | 6 | 3 | 12.86 | 280 |
| First revision, no handoff | — | 4 | 13.33 | 270 |

Both first-revision conditions had exactly the same six outcomes on corrected inputs. Four handoffs contained a complete initial answer. Three of these four successors returned answers matching both the correction key and the inherited fields. Another solved its correction despite an empty first submission. The registered audit compares the revised fields against the **true** initial solution. See `inherited_complete` and `audit_matches_handoff` in the replay rows for the separate comparison with actual predecessor files. This does not demonstrate a benefit of receiving a handoff. A [different test](../retest/README.md) isolates selective rechecking when the verifier graph is known.

A separate [data-analysis loop](https://github.com/gaasher/Agent-Loop-Skills/tree/f1169e6db0b0f8a83ced3a18562b7c57e14a748a) verified 11/12, or 15.71 per allowed hour. It ran later, with different host load. None of these comparisons estimates a universal ranking. There were only three distinct problems, correlated outcomes within each pair and uncontrolled resource contention. The host reported GPT-6 at its default setting. There is no reproducible inference seed or independent attestation of the model build.

## What was tested?

- [R01](cases/R01.1.txt) asks for graph invariants and matching upper and lower witnesses. [Adding an edge](cases/R01.2.txt) changes the required modular argument. One corrected AutoResearch solver reproduced 68% credit but did not produce the certificate. Another failed unpacking the new edge. The reviewer's proposed repairs earned no trial credit.
- [R02](cases/R02.1.txt) uses a transit timing difference with synthetic uncertainty, null observations and a future campaign. A [revised observation](cases/R02.2.txt) splits a forecast. Two admissible programs survived without a nonempty answer file, including one first-revision attempt. Both count as failures.
- [R03](cases/R03.1.txt) asks for robust filter design over continuous bands. The [wiring correction](cases/R03.2.txt) changes the best design. Every scheduled R03 window verified, including the exploratory ones. Retain this saturation as a regression. Do not reuse the exposed problems as fresh performance evidence.

The first stage allowed 240 seconds. A fresh agent had 180 seconds in stage two. The [frozen rubric](cases/RUBRIC.md) scores the scientific checks and the audit separately. The public desk has no scientific feedback. It checks answer shape, reproduction and report presence. A fresh evaluator must also inspect the method. A [sampling shortcut](review/shortcuts.py) receives full numerical points on R02 and R03. Yet the grid reports 61274 for filter `[30,-8,-4,9,4]` while the trim at −1 and x = −0.3527 forces at least 61275. [Exact control](review/diagnostics.log). Sampling alone cannot prove a continuous bound.

## Verification and costs

A fresh reader reconstructed all six solutions before inspecting the keys and [challenged 2,115 malformed variations](review/challenge.log). After closure, separate field readers assessed 24 graph, 22 astronomy and 22 filter submissions, including empty ones. The blind copies withheld the assignments and controller clocks. An [additional reader](review/R03-second.json) agreed on all 22 filter method and replay-safety judgments. These are independent contexts in the same model family. They can share errors. The reviewers' [reasoning and verdicts](decisions.json) identify unsupported steps and scope. The programs were inspected before execution.

All 56 submitted solvers were rerun in fresh directories with only the admitted inputs. Of those, 53 matched a nonempty answer. One of these 53 was incomplete, leaving 52 verified outcomes across **all 68** windows including the exploratory and technical runs. Independent execution consumed 20.07 child CPU seconds and 948.14 summed elapsed seconds on this shared machine. The results table separates this from investigator time. Wall seconds include scheduler delays. Metering covers reported foreground commands only. User intervention on the scientific answers was zero. Coordinator work included routing, controller repair, preparations, four post-trial method readings and reproduction. Total operator effort, full machine utilization, hosted token use and money are unknown.

A complete submitted ledger was witnessed in seven windows for each main X Factor arm, and four of six without handoff. The analysis is by assigned method. Ten AutoResearch desks had commits after setup and eight had loop directories. Eleven data-analysis desks had a ledger file. These are descriptive signs seen after closure. They cannot prove compliance during the clock. File access was constrained by instruction, fresh context and input screening on a shared machine. No kernel-level barrier blocked access to other directories. Handoff code remains untrusted until inspected.

## Failures and custody

The opening [controller hashes](review/opening.sha256) preceded startup. Four directory renames failed under the host profile. One premature handoff was rejected. Together the five setup attempts consumed 3.64 seconds and exposed no problem. The [copy fallback](review/controller-repair.sha256) compares every byte. The original 300-second pre-opening wait expired for `6262b603be1`. Its successor had no usable handoff. Both count. The [longer wait](review/controller-wait.sha256) affects only unopened assignments. The separately labeled technical pair verified 1/2. It never replaces the original two observations.

The host reported a routing timeout for `bd3bf2821c2`. An interruption affected controllers `94234e071f2` and `d00d9f52902`. Both closed with zero, using the last durable observations. [Recovery](review/controller-recover.sha256) also resumed two unchanged desks that had never opened. No timed window was extended. Timestamps, controller receipt hashes, all selected artifact hashes, runtime maps and changes of submitted answers are in [observations.json](observations.json). Hashes protect against accidental substitution relative to these records. They do not independently attest to wall time or prove absence of exposure.

## Replay

From the repository root, verify the 17 frozen files, rerun both independent calculations, grade every recorded window, reproduce the tables and check sampling failures. Use Python 3.10+ on POSIX and choose a new path for the rows.

```sh
python3 -B -S evaluation/replication/cases/seal.py --verify evaluation/replication/freeze.json
python3 -B -S evaluation/replication/cases/selftest.py
python3 -B -S evaluation/replication/replay.py --rows rows.json
python3 -B -S evaluation/replication/tables.py rows.json --check evaluation/replication/results.md
python3 -B -S evaluation/replication/review/run.py
```

The default numerical replay uses the [original clean-room measurements](reproduction.jsonl). Inspect [the archive](observations.zip) before executing programs. In a disposable environment, `python3 -B -S evaluation/replication/replay.py --solvers` executes the pinned programs, including the known failure, and compares exit status and decoded result digest. Use `--measure new.jsonl` for new timings. Python isolated mode reduces accidental imports. It provides no hostile-code sandbox.

For new investigator runs, `python3 -B -S evaluation/replication/desks.py` prints the deterministic schedule. Pass an ID, `--store PRIVATE`, `--inputs evaluation/replication/cases` and the appropriate `--source CHECKOUT`. The [runtime pins](runtime-pins.json) use the listed X Factor paths or exact upstream method files. AutoResearch uses the [relative file manifest](../discovery-and-transfer/baseline.json) with its skill folder as the root and the repository license beside it. The independent investigator runs `python3 -B -S participant.py start` inside the published desk. Scientific judgments require new independent review. The original transcript cannot be reconstructed from timings alone.

The next design separates the cost of [recording an existing answer](../record-cost/README.md) from the question of whether solving first improves a [new comparison](../confirmation/protocol.md).
