# X-HarnessBench | Blind publication transfer

**Every workflow transferred six of six results in the [matched series](continuation.md) on the original replay platform.** Exact agreement fell to four of six on [Linux](#portability-loss). All 36 had full numerical credit by 300 seconds, and all 36 programs reproduced the final answer and solved both new inputs. The earlier host contributed eight more observations. All eight transferred numerically. Two were missing substantial parts of their scientific reports, leaving six verified replications. We kept the hosts separate.

| Assignment | Verified transfers | Opened seconds per transfer | Logged tool CPU s, total | Failed calls |
| --- | ---: | ---: | ---: | ---: |
| Native | 6 | 311.2 | 52.59 | 0 |
| Original X Factor | 6 | 438.6 | 110.65 | 0 |
| Revised X Factor | 6 | 326.9 | 53.18 | 0 |
| Revised with a required ledger | 6 | 459.2 | 90.43 | 1 |
| AutoResearch classic | 6 | 406.2 | 88.37 | 0 |
| Data-analysis loop | 6 | 526.3 | 73.23 | 3 |

Native had the shortest mean time to a complete delivery that later passed review. Revised X Factor finished sooner in three of six pairs against native and three of six against the original. It finished sooner in all six against AutoResearch. Removing engineering nearly erased the native timing advantage, reducing it from 94.5 seconds total to 2.3 seconds over the four remaining pairs. The small sample, concurrent load, three tasks and unmetered inference preclude a broad ranking. At the full fixed budget every matched arm spent 900 allotted seconds per verified replication.

Both ordinary X Factor assignments allowed direct work. Neither left a saved ledger. The mandatory arm produced six matching ledger certificates and finished later in five of six pairs against the revised direct assignment. The comparison estimates the effect of **requiring** the ledger and its extra instructions. It gives no direct measure of the ledger's benefit on a later handoff. All materials are now retired from blind use.

[Per-trial results, costs and paired comparisons](results.md) · [Observation archive](observations.zip) · [Raw records](observations.json) · [Rerun outputs](reproduction.jsonl) · [Anonymous decisions](decisions.json)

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

## Regrade and replay

The three independent model reviewers saw the anonymous files and original inputs. They could inspect the code and write new checks but could not run the submissions. The reviews and their independent checks covered [mathematics](methods/A-notes.md), [gravitation](methods/B-notes.md) and [vibration modes](methods/C-notes.md). The two incomplete reports were the older host's B/record04 and C/record07. A/record06 counts cases with multiplicity across conductors. References in two reports to auxiliary iteration scripts could have provided clues about workflow. No arm, time, alternate data, scalar grade or review from another discipline was provided to the reviewers. Their decisions were hashed before executing any submission.

The following commands reconstruct the three original review packet identifiers, repeat the reviewers' own calculations and regrade the 44 receipts offline. Use a new path for the output file.

```sh
S=evaluation/paper-transfer
python3 -IBS "$S/methods.py" --compute
python3 -IBS "$S/rerun.py"
python3 -IBS "$S/replay.py" --rows rows.json
python3 -IBS "$S/tables.py" rows.json --check "$S/results.md"
```

For a full re-execution, inspect the submissions first. Run `python3 -IBS "$S/replay.py" --solvers` on a POSIX host in an isolated environment. This executes the reviewed programs as local processes, each from a fresh directory with only the task text, input and program. A temporary directory and a 30 CPU-second limit per solve provide reproducible inputs and a budget. They cannot contain arbitrary code. Use `--measure NEW.jsonl` instead to record another measurement. The first independent replay of 132 computations used 84.00 CPU seconds and 585.97 summed wall seconds including interpreter launches. The largest single CPU time was 4.05 seconds.

The [release digests](release.json) bind the anonymized archive, observations, decisions and reruns. Original receipt digests are reconstructed before scoring with the original hash of each state file. In saved state files, the local desk path alone was replaced by `<desk>`. Original raw controller hashes are retained as provenance. The review scripts assume the original folder layout, which [methods.py](methods.py) creates temporarily without writing submitted program files. The three packet hashes are reproducible without Stack+.

A second integrity review reproduced all 44 receipt digests and the tables. It identified two limits on cost accounting.

* The wait column records time in the controller that opened the desk. For schedule index 8 the [continuation](continuation.md) reused a staged desk. Its 785.4 seconds start when the controller resumes. The 7,146.7 seconds shown for the resumed frozen arm therefore omit an earlier wait of unknown length. Participant time starts at opening.
* Post-setup Git counts are supplemental metadata. A local check selected each original desk by matching the raw controller digest, then compared the HEAD log with `git rev-list --all --reflog --parents`. Each of the seven AutoResearch repositories had a single setup commit. Counting the distinct later commits gave the same totals as the logs, 14 in the resumed series and two earlier. The public archive omits those histories, so the counts cannot be independently recovered from the released receipts.

Neither measure enters scientific credit or the participant-time rankings.

### Timing correction

An [independent audit](integrity.md) found that the original [first answer calculation](https://github.com/nazeeh111/X-Factor/blob/f385a5e90c2bb86e6c35269ec7924a8718f56b85/evaluation/paper-transfer/replay.py#L211) counted a file as soon as its hash appeared. All 44 first files were empty. The 106 observed file changes contain 53 empty files and 53 valid writes, of which 46 are distinct by bytes within a trial. The corrected mean times to the first nonempty, strictly decoded JSON object are 75.75 seconds in the resumed cohort and 144.02 in the earlier cohort. They were previously reported implicitly as 69.86 and 121.36 seconds from the individual times. One earlier engineering trial moved from 150.8 to 259.9 seconds.

Every valid first answer arrived before 300 seconds. Regrading the full sequence kept all early and final scores, transfer decisions, closure times and paired comparisons unchanged. The [timing checks](timing_controls.py) include invalid or repeated answers and a deletion before a cutoff. The [tables](results.md) now show coverage where a missing close time permits only a subtotal. Original receipts and assessment records are unchanged.

### Accounting limits

Each assignment used one model investigator. There was one separate task author, one pretrial technical reader and three post-trial readers from the same provider family. The post-trial reviews took roughly 6–7, 5 and 8 minutes respectively. See [author costs](cases/COSTS.md), [independent task verification](review/REVIEW.md) and the individual review notes above. An operator staged and monitored the desks. The recovered interruption and post-closure stop are described below. There was no outside human adjudication. Full human labor totals, hosted model tokens, exact model weights, accelerator time and service charges were unavailable. The [host amendment](continuation.md) records the profile change. Successful command counts and ledger evidence show some workflow use but cannot establish compliance with every instruction. Prior familiarity with a publication cannot be excluded.

## Portability loss

The trial reference is Darwin arm64 with Python 3.14.7. One [full logged replay](reproduction.jsonl) matched all 132 numerical objects, with types checked recursively. A second run with `--solvers` checked equality without preserving separate measurements. On [Ubuntu 24.04 x86-64 with Python 3.12.3 and glibc 2.39](https://github.com/nazeeh111/X-Factor/actions/runs/49246823457/job/151506730488), all programs retained their numerical scores, but only 87 of 132 objects matched exactly. Each matched workflow fell to **4 of 6** on the strict endpoint. The earlier host's eight submissions fell to four verified transfers under the same Linux check.

The [first failure](https://github.com/nazeeh111/X-Factor/actions/runs/49246028248/job/151504065645) stopped at the first cross-platform difference. A complete comparison retained [all 45 changes](ubuntu-24.04.json). Each affected only the nominal chi-square tail in the gravitation task. Every difference was two or three units in the last place. The largest absolute difference was below 3.34 × 10⁻¹⁶. There were no integer, type, shape or other numerical changes. The operating system, Python version and math libraries changed together, so we cannot attribute this to one library call.

The [independent tail calculation](tails.py) starts from the three supplied covariance matrices, eliminates with rational arithmetic and verifies the expansion grid. For $x=Q/2$ it bounds the lower regularized gamma function at shape $15/2$ by positive series with geometric remainders, using Machin's identity for π and integer square roots. It brackets the probability over adjacent rational inputs by monotonicity. Every affected value on both platforms is within 6.41 × 10⁻¹⁶ of the corresponding tail. No decision at 0.05 changes. The first complete Linux comparison reported 31.88 CPU seconds and 34.60 summed elapsed seconds in the [CI log](https://github.com/nazeeh111/X-Factor/actions/runs/49246823457/job/151506730488). Only that log and the list of changes were retained for this measurement.

### Retained platform repeats

After the timing audit we ran every program and variant once more on each host. Each full measurement has 132 records with times, status, input and program fingerprints and the actual output bytes. The [offline check](verify_platforms.py) validates the log digests before comparing every typed result and rubric component with the original. It also reconstructs transfer counts from the reviewed grades. Both new measurements reproduce the original platform contrast.

| Platform | Unchanged /132 | Resumed transfers per workflow /6 | Earlier transfers /8 | CPU s | Summed wall s |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Darwin 27.2.0, arm64, CPython 3.14.7](platforms/arm64.jsonl.gz) | 132 | 6 | 6 | 85.06 | 585.91 |
| [Ubuntu 24.04.5, x86-64, Python 3.12.3, glibc 2.39](platforms/ubuntu.jsonl.gz) | 87 | 4 | 4 | 34.19 | 37.16 |

The Darwin repeat used [f385a5e](https://github.com/nazeeh111/X-Factor/tree/f385a5e90c2bb86e6c35269ec7924a8718f56b85) from 09:15:01 to 09:24:49 UTC on 14 December 2026. The [Linux job](https://github.com/nazeeh111/X-Factor/actions/runs/49252792873/job/151526824288) built the PR merge at `2fdb62dad43459c7e3efdaa6194b76a3047b82c9` from [44ef4e0](https://github.com/nazeeh111/X-Factor/tree/44ef4e030afa69cbe59b7da80a6d68053964b6a8). Its decoded JSONL digest matched the runner's. The solver bytes and inputs agree across all three retained measurements. Machine load and interpreter differences preclude a speed comparison.

The primary score still requires exact agreement with the original answer. CI separately checks that the Ubuntu output matches its recorded differences exactly and that all rubric components are identical. Use a fresh path in the second command.

```sh
python3 -IBS "$S/timing_controls.py"
python3 -IBS "$S/verify_platforms.py"
python3 -IBS "$S/tails.py"
python3 -IBS "$S/replay.py" --measure linux-replay.jsonl
python3 -IBS "$S/compare_platform.py" linux-replay.jsonl --reference "$S/ubuntu-24.04.json"
```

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
