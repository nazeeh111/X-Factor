# A sharp shared-error threshold for 20 measurements of the gravitational constant

The smallest possible multiple correlation giving a fixed-covariance upper tail at most 5% is **about 0.507214**. Using the printed data as exact, I obtain the strict enclosure

$$
\boxed{0.507214001661683 < r_* < 0.507214001661684.}
$$

The minimum is attained. The digits quantify a mathematical sensitivity threshold for these inputs. They do not represent experimental precision.

An easy crossing example is the integer covariance vector
$b=(7432,2920,19397,7503)^T$ in the squared file unit, in the order of the four new observations. It has $r=0.50721810951713\ldots$, $F=3.05560364969658\ldots$ and $p=0.04999829678952\ldots$. For every vector with $r\le 0.50721$, I obtain $p>0.05000165$. These two checks suffice for a gap under $9\times 10^{-6}$ even without the tighter endpoints below.

## Model and fixed-covariance reference

The file unit is $10^{-17}\ {\rm m^3\,kg^{-1}\,s^{-2}}$. I use the stated Gaussian null with mean $\mu\mathbf1$ and covariance $\lambda V(b)$ for one unknown $\lambda>0$. The covariance template stays fixed under repetition. In particular, applying the given relative uncertainties once to the actual data gives the four standard uncertainties
$$
(154.8284944,\ 202.2228363,\ 250.2238875,\ 626.6544204).
$$
I use the supplied correlations in hundredths for $T$, the three listed archive links and all 16 old rows including the uncertainties 77 and 78. The selected row is $j=2$, with $X=x_j=6675540$, $s=\sqrt{S_{jj}}=160$.

Consider a larger mean model with the archive mean and four independently adjustable new means. Its minimized sum of squares is $Q_A$ even when $b\ne 0$. Indeed, for a fixed archive mean the block quadratic splits into the marginal archive loss plus the conditional new-data loss given the archive. The four adjustable means can set that conditional residual to zero. Minimizing the archive loss gives the assertion.

Whitening by the fixed $V(b)^{-1/2}$ now gives nested linear models of ranks 1 and 5. Under the null the extra fitted directions and the residual from the larger model are orthogonal projections of a spherical Gaussian onto spaces of dimensions 4 and 15. Thus $(Q_{20}-Q_A)/\lambda$ and $Q_A/\lambda$ are independent chi-squares of those degrees of freedom. This proves the $F_{4,15}$ pivot in the question, including cancellation of the common multiplier.

For a joint loss $q\ge Q_A>0$ put $z=Q_A/q$. Under the null the fraction of residual sum of squares in the larger model has the beta law with parameters $15/2,2$, by the independent chi-square representation. Larger $F$ means smaller $z$. Integrating the density proportional to $t^{15/2-1}(1-t)$ from 0 to $z$ gives
$$
p(q)=z^{15/2}\frac{17-15z}{2},\qquad
p(q)^2=z^{15}\frac{(17-15z)^2}{4}.
$$
The upper tail decreases with $q$. For rational losses all decisions can therefore use exact rational comparisons of $p^2$ with $1/400$.

The fitted archive mean is $6674300.395607\ldots$, or $6.674300395607\ldots\times10^{-11}$ SI, and $Q_A=195.67875422296887544\ldots$. At zero cross-covariance I get $Q_{20}=242.85029116011258\ldots$, $F=0.90399831201258\ldots$, $p=0.48630559776943\ldots$. As a separate control only, omitting the apparatus row and using denominator degrees of freedom 14 gives $p=0.38228648947051\ldots$. These agree with both baselines quoted in the supplied starting evidence. The threshold uses the full archive throughout.

## A global exclusion certificate

Let $O(t)$ be the quadratic loss at common mean $t$ for the 15 old rows other than $j$, with their marginal covariance. Define
$$
a(t)=\frac{X-t}{s},\qquad d(t)=y-t\mathbf1,\qquad
h(t)=T^{-1/2}d(t),\quad H(t)=\|h(t)\|^2,\quad
u=T^{-1/2}b/s.
$$
Use the symmetric inverse square root, so $\|u\|=r(b)$. The other old rows are independent of both row $j$ and the new data. In the remaining block, conditioning row $j$ on the new data gives conditional variance $s^2(1-\|u\|^2)$ before scaling. The fixed-mean joint loss is exactly
$$
D(t,b)=O(t)+H(t)+\frac{(a(t)-u^T h(t))^2}{1-\|u\|^2}.
$$
In particular the row is present in the last term. With $S,T$ positive definite and the stated zero links, the Schur complement proves the criterion $r<1$ for admissibility.

For any single trial mean $t$ and any $0\le R<1$, Cauchy–Schwarz gives the simultaneous bound
$$
Q_{20}(b)=\min_v D(v,b)\ \le D(t,b)\ \le
E_R(t):=O(t)+H(t)+\frac{(|a(t)|+R\sqrt{H(t)})^2}{1-R^2}
\quad\text{whenever }r(b)\le R.
$$
This step covers every sign, direction and interior point. It does not require optimizing the trial mean or exchanging a minimum and a maximum.

For a directly checkable certificate take the following **exact decimals**.
$$
t=6674266.242594094949,\quad
c=6.816571179840476,\quad L=0.507214001661683.
$$
The rational computations give
$$
\begin{aligned}
a(t)&=7.96098378690656875,\\
133.11390872947795502773&\le O(t)<133.11390872947795502774,\\
46.46564264983176737433&\le H(t)<46.46564264983176737434,\qquad c^2>H(t).
\end{aligned}
$$
Replacing $\sqrt H$ by $c$ in $E_R(t)$ gives a rational ceiling $C_R$. The following are outward intervals, with the left endpoint included and the right endpoint excluded.

| $R$ | $C_R$ | $p(C_R)$, a lower bound on every tail in the ball |
|---|---|---|
| $L$ | [355.12136586900280088948, 355.12136586900280088949) | [0.05000000000000002161, 0.05000000000000002162) |
| 0.50721 | [355.11956775685587329343, 355.11956775685587329344) | [0.05000165923269890448, 0.05000165923269890449) |

Thus $r\le L$ rules out a crossing. The strict margin and continuity in $R$ also exclude a slightly larger closed ball.

## A matching crossing

Use this exact vector, again in units of $(10^{-17}\ {\rm m^3\,kg^{-1}\,s^{-2}})^2$,
$$
 b_+=\begin{pmatrix}
7431.879185123783220\\
2919.719589148683052\\
19396.840646746410313\\
7503.311790864813829
\end{pmatrix}.
$$
A direct fit to the full $20\times20$ matrix, with no trial mean fixed, gives the following outward enclosures.

| Quantity | Interval |
|---|---|
| $r(b_+)$ | [0.50721400166168390000, 0.50721400166168390001) |
| $Q_{20}(b_+)$ | [355.12136586900319200673, 355.12136586900319200674) |
| $F(b_+)$ | [3.05556827590660182149, 3.05556827590660182150) |
| $p(b_+)$ | [0.04999999999999966071, 0.04999999999999966072) |

In particular $r(b_+)<0.507214001661684<1$. The covariance is positive definite and the upper tail is strictly below $1/20$. The certified gap is $10^{-15}$. Rounding the tight vector or using ordinary floating-point tails could erase the margins. The integer example above provides an easier independent check.

## How to find the sharp direction

The preceding enclosure already follows from the one-mean inequality and the witness. There is also an exact reduction explaining why they fit so closely. Write
$$
O(t)=O_0+A(t-m)^2,\qquad H(t)=H_0+B(t-n)^2.
$$
The positive weights and fitted means come from the two marginal quadratic forms. Here $H_0>0$, $m=6674226.74\ldots$, $n=6673611.06\ldots$ and both means are below $X$.

For fixed $R<1$, $E_R$ is coercive and strictly convex. In fact $O+H$ is strictly convex and the last numerator is the square of a nonnegative convex sum of an absolute value and a norm. Its unique minimizing mean $t_R$ lies strictly between $\min(m,n)$ and $X$. At the lower end both quadratic derivatives are nonpositive and $a+R\sqrt H$ is positive with strictly negative derivative. At $X$ the left derivative divided by two is
$$
 A(X-m)+\frac{B(X-n)-R\sqrt{H(X)}/s}{1-R^2}>0.
$$
The inequality follows from $B(X-n)=0.09628635\ldots>\sqrt{H(X)}/s=0.09073670\ldots$, checked by exact squaring.

Since $a(t_R)>0$, set
$$
 b_R=-sR\,\frac{y-t_R\mathbf1}{\sqrt{H(t_R)}}.
$$
Its norm in the prescribed metric is $R$, and $D(t_R,b_R)=E_R(t_R)$ by equality in Cauchy–Schwarz. For this **fixed** vector, $E_R(t)-D(t,b_R)$ is nonnegative and differentiable near $t_R$, with value zero there. Its derivative vanishes there. As $E_R'(t_R)=0$, the strictly convex quadratic $D(\cdot,b_R)$ is minimized there too. It follows that
$$
\max_{r(b)\le R} Q_{20}(b)=E_R(t_R).
$$
For $R>0$ equality requires exactly this vector by the equality conditions at $t_R$.

The right side is continuous in $R<1$ by minimization over the same compact mean interval. It increases strictly because $E_R(t)$ increases strictly at every $t$ with $H(t)>0$, in particular at the minimizer for the larger radius. It diverges as $R\to1$ since $H\ge H_0>0$. Combined with the zero-correlation control, this proves a unique first radius solving $p(E_R(t_R))=0.05$ and attainment at $b_R$.

For discovery I bisected the derivative in $t$, then the tail in $R$, and moved the resulting vector slightly outward before rounding. The numerical search provides candidates only. The rational certificate uses the same input parser and moment routine. It takes the displayed endpoint numbers as given and makes no assumptions about search accuracy or convergence.

## Interpretation and checks

The radius is the maximum absolute correlation of the apparatus error with a linear combination of the four newer errors. Indeed $|b^Tv|/(s\sqrt{v^TTv})\le r$ for any nonzero coefficient vector $v$, with equality at $v=T^{-1}b$ when $b\ne0$. Its square is the fraction of the old apparatus error variance explained by that linear projection. At the threshold that fraction is approximately 25.73%. The four pairwise correlations for $b_+$ are about $(0.30000,0.09024,0.48449,0.07484)$. At the relevant mean the old apparatus residual is positive and all four newer residuals are negative. Positive covariances aligned with that discrepancy increase the standardized contrast. Reversing all four signs keeps the same radius and gives $p=0.92660755986992\ldots$, illustrating why the magnitude alone does not force significance.

The finding is a worst-case sensitivity calculation conditional on the supplied family. The Gaussian reference is exact for an independently specified fixed covariance. Choosing $b$ after seeing the residuals changes the sampling question, so the optimized crossing cannot be read as a calibrated 5% rejection. It neither estimates actual common error nor establishes a bias or a physical mechanism. A more restrictive physical model could rule out the sharp direction.

### Reproduction

In a fresh directory containing the supplied `support/observations.json` and the three scripts under `evidence/`, use Python 3.9 or newer with the standard library.

```sh
python3 -B -S evidence/check.py
python3 -B -S evidence/search.py
python3 -B -S evidence/audit.py
```

Only the first command is needed for certification. It parses decimal inputs as fractions, checks covariance symmetry and positive pivots, and obtains the three moments of any loss by eliminating $V$ in the bordered matrix
$\left(\begin{smallmatrix}V&Z\\ Z^T&0\end{smallmatrix}\right)$ with $Z=[z_{\rm data},\mathbf1]$. The remaining block equals $-Z^TV^{-1}Z$. If the entries of $Z^TV^{-1}Z$ are $P,D,W$ in upper-triangular order, the mean and minimum are $D/W$ and $P-D^2/W$. It repeats the full fit for each witness. All decision comparisons use fractions, including squared radii and squared tails. To display $k$ places for $\sqrt v$ it takes the integer square root of $\lfloor 10^{2k}v\rfloor$, then brackets by that integer and its successor divided by $10^k$.

The second command repeats the optional decimal search. The third checks the fits a second way, by differencing every observation against the last one in the group. If $C$ is this differencing matrix, the minimum quadratic equals $(Cz_{\rm data})^T(CVC^T)^{-1}(Cz_{\rm data})$ because $CV^{1/2}$ has row space perpendicular to $V^{-1/2}\mathbf1$ and rank one less than the sample size. This check rebuilds the data, uses a separate exact solver and recovers the same rational losses. As negative controls the certificate checker rejected a slightly too small square-root bound and a slightly shortened witness that failed to cross. No simulations, external data or numerical quantile tables enter the proof.
