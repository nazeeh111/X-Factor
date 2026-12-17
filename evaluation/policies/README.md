# Learning a measurement policy that tolerates lost observations

The earlier [experimental design problem](../constructive-search/README.md) reached its ceiling. This version changes the question. Can an investigator find a rule that selects informative measurements when an adversary can remove one or two of them? A high score on a familiar panel is insufficient. Selection uses the public training population. An independently committed population measures transfer.

[Protocol](protocol.md) · [Participant question](question.txt) · [Source and schedule pins](pins.json) · [Independent arithmetic](review/README.md) · [Holdout commitment](holdout.sha256)

The objective is the smallest surviving determinant divided by the best possible such determinant, averaged and floored as specified. Report raw ratios and the worst panel. The unweighted model assumes 13 distinct rows, a binary keep or delete choice, and three parameters. These fixtures do not establish performance on real instruments.

## What transferred?

The same host-selected GPT-6 setting ran three matched blocks on each of two design problems. Each window allowed 900 seconds and eight proposals. These percentages average the worst surviving determinant as a share of the exact optimum for each panel. The 300-second and four-proposal columns are separate cutoffs on the same traces. The last two task columns split the closure mean by the number of lost observations. Cost includes every assignment. An improvement means finishing above the fixed rule `d` on unseen data.

| Method | At 300 s | At four | Closure | One loss | Two losses | Improved / 6 | Charged s per improvement | Allotted s per improvement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 87.945 | 90.038 | 89.745 | 95.731 | 83.759 | 5 | 546.01 | 1080 |
| [Public X Factor](https://github.com/nazeeh111/X-Factor/tree/45fef7e96c6bfeaa657dfe7e4381d8e22ce9542a) | 92.544 | 94.220 | 93.990 | 94.830 | 93.150 | 6 | 283.09 | 900 |
| [Revised X Factor](https://github.com/nazeeh111/X-Factor/tree/a8a0e2025f5745bda32374b209317bfa47c38009) | 88.372 | 92.883 | 92.559 | 92.606 | 92.512 | 5 | 379.60 | 1080 |
| [AutoResearch classic](../discovery-and-transfer/baseline.json) | 92.757 | 92.812 | 92.607 | 92.189 | 93.025 | 5 | 669.52 | 1080 |
| [FunSearch](fun.py) | 94.513 | 94.573 | 94.261 | 95.518 | 93.004 | 6 | 611.75 | 900 |

**No stable winner.** FunSearch led at closure. Dropping each block in turn gives three different leaders. Public X Factor beat the revision in four of six pairs. Both arms met the 95% threshold at closure twice, all on the easier task. Revised tied AutoResearch once and split its other five pairs three to two. Removing the first block reverses the ordering of the two X Factor versions. The [independent audit](review/POLICY_AUDIT.md) gives every replicate, tie, first crossing, loss, missing measurement, shortcut and sensitivity analysis. [Machine-readable scores and paired differences](results/scores.json).

Selecting on the same twelve examples throughout had a cost. Of 62 later strict gains after the first public improvement, 36 reduced transfer. Even the perfect public fit scored 95.4861% on new panels. All five arms lost ground on average between the four-proposal checkpoint and closure. Every valid program exploited the provided lookahead that solves the final two choices. A short rule assembled from existing public incumbents averaged 95.3514% after review. This retrospective comparator was unavailable as a preselected arm. This family is a regression for selection under distribution changes. A fresh search comparison needs a problem without that shortcut.

## Exposure and uncertainty

[All training decisions](results/decisions.json) and [receipts](results/receipts.json) were [published](https://github.com/nazeeh111/X-Factor/commit/d636f7851b6af462ba4334c1cc57bed27c27a70a) before opening the [previously committed seed](holdout.sha256). All 30 trials are included. The 48 panels are reused across both tasks, blocks and methods. Windows overlapped on a shared host. Separate fresh contexts and work directories, source inventories and explicit restrictions reduce leakage. They cannot prove independence, hidden training content or compliance outside the recorded console. The study has no human or cross-model replication.

The first seven trials made 12 attempts. A host interruption then separated those trials from 23 full runs. The interrupted direct trial used its only submission on `--help`. The full window was charged. One later unopened desk was rechecked before restarting, with no feedback, clock or START file present. Its offline interval is outside the charged window and the recorded wait. An AutoResearch trial timed out with no submission. The revised trial marked `missing_request` had a file when inspected later. The controller did not capture it, so we kept its fallback. File timestamps indicate a possible publication race. They cannot identify the cause. No trial was replaced. Five AutoResearch desks contained loop directories with at least three Git changes each. The sixth had none. This supports only partial compliance checks.

The 29 measured controller CPU times sum to 71.70 s. One direct observation is missing. Setup cost an additional 7.77 CPU seconds. The history includes [227 original messages](results/feedback.jsonl.gz), one JSON object per line in receipt order. Their method prompts contain 343,268 bytes for public X Factor, 265,463 for revised X Factor and 24,665 for FunSearch. The direct and AutoResearch methods read instructions separately. These bytes exclude model reasoning, host coordination and some initial materials. The system exposed neither exact tokens nor financial cost. The only human direction here was the research brief. No human solved or graded individual trials. Human review time is unmeasured.

## Replay the release

```sh
python3 -B -S evaluation/policies/replay.py
python3 -B -S -m unittest discover -s evaluation/policies/review
python3 -IBS evaluation/policies/review/reproduce_policy.py
```

The first command checks assignment, evidence, timing, messages, selection and unseen scores against two implementations. The third runs another data-only interpreter and an independently written enumeration. It requires the full Git history to reproduce [three weaknesses of the original validator](review/POLICY_AUDIT.md) against its exact source hash. The [current validator](integrity.py) rejects the engine swap, missing score and impossible clock order. It also rejects extra task materials and incorrect native calls. [Controls](review/test_integrity.py). No primary score changed. Verification is separate from regenerating the original model outputs.

## Arithmetic controls

Run these from the repository root with Python 3.10+ on POSIX. All grading and independent finite calculations use the standard library.

```sh
python3 -B -S evaluation/policies/training.py --check
python3 -B -S evaluation/policies/review/controls.py
python3 -B -S evaluation/policies/review/adapter_control.py
python3 -B -S -m unittest discover -s evaluation/policies/review -p test_policy_checker.py
```

## Run the real FunSearch loop

Only the upstream comparison needs third-party packages. Use Python 3.13 with the [registered versions](pins.json). Create a local environment and check out the exact [published code](https://github.com/google-deepmind/funsearch/tree/cc53f274237d7ab05c19df939edbc1f9616a7c19). The checkout directory must be named `funsearch` under the supplied upstream directory. This smoke test verifies predeclared valid and invalid expressions against the ordinary evaluator. It does not make a model call.

```sh
python3.13 -m venv .validation/policy-env
.validation/policy-env/bin/python -m pip install numpy==2.5.5 scipy==1.18.1 absl-py==2.5.1
git clone https://github.com/google-deepmind/funsearch.git .validation/upstream/funsearch
git -C .validation/upstream/funsearch checkout --detach cc53f274237d7ab05c19df939edbc1f9616a7c19
PYTHONPATH="$PWD/.validation/upstream" .validation/policy-env/bin/python -m unittest funsearch.implementation.code_manipulation_test funsearch.implementation.evaluator_test funsearch.implementation.funsearch_test funsearch.implementation.programs_database_test
.validation/policy-env/bin/python -B evaluation/policies/check_fun.py .validation/upstream
```

The upstream project leaves language-model sampling and controlled evaluation open to the operator. [The adapter](fun.py) supplies those two interfaces. In a measured window an investigator receives each actual prompt and returns a proposed expression through [the console](ask.py). The evaluator interprets a small arithmetic language, with no execution of generated Python. The upstream code manages two islands, selects ancestral implementations and formats the next prompt. The host uses a single continuing model context. There is no claim of equivalence to the scale or model in [the original experiments](https://www.nature.com/articles/s41586-023-06924-6).

## Controlled comparison

List the schedule with `python3 -B -S evaluation/policies/bench.py`. Start one observer per ID in an empty private store. Supply `--source` for either X Factor checkout or the [AutoResearch classic method files](../discovery-and-transfer/baseline.json). The latter use paths relative to the skill folder, with the repository license alongside. Omit it for the direct and FunSearch assignments. Use the same Python environment and console for all arms. The operator command for a FunSearch window is

```sh
.validation/policy-env/bin/python -B evaluation/policies/bench.py ID --store PRIVATE --upstream .validation/upstream
```

Hand only `PRIVATE/desks/ID` to a fresh investigator. Their first command is `python3 -B -S ask.py start`. Keep the controller, keys and other desks inaccessible. Wait for a final receipt. Record the real initial prompt, errors, timings and every attempted proposal. Use `--recover` only for a stopped observer. An opened trial cannot restart.

The [arithmetic controls](review/controls.md) and any results from a previous trial are outside the investigator's materials. After disclosure, keep this version as a fixed regression and choose a new independently reviewed population for a fresh comparison.
