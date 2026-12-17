# A smaller dual bound from the same weights

This is a post hoc deduction from the affine test in [directed.md](../proposal/directed.md). Only the certificate changes. Let $d>0$ be the working dimension, $k=1+\epsilon$, and $\mathcal C$ the product of column simplices. Write

$$
 B(Y)=\max_{V\in\mathcal C}\{\operatorname{tr}V+\langle Y,D(V)\rangle\}.
$$

For $Y\succeq0$ and feasible $W$, the optimum loss lies between $1-B(Y)/g$ and $\ell(W)$. Its bracket width is $(B(Y)-\operatorname{tr}W)/g$.

## Removing a positive term

At a strictly feasible witness set $M=\operatorname{diag}_b H_b(W)$, $E=\mathbf1\otimes I_d/\sqrt g$, $S=M^{-1}E$, $T=E^*S$ and $F=kI-T$. Then $D(W)=M-EE^*/k$. Inverting this update gives

$$
 Y_0=\mu D(W)^{-1}=\mu M^{-1}+Y_1,\qquad
 Y_1=\mu S F^{-1}S^*\succeq0.
$$

Discarding a positive term from a generic dual matrix need not improve the bound. Here the cap $H_b(W)\preceq h_+I$ from [commuting.md](../proposal/commuting.md) gives, for **every** $V\in\mathcal C$,

$$
 \langle\mu M^{-1},D(V)\rangle
 =\mu\left[\sum_b\operatorname{tr}(H_b(W)^{-1}H_b(V))
       -\frac{\operatorname{tr}T}{k}\right]
 \ge \mu d\left(\frac{g}{h_+}-1\right).
$$

Indeed $\sum_b H_b(V)=gI$ and $T\preceq kI$. Evaluation at a maximizer for $B(Y_1)$ proves the same lower bound on $B(Y_0)-B(Y_1)$. It is positive for $\mu>0$ since $h_+<g$. This proof does not require commuting rows or a central-path assumption.

Now put $a_{bi}=g\langle(Y_1)_{bb},P_i\rangle$ and $\Delta_i=\max_{b\ne i}a_{bi}-a_{ii}$. For $\alpha\ge0$,

$$
 B(\alpha Y_1)=\alpha\langle Y_1,D_0\rangle
 +\sum_i\left[1+\alpha a_{ii}+(\alpha\Delta_i-1)_+\right].
$$

This convex piecewise linear expression is bounded below by a feasible trace. Its minimum occurs at zero or at a positive breakpoint $1/\Delta_i$. The checker also tests scale one. Identity dispatch uses $Y=0$ and needs no inverse of a possibly singular cone.

## Exact replay without square roots

[exact.py](exact.py) treats binary64 components as dyadic rationals, sets $\sigma=11/5$ and $k=9/8$, and divides each stored mass column by its exact sum. In the source pass it forms $G=XX^*$ exactly. The separate rounded-Gram pass identifies and reports any required shift. For $Q=L^{1/2}X^*$,

$$
 Q^*H_bQ=A_b=\sigma G+G\operatorname{diag}(w_b)G,\qquad
 Q^*Q=\bar A=\sigma G+G^2/g.
$$

Thus test $\operatorname{diag}_b A_b-(\mathbf1\mathbf1^T/(gk))\otimes\bar A$. Even when $G$ is singular, $Q$ maps onto the entire row span and the complementary test is strictly positive. If $\operatorname{tr}G\le g\sigma\epsilon$, identity is already feasible because $T\preceq I+X^*X/(g\sigma)$.

Every positive dispatch has full row rank. The displayed congruence is then invertible on the working span, preserving the inverse trace pairings for both duals. The checker clears denominators and uses fraction-free Hermitian elimination with exact division checks. A zero pivot requires a zero remaining row. The determinant ratio $\det(A+uu^*)/\det A-1=u^*A^{-1}u$ supplies each rank-one pairing. Subtracting the local inverse terms produces $Y_1$ with cone pairing $\mu\sum_b\operatorname{tr}(A_b^{-1}\bar A)/(gk)$.

For common contrast, $D(t)=C+tN$ with $C=I-EE^*/k\succ0$. On active bins $t_*=-1/\lambda_{\min}(C^{-1/2}NC^{-1/2})$. This value merely locates two grid points spaced at most $3/2^{40}$ apart. Exact tests certify feasibility below and infeasibility above. Convexity and feasibility at zero bracket the largest contrast, hence the minimum common loss. Negative contrasts cost more than zero.

The JSON mean bounds use integer numerators, rounded outward for each bin at scale $10^{14}$, with denominator $16\,320\cdot10^{14}$. Gap ceilings use that scale without the bin count. Printed floating means are for convenience.
