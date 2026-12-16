# How much of the skill did the operator need?

We adopted the [141-token skill](../frontiers/limits/short.md) after both versions passed all six assigned project sessions. It removes **433 of 574 tokens** from the instructions loaded with the skill. Command details remain in [the reference](../../CLI.md). The result supports a smaller initial prompt. It does not establish a general time or discovery advantage.

## Decision

The [scientific comparison](../frontiers/limits/results.md) held the engine fixed. Both arms produced a qualifying result in four of six assignments at 900 seconds and five of six at closure. Neither lost a qualifying result within a field relative to the other on either reading. Neither had a central error. Short had two top grades versus three with the full text. This matters even though the [registered minimum](../frontiers/limits/protocol.md) used qualifying progress.

The [project test](protocol.md) then paired three requests twice, reversing the second block. The same local registration exposed the skill and the same commands. Each assignment required an isolated one-round ledger, a selective correction in another ledger, and an untouched open request in a third. These are public compatibility tests, separate from discovery.

| Project change | Required rechecks | Full text, elapsed s | Short text, elapsed s |
|---|---|---:|---:|
| Damaged proof | 2 | 594.61, 378.95 | 511.63, 371.52 |
| New packaging of the original proof | 3 and 5 | 726.77, 648.04 | 785.47, 658.16 |
| Missing proof | None | 657.61, 427.65 | 414.03, 477.58 |
| All six sessions | Six recorded rechecks | **3,433.62** | **3,218.39** |

Every [operator receipt](runs.jsonl) correctly distinguished the partial numerical check from a full proof, named the surviving conditions and preserved the original submissions and issued request. We compared the saved states to their pretrial digests. The short text was faster in three of the six pairs. In slot 9 the original skill's operator encountered two cleanup failures using a project-local temporary directory. The ordinary system temporary location worked. The elapsed time includes that recovery. The counts above cover committed rechecks only. Host contention, scheduling and startup affect these times. No provider token, human effort or total CPU estimate is available.

## Check the decision

Run `python3 -IBS evaluation/skill-transfer/report.py` in the repository. It checks the archived rows against their digest, verifies the schedule, recomputes the operational checks from the reported fields and tests the threshold against both sets of scientific grades. The published records omit private workspace paths and the open request IDs. Only repeating the exercise can directly test a new installation. The [counting method](../frontiers/limits/operation.md#visible-instruction-cost) separates supplied instructions from actual model use.

To repeat slot 1, use a full checkout containing the [fixture revision](https://github.com/nazeeh111/Project-Z/tree/2bfce3e3f3eedb8833579fa2be9596a6b61977b8), Python 3.10+ and C++17. The exercise uses local Git archives and checks for changes to the fixture code and data. Use the archived installation before the Project Z rename so both operators see the original skill name. Choose a new slot directory for each assignment.

```sh
work="$(mktemp -d)"
git clone --quiet --no-checkout . "$work/replay"
git -C "$work/replay" switch --detach 5c8faf217d712ba026177cdcb50b07ef51a4ac97
B="$work/replay/evaluation/skill-transfer"
python3 -IBS "$B/exercise.py" prepare "$work/desk" 1
python3 -IBS "$B/exercise.py" open "$work/desk" 1
```

Give the path printed by `open` to a fresh operator using the [frozen request](protocol.md). Keep the parent folder, grading code and results outside their access. On return run `python3 -IBS "$B/exercise.py" score "$work/desk" 1`. Use the same slot number for all three commands. Repeat for slots 2 to 12 to run the full comparison.
