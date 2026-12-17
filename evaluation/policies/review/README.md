# Independent arithmetic review

The reviewer received [the protocol](../protocol.md), [problem](../question.txt), implementation and two development controls. The holdout seed was withheld. The review covered the mathematical objective, comparator parity and exposure risks in the supplied files. It did not establish isolation of the runtime environment.

The independent [checker](check_policy.py) uses the squared scalar triple product for each three-row minor. The volume on more than three rows follows from Cauchy–Binet. Summing the one-row deletions counts each minor exactly k−3 times on a k-row set. Cross products supply the two-row squared areas. Direct enumeration over bit masks checks the deletion sets, retained minima, one-step features, selected rows, first-on-tie rule and maxima. The primary implementation uses direct Gram determinants and tuples.

On both development and public-training inputs, exhaustive comparisons agreed on 247,416 prospective choices under one loss and 391,560 under two losses per population. The seven control expressions agreed throughout 336 complete traces across both tasks and populations. [Control table](controls.md). These observations were made before the unseen evaluation.

The reviewer found a parity defect. A leading space or tab was accepted by the common evaluator and rejected by the initial FunSearch adapter's syntax comparison. The corrected adapter checks the same raw length, then uses the stripped expression for both the submitted body and AST comparison. Tests exercise whitespace, invalid operations, Python integer spellings, ties, singular panels and zero credit on only those unseen panels where a selected expression is undefined.

Run from the checkout root.

```sh
python3 -B -S evaluation/policies/training.py --check
python3 -B -S evaluation/policies/review/controls.py
python3 -B -S evaluation/policies/review/adapter_control.py
python3 -B -S -m unittest discover -s evaluation/policies/review -p test_policy_checker.py
python3 -B -S evaluation/policies/review/check_policy.py --seed public-training --compare evaluation/policies --expr d
```

The short adapter control uses a local stand-in for the upstream callback. The separate integration run uses the actual pinned repository, NumPy, SciPy and absl-py. The reviewer spent about 22 minutes including host delays. A separate complete repeat of the development calculations checked the remaining feature comparisons.