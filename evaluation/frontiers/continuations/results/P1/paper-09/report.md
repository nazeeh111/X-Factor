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
