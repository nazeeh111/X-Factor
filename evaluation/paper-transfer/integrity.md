# Audit of the publication transfer measurements

**The first audit failed on timing accuracy.** The outcome grades survived. This note records the response to a fresh AI reader's check on [the earlier version](https://github.com/nazeeh111/X-Factor/tree/f385a5e90c2bb86e6c35269ec7924a8718f56b85/evaluation/paper-transfer). The reviewer used 104 packet files and inspected 230 archive members. The review was read-only and from the same provider family. It is provisional. The reviewer did not execute participant submissions or consult the live workflow or publications.

| Check | Finding | Follow-through |
| --- | --- | --- |
| Reference provenance | Passed for the supplied sources and keys. The extensions and variants are constructed tasks. | [Reconstruct the task review](vetting.py) and [read the input provenance](cases/SOURCES.md). |
| Score calculation | Passed. Task weights are fixed and the grade is independent of each investigator's output scale. | Retain binary64 endpoint limitations and [arithmetic challenges](review/REVIEW.md). |
| Reporting accuracy | Failed. A digest of empty bytes counted as an answer. A missing observation in the overhead total was not identified. Two cross-platform statements lacked full supporting logs. | [Recompute timing](timing_controls.py), show overhead coverage in the [tables](results.md) and [verify new full logs](verify_platforms.py). |
| Use of metrics | Passed. All 24 numerical rubric components reached the published results. | The public file check remains separate from the technical verdict. |
| Scope | Warning. Three related problem families, two repeats, six matched assignments per workflow, one interrupted host. | Keep host cohorts separate. All reruns are checks of existing submissions. |
| Type of evidence | Numerical reconstruction, synthetic variants, a discrete physical model and AI technical assessment. | No human adjudication, independently certified blind custody or proof of freedom from pretraining overlap. |

The audit independently reconstructed all 44 receipt hashes and all 132 input, program and result correspondences. One shared replay helper was absent from the packet. The reviewer reimplemented the checks from the supplied records. Earlier and later versions use the same [release digests](release.json).

The [timing repair](https://github.com/nazeeh111/X-Factor/commit/44ef4e030afa69cbe59b7da80a6d68053964b6a8) keeps all file changes in order, including deletions and invalid writes. Scoring at the 300-second cutoff reads the last observation as it stood. Reporting first arrival reads the first valid nonempty object. Only first-arrival and write-count fields changed when the same [original logs](reproduction.jsonl) were regraded. The [new platform measurements](README.md#retained-platform-repeats) address coverage of rerun costs. The discarded earlier raw Linux log cannot be recovered from its timing summary or list of numerical differences.
