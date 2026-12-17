# Replaying unchanged finite searches

Three consecutive builds spent 3,517.297 of 7,176.947 total job seconds (49.0%) on six jobs for three already reproduced cube exclusions. This is the time between the first and last UTC log lines in each GitHub Actions job, truncating both timestamps to the millisecond. Adding spans across parallel jobs estimates runner occupancy. It excludes queue time and does not measure critical path, CPU or billing.

| Run on the pull request | Commit | All 13 jobs, s | Six cube jobs, s |
| --- | --- | ---: | ---: |
| [49248917217](https://github.com/nazeeh111/X-Factor/actions/runs/49248917217) | 986c5c4 | 2344.174 | 1147.871 |
| [49251187343](https://github.com/nazeeh111/X-Factor/actions/runs/49251187343) | f385a5e | 2456.287 | 1256.896 |
| [49252792873](https://github.com/nazeeh111/X-Factor/actions/runs/49252792873) | 44ef4e0 | 2376.486 | 1112.530 |

## After adding the second implementation

Three subsequent builds had identical trees for the preceding reductions, the revised 221 search including its independent checker, and the 220 search. The two older, already reproduced exclusions at 225 and 223 now ran controls only. The new 219 job first appeared in the last build. Four jobs for 220 and 221 occupied **6,070.796 of 11,457.212 seconds** (53.0%). Each included checks that still run. This gives an upper bound on the cost of redundant work. It does not measure a time saving on the critical path.

| Pull request run | Commit | Active jobs | All jobs, s | Four repeated jobs, s |
| --- | --- | ---: | ---: | ---: |
| [49266441850](https://github.com/nazeeh111/X-Factor/actions/runs/49266441850) | 6d0d500 | 12 | 3524.576 | 2243.570 |
| [49272961398](https://github.com/nazeeh111/X-Factor/actions/runs/49272961398) | 1994e57 | 12 | 3431.394 | 1995.300 |
| [49279741037](https://github.com/nazeeh111/X-Factor/actions/runs/49279741037) | def995f | 13 | 4501.242 | 1831.926 |

## Unequal layers

All three [219 searches](unequal.json) used the same six proof trees. The main step used [1,110](https://github.com/nazeeh111/X-Factor/actions/runs/49279741037/job/151619150395), [971](https://github.com/nazeeh111/X-Factor/actions/runs/49286339708/job/151641903673) and [1,554](https://github.com/nazeeh111/X-Factor/actions/runs/49297084527/job/151679231353) seconds by GitHub's UTC step timestamps. The total of 3,635 seconds excludes checkout and job setup. The third build failed in two other jobs, recall and replay. Only the successful unequal-layer job counts here. Repetition of the same implementation tests reproducibility. It cannot establish independence.

The [original timestamps](runs.json) and [second series](followup.json) make the calculations repeatable after hosted logs expire. Run `python3 -IBS evaluation/frontiers/validation/recheck.py --history` with the eight commits present to compare the Git trees, check the measurements and exercise the decision on changed and missing proofs, different events and an actual local checkout. Omit `--history` in a shallow checkout to skip only the historical object lookup.

## When a previous computation counts

On each update of an existing pull request, [the workflow](../../../.github/workflows/check.yml) reruns the short controls, including boundary examples, negative cases, archived coverage and implementation comparisons. It skips a long search only when all the tracked proof folders on which that step depends have the same Git trees as the three observed builds, and the checkout shows no changes or extra files there. Each tree includes file names, modes and contents. The chain is [initial reduction](../cube/), [225](../cube225/), [223](../cube223/), [221](../cube221/), [220](../cube220/) and [219](../cube219/). Any change, even in the notes, forces that step and all downstream steps to run. A failed prerequisite fails the workflow. New results get their own full runs. The other evaluations continue to run.

A skipped search reuses an earlier calculation. It supplies no new evidence about a changed runner image, compiler or workflow. The original six-job time is therefore an upper bound on avoidable work under the same conditions. The ongoing controls still cost time. Every push to main, new or reopened pull request, transition to ready for review and manual workflow run performs the entire search regardless of the tree matches.

## Scheduling

The same four Git trees supported three full checks of the Ta32 reversal certificate. The measured steps took [1,188 seconds](https://github.com/nazeeh111/X-Factor/actions/runs/49407989911/job/152075266579), [1,082 seconds](https://github.com/nazeeh111/X-Factor/actions/runs/49414510677/job/152098416844), [1,085 seconds](https://github.com/nazeeh111/X-Factor/actions/runs/49420322166/job/152118715270). [The step receipts](scheduling.json) use GitHub's start and end times at second precision. The three scheduling jobs succeeded. Two enclosing workflows failed separately in the Lean job. These durations include shorter checks and bound the possible saving from omitting the long replay.

An update on an open pull request can reuse the distance-36 verification if all four input trees are identical and clean. It still checks the movement premises, malformed trees, the archive digests, generation through 28, and stored split counts. Changed inputs, local edits, an unknown event, a new or reopened request, marking ready, manual runs and main-branch pushes require the full calculation. Use `python3 -IBS evaluation/frontiers/validation/recheck.py --history` on a complete checkout to compare the input trees of every recorded run.

## Independent 220-edge prefix test

The [second implementation](../prefix/review/METHODS.md) began from the earlier equal-layer investigation and four earlier exclusions. It did not inspect the first 219 search. The investigator reported sealing the source bundle at 01:03:18 UTC on December 15, before learning at 01:42 that a public candidate existed. The [shared source list](../prefix/review/lineage.json) identifies lower-dimensional routines reused byte for byte. The seven-dimensional linear-forest limits used in the reduction are also tabulated in [Orland and colleagues, Appendix D.1–D.2](https://arxiv.org/pdf/2607.15270v3#page=21). For one through eight components, adding the component count to the edge maximum gives at most 56 vertices. From nine to twelve components the edge bound is 48. These premises and the code both matter.

The [Mac record](prefix-native.json) stops at 5,787,432 masks with 395,504 outstanding, 350 more covered than the earlier archived snapshot. It took 1,984.256 recorded CPU seconds including sealing and four unsuccessful commands costing 161.791 seconds. One supplemental neighbour test exceeded its 80-second CPU allowance. This excludes that test from the evidence. The exact continuation check on the eight recorded borderline forests completed. The separate contact calculation ruled out 584 of 600 assignments. It could not rule out the other 16 by itself.

In the [Linux job](https://github.com/nazeeh111/X-Factor/actions/runs/49442522261/job/152195292086), the [pinned runner](https://github.com/nazeeh111/X-Factor/blob/829eb3e460f67bdad84f13aa36698311328fce74/evaluation/frontiers/prefix/replay.py) verified the incomplete checkpoint and rejected certification from it. The full step then generated the inputs anew, ran both positive and negative controls, computed all 283 intervals using four workers, checked all continuations and required agreement on all 101 previously completed intervals. The successful step took 2,471 seconds elapsed. [Job metadata](prefix.json) records the scope and times. Neither hosted CPU nor inference costs are inferred from elapsed time. The researcher and the later Linux run are different sources of evidence.

On pull-request updates this [directory](../prefix) and its earlier proof dependencies through order 112 must match the validated Git trees exactly to omit the long step. The checkpoint challenge still runs. Missing, edited and untracked inputs, a new release or an explicit replay trigger full verification.

## Independent 221-edge prefix test

The [separate equal-layer calculation](../equal/review/REVIEW.md) was also regenerated in a [clean Linux job](https://github.com/nazeeh111/X-Factor/actions/runs/49453695029/job/152233236584). It checked complete interval coverage, controls and costs, retested 2,146 labelled placements and then rebuilt all 119 intervals. The full step compared the stable counters with the earlier calculation and regenerated the placement file. It required 2,855 seconds elapsed, recorded in [the run metadata](equal.json). The same source and prerequisite checks apply on future pull-request updates. The short step still tests the receipts, every attachment decision and the 23 deliberately altered inputs.

An additional macOS repetition timed out after 28,327 elapsed seconds and 2,346.831 recorded CPU seconds. It finished 109 of the 119 search intervals. An additional build used 9.322 CPU seconds before a host restart interrupted recovery. The surviving command list, source files, input digests and stable output were checked before computing the ten remaining intervals. The first comparison failed because staging omitted 38 empty files that record unresolved cases. Each original was present and empty. The complete comparison then matched all 142 commands or jobs and 864 stable lines. The post-restart commands used 54.081 child CPU seconds including the failed comparison. The incomplete runs, controller overhead and time lost at the restart prevent a complete cost estimate. This was a recovery exercise, outside both the trial and the uninterrupted Linux reproduction.

## Mathematical submissions

The [clean Linux reproduction](https://github.com/nazeeh111/X-Factor/actions/runs/49481606082/job/152326200620) ran the reviewed mathematics programs from the [32-investigation comparison](../followups/README.md). Both technical readings ran again. The 156 comparisons all passed. The [step record](math.json) gives 1,452 elapsed seconds for fresh calculation. Each run still checks the archived outputs and reviews. Only an update to the same pull request with matching evidence, evaluator and controller trees may reuse this computation. A change to any of the five trees, unavailable Git metadata, a new pull request, a release or manual execution triggers the longer step.

An additional local repetition of the short physical and engineering programs used 21.43 and 131.95 child CPU seconds respectively. Elapsed times were 168.11 and 752.08 seconds. The subsequent mathematics repetition was lost in a host restart after more than six hours, without a final meter or result. Count that as an incomplete attempt with unknown CPU. The replay driver now retains work directly in a requested output directory. A control exits abruptly after one check and tests that the saved evidence survives a refused second launch.
