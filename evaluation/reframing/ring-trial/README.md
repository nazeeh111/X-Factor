# Which scanner reading identifies a calibration mask?

Two fresh research sessions audited the same proposed calibration templates. A 16-sector ring can be rotated or flipped, and a single feasible template is insufficient evidence of unique identification. Each participant received the same [brief](brief.md), a Python workspace, and three minutes. The [scoring protocol](protocol.md) was frozen before dispatch.

Both solvers enumerated 8,008 possible six-sector masks. Mask A admits three inequivalent templates with exactly the supplied pair counts. Counting occupied triples shaped like sectors 0, 1 and 4 gives readings 1, 2 and 0 in the specified class order. That one scan distinguishes all three. Mask B already has a single class. Releasing it requires no further measurement.

| Instructions | Correct endpoints | Dispatch to complete handoff |
| --- | ---: | ---: |
| Use the strongest applicable method and independently check the result | 4/4 | 47.731 s |
| Same, plus a conditional suggestion to probe a blocking assumption | 4/4 | 44.940 s |

The [baseline report](slate/report.md) describes an independent bit-mask and cyclic-gap check. The [conditional report](amber/report.md) uses cyclic-gap compositions as a second derivation. Both gave the correct release decisions and identified why another pair measurement could leave the ambiguity unresolved. The added instruction produced no observed scientific gain on these cases. The tasks come from one synthetic instance family. Timing has one observation per arm, includes dispatch and file delivery, and excludes retrospective grading. The participants ran sequentially on a shared host. Token usage and model CPU were unavailable.

Run `python3 -B -S evaluation/reframing/ring-trial/replay.py` from the repository root. The grader reconstructs the answers by rotating and reflecting bit patterns, rejects a plausible answer that omits one class, and reruns each delivered solver in a clean directory. [Dispatch receipts and scores](results.json)
