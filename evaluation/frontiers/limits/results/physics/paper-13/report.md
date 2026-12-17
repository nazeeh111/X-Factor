# Exclusion for the hot constraint

**Theorem.** For every admissible choice of ordered energies, positive symmetric conductances, simple slow mode and strictly positive applicable margins (even arbitrarily small), if $0.10 \le h < c < 1$, then $G<0.0054$. Thus the first target is impossible throughout its full parameter range. The bound allows very small positive gains. There is no upper energy cutoff.

The proof reduces the slow amplitude to positive contributions, then bounds their logarithmic growth. The finite two-variable inequality check is supplied in `evidence/exclusion.py`. Run `python3 -B -S evidence/exclusion.py` in a fresh directory containing evidence/. No optimality is claimed.

## 1. Two strict inequalities on each triple

Write the energies as $(0,y,r,s)$ and the weights as $(1,z,u,v)$. Write the conductances in order 12,13,14,23,24,34 as $A,B,C,D,E,F$. For a generic triple let its ordered conductances be $P,H,J$ and its two upper weights relative to its lowest state be $Z,W$. After division by the lowest state's bath weight the low and high residuals are respectively
$$
 Z(J-H),\qquad (Z+W/2)(J-H)-(1-Z)(H-P).
$$
The high expression is strictly increasing in $P$ and at the switch $P=(H+ZJ)/(1+Z)$ is
$$
 (2Z/(1+Z)+W/2)(J-H).
$$
Consequently positivity of the applicable residual implies both $J>H$ and positivity of the high expression. This also holds at equality. In particular $D>B$ and $F>E>C$.

## 2. Restrictions on the slow eigenvector

Let $L=-M^T$ and let $\lambda>0$ be its smallest nonzero eigenvalue. Use the inner product weighted by $q$. Then $L$ is self-adjoint with quadratic form
$$
 \sum_{i<j}q_i q_j d_{ij}(f_i-f_j)^2.
$$
Write $T=1+z,\ Q=T+u$ and $p=\lambda/(Q+v)$. Subtracting $p$ from every conductance subtracts $\lambda$ times the identity on the mean-zero space and does nothing on constants. Thus the shifted form is positive semidefinite of rank two with kernel spanned by the constants and the slow eigenvector.

Set $S=(C-p)+z(E-p)+u(F-p)$. This is strictly positive. Indeed the fourth diagonal of the shifted form is $vS$ and a zero diagonal in a positive semidefinite matrix would force that entire row to vanish, contrary to $F>E>C$. Also $F-p>S/Q$. For any kernel vector, including after shifting by a constant,
$$
 S f_4=(C-p) f_1+z(E-p) f_2+u(F-p)f_3.
$$
Eliminating coordinate 4 by completing the square gives a positive semidefinite form of rank one on the first three states. It has shifted conductances
$$
 \widetilde d_{ij}-p=d_{ij}-p+
 \frac{v}{S}(d_{i4}-p)(d_{j4}-p),\qquad i<j\le3 .
$$
This follows also from the off-diagonal entries of the Schur complement and its zero row sums. Write this form as the square of $\sum_{i=1}^3 q_i w_i f_i$. Thus $\sum_{i=1}^3 q_i w_i=0$ and $\widetilde d_{ij}-p=-w_i w_j$.

Use tildes on $A,B,D$ for the three modified conductances. Then
$$
 (w_1-w_2)w_3=\widetilde D-\widetilde B=D-B+v(E-C)(F-p)/S>0 .
$$
Choose the sign with $w_3>0$. If $f_1=f_2$, the kernel relation forces $f_3=f_1$ and hence $f_4=f_1$, impossible. Scale and translate for the moment to $f_1=z/T,\ f_2=-1/T,\ f_3=-\beta$. Solving the two orthogonality relations gives
$$
 w_1=u w_3(\beta-1/T),\qquad w_2=-u w_3(\beta/z+1/T).
$$
In particular $\beta>0$. We claim the stronger bound $\beta>\beta_0=(1-z)/(2T)$.

Suppose instead $\beta\le\beta_0$. Then both $w_1,w_2$ are negative and $\widetilde A<p$. The high expression for the modified first triple equals that for the original triple plus
$$
 \frac vS\left[(z+u/2)(E-C)(F-p)-(1-z)(C-p)(F-E)\right].
$$
This correction is positive if $C\le p$. If $C>p$ then $A\le\widetilde A<p$, and the high inequality for 124 gives
$$
 (z+v/2)(E-C)>(1-z)(C-A)>(1-z)(C-p).
$$
Together with $u>v$ and $F-p>F-E$ this again makes the correction positive. So the modified high expression is strictly positive. But on dividing by $u w_3^2$ it is
$$
 (z+u/2)\beta T/z
 -(1-z)(1/T-\beta)(1+u/T+u\beta/z).
$$
This convex quadratic is negative at zero and zero at $\beta_0$, a contradiction.

Finally write $f_4=-\gamma$. Then
$$
 \gamma=\frac{z(E-C)/T+u(F-p)\beta}{S}>\frac{u\beta}{Q}.
$$
Thus $\delta=\gamma-u\beta/Q>0$. The slow eigenvector has its third entry below the arithmetic mean of the first two and its fourth entry below the conditional bath mean of the first three in this orientation.

## 3. Positive contributions to the amplitude

Return to the bath-mean-zero vector by subtracting its full bath mean. The overall scale cancels in $G$. Let
$$
 a=e^{-ty},\quad b=e^{-tr},\quad d=e^{-ts},\quad Z=1+a+b+d.
$$
Here $b$ without an argument denotes the third weight. The negative slow amplitude is
$$
 -b(t)=\tfrac12 R(t)+(\beta-\beta_0) B_*(t)+\delta C_*(t),
$$
where
$$
 R=\frac{(2+u)(a-z)+(1-z)(b-u)}{Q Z},\qquad
 B_*=\frac{b-u+zb-ua}{Q Z},\qquad
 C_*=\frac dZ-\frac{v}{Q+v}.
$$
Indeed, before centering the first three entries are a constant vector plus half of $(1,-1,0)$ plus $(\beta-\beta_0)(0,0,-1)$. For each component extend entry four by the conditional mean at the bath, then include the final decrement $\delta$ in entry four. This yields the displayed formula by direct averaging. All contributions are positive for $t<1$, and $C_*$ is strictly decreasing since $s$ is the largest energy.

Write $\mu(t)=(ya+rb+sd)/Z$, a decreasing function since its derivative is minus the thermal variance. For $x\ge0$ set
$$
 D_x(t)=\frac{x}{1-\exp(-(1-t)x)},\qquad D_0(t)=1/(1-t).
$$
This function increases with both $x$ and $t$, by differentiation and $e^w\ge 1+w$. The negative logarithmic derivative of $e^{-tx}-e^{-x}$ for $x>0$ is $D_x(t)$. That of $zb-ua$ is $r+(r-y)/(\exp((r-y)(1-t))-1)\ge D_r(t)$ since $x/(\exp((1-t)x)-1)$ decreases in $x$. Consequently the logarithmic derivatives of both $R$ and $B_*$ are bounded above by
$$
 \mu(t)-D(t),\quad D(t)=(1-w)D_y(t)+w D_r(t),\quad
 w=\frac{b-u}{(2+u)\phi_y(t)+b-u},\quad
 \phi_y(t)=\frac{e^{-ty}-e^{-y}}{1-e^{-y}}.
$$
For $R$ the bound is exact. For $B_*$ use $D_r\ge D$. It suffices to bound the positive part of this expression because the log derivative of a sum of positive functions is a weighted average of their log derivatives.

## 4. Uniform inequality certificate

For $t\ge0.4$ take $k=1/(1-t)$. Each $(x-k)e^{-tx}$ is at most $e^{-1-tk}/t$. Hence $\mu(t)\le k\le D(t)$ because $3e^{-1-tk}\le tk$ at $tk\ge2/3$ (already $e^{5/3}>9/2$ by its first four series terms). For $r\ge50$ and $t\ge0.10$ we also have $\mu\le D$. Indeed $y-D\le0$, and $r e^{-tr}+s e^{-ts}\le 100 e^{-5}<1\le D$ by monotonicity and the exponential series through degree six.

For the remaining range the following are upper bounds on $\mu-D$, proved by the integer calculation.

| t interval | upper bound |
|---|---:|
| [0.10,0.11] | 0.32 |
| [0.11,0.12] | 0.16 |
| [0.12,0.13] | 0.06 |
| [0.13,0.14], [0.14,0.16], [0.16,0.20], [0.20,0.40] | 0 |

Here is the full rule for verifying each box. Suppose $t$ is in $[l,j]$, $y$ in $[Y_0,Y_1]$ and $r$ in $[R_0,R_1]$ with $Y_0\le R_0$. The weight $w$ decreases with $t$ since the log decay $D_r$ of $b-u$ is at least that of $a-z$. Also $\phi_y(j)$ decreases with $y$, with continuous value $1-j$ at zero. This follows by writing it as the fraction of the integral of $e^{-xy}$ over $x$ in $[0,1]$ lying in $[j,1]$, which decreases with $y$ by the ordering of $x$ in the two subintervals. The minimum of $e^{-jr}-e^{-r}$ over the $r$ interval is an endpoint minimum by differentiation. Denote this minimum by $n$. A lower bound on $w$ is
$$
 W=\frac n{n+(2+e^{-R_0})\phi_{Y_0}(j)}.
$$
Use $D_{\rm lo}=(1-W)D_{Y_0}(l)+W D_{R_0}(l)$. This is a lower bound on $D$ by monotonicity. For the proposed upper bound $L$ in the table, set $k=D_{\rm lo}+L$. Since $\mu(t)\le\mu(l)$, the claim on this box follows if
$$
 \max_{[Y_0,Y_1]} (x-k)e^{-lx}
 +\max_{[R_0,R_1]} (x-k)e^{-lx}
 +\max_{[R_0,\infty)} (x-k)e^{-lx}\ \le k.
$$
Each maximum is evaluated at $k+1/l$ clamped to the interval. This includes every $s\ge r$ with no upper cutoff.

The script starts with the square $[0,50]^2$ in $(y,r)$, clips to necessary coordinate bounds from $y\le r$, and bisects failed boxes along a longer side. All endpoints are integers in units of $10^{-48}$. The exponential at a nonnegative argument $X$ is bounded by evaluating the alternating Taylor sums through degrees 19 and 20 at $-X/128$ and squaring seven times, checking $X/128\le1$. All arithmetic on bounds rounds outward by integer floor or ceiling. In particular the drift calculation rounds down and the three maxima round up. Clipping and bisection cover every point including the boundaries. Completion verifies the table.

Integration of the nonnegative upper bounds gives $\log(|b(c)|/|b(h)|)\le 0.0054$, whence $G\le 1-e^{-0.0054}<0.0054$, proving exclusion. The supplied fixed-energy family and rational example are consistent with this result. Their exclusion of strict reversal at these $h$ in a narrower family is a different assertion.


# A compact four-state reversal

With the precise applicable-branch convention and the colder amplitude as denominator, I certify a compact example. All decimals specifying inputs are exact.

* Energies (0, 0.0000001, 0.2252, 6).
* In order 12, 13, 14, 23, 24, 34, conductances (0.000001, 0.990065, 1, 2.2002, 1.0010002, 1.003757).
* Inverse temperature ratios h = 0.0000001 and c = 0.05.

Here 0.001000322473451 < m < 0.001000322473452 and 0.009566352711782 < G < 0.009566352711783. This exceeds the supplied Appendix A search figures for the compact case and the intermediate compact threshold. It falls short of G = 0.01 and uses an extremely hot preparation. It makes no assertion about finite-time ordering. The smallest nonzero decay rate is in (1.037424534526899, 1.037424534526900). With f1 = 1 the slow eigenvector is approximately (1, -0.75302725376521, -0.30934858571289, -0.00095113502566). The projections are in (-0.015831744205529, -0.015831744205528) and (-0.015984659092384, -0.015984659092383) respectively.

## Independent check

In a fresh directory containing evidence/ run `python3 -B -S evidence/check.py` using standard Python 3 with assertions enabled. It first reproduces the supplied Petkov example by exact rational input. There m lies in (0.001023168107639, 0.001023168107640), G in (0.012090020225056, 0.012090020225057) and the b values agree with the question. This reproduction is only a control.

The check uses integer intervals on a grid of spacing 10^-68. Products and quotients are rounded outwards over endpoint combinations and divisors must exclude zero. For exp(-x), the partial sums of orders 61 and 60 at -x/256 give rational lower and upper bounds by the alternating series test. Squaring eight times gives the desired weight. The separate normalized residuals for both branches are computed from a_ij = q_i d_ij, without eliminating a state. For the compact example the K's in order 123, 124, 134, 234 are approximately 1595132.47, 1000500.10, 1.0117193, 0.455515. They are all separated from 1. The respective applicable margins are about 0.769564, 0.0010003391, 0.0010007540, 0.0010003225. For 124 the inapplicable margin is about 0.0009992006, positive but below 0.001.

To check the mode, put L = -M^T, so (Lf)_i = sum_j q_j d_ij (f_i - f_j), with d_ii = 0. This map kills constants and has q-weighted mean zero in its range by symmetry. In coordinates g_i = f_i - f4 for i = 1, 2, 3 the quotient by constants has matrix P_ij = L_ij - L_4j for i,j <= 3. Its determinant polynomial det(P - sI) has signs +,-,+ at s = 0, 2, 3.5 respectively for the compact example (0, 3, 10 for the control). As it tends to minus infinity it has three distinct positive roots, one in each indicated intervening interval and one above the last point. These exhaust all nonzero decay rates. The checker bisects the first root 164 times with certified signs, crosses two rows of P - sI at this root, and checks the resulting null vector is nonzero. Appending zero and subtracting the q-weighted mean lifts the vector from quotient coordinates. The eigen-equation then holds exactly because the discrepancy is both constant and of q-weighted mean zero. Dividing by its first entry gives f as reported. Direct weighted averages and the stipulated absolute-value ratio certify G.

## Search

I parameterized three top-row conductances freely. For any triple with conductances D = d_ij, B = d_ik, C = d_jk, both residuals after division by q_i are increasing affine functions of C. I solved the branch inequalities including the desired multiplier of max(D,B,z C) and used the resulting lower bounds to propose d23 and d24, then d34 with the larger of its two bounds. A stochastic differential-evolution search using approximate symmetric eigensolutions produced leads. Search precision and success have no bearing on the independent interval certificate. In an initial search at h = 0.1 with c = 0.15 and x4 up to 30 I did not obtain a positive gain. This does not establish exclusion.
