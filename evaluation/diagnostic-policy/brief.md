# Diagnostic tests under a hard cap

A dispatcher must determine the correct intervention for one hidden equipment state. The state is drawn once and stays fixed. State probabilities are proportional to the weights below. Tests are deterministic, and each can be used at most once along a path. A policy must be correct for every listed state. It may stop as soon as the intervention is determined, even if several states remain possible. Test costs add along a realized path. Policies are deterministic.

| State | Weight | Intervention | T1 | T2 | T3 | T4 | T5 |
|---|---:|:---:|---:|---:|---:|---:|---:|
| s1 | 8  | B | 0 | 0 | 1 | 0 | 0 |
| s2 | 7  | B | 0 | 1 | 1 | 0 | 1 |
| s3 | 13 | C | 1 | 1 | 1 | 1 | 1 |
| s4 | 3  | A | 1 | 1 | 0 | 1 | 1 |
| s5 | 13 | C | 0 | 0 | 0 | 0 | 0 |
| s6 | 14 | B | 1 | 1 | 1 | 0 | 1 |
| s7 | 8  | C | 0 | 1 | 0 | 0 | 0 |

The costs of T1 through T5 are respectively 1, 2, 2, 3 and 4.

1. Give an exact method for arbitrary finite instances of this model with strictly positive weights and costs. Prove that it optimizes expected cost subject to a cap on **every** realized path, or detects infeasibility. Address whether the history of previously tested columns must be stored separately from the remaining possible states.
2. For this instance, minimize expected cost with cap 5, and separately with no cap. For both cases give an optimal decision tree, the exact expected cost and the tree's worst path cost. Include a reproducible lower-bound certificate, such as an exact recurrence and sufficient auditable computation to reproduce the reported optimum. A numerical value or a feasible tree alone is insufficient.
3. Under cap 5, solve the restricted policy problem where a single permutation of all five tests is fixed before any outcomes. The dispatcher takes the next test in that order until the intervention is known. It cannot skip a scheduled test, even when its outcome is already implied by previous outcomes. Give an optimal order, exact expected cost, worst cost, and a reproducible justification of optimality. Quantify the difference in expected cost from the adaptive optimum and explain what the comparison establishes.
