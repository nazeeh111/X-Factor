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
