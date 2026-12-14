# When one directed transfer beats uniform sharing

14 December 2026, 06:50 UTC. This is a mathematical and numerical follow-up **after** seeing the symmetric, envelope and asymmetric two-row results. The prediction below precedes implementing the directed solver. The manuscript must separate this follow-up from the original [plan](code/framework_plan.md), [envelope](code/envelopes.md) and [two-row prediction](code/two_rows.md). No claim of priority.

## Objective and scope

Fix one frequency, positive penalty $\sigma$, $g\ge2$ measured rows $X$, and discrepancy tolerance $\epsilon>0$. Allocate mass $w_{bi}\ge0$ of residual $i$ to copy $b$, with $\sum_b w_{bi}=1$. Minimize the fraction assigned to other copies $\ell=1-\operatorname{tr}(W)/g$. This objective penalizes sharing relative to **the given labels**. It measures neither rank nor communication bytes. Let

$$
L=\sigma I+X^*X/g,\quad P_i=L^{-1/2}x_i^* x_i L^{-1/2}/g,\quad
H_b=I-\sum_iP_i+g\sum_i w_{bi} P_i.
$$

Require $g^{-1}\sum_b H_b^{-1}\preceq (1+\epsilon) I$. The arithmetic mean is $I$ and the inverse mean is at least $I$. No row sum condition. Each $H_b$ is positive definite. This is a criterion on a local response, with maps, weights and duals fixed. Grouped consensus already implements the transformed residuals. The question is which weights to supply.

## One exact family

Choose
$$
a=\sqrt{\frac{g\epsilon}{2+g\epsilon}},\quad a<c<1,\quad
0<\tau<1-c,\qquad h^0=(1+c,1,\ldots,1,1-c).
$$
Use one filter, $\sigma=1$ and $|x_i|^2=h_i^0/\tau-1$. All rows are nonzero. Then $L=1/\tau$ and $H_b=h_b=\tau+\sum_i w_{bi}(h_i^0-\tau)$.

**Prediction.** The unique minimizer moves just $\delta=(c-a)/(1+c-\tau)$ of column 1 from copy 1 to copy $g$. All other columns are unchanged. It has $\ell_*=\delta/g$. The best common contrast $W=tI+(1-t)\mathbf1\mathbf1^T/g$ costs $(g-1)(1+c-\tau)/c$ times as much, strictly more than $2(g-1)$. Allowing an independent contrast per column with equal off-diagonal entries is still strictly suboptimal for $g>2$.

**Derivation.** The proposed transfer produces $h^*=(1+a,1,\ldots,1,1-a)$. Its inverse gap $2a^2/[g(1-a^2)]$ equals $\epsilon$. Write $B_b=1/(h_b^*)^2$. By convexity of $\sum_b 1/h_b$ and the supporting plane at $h^*$, every feasible vector satisfies $\sum_b B_b(h_b-h_b^*)\ge0$. Subtract the initial response and use the column sums to get

$$
(c-a)(B_g-B_1)\le\sum_{i,b\ne i}(h_i^0-\tau)(B_b-B_i)w_{bi}
\le(1+c-\tau)(B_g-B_1)g\ell.
$$

The last coefficient can be attained only for $i=1,b=g$. This proves optimality and uniqueness. The common contrast produces $1\pm tc$ at the ends and 1 elsewhere, hence its largest feasible value is $a/c$. This proves the ratio. For instance choose $c=(1+a)/2$ and $\tau=(1-c)/2$ at fixed $\epsilon$ as $g$ grows. No dimension-independent factor suffices for this rule.

More generally, let $r=(1-B_1)/(B_g-B_1)=(2+a)(1-a)^2/4<1/2$. Requiring uniform transfers to the $g-1$ other copies in each column bounds the mean coefficient in that column by $(1+c-\tau)(B_g-B_1)(1+(g-2)r)/(g-1)$. Indeed the average difference of the $B$ values is largest for the smallest $B_i$, and column 1 has both that minimum and the largest input. Thus even the column-specific uniform restriction costs at least $(g-1)/(1+(g-2)r)$ times the unrestricted minimum. At fixed positive $\epsilon$, $1-a=O(1/g)$, so this lower bound also grows without bound.

For $g=3,\epsilon=1/8,c=3/4,\tau=1/8$ the powers are $(13,7,1)$ and $a=\sqrt{3/19}$. The common contrast penalty factor is exactly $13/3$. This example has one coefficient dimension. It makes no assertion about typical filter banks.

## Certificates for measured coefficient rows

Set $D_0=I_g\otimes(I-\sum_iP_i)-\mathbf1\mathbf1^T\otimes I/[g(1+\epsilon)]$. A Schur complement gives the equivalent affine matrix inequality
$$
D(W)=D_0+g\operatorname{diag}_{b}\left(\sum_i w_{bi}P_i\right)\succeq0.
$$
It suffices to work on the span of the rows. In the complement all local matrices are identity. For any positive semidefinite $Y$ of the same size,

$$
\operatorname{tr}(W)\ \le\ \operatorname{tr}(W)+\langle Y,D(W)\rangle
\ \le\ \langle Y,D_0\rangle+
\sum_i\max_b\{\mathbf1_{i=b}+g\langle Y_{bb},P_i\rangle\}.
$$

A feasible matrix and any such upper bound on the trace bracket the minimum loss. Slater feasibility follows from uniform columns. Both the [Schur complement and barrier method](https://web.stanford.edu/~boyd/cvxbook/) and [semidefinite optimization](https://web.stanford.edu/~boyd/papers/sdp.html) are standard tools. The [existing grouped updates](https://openaccess.thecvf.com/content_ICCV_2017/papers/Choudhury_Consensus_Convolutional_Sparse_ICCV_2017_paper.pdf#page=3) and the [prior audit](../review/sources.md) delimit any contribution.

## Planned checks

* Verify the scalar example in exact arithmetic, the asymptotic obstruction with independent values of $g$ and a case in which the identity already suffices. Verify complex rows, repeated vectors, accidental rank deficiency, already feasible and zero cases. Test direct inverses in coefficient space, PSD bounds and permutations. Include a control that conserves every column but violates the inverse constraint. Compare the unrestricted numerical rule to [the exact two-row optimum](code/two_rows.md).
* Use actual coefficients from each of the three envelope trajectories at iterations 1, 10, 50, 100 and 250, in both image groups. Directly evaluate each of the 544 stored real FFT bins. Compare the realized common contrast, the earlier guarded envelope and the unrestricted matrix on exactly the same coefficients. Record the number of identity cases, lower and upper bounds, infeasibilities, numerical failures and CPU. Retain all instances. Use an absolute target width of $10^{-5}$ in mean off-diagonal mass per instance. A numerically small primal–dual gap is evidence at floating precision. Only the symbolic argument establishes the exact theorem.
* An implementation may use early exit at a feasible identity, row reduction or backtracking. Report costs separate from the training run. Do not infer training gain, wall time gain or a general convergence result from this local comparison.
