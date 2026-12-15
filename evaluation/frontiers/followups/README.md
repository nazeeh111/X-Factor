# X-DiscoveryBench | Beyond a published baseline

**The revised workflow delivered independently supported progress on six of six assignments. Native and unmodified X Factor delivered five each.** The required-record condition and AutoResearch also reached six. Every physics and engineering assignment reached the highest level. The two missing results followed interrupted math commands. With just one question per field and two repetitions there is no basis for a general ranking.

[Matched results and costs](results.md) · [What follows from the literature](sources.md) · [Registered comparison](protocol.md) · [Grading rules](assessment.md)

## Results worth checking

| Field | Finding | Independent evidence |
| --- | --- | --- |
| [Mathematics](math/question.md) | With exactly three left primitives, the Eliahou number is nonnegative for every conductor when the first gap is 1 through 6. The supplied gap-seven example is negative. | [Trial argument](results/math/paper-09/report.md), [independent reductions](results/primary/math/ARGUMENTS.md) and [challenge](results/challenge/math/REVIEW.md) |
| [Physics](physics/question.md) | With the specified printed covariance inputs and a single permitted row of cross-experiment dependence, the infimum radius for a 5% predictive upper tail lies in (0.50721400166168308173, 0.50721400166168308174). | [Rational checks](results/primary/physics/REVIEW.md) and [independent proof](results/challenge/physics/REVIEW.md) |
| [Engineering](engineering/question.md) | The ideal tapered beam has two simple fourth-harmonic crossings in (0,20]. They lie in (1.033632282409, 1.033632282410) and (5.680851854246, 5.680851854247). | [Continuum estimates](results/primary/engineering/REVIEW.md), [independent shooting method](results/primary/engineering/SHOOTING.md) and [second calculation](results/challenge/engineering/REVIEW.md) |

The math conclusion is the three-left-primitive restriction of [Bacher's Conjecture 6.7](https://arxiv.org/html/2604.25051v11#S6.SS2). Its proofs combine unrestricted reductions and exact finite calculations. The full conjecture remains open here. The physics result quantifies sensitivity to a hypothetical covariance. It cannot diagnose a shared apparatus error. The engineering proof covers the specified ideal equations. It gives no operating limits for equipment.

These are three scientific results. They recur across workflows. Separate reviewers checked each submitted argument and its computations. A later derivation cannot raise the grade of an earlier submission. [The source analysis](sources.md) removes credit in a separate comparison for the gap-one implication of [Svoray’s earlier identity](https://arxiv.org/html/2612.15621v1#S4.SS3). That leaves Current and Native tied at 5/6 after 900 seconds. Counting a sweep executed only in review would change that early outcome. Publication priority remains unestablished.

## Interpretation

* **At fixed budget.** Each investigation had up to 2,700 seconds elapsed, 240 seconds of child CPU and the same offline supplies within the field. A second observation at 900 seconds is paired with the later one. The protocol scores level 2 or higher with independent evidence and no false central conclusion. The two extra MathRSI investigations cover mathematics alone. The primary comparison uses the [specified revisions and method access](protocol.md#before-opening). Current names the tested version at 775d024, before the later changes to search and prior attribution.
* **Including failure.** The three interrupted commands were a terminated search in AutoResearch math block 1 and timeouts in Frozen math block 1 and Native math block 2. AutoResearch had already produced eligible evidence. The latter two desks had none. Three other investigations reached the deadline. Twenty-six delivered early with a matching digest and acknowledgment. No controller was lost. No investigator was replaced.
* **Cost per success.** Open seconds were 794.46 for Native versus 999.02 for Current. Charging the full time on interrupted commands changes those values to 1,317.96 and 999.02 respectively. Current used 34.43 charged child CPU seconds per success. Record used 61.17. Requiring a final ledger increased matches from five to six, with no additional scientific success. Interpreting the ledger as a scientific verifier would give spurious credit.
* **Errors.** [Math 13](results/primary/math/REVIEW.md) incorrectly excluded the residue of the last gap. Its first two gaps survive. [Engineering 01, 04, 07, 11, 15 and 18](results/primary/engineering/REVIEW.md) printed the wrong normalized upward shift. The printed magnitude is an overestimate, so the inequalities still hold. The optional random stress program from math 08 can overflow a signed product and was excluded from execution. The proof computations and an independent domain check remain reproducible.
* **Limits.** The same host model selection and default settings were used. Exact model build, hidden inference, billing, other machine load, pretraining overlap and active human effort were not controlled. Desks, timing and observer checks rely on cooperation. The visible artifact metric can mislead an optimization loop. These are local workflow comparisons with bounded tools. Physics and engineering saturated. Keep these three cases as public regressions only.

## Integrity and cost

A [technical review](review/review.md) led to [changes before launch](review/resolution.md). The schedule, material hashes and controller were [frozen](pins.json). The scientific material remained private until all 32 desks closed. Both eligible observations per desk were shuffled, with no workflow, timing or private path supplied to reviewers. No masking changed a scientific file. Duplicates, writing style or content can still suggest relationships. The [six sealed readings](readings.json) precede the mapping back to treatments. One of 64 levels differed between readers, with no change to whether that observation reached level 2.

Across all assignments the meter records 619 child commands including 14 nonzero exits. The sum of open times was 30,692.215 seconds. Preparation used 9.544 seconds, waiting for launch 15,139.128 and closure 5.362. These sums include concurrent windows. Descendant CPU can be incomplete. Each incomplete command meter is charged the full allowance. See [all durations, custody and meter events](results/windows.jsonl). For a recorded run the archive retains the state digest and an extract of its certified file mapping. Only the original controller saw the complete local state.

Independent checks incurred separate costs. The math primary review used 1,416.010 metered CPU seconds plus an allowance of 20 for an [interrupted attempt](results/primary/math/interrupted/README.md). The [challenge](results/challenge/math/REVIEW.md) records 508.861 seconds. The [engineering primary](results/primary/engineering/SEAL.json) measured 86.930 child seconds, with [matrix and shooting repeats](results/challenge/engineering/REVIEW.md) accounted separately. The [physics primary](results/primary/physics/SEAL.json) measured 24.268 child CPU seconds plus 0.879 driver CPU on replays. The [second reader](results/challenge/physics/REVIEW.md) counted 9.07 CPU seconds in six invocations. A fresh replay from the release layout cost another 21.43 child CPU seconds for physics and 131.95 for engineering on a shared Mac. These figures do not capture unmetered reading, source search or reasoning.

## Replay

Use a full checkout on POSIX with Python 3.10 or later. Run from the repository root. Start with the grade reconstruction, changed-input controls and saved arithmetic. These commands run no participant programs.

```sh
B=evaluation/frontiers/followups
python3 -IBS "$B/replay.py"
python3 -IBS "$B/negative.py"
python3 -IBS "$B/audit.py" recorded
```

The archive includes all eligible scientific submissions, review programs and timings. The [compressed math outputs](results/primary/math/outputs.json.gz) reconstruct the original files by name and hash. The host-specific error text of one discarded parser attempt stays private. Its cause, digest and correction are retained. The saved arithmetic checks include 156 comparisons from the primary math review. The initial review used a private working path. Its released numerical controls are at `$B/review/controls.py`.

For fresh computation, review the exact subjects, source and [math](results/primary/math/SAFETY.md), [physics](results/primary/physics/SAFETY.md) and [engineering](results/primary/engineering/SAFETY.md) execution decisions first. The following commands create fresh temporary directories. The independent mode reruns the challenge calculations and compares original readings. The solvers mode also executes the individually reviewed programs. A C++17 compiler at /usr/bin/c++ with common integer builtins is required for the long mathematical checks. The original machine-dependent time limits remain in effect. The math computation can take hours.

```sh
python3 -IBS "$B/audit.py" independent --task physics
python3 -IBS "$B/audit.py" solvers --task engineering
python3 -IBS "$B/audit.py" solvers --task math --out new-math-check
```

When using `--out`, choose a new directory with enough room for the input packets, compiler files and both reviews. The driver writes there as the calculation proceeds. A stopped calculation can leave an incomplete last file. Check the receipt, digest and full coverage before using an output. Unfinished work receives no credit. With no output directory the calculation uses disposable scratch space.

For a new experiment use different unseen problems, keep the old cases unchanged and obtain a fresh technical reading of the tasks, baselines and evaluation rules.
