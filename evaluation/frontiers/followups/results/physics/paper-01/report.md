# How much shared error could change the comparison?

Keeping all 20 measurements, the smallest radius capable of a 5% crossing is about **0.507214**. More precisely, my enclosure is

$$
0.507214001661 < r_* < 0.507214001662.
$$

The width is $10^{-12}$ for the printed data. A simple crossing vector, in squared file units and in the supplied order, is
$b=(7432,2920,19397,7503)^T$. It has $r\approx0.50721811$, $F\approx3.05560365$ and upper tail $\approx0.04999830$. A second vector below certifies the tighter upper endpoint.

**Interpretation.** This is a sensitivity result. The radius is the largest absolute correlation of the apparatus-row error with any linear combination of the four new errors. Indeed, maximizing $|b^Tc|/(s\sqrt{c^TTc})$ over $c\ne0$ gives $r$ by Cauchy–Schwarz, where $s=\sqrt{S_{jj}}=160$. The direction matters. For example, the tighter witness has pairwise correlations about $(0.30000,0.09024,0.48449,0.07484)$. Positive correlations can make the observed high old value and low new values harder to reconcile. Nothing here measures an actual shared effect or determines whether such a direction is physically plausible.

## The reference calculation

Assume Gaussian errors with the specified block covariance multiplied by a single unknown $\lambda>0$, and a common true mean. Fix all covariance inputs, including $b$, across repetitions. Write $V$ for the unscaled joint matrix. Factor $V=BB^T$ with $B$ lower triangular and positive on the diagonal. Whiten using $W=B^{-1}$, so $WVW^T=I_{20}$. The first 16 transformed observations then use exactly the archive whitening. The archive residual space, padded with four trailing zeros, lies in $(W\mathbf1)^\perp$. The respective dimensions are 15 and 19. The two fitted sums of squares are the squared lengths of the corresponding orthogonal projections of the whitened data. Both projections annihilate the mean. Hence $Q_A/\lambda$ and $(Q_{20}-Q_A)/\lambda$ are squared lengths in orthogonal subspaces of a standard Gaussian, independent chi-squares with 15 and 4 degrees of freedom. Their mean-square ratio in the order new increment over archive is $F_{4,15}$.

Set $D=Q_{20}-Q_A$, $t=Q_A/(Q_A+D)$. The upper tail at $F=15D/(4Q_A)$ is the lower tail at $t$ of a $\mathrm{Beta}(15/2,2)$ variable by the independent chi-square ratio. Integrating its density proportional to $z^{13/2}(1-z)$ gives
$$
p(D)=t^{15/2}(17-15t)/2.
$$
This decreases with $D$ and its square is rational for rational input. Choosing $b$ after inspecting the observations does **not** give a calibrated 5% test of that selection procedure. Each value of $p$ here is the reference tail if the particular covariance had been specified independently.

## A bound for every direction

Let $A,I,Q_A$ be the archive fitted mean, information $\mathbf1^TS^{-1}\mathbf1$ and residual sum. Define $Y,J,Q_Y$ similarly for the new block alone. For a trial mean $m$ put
$$
d=T^{-1/2} b/s,\qquad u=(x_j-m)/s,\qquad
v=T^{-1/2}(y-m\mathbf1),\qquad L=\|v\|=\sqrt{Q_Y+J(m-Y)^2},
$$
using the symmetric square root. Row $j=2$ is isolated in $S$, so conditioning on the archive subtracts $b(x_j-m)/s^2$ from the new residual and leaves unscaled covariance $C=T-bb^T/s^2$. Its whitened form $I_4-dd^T$ is positive definite exactly when $r=\|d\|<1$. Completing the archive square and using this Schur complement yields
$$
D(b)=\min_m H_d(m),\qquad
H_d(m)=I(m-A)^2+(v-u d)^T(I_4-dd^T)^{-1}(v-u d).
$$

For **any** chosen $m$ and all $\|d\|\le R<1$, the largest eigenvalue of the inverse is $1/(1-\|d\|^2)$. The triangle inequality gives
$$
D(b)\le H_d(m)\le E_R(m):= I(m-A)^2+
\frac{(L+R|u|)^2}{1-R^2}. \tag{1}
$$
This upper bound on the increment gives a *lower* bound on the radius necessary for rejection. No sign restriction, direction sample or optimization accuracy enters (1).

## Exact comparison at both endpoints

Use the file unit $10^{-17}\,\mathrm{m^3\,kg^{-1}\,s^{-2}}$. With archive links indexed from 1, new uncertainties $y_i k_i/10^7$, and new correlations given in hundredths, the two fitted triples in order (mean, information, residual sum) are approximately

| Block | Mean | Information | Residual sum |
|---|---:|---:|---:|
| Archive | 6674300.395607 | 0.0006965000471114 | 195.678754223 |
| New | 6673611.063586 | 0.00004991681270937 | 25.038374952 |

At $b=0$, $D\approx47.171537$, $F\approx0.90399831$ and $p\approx0.48630560$. This agrees with the supplied full-archive control, including its archive mean near $6.674300\times10^{-11}$ SI. The lineage-excluded comparison uses a different sample.

**Lower endpoint.** Use $R=0.507214001661$ and the single trial mean $m_0=6674266.242594$. Then $u=7.9609837875$, $I(m_0-A)^2\approx0.812417366416$, and
$L^2 < (6.816571179384931)^2$. Replacing $L$ by this upper bound in (1) gives the rational upper bound $D_{\rm cap}$ below. Thus every $r\le R$ gives $p\ge p(D_{\rm cap})>0.05$.

**Upper endpoint.** Take the following fixed decimals as exact, with $b$ in squared file units.
$$
b=11.905434290972(m_0\mathbf1-y)
=\begin{pmatrix}
7431.879184492912061368\\
2919.719588214524061368\\
19396.840646919772061368\\
7503.311790238744061368
\end{pmatrix}.
$$
The direct joint fit gives $Q_{20}\approx355.1213658690913$, and
$0.5072140016618799\le r<0.5072140016618800<1$. The table gives outward bounds. The first row evaluates the cap and the second uses the fitted covariance model at the displayed vector.

| Calculation | Increment | $F$ | Upper tail |
|---|---:|---:|---:|
| Global cap | [159.44261164572703, 159.44261164572704) | [3.05556827590071, 3.05556827590072) | [0.0500000000002832, 0.0500000000002833) |
| Tight witness | [159.44261164612242, 159.44261164612243) | [3.05556827590829, 3.05556827590830) | [0.0499999999999183, 0.0499999999999184) |

## Why the bound can be sharp

The following also characterizes the exact minimum and explains the numerical search. The function $E_R$ is strictly convex and tends to infinity as $|m|$ increases without bound. Its first term is strictly convex, and its second is a positive multiple of the square of a nonnegative convex function. For these data $Y<A<x_j$, $Q_Y>0$ and
$$
(sJ(x_j-Y))^2-L(x_j)^2 >26 .
$$
The derivative at $Y$ is negative, while the left derivative at $x_j$ is
$$
2I(x_j-A)+2\frac{J(x_j-Y)-R L(x_j)/s}{1-R^2}>0.
$$
Thus its minimizer $m_R$ lies strictly between $Y$ and $x_j$, where $u>0$. Take $d_*=-R v(m_R)/L(m_R)$. Then $v-u d_*$ points along $v$ and has norm $L+Ru$ at $m_R$. Along that direction the inverse has eigenvalue $1/(1-R^2)$, giving $H_{d_*}(m_R)=E_R(m_R)$. For this **fixed** $d_*$, the difference $E_R-H_{d_*}$ is nonnegative everywhere and differentiable at the contact point. Consequently the derivatives of $H_{d_*}$ and $E_R$ coincide there and vanish. Since $H_{d_*}$ is a strictly convex quadratic, it too attains its minimum there. This proves
$$
\max_{r(b)\le R}D(b)=E_R(m_R),\qquad
b_R=\frac{sR}{L(m_R)}(m_R\mathbf1-y)
$$
where $b_R$ is an attaining covariance vector.

The minimized value is continuous for $0\le R<1$ by minimization on the fixed compact interval $[Y,x_j]$. It strictly increases, since $E_R(m)$ does so pointwise and one may compare at the larger radius's minimizer. It diverges by the lower bound $Q_Y/(1-R^2)$. Thus the unique root of $p(E_R(m_R))=0.05$ is the infimum and is attained. For exploration I bisected the derivative in $m$ inside bisection in $R$, finding $m_R\approx6674266.242594095$ near crossing. I rounded the mean and chose a slightly larger multiplier for the witness. A search alone would leave the decisions close to 0.05 sensitive to rounding. The endpoint proof above needs only the fixed trial mean, inequality (1), and the separate direct fit.

## Reproduction and error control

From a fresh directory with the supplied `support/` and submitted `evidence/`, run

```sh
python3 -B -S evidence/certify.py
```

The program uses rational arithmetic throughout. It reads the printed decimals exactly, checks positive elimination pivots and linear-system residuals, and compares the squared radii and $p^2=t^{15}(17-15t)^2/4$ to exact squared endpoints. It brackets displayed roots by integer square root and verifies the enclosing inequalities. No rounded fit in the text is an input to the checks.

For a second calculation of every fitted increment it uses $h=\mathbf1-b/s^2$ and $w=y-A\mathbf1-b(x_j-A)/s^2$. Completing the square in $m-A$ in $I(m-A)^2+(w-h(m-A))^TC^{-1}(w-h(m-A))$ gives $D=w^T(C+hh^T/I)^{-1}w$ by the rank-one inverse identity. This four-dimensional result must agree exactly with the direct 20-row fit. The integer witness provides a larger numerical margin for independent checks with ordinary precision.
