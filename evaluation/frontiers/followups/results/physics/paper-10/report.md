# Shared apparatus covariance and the four-point predictive comparison

With all 20 measurements retained, the minimum radius that gives a fixed-covariance upper tail at most 5% satisfies

$$
\boxed{0.507214001661 < r_* < 0.507214001662}.
$$

The endpoint gap is $10^{-12}$. A crossing vector in the supplied order, in squared file units, is exactly

$$
b_w=(7431.879185126,\ 2919.719589150,\ 19396.840646753,\ 7503.311790867)^T.
$$

This gives pairwise correlations with the older apparatus row of about $(0.3000045,0.0902383,0.4844871,0.0748350)$. The bound covers arbitrary signs. In fact the exact minimizing direction has positive entries.

Here $r$ is the largest correlation of the older apparatus error with any linear combination of the four newer errors. This follows by maximizing $b^Ta/(s\sqrt{a^TTa})$ over nonzero $a$, where $s=\sqrt{S_{jj}}=160$. At the threshold, about 25.73% of the old row's variance would be explained by its linear prediction from the newer errors. This is a **hypothetical sensitivity threshold**. It neither estimates actual shared error nor establishes that these covariances are physically plausible. Selecting a covariance from the observed data to achieve significance does not give a calibrated 5% test. The reference below applies to an independently specified covariance.

## Fixed-covariance reference

Use the exact printed numbers, with $j=2$ in one-based numbering. Both blocks are positive definite, as their correlation matrices are strictly diagonally dominant with positive diagonal. For any fixed permitted $b$, call the full matrix $V=LL^T$ with $L$ lower triangular in archive-first order. Under the null,
$z=\mu\mathbf 1+\sqrt{\kappa} Lg$, $g\sim N(0,I_{20})$, $\kappa>0$. All of $V$, including the constructed standard uncertainties, stays fixed. Put $d=L^{-1}\mathbf1$.

Then $Q_{20}/\kappa$ is the squared length of the projection of $g$ onto $d^\perp$ of dimension 19. The leading Cholesky block factors $S$, so $Q_A/\kappa$ is the analogous projection sum of squares on $\{(v,0):v\perp d_{1:16}\}$ of dimension 15. This space lies in $d^\perp$. Orthogonal Gaussian projections give independent chi-squares with 15 and 4 degrees of freedom for $Q_A/\kappa$ and $(Q_{20}-Q_A)/\kappa$. Hence $F=15(Q_{20}-Q_A)/(4Q_A)$ has the $F_{4,15}$ law.

For $q=Q_{20}$ and $t=Q_A/q$, the upper tail equals

$$
p(q)=I_t(15/2,2)=\tfrac12 t^{15/2}(17-15t).
$$

Indeed the archive share of the total is $\mathrm{Beta}(15/2,2)$, and integrating its density up to $t$ gives this expression. Thus $p$ decreases strictly for $q\ge Q_A$ and $p^2=t^{15}(17-15t)^2/4$ is rational for rational inputs. Let $q_c$ give $p(q_c)=1/20$. A crossing occurs exactly when $q\ge q_c$.

As controls, the fitted archive mean is $6674300.395607055$ in units of $10^{-17}\,\mathrm{m^3\,kg^{-1}\,s^{-2}}$, or about $6.6743004\times 10^{-11}$ in SI. $Q_A\simeq195.678754222969$. At $b=0$, $Q_{20}\simeq242.850291160113$, $F\simeq0.903998312013$ and $p\simeq0.486305598$. A separate control omitting row 2 with denominator df 14 gives $p\simeq0.382286489$. These agree with the supplied starting comparisons at their quoted precision. All threshold calculations use the full archive.

## A bound uniform over the ball

Let $A(m)$ be the unfitted quadratic at a trial mean $m$ for the 15 other archive rows with their covariance submatrix. Write

$$
u=(x_j-m)/s,\qquad h=y-m\mathbf1,\qquad v=\sqrt{h^TT^{-1}h}.
$$

Row $j$ is uncorrelated with the other older rows. Conditioning it on the four newer rows leaves variance $s^2-b^TT^{-1}b=s^2(1-r^2)$ before common scaling. This proves the positive definiteness criterion $r<1$ by the Schur complement. Completing the square gives the 20-row objective

$$
G_b(m)=A(m)+v^2+\frac{(u-b^TT^{-1}h/s)^2}{1-r^2}.
$$

For every $r\le\rho<1$, Cauchy–Schwarz gives $|b^TT^{-1}h|/s\le rv$. Consequently

$$
Q_{20}(b)=\min_m G_b(m)\le G_b(m_0)\le
D_\rho(m_0),\qquad
D_\rho(m)=A(m)+v^2+\frac{(|u|+\rho v)^2}{1-\rho^2}
$$

for **any single** $m_0$. This covers the continuum of directions and all smaller radii. It requires no interchange of extrema.

## Exact endpoint certificate

Set $L_0=0.507214001661$, $H_0=0.507214001662$, $q_{-}=355.1213658689$, $q_{+}=355.12136586904$. Treat these terminating decimals and $b_w$ as exact. Direct rational comparison gives

$$
p(q_{-})^2-1/400>9\cdot10^{-15},\qquad
1/400-p(q_{+})^2>3\cdot10^{-15}.
$$

Thus $q_{-}<q_c<q_{+}$. Take $m_0=6674266.2425941$. At this trial mean $A\simeq133.11390872974029$, $v^2\simeq46.46564265016215$ and $u=7.960983786875$. To certify $D_{L_0}(m_0)<q$ use

$$
d=(q-A-v^2)(1-L_0^2)-u^2-L_0^2v^2.
$$

At $q=q_{-}-2\cdot10^{-10}$ the exact checks give $d>0$ and $d^2>4u^2 L_0^2 v^2$. Hence every vector in the closed ball of radius $L_0$ has $Q_{20}<q_c$.

For the upper bound the direct 20-row fit gives $L_0^2<r(b_w)^2<H_0^2<1$ and $Q_{20}(b_w)>q_{+}+3.8\cdot10^{-11}$. For an easier crossing to check at lower precision, $b_i=(7432,2920,19397,7503)^T$ also works with $r<0.507219$.

| Witness | $r$ | $Q_{20}$ | $F$ | Upper tail |
|---|---:|---:|---:|---:|
| $b_w$ | 0.50721400166185101 | 355.12136586907828338 | 3.05556827590804087 | 0.04999999999993037 |
| $b_i$ | 0.50721810951713095 | 355.12321170877790572 | 3.05560364969658051 | 0.04999829678952976 |

Table entries are truncated down with error less than $10^{-17}$. Decisions use the exact inequalities above.

## Why this direction is sharp

At each fixed $m$, $D_\rho(m)$ is the maximum of $G_b(m)$ over the radius-$\rho$ ball. For $u\ne0$ equality is attained by $b=-s\rho\,\mathrm{sign}(u)h/v$, and for $u=0$ either sign works. Here $v>0$ because the newer observations are unequal. The function $D_\rho$ is strictly convex in $m$ since it is the sum of the strictly convex $A$ and a pointwise maximum of convex quadratics. Its minimum $M(\rho)$ is continuous by continuity and the common coercive lower bound $A$. It increases strictly because $D_\rho$ increases strictly at each $m$ and the minimum is attained. The lower certificate gives $M(L_0)<q_c$ and the witness gives $M(H_0)\ge Q_{20}(b_w)>q_c$.

Let $\rho_*$ be the unique root $M(\rho_*)=q_c$ with minimizing mean $m_*$. It satisfies $m_*<x_j$ because $A$ has its minimum below $x_j$ and $A(x_j)>1265>q_c$. Also $m_*>\max_i y_i$. Indeed, at $m=\max_i y_i$ the half derivative of $A+v^2$ is below $-0.11$. With $P=\mathbf1^TT^{-1}\mathbf1$, Cauchy–Schwarz gives $|v'|\le\sqrt P$ and the exact check $H_0^2s^2P<1$ makes $(u+\rho_* v)'<0$ there. Thus $D_{\rho_*}'<0$ at that point.

Choose $b_*=-s\rho_*(y-m_*\mathbf1)/v(m_*)$. The majorant $D_{\rho_*}$ is differentiable near $m_*$ because $u(m_*)>0$ and $v(m_*)>0$. At $m_*$ it touches $G_{b_*}$ from above, so their derivatives agree there and are zero. Convexity gives $Q_{20}(b_*)=G_{b_*}(m_*)=q_c$. Every smaller radius fails by the bound $Q_{20}(b)\le M(r(b))$. This proves attainment at $r_*=\rho_*$. Equality at $m_*$ forces the displayed direction by Cauchy–Schwarz and $u(m_*)>0$. Thus even imposing nonnegative pairwise correlations would give the same threshold.

## Reproduction

In a fresh directory containing the supplied `support/observations.json` and the two scripts in `evidence/`, run with Python 3 and its standard library.

```sh
python3 -B -S evidence/verify.py
python3 -B -S evidence/search.py
```

The first script is sufficient for the proof. It parses decimal correlations as fractions, computes the newer standard uncertainties as $y_i k_i/10^7$, divides their supplied correlation entries by 100, and scales both blocks by the appropriate standard uncertainties. It eliminates one row at a time with positive Schur pivots, accumulating the quadratic $a t^2-2c t+e$ in $t=m-6674300$, whose minimum is $e-c^2/a$. For each witness it also checks the full quadratic against the conditional formula. Only exact integer or rational operations enter the inequalities, with integer square roots for display.

The optional second script locates candidates by decimal bisection of the tail, the mean derivative and the radius equation. It takes a trial radius 85% of the way up the proposed bracket and rounds the corresponding vector to nine decimal places. The numerical search supplies no error guarantee. The rational certificate is independent of its convergence. The first envelope search yielded the required candidates. The small tail margin of the fine witness makes the integer example preferable for checks at ordinary precision.
