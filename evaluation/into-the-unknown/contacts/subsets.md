# What is forced onto a subset of the copies?

14 December 2026, 10:30 UTC. The [support experiment](question.md) already has an exact numerical answer. The column bound was sharp on only 11 of 419 active cases. Can the one-copy curvature argument in [the earlier note](../proposal/commuting.md) explain more of those answers? This is an analysis of exposed data. No results of this subset calculation have been inspected yet.

## A necessary condition for any number of copies

For a set $S$ of $k$ copies, with $0<k<g$, put $p=k/g$, $H_b=L^{-1/2}M_bL^{-1/2}$ and $F=\sum_{b\in S}H_b/g$. Two applications of convexity of inversion give
$$
p^2 F^{-1}+(1-p)^2(I-F)^{-1}\preceq \frac{1}{g}\sum_b H_b^{-1}\preceq (1+\epsilon)I.
$$
The leftmost inverse factors commute. Each eigenvalue $z$ of $F$ must therefore satisfy
$$
(z-p)^2\le\epsilon z(1-z),\qquad
z\le u_p=\frac{2p+\epsilon+\sqrt{\epsilon^2+4\epsilon p(1-p)}}{2(1+\epsilon)}.
$$
The lower bound on $z$ follows from the upper bound for the complement.

Fix a candidate support, including self assignments. Let $\alpha_i$ be 1 if all permitted recipients of column $i$ lie in $S$, its minimum retained share if only its owner is forced into $S$, and 0 otherwise. Every feasible assignment satisfies
$$
k\sigma I+\sum_i \alpha_i x_i^*x_i\preceq\sum_{b\in S} M_b\preceq g u_p L.
$$
Only the support pattern enters this test. Unequal ownership floors can be used unchanged. This is necessary by the argument above. Satisfying the tests independently need not yield weights for all sets at once.

For $g=3$ and $\epsilon=1/8$, the upper endpoints are $(19+\sqrt{73})/54$ and $(35+\sqrt{73})/54$. Check all six proper nonempty subsets on the row span. Take a congruence by $X^*$ and clear positive denominators. Principal minors up to order three then live in the rationals extended by $\sqrt{73}$, and signs can be compared using only integers. The complement of the row span automatically passes. Once a column has at least one outside recipient, its total required allocation in $S$ is independent of the names of its other allowed recipients. Cache these repeated tests within each instance.

## Test

Compute the least number of extra links satisfying all subset conditions on each of the 419 active systems. Use the original endpoints, groups, owners and row data. Keep the single-column projection as a control. Compare lower bounds with the certified optima, recording misses and any contradiction. Also test the one-copy rule alone. I expect the joint rule to explain more than half of the active minima, and some patterns to pass the six tests without a feasible allocation. Recheck the bound on orthogonal rows, and construct a small counterexample if a support test is insufficient. No support certificates from this analysis replace the previous witnesses.
