# Power comparisons at a common time

I obtain strict ordering through order 3 and a strict counterexample at order 208.57. I use exactly the physical region of the supplied ROUNDING note, with $E_1=0$, $e=E_2\in[.05,.15]$, $.5\le d=E_3\le B_{13}$, the barriers in $[1.5,2.5],[1.005,1.015],[9.5,10.5]$ in edge order 12,13,23 and $T_b,T_c,T_h$ in $[9.5,10.5],[.25,.35],[.775,.785]$. The prefactor is common. Decimal constants in the arguments denote rationals.

## A reduction for the continuum of orders

Write $x=p_c/\pi$, $y=p_h/\pi$ at the comparison time. I use the supplied ROUNDING §§1–2. Let $N=p_h-\pi$, $V=p_c-p_h$ now denote the evolved chords. Write $N=R_N X(z_N)$, $V=R_V X(z_V)$, with $X(z)=(z,1-z,-1)$. Put $L=\exp(e/T_b)$, $M=\exp(d/T_b)$ and write $-\alpha,Q$ for the two eigen-slopes there. Thus $\alpha>0$, $Q>1.45$. The negative slope goes with the slow mode. Indeed, the third row gives the eigenvalue on a root $z$ as $M(B+C)+CL+(B-CL)z$, with $B-CL>0$ in that note's notation. At time $\tau$ put $r=\exp[-(f-s)\tau]\in(0,1]$. For either chord
$$
\frac{z+\alpha}{Q-z}=r\frac{z(0)+\alpha}{Q-z(0)} .
$$
Hence $z_N<z_V\le z_V(0)<1.366$ and both $R$'s are positive and nonincreasing. Index 3 is a minimum in each likelihood vector by the eigenvector property in ROUNDING §3. Also $x_3<y_3$.

The hinge difference $H(t)=\sum_i\pi_i[(x_i-t)_+-(y_i-t)_+]$ is either nonnegative or has just one change of sign, positive to negative (ignoring zeros). Here is a proof.

* When $0\le z_V\le1$ only index 3 loses mass and both gaining intervals are above $y_3$. Thus $H\ge0$. When $z_V<0$, $z_N<0$ implies $y_1<1<y_2$. The only gaining interval is then index 2, wholly above the losses, again giving $H\ge0$. These interval arguments integrate $1_{u>t}$ over the gains and losses, using equal total weighted lengths.
* When $z_V>1$, only index 1 gains. Below $y_1$, $H$ is nondecreasing since the gains are all counted in the derivative representation by interval lengths and raising the threshold only removes losses. On $[y_1,x_1]$ it is nonincreasing since $y_3\le y_1$ and the falling gain has slope $-\pi_1$ against at most $+\pi_2$, with $\pi_2<\pi_1$. Above $x_1$ it is nonpositive. In particular $H\ge0$ unless $y_2>x_1$.

More explicitly, below $y_1$ in the last case the full weighted length of the gain is fixed, and the lengths of losses above the threshold can only decrease. By integration, $F_q(c)-F_q(h)=\int_0^\infty H(t)t^{q-2}\,dt$. A positive value at one order implies strict positivity for every smaller order greater than one. In the sign-changing case multiply the integrand by the decreasing power $t^{q_{\rm small}-q_{\rm large}}$ and compare with its value at the sign change. This use of hinges concerns the entire family and requires no extrapolation from isolated numerical signs.

## Short independent lower bound

I give a direct check at order 3. The only case requiring work is $z_V>1$. Write $u=z_N$, $v=z_V$ and $D=R_N/\pi_1$. The initial derivative formula in ROUNDING gives $u(0)>.5$ immediately. We have $1<L<1.016$, $1<M<1.114$ (e.g. sum through degree 6 and bound the tail by term 7 divided by $1-t/8$ for the respective upper exponents). Orthogonality gives
$$
\alpha=\frac{M-L(Q-1)}{(1+L)Q-L}<.35 .
$$
Also $D<.66$ by $R_N\le R_N(0)<1/3-13/113$ from ROUNDING and $\pi_1>1/3$.

For $(b,a,k)=(1,-.15,.31),(1.25,0,.60)$ we have $v\ge b\implies u>a$. Indeed by the projective identity
$$
\frac{u+\alpha}{Q-u}\ge \frac{b+\alpha}{Q-b}\frac{Q-1.366}{1.366+\alpha}\frac{.5+\alpha}{Q-.5}.
$$
This exceeds $(a+\alpha)/(Q-a)$ since
$$
 (Q-1.366)(Q-a)>k(Q-b)(Q-.5),\qquad
 k(b+\alpha)(.5+\alpha)>(a+\alpha)(1.366+\alpha).
$$
The first difference has positive coefficients in $Q-1.45$, the second is concave and positive at $0,.35$.

By the tangent inequality for the cubic cost the desired strict comparison follows from
$$
 (y_1^2-y_3^2)>(v-1)(y_2^2-y_1^2).
$$
For $y_2\le y_1$ this holds directly. Otherwise divide through by the positive left side. For $1<v\le1.25$ take $a=-.15,m=.25$ and for $1.25<v<1.366$ take $a=0,m=.366$. Since $y=(1+Du,1+DL(1-u),1-DM)$, the resulting right side is bounded above by
$$
 m\frac{1.016(1-a)-a}{1+a}
 \left(1+\frac{.66[1.016(1-a)+1.114]}{2-.66(1.114-a)}\right)<1
$$
in either case by rational arithmetic. This proves the through-3 assertion even at arbitrarily late finite times.

## Strict witness

Use $(e,d,B_{12},B_{13},B_{23},T_b,T_c,T_h)=(.15,1.015,2.5,1.015,10.213,9.5,.25,.775)$ and $r=.31084$ exactly. The common dimensionless time is $-\log r/(f-s)\in[1.1657738130172,1.1657738130173]$. At $q=208.57$ the cold minus warm cost lies in $[-4.9476810,-4.9476808]\cdot 10^{-7}$, whereas at 208 it is positive. Reproduce from the submission root by running
```
python3 -B -S evidence/witness.py
```
This uses the supplied 55-digit interval operations with directed rounding and a one-neighbor expansion around correctly rounded transcendental values, applied to both spectral projectors and the powers. The comparison uses $q(q-1)$ in the denominator. This improves on the supplied order 575 witness. Searching at just a tie did not optimize the threshold. I varied the scaled time as well as the parameters. The exploratory search plays no role in the signs and does not prove global optimality.
