# Power divergences under physical heating rounding

## A uniform guarantee through 3

For every parameter choice and every finite time in the question, the cold-minus-warm difference is strictly positive simultaneously for all real orders in $(1,3]$. Here is a direct proof. Below I use the supplied review/ROUNDING.md, §§1–2 and its scalar bounds, with exactly its energy, barrier, preparation and time conventions. This includes $E_1=0$, $e=E_2$ from .05 to .15, $d=E_3$ from .5 to 1.015 with $d\le B_{13}$, barriers in edge order 12,13,23 from $[1.5,2.5],[1.005,1.015],[9.5,10.5]$, temperatures $T_b,T_c,T_h$ from $[9.5,10.5],[.25,.35],[.775,.785]$ and a common attempt rate.

Write $A,B,C$ for the three conductances, $L=\exp(e/T_b)$, $M=\exp(d/T_b)$, $Z=1+1/L+1/M$. Additional elementary bounds used here are
$$
.76<A<1,\quad .89<B<1,\quad .33<C<.41,\quad 1<L<1.016,\quad 1<M<1.113 .
$$
For reproducible rational checks, substitute the extreme exponents and bound $\exp(x)$ at positive $x$ by $S=\sum_{i=0}^{14}x^i/i!$ and $S+x^{15}/(15!(1-x/16))$, inverting the interval for negative exponents. These follow by comparison to a geometric series. In particular $BM\le1$.

Put $m=z_-,n=z_+$ for the two roots in ROUNDING. Orthogonality gives
$$
m=\frac{L(n-1)-M}{n+L(n-1)},\qquad
-.35<m<0,\quad 1.45<n<2.113.
$$
Indeed the numerator exceeds $.45-1.113$, the denominator exceeds $1.90$ and the numerator is negative. In the first two mass coordinates the positive decay matrix has entries
$$
H=A+B+BM,\quad U=BM-AL,\quad V=CM-A,\quad W=(A+C)L+CM
$$
in row-major order. Here $U>0,V<0,H>W$ by the bounds above ($H-W=A(1-L)+B(1+M)-C(L+M)$). Thus the gap $g=\sqrt{(H-W)^2+4UV}$ is less than $H-W$ and the slow rate $s=(H+W-g)/2$ exceeds $W>1.42$. As $H\le3$ this gives $\gamma=s/g>2/3$. The decay eigenvalue on $x(z)=(z,1-z,-1)$ is $Bz+CL(1-z)+(B+C)M$, increasing in $z$, so $m$ is slow.

At time $\tau$ put $r=\exp(-g\tau)\in(0,1]$. The warm excess in masses and the cold-minus-warm difference in masses are respectively $S x(a)$ and $D x(b)$ with $S,D>0$. By the supplied positive mode decomposition their initial slopes $a_0=z_N,b_0=z_V$ satisfy
$$
1/2<a_0<b_0<1.366,\qquad
\frac{a-m}{n-a}=r\frac{a_0-m}{n-a_0},\quad
\frac{b-m}{n-b}=r\frac{b_0-m}{n-b_0}.
$$
The half bound follows from the Gibbs tangent formula of ROUNDING (numerator exceeds $d$, denominator below $2d$). Consequently $m<a<b<n$, and $a\le a_0,b\le b_0$.

Let $Y$ denote the warm likelihood ratios. Its third component is smallest, as in ROUNDING §3, and
$$
Y_1-Y_3=ZS(a+M),\qquad Y_2-Y_3=ZS(L(1-a)+M).
$$
If $Y_2>Y_1$ then $Y_2>1$ and $Y_1/Y_2>.713$. To see this, the warm slow coefficient at time zero is
$$
S_0\frac{n-a_0}{n-m}<.219\cdot.765,
$$
using $S_0<1/3-13/113$ from ROUNDING and $1-.5/2.113<.765$. The initial $Y_2-Y_1$ is negative by Gibbs order. Factoring out $r^\gamma$, the difference is affine in $r$, so
$$
Y_2-Y_1\le r^\gamma(1-r)\,3\cdot .219\cdot .765\cdot(1.016\cdot1.35+.35)<.287.
$$
Here $r^{2/3}(1-r)\le(2/5)^{2/3}3/5<.33$ by differentiation and cubing.

By the tangent inequality for the convex power function it suffices, with $k=q-1$, to prove
$$
b(Y_1^k-Y_3^k)+(1-b)(Y_2^k-Y_3^k)>0 .
$$
This holds when $0\le b\le1$, or when $b<0$ (then $a<0$ and $Y_2>Y_1$), or when $b>1$ and $Y_1\ge Y_2$. Otherwise $b>1$ and $Y_2>Y_1$. The ratio of these two positive differences is nonincreasing in $k>0$, by writing each as an integral of $k t^{k-1}$ and noting that increasing $k$ weights the upper subinterval more heavily. At $k=2$ this ratio is at least
$$
\frac{M+a}{M+L(1-a)}\frac{Y_1}{Y_2}.
$$
For $b\le1.25$ this exceeds $(1-1/1.45)\cdot.713>.2\ge 1-1/b$, using the lower bound at $a=m$ and orthogonality. For $b>1.25$, division of the two mode identities gives
$$
a-m=(b-m)\frac{a_0-m}{b_0-m}\frac{n-b_0}{n-b}\frac{n-a}{n-a_0}
>1.25\frac{.5}{1.366}\frac{1.45-1.366}{1.45-1.25}>.192 .
$$
Thus $a>-.158$ and the ratio exceeds $.713\cdot.842/(1+1.016\cdot1.158)>1-1/1.366>1-1/b$. This proves the assertion including arbitrarily late finite times. At equilibrium the difference tends to zero.

This step extends the supplied KL, quadratic and continuity arguments. The earlier hinge and order-575 examples alone give no guarantee at order three.

## A finite cap and a reduction of the remaining claim

At $(e,d,B_{12},B_{13},B_{23},T_b,T_c,T_h)=(.15,1.015,2.5,1.015,10.212,9.5,.25,.775)$ choose $r=.31083$, hence a finite positive time. The equality $B_{13}=d$ is allowed. Running `python3 -B -S evidence/witness.py` from the directory with support/ gives the following enclosures for the cold-minus-warm moment divided by $Y_2^q$:

* $q=208$ gives $[.0004509711237407,.0004509711237408]$.
* $q=209$ gives $[-.0003473250447350,-.0003473250447349]$.

The checker reuses the supplied certify.Chain and intervals.I, with directed 55-digit decimal arithmetic and nearest transcendental evaluations widened by one adjacent decimal at either end. All inputs are exact decimals. The positive scale and $q(q-1)$ preserve the sign. This improves the supplied cap of 575. A numerical search suggested this point by moving the preparations to opposite ends of the admissible contrast and varying the third barrier and time. The positive check at one input is not a uniform lower bound.

There is a useful reduction from the continuum of orders to a single moment. Let $X$ be the cold likelihood ratios. The tangent argument already settles all $q>1$ unless $b>1$ and $Y_2>Y_1$. Then $X_1>Y_1$, $X_2<Y_2$, $X_3<Y_3$. For a threshold $u$ let
$$
K(u)=\sum_i\pi_i[(X_i-u)_+-(Y_i-u)_+].
$$
For $u\le Y_1$ this is nonnegative by using puts instead (equal means, with no put contribution from state 1). Above $Y_1$ the state 3 terms vanish. If $X_1\ge Y_2$, then $K\ge0$ since $\pi_1\ge\pi_2$. Otherwise $K$ is nonincreasing on $[Y_1,X_1]$ since the first term has slope $-\pi_1$ there while the second has slope at most $\pi_2$. Above $X_1$ it is nonpositive. Therefore the only possible obstruction is
$$
Y_2>X_1,\quad Y_2>X_2,
$$
and in this case the hinge difference changes sign at most once, from positive to negative. The power divergence difference is exactly $\int_0^\infty u^{q-2}K(u)\,du$ by integration twice. At a sign transition $v>0$, for every $1<q<Q$ this is at least $v^{q-Q}$ times the difference at $Q$, because $u^{q-Q}$ decreases. If there is no negative part, all orders pass directly. Thus a proof for a single $Q$ on the obstruction set gives coverage of every order through $Q$.

## Sharper uniform estimate by a rational cover

The program `python3 -B -S evidence/lower.py` strengthens the preceding sufficient tangent test. Here are the bounds and proof of coverage. All numerical comparisons in the program use exact fractions.

First $M>1.048$ since $d/T_b\ge .5/10.5$, and $C/B>.36$ since $(B_{23}-B_{13})/T_b\le(10.5-1.005)/9.5$, by the Taylor bounds above. Dividing the two rates by $B$ gives
$$
\gamma=\frac{m+(C/B)L(1-m)+(1+C/B)M}{(1-(C/B)L)(n-m)}
\ge\frac{.64m+.36+1.36(1.048)}{.64(n-m)}>1.3.
$$
Indeed $m\ge(n-2.113)/(2n-1)$, and after cross multiplication the lower bound on the numerator minus 1.3 times the denominator is concave in $n$ upon substituting this expression for $m$. It is positive at $1.45,2.113$, as checked by direct substitution.

Divide $e$ into hundredths. For a cell with endpoints $e_-,e_+$ take $x=1.16e_-$. The initial warm ratio gap gives
$$
(1+L)a_0-L
=\frac{1-\exp[-e(1/T_h-1/T_b)]}{(1+\exp(-e/T_h)+\exp(-d/T_h)) S_0}
\ge\frac{x}{(1+x)2.54(.219)}=:j .
$$
Here $1/.785-1/9.5>1.16$, and $j<1$. Thus $a_0\ge(1+j)/2$. Bound $b_0$ from above at $e_+$ and both endpoints of $d$ using the maximization in ROUNDING §1. The function upper uses its formula, enclosing negative exponentials by reciprocals of degree-24 Taylor bounds with geometric remainder and rounding the final upper bound up to a multiple of $10^{-5}$.

Divide $n$ into twentieths from $1.45$ to $2.15$ and $r$ into fortieths covering $[0,1]$. For a cell $n\in[n_-,n_+]$, use
$$
m_-=(n_- - 2.113)/(2n_--1),\qquad
m_+=\min\{0,(1.016(n_+-1)-1.048)/(n_++1.016(n_+-1))\}
$$
by monotonicity of the orthogonality formula. The evolved slope
$$
m+\frac{(n-m)r(a_0-m)}{n-a_0+r(a_0-m)}
$$
is increasing in $m,r,a_0$ and decreasing in $n$ (weakly, by differentiation). The same formula applies to $b_0$. Thus the program obtains a lower bound $a_-$ for $a$ and upper bound $b_+$ for $b$ by appropriate endpoint substitutions. A cell needs no further work if $b_+\le1$ or $a_-\ge1.016/2.016$.

For the rest put $r_+$ equal to the upper cell endpoint, and round $r_+^{13/10}$ upwards to the nearest multiple $z$ of $.0001$ by integer powers. Then the sum of the two warm mode coefficients after decay gives
$$
ZS\le 3(.219)z\left[1-(1-r_+)\frac{a_{0,-}-m_+}{n_+-m_+}\right]=w .
$$
In the only unresolved case $Y_2>Y_1$ this implies
$$
\frac{Y_1}{Y_2}\ge\frac{1+wa_-}{1+w(1.016)(1-a_-)}=Y,\qquad
\frac{Y_1-Y_3}{Y_2-Y_3}\ge\frac{1+a_-}{1+1.016(1-a_-)}=T .
$$
For integer $Q\ge2$, factoring the two differences of powers of degree $Q-1$ shows that their ratio is at least $T Y^{Q-2}$, by comparing corresponding terms in the geometric sums. The program decreases a common integer $Q$ until this exceeds $1-1/b_+$ on each tested cell. Decreases preserve every earlier successful comparison. Monotonicity in the real exponent proved above completes the argument.

A more ambitious box search on the full moment near the example did not finish a cover. Neither an optimizer nor bar-by-bar comparisons certify optimality of that example.

## Conclusion

The rational check returns `5600 cells. Uniform order through 16`. Thus **$16\le q_*<209$**. The strict upper endpoint uses continuity in order at the negative witness. The guarantee is strict at each finite time for every real order through 16. The width-one question remains open here.
