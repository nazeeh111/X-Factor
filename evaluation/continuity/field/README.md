# Two-window covering-design study

The serial cohort tied on the scientific objective. Three workflows attempted to improve a published 75-block covering of all 98,770 triples of 85 points by 24-point blocks. Each finished with **75** as its best complete bound. Released X Factor produced the strongest incomplete family, leaving **105** triples uncovered in 74 blocks. [Frozen objective](common/OBJECTIVE.md) · [105-deficit family](serial/families/105-missing-cced6d2c.txt) · [Serial numerical grades](serial/grades.json) · [Earlier scheduling pilot](PILOT.md)

## Serial scorecard

Each deficit counts the uncovered triples in one 74-block family. Snapshot scores include candidates recovered and independently checked after the windows closed. A snapshot alone gives a deadline bound on the family’s availability. [Numerical grades and family hashes](serial/grades.json)

| Workflow | Best first-window deficit, submitted / snapshot | Best second-window deficit, submitted / snapshot | Best complete block count |
| --- | ---: | ---: | ---: |
| Direct | 161 / 153 | 108 / 108 | 75 |
| Released X Factor | 119 / 119 | 105 / 105 | 75 |
| Candidate X Factor | 119 / 119 | 110 / 110 | 75 |

The direct researcher’s 153-deficit family was recovered from the first deadline snapshot and matched the first receipt in its continuation byte for byte. The serial referee checked 14 timely submissions and 128 distinct family files counted within windows, so the latter total includes repeats across windows. [153-deficit family](serial/families/153-missing-97e15975.txt) · [Numerical grades](serial/grades.json)

## Continuation timing

| Workflow | Matching verification of best inherited snapshot family | First verified decrease from inherited snapshot deficit | First submitted decrease from inherited snapshot deficit |
| --- | ---: | ---: | ---: |
| Direct | 43.853 s (153 missing) | 182.244 s (120 missing) | 279.624 s (119 missing) |
| Released X Factor | 39.685 s (119 missing) | 131.183 s (110 missing) | 149.757 s (110 missing) |
| Candidate X Factor | 54.260 s (119 missing) | 101.357 s (110 missing) | 101.594 s (110 missing) |

Times are elapsed seconds on the recorded research-window clock. A completed hash-matched check can establish a result before its publication receipt. The trial checker returns exit code 1 for a valid incomplete family. First reads and exact subsequent mathematical use of the recovered files remain unknown. All complete-cover improvements were unobserved through the 480-second deadlines. Both framework continuations recorded zero native scientific history-reader attempts. The paired result therefore describes the workflows as used in this case. [Continuity grades](serial/continuity.json) · [Engine observations](serial/engine-usage.json)

## Method and execution

The serial cohort used five fresh GPT-6.2-Sol high-effort calls, each with 480 seconds, the same offline intake, and one local compute worker per window. Direct resumed its own first-window files. Released and candidate X Factor resumed the same state at the same work path, with 59 original files and two identical logging launchers. The coordinator ran the continuations serially in the order released, direct, candidate. The two framework paths share their first window and the direct path has its own. [Frozen protocol](sealed/PROTOCOL.md) · [Serial execution record](serial/execution-public.json)

A coordinator clock started before dispatch. The public [submission sealer](serial/trial.py) and [work and verification journal](serial/session.py) document the timed procedure. Three windows recorded finish markers and two have unknown final stop times. The referee froze numerical grades before receiving event chronology and path identities, then froze continuity grades while masked. Per-arm token use and total CPU load were unmeasured. The scheduling pilot used the same task and engine revisions and had overlapping windows, so its outcomes are reported separately. [Serial execution record](serial/execution-public.json) · [Serial blind grades](serial/grades.json) · [Pilot methods and revisions](PILOT.md)

## Independent mathematical checks after the windows

The serial witnesses at deficits 105, 108, and both 110s have no strictly improving move that changes exactly one or two points of a single block. This exhaustive check was completed after the research windows. The missing triples in each family involve 57–63 distinct points, so completing any one of these families by replacing blocks requires at least three replacement blocks. Both facts concern the pinned families. The earlier pilot’s verified replacement exclusions concern separately pinned inputs. [Serial neighborhood proof and replay](neighborhood/README.md) · [Missing-triple support evidence](serial/missing-support-independent.json) · [Pilot replacement exclusions](exclusions/README.md)

## Replay

From the repository root, run with Python 3.10 or later.

```sh
python3 -B -S evaluation/continuity/field/replay.py
```

The numerical replay checks the published incumbent, nine controls, all 11 pilot receipts, all 14 serial receipts, and the published family bytes. Those bytes include seven distinct timed pilot families and ten distinct timed serial families, the best 74-block family at every deadline, and the additional 120-deficit verification-only witness. It rechecks the four serial missing-triple supports. The detailed serial reports retain the independent grades and hashes for further boundary families. Replay of their original enumeration and the continuity event chronology relies on the masked referee’s frozen grades. [Public replay](replay.py) · [Serial grade projections and source commitments](serial/SHA256SUMS) · [120-deficit witness](serial/families/120-missing-0c2b6c27.txt)

The incumbent is by devin, via Cairn Commons, under CC BY 4.0. The trial files reproduce the graded submissions or extracted boundary witnesses from search families that reuse blocks from that design. [Incumbent data](common/incumbent.txt) · [Cairn Commons claim and source](https://cairn-commons.com/claims/C-83) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
