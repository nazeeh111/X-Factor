# Bounded constructive search

Use `integrations.search.late_acceptance` when you have a feasible start, a cheap way to propose a neighbor, and a score to minimize. Choose a domain-specific solver whenever it better fits the problem.

For example, this proposal exchanges one element of a fixed-size subset. Run the code with the X Factor checkout on Python’s import path.

```python
from integrations.search import late_acceptance

weights = (3, 5, 8, 13, 21, 34)
target = 29

def exchange(subset, rng):
    removed = rng.choice(sorted(subset))
    added = rng.choice(sorted(set(range(len(weights))) - subset))
    return (subset - {removed}) | {added}

def error(subset):
    return abs(sum(weights[i] for i in subset) - target)

result = late_acceptance({0, 1}, exchange, error, seed=42, evaluation_budget=100)
print(sorted(result.candidate), result.cost, result.evaluations)
```

The budget includes one score call for the initial candidate and one for each proposal. Return an `int` or `fractions.Fraction` for feasible candidates and `None` for an invalid proposal. The initial candidate must be feasible. To maximize an objective, return its negative. Provide a deterministic score and use the supplied random generator for repeatable proposals. Each move receives a deep copy of the current state and returns the proposed state.

A proposal can replace the current candidate if its cost is at most the current cost or at most the cost saved `history_length` steps ago. The history starts with the initial cost and records the current cost after each proposal. The default length is 64. A length of one gives greedy hill climbing with ties. The return value holds the lowest-cost candidate seen and the total evaluations used. An optional `on_improvement(result)` callback receives a snapshot at the initial evaluation and at every strict improvement.

Check the returned candidate against the original constraints and objective using an independent checker. Optimality requires separate evidence. The acceptance rule follows the late-acceptance hill-climbing method of Edmund K. Burke and Yuri Bykov. [European Journal of Operational Research (2017)](https://doi.org/10.1016/j.ejor.2016.07.012)
