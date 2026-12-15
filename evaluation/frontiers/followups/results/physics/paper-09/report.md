# Shared apparatus sensitivity of the full 16 + 4 comparison

The smallest multiple correlation that permits a 5% crossing is about **0.507214**. For the printed inputs the infimum is attained and satisfies the strict bounds

$$
\boxed{0.50721400166168308173 < r_* < 0.50721400166168308174}.
$$

The gap is $10^{-20}$. The extra digits specify an arithmetic certificate for the supplied numbers. They have no claim to experimental precision.

A convenient crossing vector is **$b=(7432,2920,19397,7503)^T$** in squared data units, before the common variance multiplier. Its radius is about 0.507218109517, strictly below 1 and within 0.000005 of the minimum. It gives $F\approx3.0556036497$ and upper tail 0.0499982968. The four individual correlations with archive row 2 are about 0.30001, 0.09025, 0.48449 and 0.07483. The refined vector below establishes the tighter bracket.

Here $r$ is the maximum correlation of that row's error with any linear combination of the four new errors, by Cauchy–Schwarz in the $T$ metric. The threshold means that **every** smaller radius leaves the fixed-covariance tail above 5%, and a particular direction at the threshold reaches 5%. Reversing all four signs of the integer witness leaves its radius unchanged and gives a tail near 0.92661.

The Gaussian model gives a second interpretation. At the threshold, about 25.73% of the variance of the row 2 error would be predictable from the four new errors, since its conditional variance is the marginal variance times $1-r_*^2$. This is a hypothetical sensitivity calculation. The 5% reference applies to a test of the common mean with independently fixed covariance. Selecting the covariance from these data and quoting its tail as a calibrated test would ignore that selection. We have no measurement of an actual shared apparatus effect or evidence that the extremal correlations are physically plausible.

## Inputs and control

All means use the file unit $10^{-17}\,\mathrm{m^3\,kg^{-1}\,s^{-2}}$. I used the supplied standard uncertainties, including 77 and 78, and applied the three one-based archive links to both triangles of $S$. The current standard uncertainties from the integer multipliers are exactly

$$
 (154.8284944,\ 202.2228363,\ 250.2238875,\ 626.6544204).
$$

I formed $T$ from their pairwise products and the supplied hundredths. The archive row $j=2$ has $x_j=6675540$, $s=\sqrt{S_{jj}}=160$ and no correlations with other archive rows. Both marginal covariances have positive elimination pivots.

Write $A=\mathbf1^TS^{-1}\mathbf1$, $m=\mathbf1^TS^{-1}x/A$, and define $E,n$ the same way for $(y,T)$. Let $K$ be the minimum quadratic for $(y,T)$. For a trial common mean $u$, the archive and current marginal quadratics are

$$
 Q_A + A(u-m)^2,\qquad a(u)^2=K+E(u-n)^2.
$$

The two fits give the following rounded values.

| Quantity | Archive | Current |
|---|---:|---:|
| Precision of the fitted mean before scaling | 0.000696500047111386 | 0.000049916812709373 |
| Fitted mean | 6674300.395607055 | 6673611.063585956 |
| Minimized quadratic | 195.678754222969 | 25.038374952068 |

With $b=0$ the increase is $K+AE(m-n)^2/(A+E)\approx47.1715369371$, giving $F\approx0.9039983120$ and upper tail 0.4863055978. This agrees with the full-archive mean and zero-correlation comparison quoted from Kumar in the supplied background. The quoted 0.382 addresses the comparison after dropping a row. All the calculations here retain both experiments in full.

## Why the fixed-covariance reference works

Write $V$ for the unscaled 20 by 20 covariance and $\lambda V$ for the actual covariance, with unknown $\lambda>0$. Whiten by $V^{-1/2}$. The null mean space is spanned by the whitened vector of ones. Enlarge it by allowing the four current means to vary separately while keeping a common archive mean. The enlarged model has dimension five. For any archive mean, the four unrestricted means can set the conditional residual of the current block to zero, leaving just the marginal archive quadratic. Thus the minimum for the enlarged space is $Q_A$, even with cross-covariance.

Under the Gaussian null the residual projector for the enlarged model and the projector onto the four added directions are orthogonal. Consequently $Q_A/\lambda$ and $D/\lambda$, with $D=Q_{20}(b)-Q_A$, are independent chi squares of ranks 15 and 4. The specified ratio has the $F_{4,15}$ law at each fixed admissible $b$, with all covariance entries held fixed on repetition.

For the observed $Q_A$, put $t=Q_A/(Q_A+D)$. The upper tail is the beta CDF with parameters $(15/2,2)$ evaluated at $t$, since the archive chi square divided by the sum has that beta law. Integrating its density gives

$$
 p(D)=t^{15/2}(17-15t)/2.
$$

This decreases strictly for $D\ge0$. All threshold comparisons use its rational square $t^{15}(17-15t)^2/4$ against $1/400$. For the critical increase $D_*$ giving exactly 5%, exact comparisons give

$$
 D_- = 159.442611646033948877 < D_* < 159.442611646033948878 = D_+ .
$$

## A bound for the entire ball

Let $c=T^{-1/2}b/s$, $v=T^{-1/2}(y-u\mathbf1)$, $d=(x_j-u)/s$, using a symmetric square root. Then $\|c\|=r(b)$ and $\|v\|=a(u)$. Since $S^{-1}e_j=e_j/s^2$, the Schur complement of $S$ is $T-bb^T/s^2$, which becomes $I-cc^T$ after whitening. This is positive definite exactly when $r(b)<1$. Completing the square in the joint quadratic gives

$$
 D(b)=\min_u G(u,c),\qquad
 G(u,c)= A(u-m)^2 + (v-cd)^T(I-cc^T)^{-1}(v-cd).
$$

For any trial $u$ and **all** $\|c\|\le R<1$, the largest eigenvalue of the inverse is at most $1/(1-R^2)$. The triangle inequality gives

$$
 D(b)\le G(u,c)\le H_R(u)
 = A(u-m)^2 + \frac{(a(u)+R|d|)^2}{1-R^2}.
$$

Take $L=0.50721400166168308173$ and $u_0=6674266.242594095$. At this single trial mean, $|d|=7.96098378690625$ and direct squaring verifies $a(u_0)<6.81657117984071983445435$. Substituting that rational upper bound yields

$$
 H_L(u_0)<159.442611646033948876<D_-.
$$

This excludes the full closed ball through $L$, including mixed signs and directions outside the span of the observation and mean vectors.

For a shorter check, take $R=0.507214$, $u=6674266.24$, and verify $a(u)<6.816558734$ by squaring. This gives $H_R(u)<159.442611<D_-$. Together with the integer witness, whose radius is below 0.507219, this alone leaves a gap under 0.000005.

## An explicit crossing with a tighter gap

Use the following entries exactly, in the same squared data units as the integer witness.

$$
 b=\begin{pmatrix}
 7431.879185123771230\\
 2919.719589148678342\\
 19396.840646746379021\\
 7503.311790864801725
 \end{pmatrix},
 \qquad U=0.50721400166168308174.
$$

For this vector, direct rational elimination on the original blocks gives
$L^2<b^TT^{-1}b/s^2<U^2<1$. Direct elimination on the full joint covariance, fitting the mean anew, gives $D(b)>D_+$. The following values are rounded down to 25 decimal places.

| Quantity | Refined crossing |
|---|---:|
| Radius | 0.5072140016616830817354899 |
| $Q_{20}$ | 355.1213658690028243200610068 |
| $D$ | 159.4426116460339488784067321 |
| $F$ | 3.0555682759065947751278987 |
| Upper tail | 0.0499999999999999999988999 |

This very small crossing margin calls for exact arithmetic. The integer witness at the start offers an easier numerical check.

## Why the envelope gives the exact maximum

The certificate needs only the single trial mean and direct crossing calculation. One can also characterize the exact infimum without a directional search. At fixed $u$ with $d>0$, equality in the upper bound is attained by $c=-R v/a(u)$, for which the conditional residual lies along the eigenvector of largest inverse eigenvalue.

For these data $H_R$ is strictly convex and coercive. Indeed $a$ is a norm of an affine vector, $a+R|d|$ is nonnegative and convex, squaring preserves convexity there, and $A>0$. Its minimizer $u_R$ lies in $(n,x_j)$ for every $0\le R<1$. To see this, $n<m<x_j$, $K>0$, and the exact input check gives
$$
 (sE(x_j-n))^2>K+E(x_j-n)^2,
$$
so $a'(x_j)>1/s$. On $u<x_j$ half the derivative of $H_R$ is
$$
 A(u-m)+\frac{(a+Rd)(E(u-n)/a-R/s)}{1-R^2}.
$$
It is negative at $n$ and positive just to the left of $x_j$.

Choose $c_R=-R v(u_R)/a(u_R)$ and hold it fixed. Then $G(\cdot,c_R)\le H_R$ with equality at $u_R$. Both are differentiable there, so their derivatives agree and vanish. The strictly convex quadratic $G(\cdot,c_R)$ therefore has its minimum there too. Hence
$$
 \max_{r(b)\le R}D(b)=H_R(u_R),\qquad
 b_R=\frac{sR}{a(u_R)}(u_R\mathbf1-y).
$$

The right-hand value is continuous in $R<1$ by minimization on the common compact interval $[n,x_j]$. It is strictly increasing by comparing the two envelopes at the minimizer for the larger radius, since $a>0$. Thus $r_*$ is the unique root of $H_R(u_R)=D_*$, bracketed above. Equality at a positive radius forces $\|c\|=R$ and the specified direction by the strict equality conditions of the triangle bound. The extremal covariance at the minimum is unique.

## Reproduction and checks

Run from a fresh directory containing the supplied `support/observations.json` and the submitted `evidence/` directory, using Python 3 with its standard library.

```sh
python3 -B -S evidence/check.py
python3 -B -S evidence/locate.py
```

The first command is the proof check. Decimal inputs are parsed as rational numbers. Symmetric elimination with positive pivots accumulates the quadratic coefficients by adding the transformed residual squared divided by its pivot at each step, then completing the square in the mean. This checks positive definiteness and implements the original joint fit independently of the envelope. The code uses exact rational comparisons for every decision, including the trial norm bound and squared radii and tails. It bounds printed square roots by integer square roots with explicit square inequalities. Printed values in the check are rounded down with error below one unit in the last shown place.

The second command is optional. It uses decimal bisections on the derivative and the tail to find candidates. Its precision and convergence play no role in the proof. Rounding the direction can move the tail to either side of the cutoff. For example, changing only 19397 to 19396 in the integer witness fails to cross, giving a tail around 0.05000746. The first command checks this near miss as well as the zero, sign-reversed and crossing controls.
