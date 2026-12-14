# Replaying unchanged finite searches

Three consecutive builds spent 3,517.297 of 7,176.947 total job seconds (49.0%) on six jobs for three already reproduced cube exclusions. This is the time between the first and last UTC log lines in each GitHub Actions job, truncating both timestamps to the millisecond. Adding spans across parallel jobs estimates runner occupancy. It excludes queue time and does not measure critical path, CPU or billing.

| Run on the pull request | Commit | All 13 jobs, s | Six cube jobs, s |
| --- | --- | ---: | ---: |
| [49248917217](https://github.com/nazeeh111/X-Factor/actions/runs/49248917217) | 986c5c4 | 2344.174 | 1147.871 |
| [49251187343](https://github.com/nazeeh111/X-Factor/actions/runs/49251187343) | f385a5e | 2456.287 | 1256.896 |
| [49252792873](https://github.com/nazeeh111/X-Factor/actions/runs/49252792873) | 44ef4e0 | 2376.486 | 1112.530 |

The [job timestamps and IDs](runs.json) make the calculation repeatable after hosted logs expire. Run `python3 -IBS evaluation/frontiers/validation/recheck.py --history` with the three commits present to compare the Git trees, check the measurements and exercise the decision on changed and missing proofs, different events and an actual local checkout. Omit `--history` in a shallow checkout to skip only the historical object lookup.

## When a previous computation counts

On each update of an existing pull request, [the workflow](../../../.github/workflows/check.yml) reruns the short controls, including boundary examples, negative cases, archived coverage and implementation comparisons. It skips a long search only when all the tracked proof folders on which that step depends have the same Git trees as the three observed builds, and the checkout shows no changes or extra files there. Each tree includes file names, modes and contents. The chain is [initial reduction](../cube/), [225](../cube225/), [223](../cube223/) and [221](../cube221/). Any change, even in the notes, forces that step and all downstream steps to run. A failed prerequisite fails the workflow. New results including [220](../cube220/) get their own full runs. The other evaluations continue to run.

A skipped search reuses an earlier calculation. It supplies no new evidence about a changed runner image, compiler or workflow. The original six-job time is therefore an upper bound on avoidable work under the same conditions. The ongoing controls still cost time. Every push to main, new or reopened pull request, transition to ready for review and manual workflow run performs the entire search regardless of the tree matches.
