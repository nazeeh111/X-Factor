# Diagnostic tests under a hard cap

| Policy class | Minimum expected cost | Worst path of the given optimum |
|---|---:|---:|
| Adaptive, cap 5 | \(47/11\) | 5 |
| Adaptive, no cap | \(130/33\) | 6 |
| Fixed order, cap 5 | \(5\) | 5 |

## Exact optimization for finite instances

Let \(S\) be the states consistent with the observations so far, \(b\) the remaining budget, and \(W(S)=\sum_{s\in S}w_s\). For test \(j\) with cost \(c_j\), write \(S_{j,a}\) for the subset with outcome \(a\). A test splits \(S\) when it has at least two nonempty outcome subsets.

Let \(F(S,b)\) be the minimum weighted sum of additional path costs over \(S\). Use \(+\infty\) for infeasibility. If \(b<0\), return \(+\infty\). If all states in \(S\) have the same intervention and \(b\ge 0\), return 0 and output that intervention. At all other nodes compute

\[
F(S,b)=\min_{\substack{j\text{ splits }S\\c_j\le b}}
\left(c_jW(S)+\sum_{a:S_{j,a}\ne\varnothing}F(S_{j,a},b-c_j)\right),
\]

where the minimum over an empty set is \(+\infty\). Evaluate recursively, optionally memoizing by \((S,b)\), and retain a minimizing test at each finite mixed node. At the root, divide the finite value by the total weight to obtain the minimum expectation. For the uncapped problem, use the sum of all test costs as the initial budget, since no path can spend more than that sum.

Any test constant on \(S\) can be removed by taking its unique reachable child immediately. This preserves every intervention and decreases the costs of paths through the node. Every previously tested column is constant on \(S\), so every candidate that splits \(S\) is unused. This also holds at all descendants. The remaining budget captures the effect of costs already paid, and the identities of previously tested columns need no separate record.

Induct on \(|S|\). At an intervention-homogeneous node, stopping costs zero and is optimal. At a mixed node, any optimal policy can be taken to start with one of the splitting tests in the minimum. All states pay for that test. In each nonempty outcome subset, the policy has a smaller set of states and the full residual budget \(b-c_j\) for each path. By induction the corresponding term is its best attainable weighted cost. Conversely, combining independently optimal children after \(j\) achieves the displayed sum and respects the budget on every reachable path. Any infeasible child makes that first test infeasible. Each split strictly reduces the subset size, so the computation terminates even with nonintegral costs, using exact arithmetic and comparisons.

## Adaptive optima for the seven states

The total weight is 66. Read each edge label as the observed test result.

**Cap 5**

```text
T3
├─ 0 → T1
│      ├─ 0 → C
│      └─ 1 → A
└─ 1 → T4
       ├─ 0 → B
       └─ 1 → C
```

The path costs in state order \(s_1,\ldots,s_7\) are \((5,5,5,3,3,5,3)\). The weighted cost is \(3\cdot24+5\cdot42=282\), giving \(282/66=47/11\).

**No cap**

```text
T1
├─ 0 → T3
│      ├─ 0 → C
│      └─ 1 → B
└─ 1 → T4
       ├─ 0 → B
       └─ 1 → T3
              ├─ 0 → A
              └─ 1 → C
```

The path costs are \((3,3,6,6,3,4,3)\). The weighted cost is \(3\cdot36+4\cdot14+6\cdot16=260\), giving \(260/66=130/33\).

### Lower-bound certificate

If two states have different interventions and differ on just one test, both of their paths must include that test. In particular, \((s_3,s_4)\) forces T3 and \((s_3,s_6)\) forces T4. The path for \(s_3\) therefore must spend at least 5 on those two tests alone.

With cap 5 the root must be T3 or T4. After T3, the 0-branch has weight 24 and contains A and C, requiring at least one more test for every state there at a cost of at least 1. The 1-branch has weight 42 and contains \(s_3,s_6\), so T4 must be its first test because T4 exhausts the remaining budget on \(s_3\). This gives the lower bound \(2\cdot66+24+3\cdot42=282\). After T4, T3 is forced by \((s_1,s_5)\) in the 0-branch and by \((s_3,s_4)\) in the 1-branch. Its cost uses the entire remaining budget, so it must be next in both branches, giving 330.

For the uncapped calculation, the following bounds cover all five possible roots.

| Root | Weighted lower bound | Calculation |
|---|---:|---|
| T1 | 260 | The 0-branch has weight 36 and costs at least \(2\cdot36\) because the cheapest available test costs 2. The 1-branch is \(\{s_3,s_4,s_6\}\) of weight 30 and only T3 and T4 split it. T3 first costs \(2\cdot30+3\cdot27=141\). T4 first costs \(3\cdot30+2\cdot16=122\). The root adds 66. |
| T2 | 287 | The root adds 132. The pairs \((s_1,s_5)\) and \((s_3,s_4)\) force T3 on states of total weight 37. The pair \((s_3,s_6)\) forces T4 on states of weight 27. The sum is \(132+2\cdot37+3\cdot27\). |
| T3 | 279 | The root adds 132 and the mixed 0-branch costs at least 24. In the 1-branch of weight 42, T4 first costs 126. Any other first test costs at least \(1\cdot42\) and T4 is still required on the paths for \(s_3,s_6\), adding \(3\cdot27\). Thus the 1-branch costs at least 123. |
| T4 | 264 | Both branches are mixed and every state needs at least one further test. This gives \(3\cdot66+1\cdot66\). |
| T5 | 264 | The root alone costs \(4\cdot66\). |

Running `python3 certificate.py` prints the exact weighted optima under each choice of root using the recurrence. It also checks the two displayed trees state by state and compares the recurrence against an enumeration of attainable pairs of worst path cost and weighted cost with the unused tests tracked explicitly.

## Fixed order under cap 5

One optimal permutation is \((T3,T4,T1,T2,T5)\). The path for \(s_3\) must execute T3 and T4. Their total cost is 5, so any additional test scheduled before either would violate the cap on that path. This forces the first two positions in any feasible order to be T3 and T4 in either order. Every outcome of either first test leaves at least two interventions possible. After both tests, the outcome pairs in \((T3,T4)\) order determine the intervention as follows.

| Outcomes | Remaining states | Intervention |
|---|---|---|
| \((0,0)\) | \(s_5,s_7\) | C |
| \((0,1)\) | \(s_4\) | A |
| \((1,0)\) | \(s_1,s_2,s_6\) | B |
| \((1,1)\) | \(s_3\) | C |

Thus the 12 feasible permutations all spend 5 on every state, so both the expected cost and worst cost are 5. The fixed-order restriction increases the minimum expected cost by \(5-47/11=8/11\) under the same correctness requirement and cap. Adaptivity achieves that saving by choosing T1 after T3 returns 0, which costs 2 less than T4 on states of total probability \(24/66\).
