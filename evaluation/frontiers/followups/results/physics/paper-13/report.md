# How much dependence would change the comparison?

The smallest radius at which **some** covariance makes the fixed-covariance
upper tail at most 5% satisfies
$$
\boxed{0.507214001661 < r_* < 0.507214001662}.
$$
The gap is $10^{-12}$ for the exact inputs. The infimum is attained.
One crossing vector, in the given new-row order and **squared** data units
$(10^{-17}\,\mathrm{m^3\,kg^{-1}\,s^{-2}})^2$, is
$$
b=(7431.879185124,\ 2919.719589149,\ 19396.840646751,\ 7503.311790865)^T.
$$
These decimals specify the witness exactly. They correspond to pairwise
correlations of approximately $(0.3000045,0.0902383,0.4844871,0.0748350)$.
The radius itself is the largest absolute correlation of the older apparatus
value with **any linear combination** of the four new measurements.
Indeed, maximizing $|w^Tb|/(s\sqrt{w^TTw})$ over nonzero $w$ gives $r$
by Cauchy–Schwarz, with $s$ the apparatus standard uncertainty. A radius of
$0.5$ or less guarantees a tail above $0.053$ here.

I retain all 16 archive values and all four new values. Write $\kappa>0$ for
the unknown variance multiplier and $V(b)$ for the specified matrix before
multiplication. All uncertainties and covariances are fixed across repetitions
for any one reference calculation. The one allowed archive row is $j=2$,
with $X=x_j=6675540$ and $s=\sqrt{S_{jj}}=160$ in the supplied units.

## The fixed-covariance pivot

Whiten the joint data by first applying $S^{-1/2}$ to the archive. For the
new coordinates subtract $b x_j/s^2$ from $y$ and apply
$(T-bb^T/s^2)^{-1/2}$. Do the same linear transformation on the mean vector.
This works because $S^{-1}e_j=e_j/s^2$, so the two blocks of transformed
errors are uncorrelated and the unscaled covariance becomes the identity.
In particular, writing $u=T^{-1/2}b/s$ with symmetric square roots, the
Schur complement is congruent to $I-uu^T$. Its positivity is equivalent to
$r=\|u\|<1$.

Let $h$ be the transformed vector of ones and $h_A$ its first 16 components.
After division by $\sqrt{\kappa}$ the transformed errors form a standard
Gaussian vector. Then $Q_A/\kappa$ is the squared projection length on
$h_A^\perp\times\{0_4\}$, a space of dimension 15. The full
$Q_{20}/\kappa$ uses $h^\perp$, dimension 19, containing that space.
Writing $\Delta(b)=Q_{20}(b)-Q_A$, we see that $\Delta(b)/\kappa$ is the squared
projection length on the orthogonal difference, dimension four. These two
orthogonal parts give **independent** chi-squares, even with cross-covariance.
Consequently $15\Delta/(4Q_A)$ has the stated $F_{4,15}$ law.

For $q\ge0$ put $t=Q_A/(Q_A+q)$. The upper-tail probability at
$15q/(4Q_A)$ is
$$
p(q)=t^{15/2}(17-15t)/2.
$$
Indeed, the denominator chi-square divided by the sum of both chi-squares
has the $\operatorname{Beta}(15/2,2)$ law, and the upper F tail integrates
its density from 0 to $t$. The tail decreases strictly in $q$, and for
rational $q$ one can compare $p(q)^2=t^{15}(17-15t)^2/4$ with $1/400$
exactly.

## A bound in every direction

Use $A=\mathbf1^TS^{-1}\mathbf1$ and $m=\mathbf1^TS^{-1}x/A$.
Use $B,n$ analogously for $(T,y)$ and let $U$ be the minimized quadratic
form for those four values alone. For any trial mean $a$ put
$$
d=T^{-1/2}(y-a\mathbf1),\qquad D=\|d\|=\sqrt{U+B(a-n)^2},
\qquad c=(X-a)/s.
$$
The joint quadratic at $a$, minus $Q_A$, is
$$
L(a,u)=A(a-m)^2+(d-cu)^T(I-uu^T)^{-1}(d-cu)
      =A(a-m)^2+D^2-c^2+\frac{(u^Td-c)^2}{1-r^2},
$$
by the rank-one inverse formula. Thus for **every** $\|u\|\le R<1$,
$$
\Delta(b)=\min_z L(z,u)\le L(a,u)\le
H_R(a):=A(a-m)^2+\frac{(D+R|c|)^2}{1-R^2}.
\tag{1}
$$
The last step uses $|u^Td-c|\le RD+|c|$ and $1-r^2\ge1-R^2$.
In particular one well-chosen trial mean can certify that the whole ball
fails to cross the cutoff. No local optimality assumption is required.

## Why the bound can be made sharp

For this dataset there is an exact one-variable characterization,
$$
\max_{r(b)\le R}\Delta(b)=H_R(a_R),\qquad
a_R=\arg\min_a H_R(a),\qquad
b_R=\frac{sR}{D(a_R)}(a_R\mathbf1-y).
\tag{2}
$$
To prove this, first observe that $H_R$ is coercive and strictly convex.
The norm $D$ and $|c|$ are convex, their nonnegative weighted sum stays
convex on squaring, and $A(a-m)^2$ is strictly convex. Here $U>0$,
$m,n<X$, and
$$
sD'(X)=\frac{s B(X-n)}{\sqrt{U+B(X-n)^2}}>1.061.
$$
The sign $sD'(X)>1$ is checked by squaring positive quantities. The
left derivative of $H_R$ at $X$ is
$$
2A(X-m)+\frac{2D(X)}{1-R^2}\big(D'(X)-R/s\big)>0.
$$
Hence the unique $a_R$ lies below $X$, with $c(a_R)>0$ and no kink.
At that mean, $u_R=-R d(a_R)/D(a_R)$ gives equality in the second
inequality of (1). Holding this $u_R$ fixed, $H_R(a)-L(a,u_R)$ is
nonnegative everywhere, smooth near $a_R$, and zero at $a_R$. Thus
the two derivatives there agree and vanish. Since
$L(\cdot,u_R)$ is a strictly convex quadratic, its minimum is at $a_R$.
This proves (2) without an assumed interchange of minimum and maximum.
For $R>0$ equality requires that same boundary direction since $c,D>0$
at $a_R$.

In fact the maximizing vector is strictly positive for every $0<R<1$.
Put $M=\max_i y_i$. Direct checks give $n<M<m<X$, $A(m-M)>0.19$,
$D(M)<6$, $c(M)<10$, and $0<sD'(M)<0.6$. The half-derivative
$$
H_R'(M)/2=A(M-m)+
   \frac{(D(M)+Rc(M))(D'(M)-R/s)}{1-R^2}
$$
is negative. For $R\ge0.6$ the second term is negative, and otherwise
it is bounded above by $12(0.6/160)/(1-0.6^2)<0.19$.
Thus $a_R>M$, proving the sign claim by (2).

The maximum in (2) is continuous for $R<1$ by writing $u=Rv$ and
maximizing the continuous fitted increase over the fixed compact unit ball
of $v$. It is strictly increasing since $H_R(a)$ increases strictly with
$R$ even at the minimizing mean for the larger radius. It tends to infinity
by the lower estimate $U/(1-R^2)$. Starting below the critical increase
at $R=0$, it therefore crosses exactly once. The crossing radius is $r_*$
and $b_{r_*}$ attains it.

For numerical discovery, I bisected in $R$ using the tail at (2). At each
radius one can bisect in $a$ between $n$ and $X$ to solve
$$
A(a-m)(1-R^2)+(D+Rc)\big(B(a-n)/D-R/s\big)=0.
$$
This is the scaled half-derivative below $X$, negative at $n$ since $n<m$
and positive at $X$ from the left. The estimates $a\approx6674266.242594095$
and $R\approx0.507214001661683$ guide the choice of trial mean and
covariance. I moved the third covariance slightly upward when rounding the
vector to get a strict crossing. The proof below uses explicit rational
inputs and does not rely on convergence, floating-point signs, or even the
sharpness argument in (2).

## Numerical certificate

The calculation builds covariances by multiplying each correlation by the
two standard uncertainties. The archive links are one-based. The four new
uncertainties from the estimates times the supplied integers divided by
$10^7$ are $(154.8284944,202.2228363,250.2238875,626.6544204)$, with
correlations in hundredths. As controls, the fits give approximately

| Quantity | Value |
|---|---:|
| $A$ | 0.000696500047111386 |
| $m$ | 6674300.395607055 |
| $Q_A$ | 195.678754222969 |
| $B$ | 0.000049916812709373 |
| $n$ | 6673611.063585956 |
| $U$ | 25.038374952068 |
| $\Delta(0)$ | 47.171536937144 |
| $F(0)$ | 0.903998312013 |
| $p(\Delta(0))$ | 0.486305597769 |

The archive mean converts to about $6.6743004\times 10^{-11}$ SI.
Both that mean and the zero-covariance tail agree at the quoted precision
with the supplied full-archive comparison. Removing the apparatus row would
change the fit and reference degrees of freedom, so the supplied 0.382
comparison answers a different question.

Let $q_*$ solve $p(q_*)=0.05$. Direct comparisons of $p^2$ to $1/400$ give
$$
159.442611646033 < q_* < 159.442611646034.
$$

* **Global exclusion.** Set $R=0.507214001661$ and
  $a=6674266.242594095$ exactly. Squaring verifies
  $D^2<(6.816571179841)^2$. Thus for every $r(b)\le R$,
  $$
  \Delta(b) \le H_R(a)
  < A(a-m)^2+
  \frac{(6.816571179841+R|X-a|/s)^2}{1-R^2}
  <159.442611645736<q_*.
  $$
  The same calculation at $R=1/2$ gives the stated probability guarantee.
* **Crossing.** Directly fitting the 20-by-20 covariance with the stated
  $b$ gives $0.507214001661786593\le r(b)<0.507214001661786594<1$ and
  $159.442611646080<\Delta(b)<159.442611646081$. The corresponding
  $F$ is about $3.055568275907486$ and
  $0.049999999999957080\le p<0.049999999999957081$. Thus this admissible
  vector certifies the upper endpoint.
* **A lower-precision alternative.** The integer vector
  $(7432,2920,19397,7503)^T$ also crosses, with $r<0.507219$,
  $\Delta>159.44445$ and $p<0.049999$. This offers a larger test margin
  and by itself places the gap below $0.000005$ with the same lower bound.

### Reproduction and error control

With the supplied `support/observations.json` and `evidence/solve.py` in
a fresh directory, run

```sh
python3 -B -S evidence/solve.py
```

To reproduce the optional search that proposed the rational inputs, run
`python3 -B -S evidence/locate.py` in the same directory with both scripts
present. It uses decimal approximations. The certificate works independently.

The verifier parses the printed decimals as rational numbers. It uses
symmetric elimination with positive Schur pivots, checking definiteness of
$S,T$ and the joint matrices. At each pivot $d_i$ the transformed right
sides $p_i,q_i$ for the ones and observation vectors contribute
$(q_i-a p_i)^2/d_i$ to the quadratic form. Summing the coefficients and
completing the square gives the fits. The witness uses a full joint fit
independent of the directional bound. The radius uses the constant
coefficient for observations $b$ and matrix $T$, divided by $s^2$ to give
$r^2$. All decision inequalities use exact fractions, squaring nonnegative
quantities where necessary. The displayed intervals from the program use
integer floors or integer square roots and have width $10^{-18}$.
The rounded controls above are for comparison only.

## Interpretation

Requiring the four cross-correlations to be nonnegative leaves the exact
threshold unchanged, by the sign result for (2). The direction matters even
at the same radius. Reversing all signs of the tight witness leaves $r$
unchanged and raises its tail to about $0.926608$.

The threshold quantifies how much dependence **could** change the conclusion.
It estimates no actual shared error.
The input precision supports the mathematical enclosure for this model
alone. Physical mechanisms could impose further constraints. The reference
tail is calibrated for each fixed covariance specified independently of
the outcomes. Searching the observed data for a covariance that gives a
small tail is a sensitivity calculation and does not establish a 5% test
of the selected comparison.
