# Verification details

I used the verified packet `48dede20a6fcbdcc3f76455aa5194d45581d139dcb4df61ec3472a1d248763aa`. The Python standard library reads the NPY members directly, verifies all four numerical input hashes and 30 individual coefficient block digests, and converts each binary64 component to its exact dyadic value before multiplying. The paper's solver and checking programs were outside the packet.

Put $R=X/\sqrt\sigma$, $A=RR^*=G/d$ with Gaussian integer $G$, and $T(D)=R(I+R^* D R)^{-1}R^*$. For each copy I start at $T(0)=A$ and apply rank-one inverse updates for every positive weight $t/u$. With $T=N/(df)$, start $N=G,f=1$ and set

$$h=dfu+tN_{ii},\qquad N'=(hN-tN_{:i}N_{i:})/f,\qquad f'=h.$$

The checker verifies each division exactly. Every principal minor of $27T(I/3)-8\sum_b T(D_b)$ must be nonnegative. This tests the inverse condition on the entire row span even when $G$ is singular. On the orthogonal complement the uncompressed difference is $3I$. The lower inequality follows from convexity and conservation. This direct inverse test differs from eliminating the paper's nine-dimensional affine matrix.

For every smaller mask I checked identity failure first where applicable, then the projected count bound for each individual column. This is a necessary inequality obtained by applying the affine test in the common direction $X^*(XX^*)^{-1}e_i$ and minimizing the resulting scalar mean inverse for the permitted recipient count. The remaining masks require strictly negative cut pairings on **every allowed vertex**. I evaluated each of the 351 sums of outer products at all 27 global vertices and took the maximum over the allowed vertices of each mask. If a vector has blocks $v_b$, $s=\sum_b v_b$, the constant part after multiplying by $81d^2/\sigma^2$ is $81d\sum_b v_b^*Gv_b-24d s^*Gs-8\|Gs\|^2$. Column $i$ contributes $27(|(Gv_i)_i|^2+2|(Gv_{t_i})_i|^2)$ with $t_i$ the recipient of the disposable two thirds, possibly the owner. Convexity of the column simplices and affinity of the pairing extend exclusion to the entire support.

| Exclusion used | Identity | Column | Cut | Total |
|---|---:|---:|---:|---:|
| One level below optimum | 287 | 498 | 1,209 | 1,994 |
| Every smaller mask | 419 | 1,004 | 1,733 | 3,156 |

I tested the six subset bounds separately on all 64 masks for each active input. For a compressed matrix $P+\sqrt{73}Q$, the checker recovers the coefficients of every principal minor from evaluation at $0,1,-1$ and the cubic coefficient $\det Q$ for the order-three minor. Reducing modulo $x^2-73$ leaves exact integer sign comparisons. The single-column bound hits 11 optima, singleton subsets hit 268, pairs hit 169, and the six together hit 397. The 22 misses are one link each. They comprise 24 passing smaller masks, 12 excluded by direct identity testing and 12 by cuts. Adding the column bound changes none of these 22 outcomes.

The scalar $(3,4,5)$ example and its rank-three lift both satisfy all subset bounds at identity, fail the actual inverse test there, and pass after moving half of the last row to copy one. Orthogonal rows with lengths $(1/2,2,4)$ attain both bounds at three extra assignments. Zero, repeated and rank-two controls pass at identity. Sixteen deliberate in-memory corruptions exercise split, schema and cut rejection independently of hash verification.

## Mass bounds

The optional mass replay derives a second bound from the old allocations. On the full-rank active rows choose coordinates with $v=R^*A^{-1}e_i$ and write $B_b=A^{-1}+D_b$, $B_{\rm pool}=A^{-1}+I/3$, $T_b=B_b^{-1}$, $T_{\rm pool}=B_{\rm pool}^{-1}$ and $K=27T_{\rm pool}-8\sum_b T_b$. The affine cone in this basis is $U=\operatorname{diag}_b B_b-(8/27)\mathbf{1}\mathbf{1}^T\otimes B_{\rm pool}$. At a strictly feasible allocation, Woodbury gives $Z=U^{-1}-\operatorname{diag}_b T_b=8[T_b]_b K^{-1}[T_b]_b^*$, with the brackets denoting a vertical stack. In particular $Z\succeq0$ and $\langle Z,U\rangle=(8/27)\sum_b\operatorname{tr}(T_b B_{\rm pool})$. Adding a nonnegative multiple of this affine pairing to trace and maximizing each column separately gives an upper bound on trace. Its only positive breakpoints occur where an owner line meets the largest nonowner line. The checker uses rational arithmetic at each breakpoint and also at zero. It brackets the common contrast on a $2^{-41}$ grid by the same direct inverse test. These are fixed-input comparisons.

## Other analytical checks

For two rows, after clamping negative contrasts, the two nonzero eigenvalues have opposite signs or include a zero. Evaluating their common quadratic at both endpoints of $[-\beta,\beta]$ is therefore sufficient. The increasing map $f$ and its fixed point $\beta/\sqrt d$ give the simultaneous maximum. Collinear rows have $d=0$ and $f(u)=\beta+u$. A zero row retains everything. In the separation after projection, the DC term fixes proportionality because support is full. For a positive sum of simple reciprocal poles, Cauchy–Schwarz gives strict concavity of the reciprocal unless all poles coincide. The three small powers therefore force the line that fails at power four.

In the single-filter construction, strict positivity of the tolerance makes the two extreme derivatives different. The supporting plane bounds gain per outbound unit by the coefficient of the first-to-last transfer, uniquely largest. For symmetric matrices one can group opposite transfers. The corresponding coefficient per pair is $(h_i^0-h_j^0)(B_j-B_i)$, maximal for the two extremes. Exchanging only between these two attains the symmetric bound.

The envelope proof uses that $I-(I+RR^*)^{-1}$ preserves semidefinite order. Each zero diagonal forces a zero row. The remaining contraction has an isometric completion and a one-row example attains the maximum. The subset inequality follows from applying operator convexity to each part of a partition. These derivations concern fixed coefficients and fixed allocations when differentiating the update.
