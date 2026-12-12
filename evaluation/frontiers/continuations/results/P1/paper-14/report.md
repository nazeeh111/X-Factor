# Powers through three under heating

**Claim.** Throughout the closed physical rounding region of the supplied
support/frontiers/physics/review/ROUNDING.md, with its common prefactor,
reference energy zero, barrier restrictions and preparation convention,
the cold divergence is strictly larger for every real $1<q\le3$ and every
finite $\tau\ge0$. This extends the supplied low-order result.

**Proof.** Retain the notation $A,B,C,L,M,Q,x(z),R_J,z_J$ of that argument.
Write $u=z_-,v=z_+$, $s<f$ for the two nonzero decay rates and
$r=\exp(-(f-s)\tau)$, $D=\exp(-s\tau)$. Here $x(u)$ carries the slow
rate since the third coordinate of $Hx(z)$ gives rate
$Bz+CL(1-z)+(B+C)M$, increasing in $z$. We use the supplied bounds
$0<z_N<z_V<1.366$, $v>1.45$, $u<0$, $R_N<1/3-13/113$ and the strict
minimum at index 3 for each likelihood mode. In fact $z_N>1/2$ because the
initial warm likelihoods satisfy $Y_1>Y_2$.

Some extra bounds are
$$
u>-.32,\qquad D\le r.
$$
Indeed $L<1.016,M<1.113,A/B>.854,C/B<.446$ and hence
$Q(-.32)/B>.854(1.64)-1.32(1.113-.32)-.446(.32)(1.32(1.016)+1.113)>0$.
For the second inequality, the matrix on probability coordinates 1 and 2 is
$$
\begin{pmatrix}A+B+BM & BM-AL\\ CM-A &(A+C)L+CM\end{pmatrix}.
$$
Its off-diagonal product is negative, its diagonal difference positive
(by $A>.76, .89<B<.91, .33<C<.446B$, and the bounds on $L,M$).
Thus $f-s\le(B-C)(1+M)$, while $f+s\ge2(A+B+C)>3(f-s)$, so $s>f-s$.

Let $Y_i=p_{h,i}/\pi_i$, and write $W_i=p_{c,i}-p_{h,i}$, both evolved.
The probability chords $N,V$ retain respectively the slopes
$Z_N=Z(z_N), Z_V=Z(z_V)$, where
$$
Z(z)=u+\frac{r(v-u)(z-u)}{v-z+r(z-u)}.
$$
This follows by evolving the two positive coefficients from ROUNDING.
Both chord scales stay positive. The map increases in $z$ and $r$, and
$u+r(z-u)\le Z(z)\le z$. Thus $Z_V>Z_N$. Each $Y_i$ is positive and
$Y_3$ strictly minimal.

Set $p=q-1$ and $G_i=Y_i^p-Y_3^p$ for $i=1,2$. Strict convexity at the
warm vector proves the claim if $W_1G_1+W_2G_2\ge0$. This is automatic
when both $W_i$ are nonnegative since $W_1+W_2>0$. If $W_1<0$, then
$Z_N<Z_V<0$ so $Y_1<Y_2$ and again the sum is positive. If $W_2<0$
we need only handle $Y_2>Y_1$, proving
$$
G_1/G_2 > -W_2/W_1 = 1-1/Z_V.
$$
For $0<p\le2$ the ratio on the left is at least its value at 2. Integrate
$t^{p-1}=t\cdot t^{p-2}$ on $[Y_3,Y_2]$ and note the second factor is
nonincreasing, increasing the relative share up to $Y_1$.

For this case $Y_2>1$. The difference $Y_2-Y_1$ equals $D$ times an
affine function of $r$, negative at $r=1$, and at $r=0$ bounded above
by $R_N((1-u)L-u)/\pi_1$ because the slow coefficient is below $R_N$.
Since $D(1-r)\le1/4$ and $\pi_1>1/3$, we get $Y_2-Y_1<.28$. Consequently
$$
\frac{G_1}{G_2}\ge
\frac{Y_1+Y_3}{Y_2+Y_3}
\frac{Y_1-Y_3}{Y_2-Y_3}
>.72\frac{M+Z_N}{M+(1-Z_N)L}.
$$
The last fraction increases with $Z_N$, and with $M$ in the case under
consideration. If $r\ge.2$, $Z_N>-.156$, giving a lower bound
$.72(.844)/(1+1.156(1.016))>.268>1-1/1.366$. For $r\le.2$ use
$Z_N>-.32$ to obtain a lower bound $.72(.68)/(1+1.32(1.016))>.2$.
Here $Z_V\le .2(1.45)(1.366)/(1.45-1.366+.2(1.366))$ so
$1-1/Z_V<.2$. Indeed $z-Z(z)=(1-r)(v-z)(z-u)/(v-z+r(z-u))$
increases with $v$ and decreases with $u$, so use $u=0,v=1.45$ to
upper bound $Z$ at $z=1.366$. This completes the proof.

**Check.** Run "python3 -B -S support/frontiers/physics/review/rounding_proof.py"
and "python3 -B -S evidence/scalars.py". The latter uses exact rational
arithmetic and the exponential series through degree 20 with an upper
tail bounded by the next term times $1/(1-x/22)$.

**Limit.** The argument uses a derivative at the warm state and loses the
positive convexity remainder. It does not locate the sharp upper endpoint.

## A strict reversal at 209

Take $E=(0,.15,1.015)$, barriers $(2.5,1.015,10.21)$ in edge order
$12,13,23$, temperatures $(T_b,T_c,T_h)=(9.5,.25,.775)$, and $r=.3109$
exactly. These lie in the closed region, with $B_{13}=E_3$. The time
$\tau=-\log(r)/(f-s)$ lies in $(1.16582,1.16584)$.
For $X_i=p_{c,i}/\pi_i$, $Y_i=p_{h,i}/\pi_i$, the unnormalized difference
$\sum_i\pi_i(X_i^{209}-Y_i^{209})$ lies in $(-1.676,-1.675)$.
Run "python3 -B -S evidence/witness.py" from the directory containing
support/ and evidence/. This uses the supplied two-mode Chain and
55-digit outward decimal arithmetic, widening each correctly rounded
logarithm, exponential and square root by one decimal neighbor. This is
an interior-time test, with the parameters changed from the supplied
order-575 example. By continuity in the order it implies $q_*<209$.
