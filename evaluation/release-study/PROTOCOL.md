# Matched release comparison

This is a prospective finite-task comparison. Both tasks, the previous calibration receipt, the correction, the observation budget, the grader and decision rule are frozen by SHA-256 before investigator access. The custodian wrote the problems, generated the data from an explicit seed, wrote the independent grading code and does not solve a trial. Numeric scoring is deterministic. Independence is from solver code and investigator contexts. The oracle author and task author are the same person or model context. No solver sees the oracle or other submissions.

## Conditions and budget

Each new, history-free investigator receives the identical BRIEF.md, input files, clock and submission schema. It has one context, the caller-selected model and reasoning setting, local command execution with standard available languages, one active compute worker, and 240 seconds wall time from its first command. The first command starts the clock and reads the brief. No network, outside datasets, study-directory exploration, other workers, saved results or other investigators. The overhead of framework use is in budget. The direct arm chooses its own method. Two framework arms use their assigned native skill and engine. The frozen arm is git revision 2d34193d9d70540f62b7eb9ede65931778337a31. The revised arm is snapshotted before the revised investigator starts. Freeze its runtime and skill hash before disclosing any outcomes to implementers. Stop each arm independently. We record missing seals and late outputs. Timing covers the interval from task access through each seal, including idle time. CPU and token consumption are not matched or measured, and a single host may be shared.

Run two matched triplets using fresh investigators on the same cases (six arms). Repetitions measure variation on these instances, not generalization to new problem families. Labels A17, J41, R36, K52, V28 and M63 are committed below. For resource availability the arms may be staggered. Each arm receives only its own desk. The desk access restrictions and single-worker rule are cooperative. No post-hoc substitution for zero scores. Unstarted, externally interrupted or unavailable arms are documented separately. A complete set of three enables descriptive comparison. Partial triplets are explicitly labeled and cannot establish a win.

| Repeat | Direct | Frozen | Revised |
| --- | --- | --- | --- |
| 1 | A17 | J41 | R36 |
| 2 | K52 | V28 | M63 |

## Outcomes and decision rule

Report both tasks separately for every run. For the survey, the primary outcome is the verified worst-condition coverage of the submitted design, higher is better. Full completion requires a globally optimal witness, correct reported guarantee and exact optimal multiplicity. For calibration, the primary outcome is the number of the seven correct entries (count, both endpoint values, two attaining witnesses, two old-witness statuses). Full completion is seven. Only the final eligible seal counts for final grades. Also report first complete seal, elapsed time of final seal, missing or false claims, and framework delivery observations separately. A missing seal receives zero correct components and no feasible design. Never rank malformed witnesses by reported values. A proof or source that is missing or unusable is disclosed separately from exact answer agreement.

Claim a descriptive revised scientific advantage only if revised weakly dominates both comparators on both primary outcomes in each complete triplet, with at least one strict improvement against each comparator across the two triplets. Do not infer population-level superiority, long-horizon ability, teaching quality or a causal mechanism from these finite trials. No scientific ablation is claimed merely for replaying a scripted interaction. An appropriate mechanism control can instead compare user-directed cancellation or corrected-evidence handling against the frozen version with exact before/after state and identical inputs. Longer real campaigns and historical published controls are retrospective, separate from this prospective comparison.

Reproduce by running python3 -B -S evaluation/release-study/replay.py at the repository root. The public materials are now regression inputs and a new blind trial would require new cases.
