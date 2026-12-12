# Least total sharing when the spectral information is incomplete

Follow-up prediction of 12 December 2026, 23:33 UTC. The [symmetric calculation](channel_rule.md), its two color experiments, the earlier collapse tests and part of the 48-panel sweep have already run. No implementation or numerical test of the refinement below has run. This is a post-pilot deduction. A rule for an uncertainty set has a different quantifier from a rule for a single known image.

## A sharp worst case

Use $g\ge2$ rows, $g$ equally penalized copies, $\sigma>0$ and $\varepsilon>0$. Write $R=X/\sqrt{g\sigma}$, $T=R(I+R^*R)^{-1/2}$. Allow **any** real nonnegative matrix $W$ with column sums one. Entry $w_{bi}$ allocates the indicated fraction of squared residual $i$ to copy $b$. Row sums need not be one. For $A_b=\operatorname{diag}_i(g w_{bi}-1)$, consider the relative inverse gap before projection

$$
F_R(W)=g^{-1}\sum_b (I+T^* A_b T)^{-1}-I.
$$

The terms being inverted are the relative Hessians. Their average is identity. The gap is positive semidefinite by convexity of the inverse.

Suppose $RR^*\preceq U=\operatorname{diag}(u_i)$, $0\le u_i<\infty$. Set $j_i=u_i/(1+u_i)$. A **fixed** $W$ over that uncertainty set has exact worst-case gap

$$
\sup_R\|F_R(W)\|_2=\max_i\left\{g^{-1}\sum_b\frac{1}{1+j_i(gw_{bi}-1)}-1\right\}.
$$

Indeed, $TT^*=I-(I+RR^*)^{-1}\preceq J=\operatorname{diag}(j_i)$. Write $T=J^{1/2} C$ with $C$ a contraction by using zero rows where $j_i=0$. For $H=J^{1/2} A_b J^{1/2}$,

$$
(I+C^*HC)^{-1}\preceq I+C^*((I+H)^{-1}-I)C .
$$

Apply inverse Jensen to the isometry with blocks $C$ and $(I-C^*C)^{1/2}$ and the block matrix $\operatorname{diag}(I+H,I)$. Averaging gives the upper bound. Equality in the norm follows by taking only a maximizing row nonzero with squared norm $u_i$. A single coefficient column suffices. In fact the same maximum holds for a single known matrix with $RR^*=U$, by orthogonality of the nonzero rows.

## Minimum allocation

Minimize all off-diagonal mass $g-\operatorname{tr}(W)$ under this uniform guarantee. In column $i$, fix its diagonal mass. The average reciprocal in the bound is minimized by dividing the remaining mass equally among the other copies, strictly when $j_i>0$ and the off-diagonal entries differ. Equal sharing is feasible, so the optimal diagonal mass is at least $1/g$. Write $w_{bi}=t_i\mathbf1_{b=i}+(1-t_i)/g$ with $0\le t_i\le1$. The column gap is the increasing function

$$
h(t_i j_i),\qquad h(s)=\frac{(g-1)s^2}{(1-s)(1+(g-1)s)} .
$$

If $\beta$ is the positive solution of $(g-1)(1+\varepsilon)\beta^2-\varepsilon(g-2)\beta-\varepsilon=0$, the unique optimum has $t_i=\min(1,\beta/j_i)$, with $t_i=1$ for a zero column bound. When the optimum hits the endpoint there is no off-diagonal mass in that column. The earlier chord rule is therefore minimax among all these allocations given only the scalar spectral bound $U=\|R\|^2 I$. The label of a weak channel can now matter. Relabeling all inputs must still relabel the allocation.

## A constructive bound at the observed codes

For a realized $R$, select an envelope with small total sharing. When $u_i>0$ set $z_i=\min(1/u_i,B)$ and $B=1/\beta-1$. Take $z_i=B$ when $u_i=0$. Then $t_i=\beta(1+z_i)$. The best sum of contrasts certified this way is obtained from a packing problem

$$
\max\sum_i z_i,\quad 0\le z_i\le B,\qquad R^*\operatorname{diag}(z_i)R\preceq I .
$$

For positive $z$ the last constraint is equivalent to $RR^*\preceq\operatorname{diag}(1/z_i)$ by a Schur complement. An envelope with $u_i<1/B$ can be enlarged to $1/B$ without changing its optimum. Zero $z_i$ represents an infinite bound by continuity, using convex combinations with a strictly feasible positive vector. A dual upper bound is $\operatorname{tr}Y+B\sum_i y_i$ for $Y\succeq0$, $y_i\ge0$ and $(RYR^*)_{ii}+y_i\ge1$. For collinear rows the primal is fractional knapsack in order of increasing row energy. For orthogonal rows the independent per-column bounds above are exact.

For general rows compare two feasible envelopes, the scalar spectral bound and $u_i=\sum_k|(RR^*)_{ik}|$. The latter dominates the Gram by diagonal dominance. Use the one with the larger sum of contrasts at each frequency. This cheap choice can never share more than the chord rule on **identical codes**. It need not solve the packing problem. Neither the packing optimum nor the minimax allocation need be optimal for unconstrained allocation at a single realized nonorthogonal $R$. For instance, identical rows already permit no sharing because their Hessians agree. The bound controls an inverse response at fixed coefficients and duals. It implies neither a better training objective nor a faster calculation.

## Checks to run

- Test the worst-case formula against dense complex solves with arbitrary column sums of one, unequal row sums, zero bounds, dependent rows, and attainment by a single row. Check orthogonal equality, minimizer, larger-diagonal violations, a deliberately unsafe use of only the Gram diagonal and the collinear packing dual. Include an example separating the allocation from the realized symmetric rule.
- In the same alternating calculation as the earlier three-channel runs, test the new rule on seeds 345, 2217 and an unused seed 6102. Keep the same two MIR crops per seed, 32 by 32 pixels, eight filters, 250 steps, $\rho=3$, $\sigma=2.2$, $\lambda=0.1$, $\varepsilon=1/8$. Keep all three reference strategies (singleton, spectral chord and symmetric eigensolve). Existing matching runs may be reused. Use a cyclic channel test for the new seed. Compare allocation volume on the same coefficient arrays, actual training endpoints and CPU cost separately. Record adverse and failed results.
- Give prior credit for [Jensen's operator inequality](https://arxiv.org/abs/math/0204049), [inverse bias in distributed Hessian estimates](https://arxiv.org/abs/1905.11546), [diagonal preconditioning by semidefinite programming](https://arxiv.org/abs/2209.00809) and the [earlier grouped consensus formulation](framework_plan.md). The intended claim is the sharp criterion for this allocation problem and the choice it suggests. Searches limited to those literatures cannot establish priority.
