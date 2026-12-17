# What ran and what it cost

All 32 assignments used fresh investigator contexts on the same service with the default host selection. Every assignment kept its original field, method and place in the [order](pins.json). The supplied inputs excluded review files and other investigators’ work. The rules barred internet access and help from other agents. They scoped direct shell use to each desk. Isolated command environments, private caches, inventory and contamination controls provide evidence of separation. They do not rule out undisclosed calls, familiarity from training or differences in host service. The published problems and evidence are now regression material.

## Two observations per assignment

A local observer recorded changed snapshots of the report, scientific files, optional run state and command log. The observer used a monotonic clock and read the last eligible snapshot at 900 seconds and at closure. A command running across the cutoff can move the eligible snapshot back. Hashes bind the supplied material, meter prefixes and scientific submissions. Reviewers received the [common instructions](results/review.md) and only the appropriate question, field rubric, starting evidence and randomly ordered anonymous papers. Review began after all windows closed. All scientific bytes were retained unchanged. Pairing an earlier version with a later version by their content remains possible.

There were **24 confirmed finishes**, six deadlines, one interrupted command and one disputed delivery. The two checkpoints yielded 59 reports out of 64 possible observations. Missing submissions count. The first 17 runs opened on December 15 UTC. A service interruption affected the end of this block of assignments. Slots 14–17 reached the deadline without a confirmed finish. The next assignment opened on December 16. Two more deadlines occurred in slots 24 and 25. There were no replacements. Block two starts at slot 17, so the service break and the change of block are not identical.

* In slot 7 a command was interrupted at 296.09 seconds. Both cutoffs end at the preceding observation at 294.96. Charge the full 240 CPU seconds and 2,700 wall seconds.
* In slot 10 the controller returned `Delivery changed` while reading the submission. Both observations receive zero. The saved closing manifest matches the last observation with exactly one difference, the final finish event in the command log. The [replay](evidence.py) reconstructs this manifest from the recorded hashes and finish time. Subsequent inspection found all twelve delivered files matched the manifest. It cannot establish which metadata or bytes changed during the original read.
* A file's status change time can advance after the observer finishes. This happened by over one millisecond on 23 of the 24 acknowledged manifests. No material was admitted using a later timestamp. The recorded times, closing event, hash and acknowledgment must agree. The [retry experiment](negative.py) permits one further read of a previously committed directory under exactly the same manifest. An injected transient status change recovered. A content change, a different commitment or repeated instability was rejected. A later read of the 25 committed directories, including slot 10, matched 168 files in 0.137 CPU seconds and 2.48 elapsed seconds. That retrospective test cannot restore lost credit.

The [recorded windows](results/windows.jsonl.gz) carry the original file hashes, observation times, command meter, closing metadata and extracted manifest entries. The [material inventories](results/materials.json.gz) bind all sixteen field and workflow combinations. Readers can check stages, cutoffs, grades and accounting without executing submitted programs. The published log does not contain the providers' internal traces, full private workspaces or complete run states. Manifest entries are extracts from those states. Matching a manifest establishes which files were registered. The file checker returned unresolved on all three registrations.

## What counts as a separate finding?

The primary outcome counts investigators meeting the registered threshold. The second count in [Repeated findings](results.md#repeated-findings) groups implications after seeing the results. It combines stronger and weaker versions only at an explicit common threshold. Two runs can thus reproduce one finding. Each eligible mathematics paper reaches at least 14 replacements. Each physics paper at closure supplies an example meeting both partial margins. Nine also exclude the hot target, and one excludes the quantitative small-span target. The eight engineering successes each force seven losses in the upgrade. Seven exclude order 50 and three also exclude order 49. This counts different excluded orders separately and gives no extra count for a second derivation, tighter constant or extra witness. These seven questions overlap. The [six grades files](release.json) remain unchanged.

The first and second readings used separate model contexts. Each assessor received only the 24 mathematics or 20 physics or 20 engineering papers for one discipline. Two assessments resumed on their existing evidence after the host session was interrupted. All six returns were hashed and checked against their inputs before the comparison. No grade or central-error flag differed. The reviews record caveats that grades do not encode. In particular the [physical rate estimate](prior/physics/REVIEW.md) has an inessential decimal error. Corrections and implications obtained during review earn no credit.

After grading, a further specialist in each field checked prior implications and assumptions against the literature. See the [tuple](prior/math/REVIEW.md), [thermal](prior/physics/REVIEW.md) and [network](prior/engineering/REVIEW.md) challenges. No qualifying result was identified as fully implied by pre-investigation work. The prior-removal column therefore equals the primary intersection. This is limited to the sources checked and can change if new evidence surfaces.

## Costs and uptake

The 32 windows reserved 86,400 seconds in total with at most four investigators at once. They used 80,133.06 observed seconds and 82,552.94 charged seconds. The meter recorded 624 commands with 22 failures, 965.04 measured child CPU seconds and 1,202.35 charged CPU seconds. Setup took 55.42 seconds, waiting for assignment 5,237.02 seconds and finalization 11.04 seconds summed across windows. These sums exclude the gap between assignment blocks, pretrial calibration, review and later work. Parallel investigator seconds differ from calendar time. Shared-host contention was substantial.

Only one of six Current investigators and two of six Short investigators saved a matching ledger. None of six Frozen investigators did. The recorded engine calls occurred in precisely these three trials. Each of six AutoResearch desks recorded Git activity, with 29 steps in total. Recorded file checks, calls and Git activity are imperfect proxies. In particular, a score difference between two workflows offered to the model does not identify the effect of executing an engine.

### Checking the readers' calculations again

All six checking programs finished on a separate local replay. Each used a fresh copy of its assigned papers, a private working directory and the checked review sources. The input inventories stayed identical. Time includes child programs. These are repeat verification costs in seconds, additional to the investigation budgets.

| Field | First CPU | First elapsed | Second CPU | Second elapsed |
|---|---:|---:|---:|---:|
| Math | 266.61 | 12703.30 | 180.45 | 8856.35 |
| Physics | 18.06 | 556.91 | 41.72 | 1627.55 |
| Engineering | 23.52 | 1016.52 | 36.44 | 1651.01 |

Summed CPU was 566.79 seconds. The wall intervals overlap and the Mac was under competing load. [Linux replay at 7239c63](https://github.com/nazeeh111/Project-Z/actions/runs/49846414122/job/153593524490) and [another after the rename](https://github.com/nazeeh111/Project-Z/actions/runs/49864253149/job/153657027450) passed the six programs. Their complete 64-observation steps took 258 and 197 elapsed seconds, including other controls. Re-executing a reader's program does not constitute another independent scientific review.

### Visible instruction cost

The following counts use `o200k_base` with tiktoken 0.14.0. Count each file independently using `len(encoding.encode_ordinary(path.read_bytes().decode("utf-8")))`. The first column counts `METHOD.md`. Add the skill files named directly in that method for the combined counts. The staged method is constant across questions for a given arm. All 32 desk inputs matched the registered hashes.

| Offered workflow | Method tokens | Additional files | Combined tokens | Combined bytes |
|---|---:|---|---:|---:|
| Native | 460 | None | 460 | 2,117 |
| Frozen | 553 | X Factor skill | 1,664 | 8,228 |
| Current | 553 | X Factor skill | 1,127 | 5,384 |
| Short | 553 | [Abbreviated skill](short.md) | 694 | 3,260 |
| AutoResearch | 540 | `method/SKILL.md`, `method/autoresearch.md` | 4,615 | 19,159 |
| MathRSI | 536 | `method/base/skills/mathrsi-research/SKILL.md` | 7,381 | 28,915 |

The [launch template](launch.txt) adds 166 tokens before substituting a path. The questions including milestones add 789 tokens in mathematics, 1,314 in physics and 882 in engineering. Short saves 433 offered tokens per trial compared with Current. This measures explicit written guidance. Actual reading and generation are unknown. The estimate excludes the path substitution, optional references, data and tool responses. Exact model builds, inference tokens, hidden compute, monetary charges and human labor were unavailable. None is treated as free.
