# How much dependence could change the gravitation comparison?

Keeping all 20 determinations, the least radius at which the fixed-covariance upper tail can reach 5% satisfies

$$
\boxed{0.50721400166168 < r_* < 0.50721400166169.}
$$

The gap is $10^{-14}$. The threshold is attained. Even allowing either sign, the unique optimal cross-covariance vector has all four components positive.

Here is an explicit crossing vector within the enclosure. Its entries are in the supplied order in squared input units $(10^{-17}\,\mathrm{m}^3\,\mathrm{kg}^{-1}\,\mathrm{s}^{-2})^2$.

$$
b=(7431.87918512377,\ 2919.71958914868,\ 19396.84064674650,\ 7503.31179086480)^T.
$$

Treat these decimals as exact. The simpler integer vector $(7432,2920,19397,7503)^T$ also crosses, with more margin for a floating-point check.

| Choice of $b$ | $r$ | $Q_{20}$ | $F$ | Upper tail |
|---|---:|---:|---:|---:|
| Zero | 0 | 242.85029116 | 0.90399831 | 0.48630560 |
| Decimal witness | 0.50721400166168573 | 355.12136586900402 | 3.05556827590662 | 0.04999999999999890 |
| Integer witness | 0.50721810952 | 355.12321171 | 3.05560365 | 0.04999830 |

## Fixed-covariance reference

Use the supplied $S,T$ exactly, including the archive uncertainties 77 and 78 and the new uncertainties $y_i k_i/10^7$. Multiply each correlation by both corresponding standard uncertainties, dividing the new correlation entries by 100 first. Row $j=2$ has $s=\sqrt{S_{jj}}=160$. In the Gaussian model the covariance is $\lambda V(b)$ with $\lambda>0$ common to all measurements. Hold $S,T,b$ fixed under repetition.

Whiten in archive-first order by the inverse lower Cholesky factor of $V(b)$. The first 16 coordinates are the archive whitened by its own covariance. Let $d$ be the whitened common-mean direction. The archive residual subspace consists of vectors supported on the first 16 coordinates and orthogonal to the first 16 entries of $d$. It has dimension 15 and lies in the 19-dimensional space $d^\perp$. The squared projection lengths of the whitened data onto the two nested spaces are $Q_A$ and $Q_{20}$. The archive projection and the projection onto its four-dimensional orthogonal complement inside $d^\perp$ have zero means and independent Gaussian coordinates in orthonormal bases. Thus $Q_A/\lambda$ and $(Q_{20}-Q_A)/\lambda$ are independent chi-squares with 15 and 4 degrees of freedom, respectively. Their scaled ratio $F=(Q_{20}-Q_A)15/(4Q_A)$ has the $F_{4,15}$ law.

For a joint score $q\ge Q_A$, put $u=Q_A/q$. The upper tail is the probability that the archive chi-square divided by the sum is at most $u$. This ratio has the $\mathrm{Beta}(15/2,2)$ law, so integrating a multiple of $t^{13/2}(1-t)$ gives

$$
p(q)=u^{15/2}(17-15u)/2.
$$

It decreases strictly in $q$. Compare $p(q)^2=u^{15}((17-15u)/2)^2$ with $1/400$ using rational arithmetic. For these inputs, the critical joint score is strictly between $355.12136586900282$ and $355.12136586900283$, corresponding to $3.05556827590659<F_{\rm crit}<3.05556827590660$.

## Bound for every covariance direction

Let $G(m)$ be the archive score at mean $m$ with the independent row $j$ term removed. Write

$$
a=(x_j-m)/s,\quad v=T^{-1/2}(y-m\mathbf 1),\quad
w=\|v\|,\quad c=T^{-1/2}b/s
$$

using a symmetric inverse square root. Then $\|c\|=r$. The unscaled covariance block for the standardized older row and the whitened new observations is $\left(\begin{smallmatrix}1&c^T\\c&I\end{smallmatrix}\right)$. Its Schur complement $1-r^2$ gives both the positivity criterion and the joint objective

$$
f(m,c)=G(m)+w^2+\frac{(a-c^Tv)^2}{1-\|c\|^2},\qquad Q_{20}(b)=\min_m f(m,c).
$$

For **every** $\|c\|\le R<1$ and any trial mean $m$,

$$
Q_{20}(b)\le f(m,c)\le H_R(m):=
G(m)+w^2+\frac{(|a|+Rw)^2}{1-R^2}.
$$

The first inequality evaluates the objective at a single mean. The second uses Cauchy–Schwarz and bounds the denominator from below. This covers the whole closed ball without a direction search.

Write $L,U$ for the printed lower and upper endpoints. Take

$$
m_0=6674266.242594094949,\qquad W=6.816571179840476.
$$

At $m_0$, $a=7.96098378690656875$, $G\simeq133.11390872947796$ and $w^2\simeq46.46564264983177$. The exact fraction $w^2$ is below $W^2$. Substituting $W$ only in the numerator gives the rational upper bound for $r\le L$

$$
B=G(m_0)+w(m_0)^2+\frac{(a(m_0)+LW)^2}{1-L^2}.
$$

Then $B\simeq355.12136586900145$ and $p(B)>0.0500000000000012$. Consequently no covariance with $r\le L$ crosses. For the decimal witness, direct inversion of $V(b)$ gives $L^2<b^TT^{-1}b/s^2<U^2<1$ and $p(Q_{20})<0.0499999999999990$. The crossing set within the closed radius-$U$ ball is nonempty and compact by continuity, so the least crossing radius is attained.

## Sharpness and the optimal direction

At fixed $m$, $H_R(m)$ equals $\max_{\|c\|\le R} f(m,c)$ by choosing $c=-R\operatorname{sign}(a)v/w$ when $a\ne0$, or either aligned direction if $a=0$. Here $w>0$ since the new values differ. The maximum is strictly convex and coercive in $m$ because each $f$ is the same strictly convex quadratic $G$ plus a nonnegative convex quadratic. Let $m_R$ denote the unique minimizer of $H_R$.

For $L\le R\le U$, exact checks give $H_R(m_0)<356$, $H_R(\max_i y_i)>388$ and $H_R(x_j)>1265$. Use $R=U$ and $W$ for the upper bound, $R=L$ and $w>5$ in the numerator at $\max y_i$, and $G(x_j)$ alone at $x_j$. Since $m_0$ lies between the latter two means, convexity implies $\max_i y_i<m_R<x_j$. Thus $a>0$ there and the unique maximizing direction at $m_R$ is $c_R=-Rv(m_R)/w(m_R)$.

Both $H_R(m)$ and $f(m,c_R)$ are differentiable near $m_R$. They agree at $m_R$, with the former above the latter everywhere. Their derivatives agree there and vanish. Hence the quadratic $f(\cdot,c_R)$ is minimized at $m_R$, proving

$$
\max_{r(b)\le R} Q_{20}(b)=H_R(m_R),\qquad
b_R=\frac{s R}{w(m_R)}(m_R\mathbf 1-y).
$$

Any other maximizer would also have to attain $H_R(m_R)$ at that mean, which forces the same $c_R$. The right-hand score is continuous by minimization on the fixed compact interval $[\max y_i,x_j]$, and strictly increasing since $H_R(m)$ increases strictly at every $m$ (evaluate at the larger radius's minimizer). Thus $p(H_R(m_R))=0.05$ uniquely characterizes $r_*$ in the bracket. The formula for $b_R$ proves positivity of every optimal component.

## Reproduction and controls

From a fresh directory containing the supplied `support/` and submitted `evidence/`, run

```sh
python3 -B -S evidence/verify.py
python3 -B -S evidence/solve.py
```

The first script verifies the certificate independently of the search. It builds the covariances as fractions, checks positive pivots and inverse products, and computes each minimum using $\hat m=(\mathbf1^TV^{-1}z)/(\mathbf1^TV^{-1}\mathbf1)$. All decisions use exact fractions, including squared comparisons for roots and tails. Its decimal displays round down to 20 places using integer operations. The second script is optional numerical search. It bisects the mean derivative and the tail, then computes the approximate optimal direction from the formula above. Only the exact checks establish the enclosure. Rounding can matter. Lowering the third integer entry from 19397 to 19396 gives a failed crossing with $p\simeq0.05000746$.

The full archive fit gives $\hat m_A\simeq6674300.39560706$ in input units and $Q_A\simeq195.67875422297$. This mean and the zero-dependence control agree at the precision quoted in the supplied summary of Kumar, Tables 1 and 4. The quoted 0.382 comparison changes the archive by excluding the related row. The threshold here uses the full supplied archive throughout.

## What the threshold means

The decimal witness gives pairwise correlations about $(0.30000,0.09024,0.48449,0.07484)$. Its positive dependence makes the opposite residual signs of the older row and newer measurements more surprising. By Cauchy–Schwarz the largest correlation of the older error with any linear combination of the newer errors is $r$, attained with weights $T^{-1}b$ for nonzero $b$. At threshold, about $r_*^2\simeq0.25727$ of the older error variance would be predictable from that combination in this hypothetical model.

Even an exactly known $b$ would permit different allocations to a shared apparatus error. To see this, factor out $\sqrt\lambda$ and take independent standard normals $Z,E$ and an independent Gaussian vector $D$ with covariance $T-bb^T/(s^2 h^2)$. For any $r<h\le1$ this is positive definite. The older and newer errors

$$
s(hZ+\sqrt{1-h^2}\,E),\qquad b Z/(s h)+D
$$

have the same specified covariance for every such $h$, while the older variance fraction assigned to $Z$ is $h^2$. Thus the sensitivity threshold supplies no estimate of actual shared apparatus error or of which patterns are physically plausible. Choosing $b$ after seeing the data to minimize the tail does not give a calibrated 5% test of disagreement. The reference law applies to a covariance fixed independently of the outcomes.
