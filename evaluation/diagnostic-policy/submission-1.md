# Diagnostic tests under a hard cap

| Policy class | Minimum expected cost | Worst cost of the displayed policy |
|---|---:|---:|
| Adaptive, cap 5 | $47/11$ | 5 |
| Adaptive, no cap | $130/33$ | 6 |
| Fixed order, cap 5 | $5$ | 5 |

The adaptive policy saves $8/11$ in expected cost relative to the best fixed-order policy under cap 5.

## Exact method

Let $S$ be the remaining possible states, $W(S)=\sum_{s\in S}w_s$, and $b$ the remaining path budget. Define $F(S,b)$ to be the minimum weighted **additional** cost, with each state weighted by its original $w_s$. Divide by $W(S)$ to obtain the conditional expected additional cost. Reaching a given history filters the original state distribution, so the conditional probabilities on $S$ are proportional to the original weights.

If all states in $S$ have the same intervention, set $F(S,b)=0$. Otherwise, let $S_{t,a}$ be the subset giving outcome $a$ on test $t$. Compute
$$
F(S,b)=
\min_{t:\ c_t\le b,\ t\text{ splits }S}
\left(c_tW(S)+\sum_{a:\ S_{t,a}\ne\varnothing} F(S_{t,a},b-c_t)\right).
$$
A test splits $S$ if at least two outcome subsets are nonempty. The minimum of an empty set is $+\infty$. Store one minimizing test at each finite entry and recursively use its minimizing continuations. Begin at the full state set and the specified cap. For the uncapped problem one can use $b=\sum_t c_t$, a bound on every path when each test can be used at most once.

To justify the state representation, every previously tested column has a constant outcome on $S$. A test constant on $S$ has a single reachable child with the same state set. Deleting that node and continuing directly at its child preserves correctness, respects the test-use constraint, and reduces path costs. Thus an optimum can use only tests that split, and every splitting test is necessarily unused along any history reaching $S$. The previously tested columns need no separate storage. The remaining budget still matters, since histories reaching the same state set can differ in cost.

Induct on $|S|$. In a homogeneous set, stopping costs zero, the smallest possible cost. In a mixed set an optimal policy, if one exists, starts with an affordable splitting test. Each reachable child has a smaller state set and inherits the same reduced cap $b-c_t$. By induction, the weighted additional cost on that child is at least the corresponding entry of $F$. The first test charges $c_t$ to every state in $S$, yielding the lower bound in the recurrence. Conversely, if a first test has finite child entries, their minimizing continuations combine into a correct policy, with every reachable path within budget and with weighted cost equal to the recurrence term. Any infinite child makes that first test infeasible. If every term is infinite, no feasible policy exists. Recursion terminates because every split strictly reduces the state set along a path. With a finite instance, the number of reachable pairs $(S,b)$ is finite even for exact noninteger costs.

## Adaptive optima

The total weight is 66. The capped optimum uses the following tree.

```text
T3
  0 → T1
        0 → C  (s5, s7)
        1 → A  (s4)
  1 → T4
        0 → B  (s1, s2, s6)
        1 → C  (s3)
```

The cost on the $T3=0$ branch is 3 for weight 24. The cost on the $T3=1$ branch is 5 for weight 42. The expected cost is $(24\cdot3+42\cdot5)/66=282/66=47/11$, and the worst cost is 5.

The uncapped optimum uses this tree.

```text
T1
  0 → T3
        0 → C  (s5, s7)
        1 → B  (s1, s2)
  1 → T4
        0 → B  (s6)
        1 → T3
              0 → A  (s4)
              1 → C  (s3)
```

The cost is 3 for the 36 units of weight reaching $T1=0$, 4 for the 14 units at $s6$, and 6 for the 16 units at $s3,s4$. The expected cost is $(36\cdot3+14\cdot4+16\cdot6)/66=260/66=130/33$, and the worst cost is 6.

### Lower-bound certificate

For each imposed first test the exact weighted costs from the recurrence are:

| Budget | T1 | T2 | T3 | T4 | T5 |
|---|---:|---:|---:|---:|---:|
| 5 | $\infty$ | $\infty$ | 282 | 330 | $\infty$ |
| 12, equivalent to uncapped | 260 | 371 | 279 | 330 | 465 |

The capped row also follows by inspection. On the path for $s3$, test T4 distinguishes it from $s6$, and T3 distinguishes it from $s4$. Each is the only column that distinguishes the respective pair. Together they consume the entire cap, so the root must be T3 or T4. With T3 first, the outcome 1 branch must use T4 immediately since it contains $s3$ and has budget 3. The outcome 0 branch is mixed, and T1 resolves it at the minimum test cost of 1. With T4 first, outcome 1 needs T3 for $s3,s4$, and outcome 0 needs T3 for $s1,s5$, a pair differing only on T3. Each branch has budget 2 and must use T3 immediately.

This Python code reproduces both rows. Finite values are computed with integer arithmetic.

```python
from functools import cache
from math import inf

weights = [8, 7, 13, 3, 13, 14, 8]
labels = "BBCACBC"
outcomes = ["00100", "01101", "11111", "11011",
            "00000", "11101", "01000"]
costs = [1, 2, 2, 3, 4]
tests = range(len(costs))
all_states = tuple(range(len(weights)))

def root_cost(states, budget, test):
    cost = costs[test]
    if cost > budget:
        return inf
    children = [
        tuple(s for s in states if outcomes[s][test] == answer)
        for answer in "01"
    ]
    if any(not child for child in children):
        return inf
    return cost * sum(weights[s] for s in states) + sum(
        optimum(child, budget - cost) for child in children
    )

@cache
def optimum(states, budget):
    if len({labels[s] for s in states}) <= 1:
        return 0
    return min(root_cost(states, budget, t) for t in tests)

assert [root_cost(all_states, 5, t) for t in tests] == [
    inf, inf, 282, 330, inf
]
assert [root_cost(all_states, sum(costs), t) for t in tests] == [
    260, 371, 279, 330, 465
]
```

## Fixed order under cap 5

The path for $s3$ has to reach both T3 and T4 by the pairwise argument above. Under a permutation, that path incurs every scheduled test up through whichever of those two tests comes second. Their combined cost is 5, so they must occupy the first two positions in either order. The other three tests can appear in any order after them, giving at most $2\cdot 3!=12$ feasible permutations.

The pairs $(T3,T4)$ of outcomes are $(0,0)$ for $s5,s7$ with label C, $(0,1)$ for $s4$ with label A, $(1,0)$ for $s1,s2,s6$ with label B, and $(1,1)$ for $s3$ with label C. Every pair determines the intervention. Each outcome of either first test by itself is possible under at least two different interventions, so every state takes both scheduled tests. Consequently all 12 permutations are feasible and have expected and worst cost 5. One optimal permutation is $(T3,T4,T1,T2,T5)$.

The gap is $5-47/11=8/11$. On the adaptive branch $T3=0$, the dispatcher can take T1 for cost 1 where the fixed permutation must take T4 for cost 3. The adaptive policy uses T4 on the other branch, where it is needed. The expected saving is therefore $2\cdot24/66=8/11$. This instance exhibits a strict advantage from choosing tests based on earlier outcomes at the same worst-path cap, even though both policy classes may stop early.
