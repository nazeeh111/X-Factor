# X-HarnessBench | Blind publication transfer

**All 44 windows have closed.** The [matched series](continuation.md) has all 36 assignments. Eight earlier runs form a separate, interrupted series. The participant materials are now public and retired from blind use. Numerical assessment and independent method review are in progress.

Each investigator received one question and its base data. The assignment was to reproduce a result without seeing the publication, the numerical answers or the altered inputs. The same program must then handle a correction and a stress case. [Protocol](protocol.md) · [Source register](cases/SOURCES.md) · [Scoring and partial credit](cases/README.md)

| Problem | Original target | Independent check |
| --- | --- | --- |
| [Numerical semigroups](cases/A/question.txt) | Reproduce five exceptional cases in a specified family | Residue classes and a separate small enumeration |
| [Newtonian gravitation](cases/B/question.txt) | Adjust 16 measured estimates of G with correlated errors | Rational contrasts and fits leaving out one measurement |
| [Vibration spectra](cases/C/question.txt) | Reproduce two finite approximations and locate crossings | Exact inertia brackets for the finite eigenproblems |

A [second investigator](review/REVIEW.md) sealed [predictions](review/predictions.json) on all nine inputs before opening the author key. The independent review identified two qualifications about floating-point endpoints and a difference between the source prose and the tabulated values. Copying the published spectra can earn 55 numerical points on one base input and zero on either change. The primary transfer outcome also requires scientific review and matching execution.

## Test the tasks and grader

From the repository root run both commands using Python 3.10 or newer.

```sh
python3 -IBS -W error evaluation/paper-transfer/cases/selftest.py
python3 -IBS evaluation/paper-transfer/vetting.py
```

The first verifies 23 committed files, all nine derivations and 2,447 grading calls. The second reconstructs the review, including 9,248 additional grading calls. It uses the [original manifest](review/review.sha256), regenerates duplicate copies of input files and programs, and restores the original two relative links and replay command in a temporary directory. Only a local project path is redacted from a failed cleanup traceback. Neither command executes participant submissions.

## What was interrupted

On 14 December 2026, the original controller recovered the eighth opening from its last durable observation, charged 900 seconds and admitted no further files. It had lost the investigator. Slot nine was staged but unopened. The remaining 27 had no desk. This lost 28 of 36 assignments on that host. A change in the host profile prevented the original matched comparison. The new series, registered before opening any answer or key, includes every assignment from the start. It retains the earlier eight records separately.

After the resumed controller sealed index 11, its participant process still appeared active. The operator asked it to stop, then interrupted that session. The observation stayed sealed and there was no replacement or scientific feedback.

## Inspect a stopped campaign

From the repository root, use the controller store in its original location. Indices in the inventory are zero based.

```sh
python3 -B -S evaluation/paper-transfer/status.py --store PATH_TO_CONTROLLER_STORE
python3 -B -S evaluation/paper-transfer/status.py --test
```

The [inventory](status.py) checks the published instrument and counts controller paths without reading receipt contents, answers, inputs or keys. A closed path indicates a receipt exists. Its validity still requires an audit after closure. Inspect unexpected combinations of paths before using recovery. A staged path is eligible for the controller's inventory check, which can still reject a changed desk.

Only the [original controller](bench.py) may recover an interrupted slot. Its `--recover` mode requires the registered ID and store. An unopened desk that passes the inventory check waits for a participant, so arrange a matching investigator before running it. An opened desk can be closed only after the original deadline. For a new experiment, keep the results and hidden cases closed until every scheduled observation has closed. Then apply the [anonymous technical review](review.md) before executing any submission.
