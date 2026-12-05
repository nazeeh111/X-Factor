# Two open construction problems

We compared an unassisted research session with X Factor on two problems outside its earlier evaluation families. The goal was the strongest *valid construction*. A proof of optimality or a new public bound would have been a separate result. Each session used the same model (`gpt-6.1-terra`), medium reasoning effort, local shell tools, one worker and a five-minute wall-clock limit. We verified the public status in advance and withheld existing witnesses from every session. Tool activity was local, and solvers received neither earlier conversations nor another arm’s work. Prior exposure through model training is unknown.

| Evaluation | Direct | Released X Factor | Proposed early search advice |
| --- | ---: | ---: | ---: |
| Seven-symbol superpermutation, shortest verified word | 5,913 | 5,913 | — |
| 18 unit squares, smallest verified container side | 4.82287565554997 | 4.822875768967 | 4.82288328 |

**Development.** Both arms produced the same literal 5,913-symbol word. Direct saved it after 10.456 seconds and X Factor after 16.254 seconds. The catalogue upper bound was 5,905. The native verifier validated the word, but the experimental adapter encoded its exact score as text. The engine omitted the malformed metric from its progress record. The independent grader could still score the artifact. In the transfer test we supplied a valid exact rational metric to every arm. [Superpermutation Almanac](https://superpermutations.com/n/7)

The released researcher tried rotating cyclic blocks and changing their order. With the baseline block order fixed, an exact calculation over all orientations gives a minimum of 5,913. This [fixed-order calculation](fixed_order.py) explains the limit of one search family. The broader search could also change the order. X Factor’s repeated-result prompt appeared only after the baseline was resubmitted near the deadline. We tested a new prompt at the first measured witness, asking the researcher to check what their allowed moves could improve before spending more on search.

**Unseen transfer.** The proposed prompt produced a packing below side 5 first (71.535 seconds). Direct reached side 4.83 first (128.485 seconds) and finished closest to the existing upper bound. Two independent exact checkers accepted all 45 deadline snapshots. The best direct, released and proposed sides exceeded the published `(7 + sqrt(7))/2` by approximately `1.77e-11`, `1.13e-7` and `7.62e-6`, respectively. Some of the proposed solver’s gap came from the safety margin when converting a numerical placement into a rational certificate. Both native runs submitted their strongest witness on their fourth and final round. The released process subsequently hit the outer time limit. We removed the proposed prompt and kept a diagnostic for malformed verifier metrics. [18-square frontier record](https://squaremath.org/cases/18.html) · [Friedman’s packing survey](https://erich-friedman.github.io/papers/squares/squares.html)

## Follow-up on the exposed packing case

After the transfer scores were known, we tested a smaller change. `submit --next` commits the reply and returns the ordinary next packet or terminal status. Split `submit` and `next` calls remain available. On a paired replay of the same submitted witnesses and state, the packet was byte-identical. The word transition used 3,555 rather than 4,268 output bytes and the packing transition 3,688 rather than 4,398. The saved 713 and 710 bytes were the duplicate verdict. This measures output at the command boundary. Model-wide context use is reported separately where available.

| Fresh session on the same packing problem | Best certified side | Time to that witness |
| --- | ---: | ---: |
| Direct | 4.822875655927 | 259.100 s |
| Released X Factor | 4.8229026602 | 288.746 s |
| X Factor with combined submit/next | 4.886816299 | 255.679 s |

The last arm actually used the combined command for all four submissions. It finished with a weaker packing. Both released packing sessions reached the outer deadline after saving their best certificates. The retained change reduces duplicate output and reports malformed verifier metrics. These trials found no improvement in discovery quality.

## Recheck the results

Run these commands in this directory. Both checkers use only the Python standard library.

```sh
python3 replay.py
python3 controls.py -q
python3 transition.py /path/to/X-Factor .
```

The word checkers enumerate distinct windows and search separately for every permutation. The packing checkers use rational separating-axis tests and independent rational polygon clipping. They test every corner for containment and every pair for disjoint interiors. The replay validates snapshot checksums, eligibility under the deadline and agreement between checkers. The generation methods were heuristic; these checks establish feasibility and score.

The [blinded grades and assignments](blind-grades.json), [protocol](protocol.json), [full per-run receipts](receipts.json), [witness archive](witnesses.zip) and [follow-up declaration](followup.json) support inspection. Input-token counts in the receipts are cumulative across model calls and include cached input. These sessions had matching ceilings; actual token consumption, compute and stopping times varied. Parallel sessions shared the machine. After the exposed repeat, three compiled search workers from the released arm were still running in its disposable room. The referee had already sealed its submissions at the deadline. We stopped the workers and added cleanup to the public runner. The time limit governs eligible certificates; total CPU was not metered. Each cell represents one stochastic session. The repeat uses an exposed problem. No general advantage in discovery rate or speed follows from these measurements.

## Run fresh sessions

The offline replay above is deterministic. Repeating inference requires the named model in a configured host with the `codex exec` interface; another provider would be a new study. From the repository root, prepare separate checkouts for the revisions recorded in `receipts.json`. Then, in this evaluation directory, run:

```sh
python3 run.py word /tmp/word-run direct=/path/to/released released=/path/to/released
python3 run.py packing /tmp/packing-run direct=/path/to/released released=/path/to/released revised=/path/to/proposal
python3 run.py packing /tmp/repeat-run direct=/path/to/released released=/path/to/released lean=/path/to/final
```

Use new output paths for each run. The live runner requires macOS or Linux, `lsof`, and permission to inspect the caller’s own processes. On exit it checks for remaining executables built and running in that arm’s directory. The offline replay has no process-inspection dependency. The runner starts fresh sessions and snapshots `candidate.json` before the deadline. Development uses the original verifier adapter so its measurement issue remains reproducible. The packing runs use the corrected adapter. The task-specific checkers belong to this evaluation and are absent from the framework’s runtime.
