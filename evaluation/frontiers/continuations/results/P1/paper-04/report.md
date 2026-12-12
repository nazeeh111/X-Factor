# Power comparisons at a common time

**Result.** $208\le q_*<208.57$. The width is .57. Strict ordering holds through order 208, in particular through 3, for every admissible tuple and every finite time. The upper endpoint is a strict reverse inequality at a single common time, so continuity in the order gives the strict upper bound. This does not locate the exact supremum. I use exactly the physical region of the supplied ROUNDING note, with $E_1=0$, $e=E_2\in[.05,.15]$, $.5\le d=E_3\le B_{13}$, the barriers in $[1.5,2.5],[1.005,1.015],[9.5,10.5]$ in edge order 12,13,23 and $T_b,T_c,T_h$ in $[9.5,10.5],[.25,.35],[.775,.785]$. The prefactor is common. Decimal constants in the arguments denote rationals.

## A reduction for the continuum of orders

Write $x=p_c/\pi$, $y=p_h/\pi$ at the comparison time. I use the supplied ROUNDING §§1–2. Let $N=p_h-\pi$, $V=p_c-p_h$ now denote the evolved chords. Write $N=R_N X(z_N)$, $V=R_V X(z_V)$, with $X(z)=(z,1-z,-1)$. Put $L=\exp(e/T_b)$, $M=\exp(d/T_b)$ and write $-\alpha,Q$ for the two eigen-slopes there. Thus $\alpha>0$, $Q>1.45$. The negative slope goes with the slow mode. Indeed, the third row gives the eigenvalue on a root $z$ as $M(B+C)+CL+(B-CL)z$, with $B-CL>0$ in that note's notation. At time $\tau$ put $r=\exp[-(f-s)\tau]\in(0,1]$. For either chord
$$
\frac{z+\alpha}{Q-z}=r\frac{z(0)+\alpha}{Q-z(0)} .
$$
Hence $z_N<z_V\le z_V(0)<1.366$ and both $R$'s are positive and nonincreasing. Index 3 is a minimum in each likelihood vector by the eigenvector property in ROUNDING §3. Also $x_3<y_3$.

The hinge difference $H(t)=\sum_i\pi_i[(x_i-t)_+-(y_i-t)_+]$ is either nonnegative or has just one change of sign, positive to negative (ignoring zeros). Here is a proof.

* When $0\le z_V\le1$ only index 3 loses mass and both gaining intervals are above $y_3$. Thus $H\ge0$. When $z_V<0$, $z_N<0$ implies $y_1<1<y_2$. The only gaining interval is then index 2, wholly above the losses, again giving $H\ge0$. These interval arguments integrate $1_{u>t}$ over the gains and losses, using equal total weighted lengths.
* When $z_V>1$, only index 1 gains. Below $y_1$, $H$ is nondecreasing because increasing the threshold keeps the full gain length and can only shorten the losses. On $[y_1,x_1]$ it is nonincreasing since $y_3\le y_1$ and the falling gain has slope $-\pi_1$ against at most $+\pi_2$, with $\pi_2<\pi_1$. Above $x_1$ it is nonpositive. In particular $H\ge0$ unless $y_2>x_1$.

In the nonnegative case the hinge gap is positive on some open interval, since $x_3$ is strictly below the warm minimum. By integration, $F_q(c)-F_q(h)=\int_0^\infty H(t)t^{q-2}\,dt$. A positive value at one order implies strict positivity for every smaller order greater than one. In the sign-changing case multiply the integrand by the decreasing power $t^{q_{\rm small}-q_{\rm large}}$ and compare with its value at the sign change. This use of hinges concerns the entire family and requires no extrapolation from isolated numerical signs.

## A short direct proof through order 3

I give a direct check at order 3. The only case requiring work is $z_V>1$. Write $u=z_N$, $v=z_V$ and $D=R_N/\pi_1$. The initial derivative formula in ROUNDING gives $u(0)>.5$ immediately. We have $1<L<1.016$, $1<M<1.114$ (sum through degree 6 and bound the tail by term 7 divided by $1-t/8$ for the respective upper exponents). Orthogonality gives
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


## Uniform comparison by a scalar minimization

I now certify strict comparison at order 208, hence through 208 by the hinge argument. A direct time grid is inefficient near the maximum. I normalize by the second warm component and take supporting lines at *different* points for the two largest cold powers. Multiplying through by a reciprocal attenuation and bounding two small warm terms then eliminates time as a search variable.

### Coordinates

Set $P=1/L,R=1/M$ (so bath weights are proportional to $1,P,R$). On the first two **likelihood excess** coordinates, dividing the positive decay matrix by the edge 13 conductance gives
$$
 \begin{pmatrix}i+1+M & n\\ -w & (i+j)L+jM\end{pmatrix},
\qquad i=e^{(B_{13}-B_{12})/T_b},\quad j=e^{(B_{13}-B_{23})/T_b},
\quad n=M/L-i,\quad w=L(i-jM).
$$
This follows by conjugating the two-coordinate probability matrix in the supplied certificate by $\mathrm{diag}(1,P)$. Let $m$ be the diagonal difference (first minus second), $\Delta=\sqrt{m^2-4nw}$, $a=2n/(m+\Delta)$, $b=2w/(m+\Delta)$, $k=(\mathrm{trace}/\Delta-1)/2$. Direct multiplication gives slow and fast directions $(-a,1),(1,-b)$ with attenuations $r^k,r^{k+1}$. In particular $a,b>0$, $ab<1$ by the displayed formulas ($m,n,w>0$ by the input bounds). Both directions are positive multiples of the corresponding eigen-slopes expressed in likelihood coordinates.

Denote the initial excesses at the first two indices by $(m_c,l_c),(m_h,l_h)$ respectively. For preparation temperature $T$ they equal
$$
 \frac{1}{1+u+v}\big(P-u+R-v,\;Lu(1+R)-1-v\big),\qquad
 u=\exp(-e/T),\quad v=\exp(-d/T).
$$
Write $(m_c-m_h,l_c-l_h)=(J,-Jz)$ with $J>0$ (this $z$ differs from the chord slope). In the code, using $(u,v)=(c',G),(h',g)$ for the cold and warm preparations, $z=L(h'-c'+h'G-c'g)/(h'-c'+g-G)$.

Define the warm slow and fast coefficients $\nu,f_0$ and the difference's slow and fast coefficients $p_0,j_0$ by
$$
 (\nu,f_0)=\frac{(bm_h+l_h,m_h+a l_h)}{1-ab},\qquad
 (p_0,j_0)=J\frac{(b-z,1-az)}{1-ab}.
$$
They are strictly positive by the chord result. Hence
$$
 y_2=1+r^k B_0,\quad B_0=\nu-brf_0=l_h+(1-r)bf_0,
\qquad V_0=j_0+(1+b)f_0,\quad \rho=bj_0/V_0.
$$

Only $x_2<y_2$ and $x_1<y_2$ need checking, by the hinge reduction. Equivalently,
$$
 r_L=\frac{p_0}{bj_0}<r<r_T=\frac{(1+a)\nu+a p_0}{V_0}.
$$
If $z\le0$ then $r_L\ge1$, so this cannot occur. Put
$$
 O=z[(1+1/b+a)m_c+a l_c/b]+l_c-m_c,\qquad
 E=V_0(r_T-r_L)=O/(1-az).
$$
For the identity substitute the four coefficients above, or expand
$bj_0 E=bj_0(1+a)(\nu+p_0)-p_0(1+b)(f_0+j_0)$.
Boxes with $O\le0$ need no further check. For $O>0$ write $t=(r_T-r)V_0/E\in[0,1]$, $W=r^{-k}+B_0=y_2/r^k$. Then
$$
 \frac{x_1}{y_2}=1-\frac{tE}{W},\qquad
 \frac{x_2}{y_2}=1-\frac{(1-t)E\rho}{W}.
$$
Also $y_i/y_2=1-D_i/W$ for $i=1,3$, where
$$
 D_1=J(1-z/b)+tE+(1-t)Ej_0/V_0,\qquad
 D_3=B_0+M[(P-a)\nu+(1-Pb)f_0 r].
$$
These follow by subtracting the first two components and using the weighted mean constraint for the third.

### Removing the time variable

Set $q=208$. Let $\xi=B_{23}-10.2$ and choose
$$
d_a=.00775+.00059\xi-.00025\xi^2,\quad d_b=.00105-.00012\xi,
\quad \lambda=.287\exp(\xi(.1\xi-2.12)).
$$
These are auxiliary constants for each parameter tuple, inspired by numerical exploration. No accuracy claim for the exploration is needed. Let $u_i=(1-d_i)^{q-1}$ for $i=a,b$ and
$$
 c_0=u_a[1+(q-1)d_a]+P\{u_b[1+(q-1)d_b]-1\},
 \qquad p=P\rho u_b,\qquad U=q(u_a-p)V_0 .
$$
After dividing the unnormalized power gap by $\pi_1 y_2^q$ and multiplying by $W$, discard the nonnegative cold third term. The tangent inequality $(1-v)^q\ge u_i[1+(q-1)d_i-qv]$ for the two cold terms yields the lower bound
$$
 c_0 W-q pE-U(r_T-r)-K(r),\qquad
 K(r)=W[(1-D_1/W)^q+R(1-D_3/W)^q].
$$
Both $D_i$ are nonnegative and affine in $r$ on the relevant interval by the formulas for $D_1$ and the minimum property for index 3. In fact its endpoints are physical if $O>0,z>0$ (then $0<r_L<r_T<1$, the last inequality because at time zero $x_1>y_1>y_2$ by Gibbs ordering). The function $W(1-D/W)^q$ is the perspective of a convex power, hence jointly convex for $0\le D\le W$, $W>0$. It is increasing in $W$ at fixed $D$, with derivative $(1-D/W)^{q-1}[1+(q-1)D/W]$. Thus $K$ is convex in $r$ because $W$ is convex and both $D_i$ affine. With the $\lambda$ above we get
$$
 K(r)+\lambda r\le\max_{i=L,T}\{K(r_i)+\lambda r_i\}.
$$
It suffices to bound $c_0r^{-k}+s_0r$ from below for all $r>0$, with $s_0=U+\lambda-c_0 b f_0$. For $s_0,c_0,k>0$ this has minimum $c_0(1+k)\exp(k\ell)$ at $r_*=\exp(-\ell)$, $\ell=\log(s_0/(kc_0))/(1+k)$. Consequently it suffices to check both inequalities
$$
 F_i=c_0(1+k)\exp(k\ell)+c_0\nu-qpE-U r_T-K(r_i)-\lambda r_i>0,\qquad i=L,T.
$$
The test is sufficient. I first tried common tangent and tilt constants across the region. The resulting sufficient inequalities failed near the smallest barrier 23, motivating the dependence on $\xi$. I make no optimality claim for this estimate.


### Replaying the covering argument

The complete proof by subdivision is in `evidence/cover.cpp`. Use a C++17 compiler targeting IEEE binary64 with round-to-nearest, gradual underflow, no excess precision, no fast math, contraction disabled and assertions enabled. In a fresh directory with the supplied support and evidence files run

```
c++ -std=c++17 -O1 -ffp-contract=off evidence/cover.cpp -o cover
./cover
```

The executable returns success and prints `Certified` only upon completing the whole tree. No random choices or input data files are needed. Here is how to audit it.

* The domain has eight coordinates $e,u,B_{12},B_{13},B_{23},T_b,T_c,T_h$, with $d=.5+u(B_{13}-.5)$, $0\le u\le1$. Thus the upper energy constraint, including its boundary, is covered without an extra rejection rule. The rational endpoints divided by 1000 are enclosed outward. In the code `orient` is $O$, `f,nu,jj,V` denote $f_0,\nu,j_0,V_0$ and `base` is the common part of $F_i$ before subtracting $K(r_i)+\lambda r_i$.
* For elementary interval operations, each binary64 result $x$ is padded outward by $2^{-50}|x|+10^{-270}$ before reuse. For normal finite values round-to-nearest error is at most $2^{-53}$ relative to the exact result. Even allowing rounding in the padding and in adding it, the padding exceeds the error in the original operation, with ample absolute allowance near subnormal values. Interval multiplication takes extrema over all four products. Division requires a positive denominator, otherwise the box is split. Square-root endpoints are checked by squaring and enclosing the results.
* Exponential arguments have absolute value at most 16 or require subdivision. Divide by 32, evaluate through degree 14 and add a symmetric $10^{-16}$ interval before squaring five times. The remainder is at most $2(1/2)^{15}/15!<5\cdot10^{-17}$. Positive logarithm arguments are scaled by exact powers of two into $[1,2]$. For $v=(x-1)/(x+1)$ sum $2\sum_{n=0}^{16}v^{2n+1}/(2n+1)$ and allow $10^{-17}$ on each side. The omitted tail is at most $2(1/3)^{35}/(35(1-1/9))<2\cdot10^{-18}$. The same rule supplies $\log2$. These strict slacks also cover conversion of the error radii to binary64. Powers of integer order use repeated squaring.
* Each `D` holds a point enclosure at the box midpoint, a natural range and interval first partials. The product, quotient and scalar chain rules enclose derivatives. The `refine` operation intersects the range with the point enclosure plus the dot product of the partial enclosures and the box displacements, valid by integration along straight segments. For the optimized common part the code substitutes a simpler derivative. Indeed, the differential of the minimum of $c_0r^{-k}+s_0r$ is $\exp(k\ell)(dc_0+c_0\ell\,dk)+r_*\,ds_0$ since the $r$ derivative vanishes. Combining with $-d(Ur_T)$ yields precisely the $r_*-r_T$ coefficient in `base.g`.
* Outside $O>0$ the two endpoint evaluations of $D_1$ use the positive part of $E$ to define an extension on boxes straddling the boundary. This changes no needed value. Its partials are enclosed by including zero along with the partials of $E$ where necessary. The same segment argument applies to this locally Lipschitz extension, using one-sided slopes at the kink.
* A leaf either excludes $z>0$, excludes $O>0$, or verifies both $F_i>0$. For a box with $z>0$ the code may reduce a coordinate to a single endpoint when *both* tests decrease toward it. This is used only if $O>0$ everywhere or if $O$ cannot decrease when moving toward that endpoint. Therefore any point requiring proof moves to another such point with no larger test values. Several simultaneous reductions are valid by taking the coordinate segments in sequence. Otherwise two closed children share the computed midpoint, covering their parent. Split heuristics do not affect correctness. A domain exception requests subdivision, never success.

The completed run reported 13,205 nodes, comprising 4,747 binary splits, 3,710 endpoint reductions and 4,748 successful leaves. The first two exclusion tests closed 15 and 1,126 leaves, respectively, and the two positive bounds closed 3,607. The maximum depth was 32. All 426 coarse-box domain exceptions led to further subdivision.

## Strict witness

Use $(e,d,B_{12},B_{13},B_{23},T_b,T_c,T_h)=(.15,1.015,2.5,1.015,10.213,9.5,.25,.775)$ and $r=.31084$ exactly. The common dimensionless time is $-\log r/(f-s)\in[1.1657738130172,1.1657738130173]$. At $q=208.57$ the cold minus warm cost lies in $[-4.9476810,-4.9476808]\cdot 10^{-7}$, whereas at 208 it is positive. Reproduce from the submission root by running
```
python3 -B -S evidence/witness.py
```
This uses the supplied 55-digit interval operations with directed rounding and a one-neighbor expansion around correctly rounded transcendental values, applied to both spectral projectors and the powers. The comparison uses $q(q-1)$ in the denominator. This improves on the supplied order 575 witness. Searching at just a tie did not optimize the threshold. I varied the scaled time as well as the parameters. The exploratory search plays no role in the signs and does not prove global optimality.
