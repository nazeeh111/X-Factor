# Power divergences in the heating cell

I prove that for all real orders $1<q\le 3$ the colder law has strictly larger $F_q$ at every finite $\tau\ge0$ throughout the stated physical rounding cell. Use the column generator with a single attempt prefactor and exactly the Gibbs laws, intervals and barrier restrictions of support/frontiers/physics/review/ROUNDING.md. I write $e=E_2,d=E_3,E_1=0$, $L=\exp(e/T_b)$, $M=\exp(d/T_b)$, $\pi=\pi(T_b)$.

## Proof through three

Use §§1–2 and the orthogonality argument of §3 of that supplied proof (rational checks in support/frontiers/physics/review/rounding_proof.py). In particular, with $x(z)=(z,1-z,-1)$, the chords $N=p_h-\pi$ and $V=p_c-p_h$ are positive multiples of $x(\alpha)$ and $x(\beta)$ respectively. Initially $1/2<\alpha_0<\beta_0<1.366$ by the Gibbs tangent formula, whose value at inverse temperature zero is $(e+d)/(2d-e)>1/2$. They are positive combinations of the directions $x(a),x(b)$ with $a<0$ and $b>1.45$. Those directions are orthogonal with weights $1/\pi_i$, so
$$a=\frac{L(b-1)-M}{b+L(b-1)}>-.35.$$
Indeed $1<L<1.016$ and $1<M<1.113$ by the same degree-40 rational Taylor bounds as in the supplied proof, evaluated at $.15/9.5$ and $1.015/9.5$. The right side is at least $(-.663)/1.9$. The $b$ direction decays faster. In fact $H=-R$ has first row $(A+B+BM,BM-AL)$ on zero-sum vectors in the supplied notation, so the difference of eigenvalues computed from first components is $(BM-AL)(1/b-1/a)>0$.

Each slope $z$ therefore moves by multiplying $(z-a)/(b-z)$ by the same factor in $(0,1]$. In particular $a<\alpha<\beta\le\beta_0$, and for $y_i=p_{h,i}/\pi_i$, $y_3$ is strictly smallest. The supporting plane inequality for the strictly convex power cost reduces our task to positivity of
$$\beta(y_1^s-y_3^s)+(1-\beta)(y_2^s-y_3^s),\qquad s=q-1.$$
This suffices since $V$ is a positive multiple of $x(\beta)$. All $y_i>0$. For $0\le\beta\le1$ the assertion follows immediately. For $\beta<0$, $\alpha<0$ implies $y_1<y_2$, giving positivity too. If $\beta>1$ we need only consider $y_1<y_2$.

In this case, for $0<s\le 2$,
$$
\frac{y_1^s-y_3^s}{y_2^s-y_3^s}
\ge \frac{y_1^2-y_3^2}{y_2^2-y_3^2}
\ge \left(\frac{y_1-y_3}{y_2-y_3}\right)^2
=\left(\frac{M+\alpha}{M+L(1-\alpha)}\right)^2.
$$
The first inequality follows by concavity of $t^{s/2}$ on $[y_3^2,y_2^2]$, the second by cross multiplication. To prove that the last quantity exceeds $(\beta-1)/\beta$, use the common factor in the slope evolution. Eliminating it gives
$$
\alpha=\beta-\frac{(\beta-a)K}{\alpha_0-a+K},\quad
K=(\beta_0-\alpha_0)\frac{b-\beta}{b-\beta_0}.
$$
Increasing $\beta_0$, decreasing $\alpha_0$ or decreasing $b$ to the stated bounds can only increase the subtracted term. Decreasing $a$ increases it too because $\alpha_0+K\ge\beta$. Consequently
$$
\alpha\ge -.35+\frac{.85(\beta+.35)}{.85+.866(1.45-\beta)/.084}.
$$
This is increasing in $\beta$. Split $[1,1.366]$ at $1.16$ and $1.24$. Substitution at the three left endpoints yields respective strict lower bounds $u=-.15,-.03,.09$ on $\alpha$. Since $y_1<y_2$, decreasing $M$ to one decreases the unsquared ratio and increasing $L$ to $1.016$ also decreases it. With $v=1.16,1.24,1.366$ respectively the exact rational comparisons are
$$
\left(\frac{1+u}{1+1.016(1-u)}\right)^2>\frac{v-1}v.
$$
This proves the claim including arbitrarily late finite times. For the upper bound, the prior check support/frontiers/continuations/prior_powers.py gives a strict reversal at 575. No assertion about monotonicity of the raw gap in the order is needed.

## Strict reversal at 209

Improve the prior upper bound by taking
$$
(E_1,e,d)=(0,.15,1.015),\quad (B_{12},B_{13},B_{23})=(2.5,1.015,10.2),\quad
(T_b,T_c,T_h)=(9.5,.25,.775).
$$
This uses the closed endpoints including $B_{13}=d$. Choose $r=\exp[-(f-s_0)\tau]=.3107$ where $s_0,f$ are the slow and fast decay rates, so $1.16729911620<\tau<1.16729911621$. Run from the report directory

    python3 -B -S evidence/reversal.py

The script reuses the supplied physics interval routines with explicit integer powering. The gap numerator $q(q-1)(F_q(c)-F_q(h))$ is between $2.0367$ and $2.0369$ at 208 and between $-1.6268$ and $-1.6266$ at 209. This new time is chosen by seeking the smallest gap over the interior of the possible reversal interval. The supplied interior tie alone need not optimize the threshold. The strict sign and continuity in $q$ give $q^*<209$.

## Reduction of uniform comparisons to one large order

Write $X=p_c/\pi$, $Y=p_h/\pi$. We continue to use $\alpha,\beta$ as the evolved slopes above. The supporting plane argument already covers all $q>1$ outside $\beta>1, Y_1<Y_2$. Inside this region $X_3<Y_3<Y_1<Y_2$, $X_2<Y_2$, $X_1>Y_1$, and $X_3<X_2$ since both positive modes have strict minimum at 3. Let
$$D(t)=\sum_i\pi_i[(X_i-t)_+-(Y_i-t)_+].$$
It is zero below $X_3$ and nondecreasing up to $Y_1$ since the warm active weight is at least the cold active weight there. If $X_1\ge Y_2$ then the cold term at index 1 alone dominates the warm terms for $t\ge Y_1$, since $\pi_1>\pi_2$. Otherwise, from $Y_1$ to $\max(X_1,X_2)$ the cold active weight is at least $\pi_2$, so $D$ is nonincreasing. From this maximum onwards $D\le0$. This proves a single change from positive to negative when $X_1<Y_2$. By the integral remainder formula $F_q(c)-F_q(h)=\int_0^\infty t^{q-2}D(t)\,dt$. If the integral is nonnegative at $q=Q$, it stays nonnegative for $1<q<Q$, since multiplying its integrand by $t^{q-Q}$ increases the relative weight of the positive portion (compare to the constant value of this factor at the crossing). Thus one needs a check at $Q$ only where $X_1<Y_2$, $Y_1<Y_2$ and $X_2<Y_2$, with $\beta>1$.

## Uniform comparison through 208

The stronger, computer-assisted conclusion is
$$
208\le q^*<209.
$$
Here is the box proof for the lower bound. The preceding hinge reduction applies to the whole physical region and transfers this one order to every smaller real order greater than one.

### Spectral formulas and pruning

Let $A,B,C_0$ be the conductances in edge order and write $H=-R$ on the first two mass coordinates of a zero-sum vector. Put
$$
H=\begin{pmatrix}A+B+BM & P\\-R_0 & (A+C_0)L+C_0 M\end{pmatrix},\qquad
P=BM-AL,\quad R_0=A-C_0 M.
$$
Use $D_0=H_{11}-H_{22}$, $\Delta=\sqrt{D_0^2-4PR_0}$, $\lambda=(D_0+\Delta)/2$, $u=P/\lambda$, $v=R_0/\lambda$, $y=\lambda/\Delta$. Here $P,R_0>0$ by the barrier bounds, $D_0>0$ (for example $D_0=A(1-L)+B-C_0 L+(B-C_0)M$ with $B>.89$, $C_0<.41$), and the strict spectral separation follows from the initial proof. Thus $f=H_{22}+\lambda$, $s_0=f-\Delta$. The projector $(fI-H)/\Delta$ onto the slow mode maps $(a_1,a_2)$ to $(-u,1)y(a_2+va_1)$. This follows from $\lambda(D_0-\lambda)=PR_0$.

Use lowercase $h_i=N_i(0)$ and $v_i=V_i(0)$ for **mass** differences. With $r=\exp(-\Delta\tau)$ and $\rho=r^{s_0/\Delta}$, set
$$
C=y(h_2+vh_1),\quad E=y(v_2+vv_1),\quad
H_1=rh_1-(1-r)u C,\quad H_2=rh_2+(1-r)C.
$$
Then $N(\tau)/\rho$ has first two coordinates $(H_1,H_2)$, and $V(\tau)/\rho$ has $(rv_1-(1-r)uE,rv_2+(1-r)E)$. Both $C,E$ are strictly positive by the earlier positive modal decomposition.

Write
$$
W=(L+u)C+uE,\qquad Z=h_1+v_1-Lh_2,\qquad
J=(1-r)W-rZ,\quad K=L[r(E-v_2)-E].
$$
Here $W>0$ and $Z>0$ since $h_1-Lh_2>0$ by initial Gibbs ordering and $v_1>0$. With $\sigma=\rho/(\pi_1+LH_2\rho)>0$,
$$
j=1-X_1/Y_2=\sigma J,\quad k=1-X_2/Y_2=\sigma K,\quad
o=1-Y_1/Y_2=\sigma(LH_2-H_1),\quad
t=1-Y_3/Y_2=\sigma[LH_2+M(H_1+H_2)].
$$
We need only check $J,K>0$. This implies $v_2<0$, and then
$$
E/(E-v_2)<r<W/(W+Z),\qquad EZ+v_2W<0.
$$
These inequalities exclude boxes and contract the remaining $r$ intervals with outward bounds using monotonicity in the displayed arguments. The code only applies a contraction if the relevant signs are certified. The endpoints of the strict inequalities need no test. In particular extremely late times do not cause a loss of sign when both divergences tend to zero.

### Power bound

For $Q=208$, put $G(z)=(1-z)_+^Q$. Divide the gap numerator by the positive $\pi_2Y_2^Q$. Dropping the nonnegative cold term at index 3 gives the lower bound
$$
L[G(j)-G(o)]+G(k)-1-(L/M)G(t).
$$
On the required subset $X_1>Y_1$, so the bracket is nonnegative. Use the box lower bound on $L$ as its coefficient, and the box upper bound on $L/M$ for the final cost. Convexity gives affine lower bounds by tangents to $G$ at the centers of the $j,k$ enclosures (clipped to $[0,1]$). For $G(o),G(t)$ use upper bounds from chords through upper enclosures of the endpoint values. This retains the correlation between the two positive terms near their joint minimum.

### Exact enclosures

Run in a fresh directory containing the supplied support and submitted evidence subdirectories, using a C++17 compiler with the 128-bit integer extension.

    c++ -std=c++17 -O3 evidence/cover.cpp -o cover
    ./cover

The two trees together visited 30,480 nodes at maximum depth 51. Of 15,241 leaves, 27 were excluded by $v_2$, 1,267 by the overlap criterion, 1,554 by time and sign restrictions, and 12,393 by strictly positive lower bounds on the normalized expression. The smallest accepted power bound was $4024031/2^{43}$. A resource cutoff or unresolved leaf exits unsuccessfully. As a rejection test, compiling separately with `-DORDER=209` and running with `1 local` instead tests just the upper-bound witness. This should decline to certify positivity there. The signed interval evaluation in evidence/reversal.py supplies the strict reversal.

The box variables are $e,d,B_{12},B_{13}$ (or slack), $B_{23},T_b,T_c,T_h,r$. For $d\in[.5,1.005]$ use the full barrier interval. For $d\in[1.005,1.015]$ use $B_{13}=d+\ell$, $0\le\ell\le.01$, a superset of the required triangle. All endpoints are rounded outwards, and the two children cover their parent after the justified time contraction. Pruning statements need only hold at physical inputs, even when the enclosures also contain unphysical values.

The arithmetic in evidence/affine.hpp represents a scalar by $c+\sum_i a_i\xi_i+\epsilon$, $|\xi_i|\le1$, $|\epsilon|\le e_0$. Each input uses one shared coordinate, and $w=\sum_i|a_i|+e_0$ bounds total deviation. The fixed unit is $2^{-43}$. Multiplication uses the first-order product, with residual $|c_x|e_y+|c_y|e_x+w_x w_y$ plus one unit per truncated coefficient including the center. A scalar linear map similarly charges a unit per truncated slope product. The reciprocal and square root use the exact remainder identities in the header. The logarithm and exponential use a Taylor remainder of $w^2/2$ times respectively $1/(c-w)^2$ or $\exp(c+w)$. Scalar derivative enclosure widths are charged against the full $w$.

For exponentials use the degree-16 Taylor sum at $|x|/8\le1$, add one upper unit for the tail $<2/17!$, reciprocate for negative arguments and square three times. For logs double into $[1,2]$ and subtract the corresponding multiple of $\log 2$. On that interval use $2\operatorname{atanh}((x-1)/(x+1))$ through degree 27 with tail at most $2/(29\cdot3^{29}(1-1/9))<2^{-43}$. Scalar powers use outward repeated squaring. Tangent slope uncertainty is charged over the whole argument range. Chord midpoint and slope rounding are outward or included in the residual.

Products and scaled divisions use 128-bit integers. Completed affine magnitudes and elementary product or quotient outputs are capped at $1024\cdot 2^{43}=2^{53}$ in integer units, with a failed enclosure triggering refinement. Intermediate coefficient sums and error additions have fewer than 100 such units of magnitude in multiples of this cap, within signed 64-bit range. Floating point only chooses splitting order, formats diagnostics and seeds a square root corrected in both directions by integer comparisons.

### Limits

The exact optimum has not been located. Early tests based on a single supporting plane lose too much at high orders. The single-sign-change observation and an interior time search led to the two different certificates. No claim is made about different prefactors, rounding conventions or temperatures outside the region.
