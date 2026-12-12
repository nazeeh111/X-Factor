# Learning a measurement policy that tolerates lost observations

The earlier [experimental design problem](../constructive-search/README.md) reached its ceiling. This version changes the question. Can an investigator find a rule that selects informative measurements when an adversary can remove one or two of them? A high score on a familiar panel is insufficient. Selection uses the public training population. An independently committed population measures transfer.

[Protocol](protocol.md) · [Participant question](question.txt) · [Source and schedule pins](pins.json) · [Independent arithmetic](review/README.md) · [Holdout commitment](holdout.sha256)

The objective is the smallest surviving determinant divided by the best possible such determinant, averaged and floored as specified. Report raw ratios and the worst panel. The unweighted model assumes 13 distinct rows, a binary keep or delete choice, and three parameters. These fixtures do not establish performance on real instruments.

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
