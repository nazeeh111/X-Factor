# Heating under rounding

The uniform guarantee extends through **13**, and order **209** can
reverse. The sharper lower bound **208** is verified for the upper
energy subregion specified at the end. The proof starts with the
simpler order-three case.

## Orders through three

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

## A one-power test

In fact at fixed parameters and time, a comparison at **any** $n>1$
implies the comparison for all $1<q<n$. We already proved the comparison
for all powers in the easy cases where $W_2\ge0$ or $Y_2\le Y_1$
(the supporting-plane proof there used only $p>0$). Otherwise
$X_1>Y_1$, $X_2<Y_2$, $X_3<Y_3$ with $X_3$ minimal, and $Y_2>Y_1>Y_3$.
Consider the signed hinge
$$
H(s)=\sum_i\pi_i((X_i-s)_+-(Y_i-s)_+).
$$
For $s\le Y_3$ this is nonnegative by equal means and the equivalent
negative-part formula. For $Y_3\le s\le Y_1$ it is at least
$W_1+W_2>0$. On $[Y_1,X_1]$ it is
$\pi_1(X_1-s)-\pi_2(Y_2-\max(s,X_2))_+$, decreasing since
$\pi_1>\pi_2$. Beyond $X_1$ it is nonpositive. Thus if $X_1\ge Y_2$ the
hinge is everywhere nonnegative. Otherwise its only sign change is
from positive to negative. Since the normalized difference is
$\int_0^\infty s^{q-2}H(s)\,ds$ by direct integration, the assertion
follows by multiplying $s^{n-2}$ by $s^{q-n}$, which decreases through
its value at the sign change. It suffices to check one power where
$X_2<Y_2$ and $X_1<Y_2$ simultaneously.

### Eliminating time outside the only possible failure interval

Scale all rates by $1/B$ and set $a=A/B,c=C/B$ (here $c$ is a rate
ratio). With $x=N_1,y=N_2,v_0=V_1,j=-V_2$, define
$$
\delta=(1-c)(1+M)-(a+c)(L-1),\quad
f_0=M-aL,\quad g_0=a-cM,\quad g=\sqrt{\delta^2-4f_0g_0}.
$$
These are the diagonal difference, upper right entry, negative lower
left entry and spectral gap of the scaled two-coordinate matrix.
Write $U=2f_0/(\delta+g), R=2g_0/(\delta+g), Z=(\delta+g)/(2g)$.
The slow projector sends $(x,y)$ to $(-U s_N,s_N)$ with
$s_N=Z(Rx+y)$, by subtracting the matrix from its fast eigenvalue times
the identity and dividing by $g$. Likewise $s_V=Z(Rv_0-j)$.
Both are positive by the two-mode proof. The evolved probability chord
has first two components given by $D$ times the convex combination
of its slow projection and initial value, in proportions $1-r,r$.
Put
$$
i=x-Ly+v_0=p_{c,1}(0)-Lp_{h,2}(0)>0,\qquad
m=(L+U)s_N+U s_V>0.
$$
Then
$$
\pi_1(Y_2-X_1)/D=(1-r)m-ri,\qquad
\pi_1(Y_2-X_2)/D=L(rj-(1-r)s_V).
$$
Thus the only interval to check requires $j>0$, $K=mj-i s_V>0$ and
$$
r_2=\frac{s_V}{s_V+j}<r<r_1=\frac{m}{i+m}.
$$
In particular, infinite-time cancellation never needs a numerical test.


## A stronger analytic bound

In fact the warm supporting plane works through **order 13**.
Here are the improvements to the earlier proof. All scalar inequalities
and the short rational subdivision below are in evidence/scalars.py.

Use the scaled conductances $a=A/B\in[.854,.956]$,
$c=C/B\in[.36,.446]$, from the extreme exponents
$-1.495/9.5,-.485/10.5,-9.495/9.5,-8.485/10.5$. Then $v=z_+<2$
because $Q(2)/B\ge3-.956(3.016)>0$ using $M>L$.
Also $D\le r^{5/4}$. Indeed $M>1.047$, so in each cell
$a\in[a_0,a_0+.001]$ the scaled trace is at least
$2a_0+1.36(2.047)$ and the scaled squared gap at most
$$
(.64\cdot 2.113)^2-4(1.047-(a_0+.001)1.016)(a_0-.446\cdot1.113).
$$
The trace exceeds $3.5$ times the gap in all 102 cells by squaring.

Since $R_N<.219$ and $x-Ly=p_{h,1}(0)(1-\exp(-e(1/T_h-1/T_b)))>
.056/3$, one has $z_N>.54$ and $Y_1(0)-Y_2(0)>.05$ using
$1/\pi_1>2.88$. The intercept of $(Y_2-Y_1)/D$ at $r=0$ is now bounded by
$$
3(.219)\frac{2-.54}{2+.32}\big(1.32(1.016)+.32\big)<.69,
$$
because $(v-z_N)((1-u)L-u)/(v-u)$ increases with $v$ and decreases
with $u$. Thus in the difficult case
$0<\delta_0=1-Y_1/Y_2\le r^{5/4}(.69(1-r)-.05r)$.

For the final test improve $v>1.45$ to $v>1.49$ using
$Q(1.49)/B\le-.854(1.98)+.49(2.603)+.446(1.49)(.623)<0$.
Use the following constants $(b_V,b_N,b_S,b_I)$ for the upper bound
on $z_V$, lower bound on $z_N$, upper bound on the intercept, and
lower bound on the initial likelihood difference, respectively.

* For $e\le.125$ take $(1.25,.54,.69,.05)$. The improved first bound
follows from the supplied monotonicity proof at the extreme preparation
temperatures. Evaluate the two endpoint expressions at $e=.125$ and
$d=.5,1.015$ by the same rational exponential bounds.
* For $e\ge.125$ take $(1.366,.60,.665,.129)$. The derivation above
with $.135$ replacing $.056$ gives all three improved bounds.

Divide $[0,1]$ into 500 equal cells $[l,h]$. In each, bound $Z_V$
above by $b=1.49h b_V/(1.49-b_V+h b_V)$, and $Z_N$ below by
$z=-.32+2.32l(b_N+.32)/(2-b_N+l(b_N+.32))$ by monotonicity of $Z$ in all
endpoints, as before. It follows that
$\alpha=(Y_1-Y_3)/(Y_2-Y_3)\ge a_0=(1+z)/(1+(1-z)1.016)$.
Let $d_0=h\,\lceil1000h^{1/4}\rceil(b_S(1-l)-b_I l)/1000$,
an upper bound on $\delta_0$ whenever this case applies. Skip cells
with $b\le1$ or $d_0\le0$. For $p=12$ the quotient $G_1/G_2$ is at least
$$
\frac{(1-d_0)^p-y_0^p}{1-y_0^p},\qquad
y_0=\max(0,1-d_0/(1-a_0)).
$$
Indeed at fixed $\delta_0$ the ratio increases with $\alpha$, since the
subtracted term $(Y_3/Y_2)^p$ decreases. At fixed $\alpha$ the ratio is
the fraction of the integral of $(1-\zeta(1-t))^{p-1}$ on $[0,1]$
lying in $[0,\alpha]$, where $\zeta=\delta_0/(1-\alpha)$. This share
decreases as $\zeta$ increases to 1, because the new integrand divided
by the old increases in $t$. Beyond that cutoff, zeroing the subtracted
term and continuing to decrease the numerator gives the displayed bound.
The exact rational check proves it exceeds $1-1/b$ in each remaining
cell. As before, the quotient only increases for smaller $p>0$.

## Checking order 208 on the bounded interval

The test takes $n=208$ and $r=r_2+t(r_1-r_2)$ with $0\le t\le1$.
In the checker, the input order is $(e,d,T_c,T_h,T_b,w,c,t)$. We enlarge
the domain by permitting the two scaled conductances to vary as
$$
a=\exp((\max(1.005,d)-2.5)/9.5)+w,\quad 0\le w\le.104,
\qquad .36\le c\le.446 .
$$
Indeed the first exponential lower bounds $A/B$ by $B_{13}\ge d$, and
is above .854, while $A/B\le\exp(-.485/10.5)<.956$. Also
$C/B\ge\exp(-9.495/9.5)>.36$. We split at $d=1.005$ to implement
the maximum smoothly. The scalar checks include these bounds.

Write $\lambda=((a+1+M+(a+c)L+cM)/g-1)/2$, $D=r^\lambda$,
$P=L((1-r)s_N+r y)$, $G=D/(\pi_1+DP)$, and define
$$
A'=(1-t)K/(s_V+j),\quad B'=tLK/(m+i),\quad
C'=A'+rv_0-(1-r)U s_V,
$$
$$
E'=P+M((1-r)(1-U)s_N+r(x+y)),\qquad
F'=E'+M((1-r)(1-U)s_V+r(v_0-j)).
$$
By the projector formula, $(X_1,X_2,Y_1,Y_3,X_3)/Y_2$ is exactly
$(1-GA',1-GB',1-GC',1-GE',1-GF')$, represented in the code by
X1,X2,Y1,Y3,X3. The expression called H in the code is the power gap
divided by $\pi_1 Y_2^n$. All tests seek strict positivity.

For a box, elimination by $j\le0$ or $K\le0$ is the preceding analytic
test. All monotone face reductions are applied only when $j>0$, $s_N>0$,
$s_V>0$, $i>0$, $m>0$ hold over the whole box. The reduced coordinates
remain in that box. If the power gap H is monotone along some axes, we
only need the minimizing face, provided every possible point with $K>0$
moves to one with $K>0$. This is ensured by requiring either $K>0$ on
the entire box, or the corresponding derivative signs for $K$. Other
inconclusive boxes are covered by bisecting a coordinate, retaining the
common boundary. Scoring of possible split coordinates has no role in
the validity of the enclosure.

The interval class I uses IEEE 754 binary64 round-to-nearest operations.
Basic results are widened on each side by $10^{-14}$ times the absolute
rounded result plus $10^{-65}$. This dominates a rounding at unit roundoff
$2^{-53}$ and the additional rounding in the padding and its addition,
including at zero and in the subnormal range. Products enclose all four
endpoint products. Reciprocals require positive lower bounds. Square root
bounds are checked by squaring. Exponentials for $|x|<32$ use a degree-18
Taylor expansion at $x/64$ with error below $10^{-21}$ by
$2(1/2)^{19}/19!$, then six squarings. For logarithms, take four square
roots to form $z$, let $t=(z-1)/(z+1)$, check $|t|\le.15$, and use
$32\sum_{k=1,3,\ldots,23}t^k/k$ with error at most
$32(.15)^{25}/(25(1-.15^2))<10^{-18}$. All powers in the comparison are
integer powers by repeated squaring. Decimal endpoints of physical
intervals are padded outwards. The additional width in the $w$ upper
limit safely covers decimal conversion.

The class J stores an interval for a function over the box, a second
enclosure at the chosen center and intervals for all partial derivatives
from the chain rule. The operation clamp intersects the first enclosure
with the center enclosure plus the interval gradient dotted into the box
offset from the center, valid by integration along a segment. A second
lower bound uses the supporting lines of the convex even power at
arbitrary representable points for the two positive terms X1 and X2,
dropping the nonnegative X3 term. This controls the loss of correlation
between the two upper-state powers as time varies.

Where $K$ can cross zero, a cheap additional branch first restricts
$r$ to the enclosing interval from the lower endpoint of $r_2$ to the
upper endpoint of $r_1$ and $K$ to $[0,\sup K]$, using only direct
interval arithmetic here. It tests eight closed equal subintervals for
$t$. It drops the positive X3 power, and replaces Y1 by the upper bound
$1-G(rv_0-(1-r)U s_V)$, valid since $A'\ge0$. In this check only, the
names h1, h3 represent the upper surrogate for Y1 and the value Y3.
These operations preserve a lower bound on the gap since likelihoods
are positive and so is the Y1 surrogate on the region being checked.

### Reproduction and status of the near-sharp test

Run from the directory containing evidence/ and support/, on a machine
with IEEE binary64 and the default rounding mode, with assertions enabled.

    c++ -std=c++17 -O3 -ffp-contract=off -fno-fast-math evidence/cover.cpp -o cover
    ./cover 30000000

The argument is a node ceiling. A limit message, assertion failure or
premature exit does not certify an unfinished region. The line starting
with "region 1 nodes" reports successful coverage of $1.005\le d\le1.015$.
A second line starting with "region 0 nodes" would report completion of
the rest of the region. For the completed region the actual run returned

    region 1 nodes 179658 roots 179486 done 76088 depth 37

Thus for **the full subregion $1.005\le E_3\le1.015$**, with all other
parameters unrestricted in their physical ranges and every finite time,
the order comparison holds through **208**, giving an interval
$[208,209)$ for the supremum restricted to that subregion. The 209
counterexample lies in this subregion.

The actual test used a 200000 node ceiling and stopped during region 0.
The higher ceiling above allows an independent reader to continue the
check. I do not count the uncompleted part as verified. An earlier direct
subdivision without the extra branch and tangent bound exhausted a
50000-node test ceiling inside region 1. The supporting-plane comparison
also loses accuracy at high orders, since it discards positive curvature
in the cold-to-warm difference.

**Overall verified conclusion:** $13\le q_*<209$ on the entire physical
region, and the only part left to check for $208\le q_*$ is $E_3<1.005$.
The three analytic or witness checks above use only standard Python
and the supplied public files. No sampling assumption is used in the
conclusions.
