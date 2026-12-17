# Structure beyond two residuals

Prediction recorded 14 December 2026 at 06:58 UTC. The general barrier solver passed a synthetic pilot after a numerical repair and the first real-data job has been launched. I have not examined that job's output. The [three-copy problem](directed.md) and previous [envelope results](../README.md) motivated these follow-up questions. Both assume the same column sums and free row sums.

## A lower bound from the individual columns

Write $P_i=r_i^*r_i$ and $A=I-\sum_i P_i$. Let $h_+>1$ be the larger solution of
$$
\frac{1}{g}\left[\frac1h+\frac{(g-1)^2}{g-h}\right]=1+\epsilon,\quad 0<h<g.
$$
The mean constraint implies $H_i\preceq h_+ I$ for each copy separately. In fact, on any unit vector $v$ the scalar responses $h_b=v^*H_bv$ sum to $g$, and $1/h_b\le v^*H_b^{-1}v$. For fixed $h_i$ the remaining reciprocals have their smallest sum when the remaining responses are equal. The displayed left side increases above 1 as $h$ goes from 1 to $g$.

But $H_i\succeq A+g w_{ii}P_i$. The rank-one inequality therefore gives
$$
w_{ii}\le \min(1,1/[g r_i(h_+ I-A)^{-1}r_i^*]).
$$
Use 1 when the denominator vanishes. Averaging one minus these caps yields a lower bound on sharing using only one inverse of dimension at most $g$. If nonzero rows are mutually orthogonal, the bound is exact. Keep the indicated mass and divide each remainder equally among the other copies. On each eigenvector the responses are the capped value and $g-1$ equal values, or the original feasible profile in that direction. Between orthogonal directions the responses decouple.

## A scalar resource allocation for every commuting instance

When the $P_i$ commute, their nonzero directions split into parallel classes orthogonal to each other. In each class let $s_i=g\|r_i\|^2$ for its members and zero otherwise, $\tau=1-\sum_i s_i/g$, and $h_i^0=\tau+s_i$. The response for that class at copy $b$ is $h_b=\tau+\sum_i w_{bi}s_i$. Each nonzero column affects exactly one class. All classes can use all copies because the row sums are free.

Any vector $h\ge\tau$ with sum $g$ can be realized at minimum total off-diagonal cost
$$
C(h)=\sum_{i:s_i>0}(h_i^0-h_i)_+/s_i .
$$
A net reduction forces at least that much outgoing mass in column $i$. Achieve equality by sending precisely the excess from every donor to the receiving copies in proportion to their net deficits. Zero columns within this class need no allocation for it. Globally zero columns keep their own mass. Thus the optimum fraction is the sum of the optimal class costs divided by $g$.

If the identity is feasible it has zero cost. Otherwise minimize $C$ subject to $\sum_b 1/h_b\le g(1+\epsilon)$ and the preceding simplex constraint. The uniform vector is strictly feasible. The reciprocal multiplier $\lambda$ must be positive, since the unique unrestricted minimum is infeasible. The optimal response vector is unique by strict convexity of the reciprocal term in the Lagrangian. Actual transfers may be nonunique.

For fixed $\lambda>0$ and sum multiplier $\nu$, a receiver has level $u=\sqrt{\lambda/\nu}$. Rows initially below $u$ rise to $u$. For a positive donor with $\nu>1/s_i$, reduce its response to $\sqrt{\lambda/(\nu-1/s_i)}$ if that level is below $h_i^0$. Otherwise keep its initial level. This follows by minimizing the one-dimensional Lagrangian on either side of $h_i^0$. The level $u$ lies between $\tau$ and 1. Search that interval to meet the sum constraint, since each response is nondecreasing with $u$. The optimal reciprocal sum for the penalized problem is nonincreasing with $\lambda$ by adding the two optimality inequalities, so a second scalar search can enforce the active constraint.

## Checks

Test random real and complex scalar designs, systems with orthogonal parallel classes and a null row. Compare with the unrestricted numerical primal and dual certificates, including the fully orthogonal case and the exact $(13,7,1)$ example. Recheck the cheap column bound using every successful observed probe from the earlier three-channel design test. Report slack, exact identity cases, all failures and numerical tolerances. These are consequences of a fixed inverse-response model. No priority or rate of convergence is asserted.
