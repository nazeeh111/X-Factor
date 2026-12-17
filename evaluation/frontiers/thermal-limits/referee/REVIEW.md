# Independent review of the thermal reversal

**Verdict.** The [construction](../construction.md) for every $n\ge5$ and the [two-sided state count](../cost.md) pass under the [specified original-rate test](../question.md). They concern late-time slow-mode amplitudes. The separate four-state exclusion is outside this packet. The extensions below are consequences of the post-trial work.

## Independent spectral check

Both constructions have $d_{ij}\ge1$ whenever $i,j\ge2$ and $i\ne j$. On the centered subspace impose one more equation, $g_1=0$. Then

$$
\langle g,Lg\rangle_q
\ge \sum_{2\le i<j}q_iq_j(g_i-g_j)^2
+\min_{i>1}d_{1i}\,\|g\|_q^2
=\left(r+s+U+\min_{i>1}d_{1i}\right)\|g\|_q^2 .
$$

Any two independent centered eigenvectors below that threshold would have a nonzero linear combination obeying $g_1=0$, a contradiction. The prescribed eigenvalue lies below it by more than $0.674$ in the fixed-temperature family. In the small-$\epsilon$ construction the separation tends to $1/5$ for each fixed $n$. This proves simplicity and slow ordering without a numerical spectrum or the contrast argument.

## Sharp bounds within the fixed-temperature family

The following checks use [independent rational arithmetic](verify.py). Run `python3 -I -B referee/verify.py` from the parent directory. The script reconstructs the unknown entries by eliminating columns 4, 3 and 1 after combining the equal-mode upper levels. It checks the full column generator and **both** residuals on every triple at $n=5,19$.

* The infimum of the margin is
  $$
  m_*=\frac{(1-r)d_{12}(0)-1+rE}{rE}
  \in(0.00119943914314,0.00119943914315),
  $$
  where $d_{12}(0)$ denotes the endpoint $U=0$. The fractional linear $d_{12}$ increases on $[0,2(0.650)^{20}]$ by its endpoint order and fixed denominator sign. For $1,2,\ell$ with $\ell\ge4$, the high branch applies and exceeds $m_*$ by
  $[(1-r)(d_{12}(U)-d_{12}(0))+q_\ell(E-1)/2]/(rE)$.
  This tends to zero as $n$ grows. The other core triples clear $m_*$ even with the worse endpoint for each term. When the middle index is at least four, $A=B$ and $zD\ge2A$ give both margins at least $1/2$.
* The **minimum gain occurs at five levels**, with $0.01466864154<G_5<0.01466864155$. For $k=n-3\ge3$, $T_2\ge 2(0.649)^2(k/2)^{1/3}>2(0.649)^2(1.14)$. Combining this with the given $T_3$ bound and the two endpoints of $v$ gives $G>0.04108$.
* A separate **six-level** example keeps the same parameters and uses twentieth roots $(1,R,S,0.801,0.800,0.799)$. All 20 triples clear $0.0012067$ on both formulas, $G>0.0146072$ and $x_6<4.5$. The last inequality follows by bounding $e^{9/40}$ below by its cubic Taylor sum.

## State count and the energy span

The sign implication $D>B$ makes each off-diagonal contrast entry strictly negative, as claimed. The positive slow coordinates give the stated positive pair expansion. In particular there is no zero of the overlap for $0<t<1$. Independently, the pair ratio divided by $(1-h)/(1-c)$ equals the average of $e^{(c-h)u}$ on $[x,y]$ with weight $e^{(1-c)u}$. The weighted mean of $u$ exceeds the midpoint, so Jensen's inequality gives the required strict bound.

The same argument gives a **sharp gain ceiling**. Over all finite sizes with strict triplet signs and $x_n\le X$ for fixed $X>0$,
$$
\sup G=1-\frac{1-h}{1-c}e^{-(c-h)X}.
$$
Every pair gives a ratio strictly greater than $(1-h)/(1-c)$ and $Z(c)/Z(h)\ge e^{-(c-h)X}$. For sharpness use any $0<y<X$ in place of $Y$ in the small-$\epsilon$ construction. The high residual on $1,2,j$, divided by $\epsilon^2$, tends to $1/5+e^{-y}/2>0$. At fixed $n\ge4$ all levels fit under the cap for sufficiently small $\epsilon$. The limiting amplitude ratio is
$$
\frac{1-h}{1-c}\frac{3+(n-3)e^{-cy}}{3+(n-3)e^{-hy}}.
$$
Let $n\to\infty$ and then $y\uparrow X$. No finite witness attains the ceiling.

Consequently $G>g$ is possible at some finite size exactly when $X>X_0=\log(\rho)/(c-h)$. In this range take $\Phi(u)=e^{-hu}-\rho e^{-cu}$, $W_X=\Phi(\min(X,Y))$ and $K_X=1+(\rho-1)/W_X$. Necessity still gives $n>2K_X$ since $x_i-m_0\le X$. Every integer $n>3K_X$ works by choosing $y\in(X_0,X)$ close enough to $\min(X,Y)$ that $(n-3)\Phi(y)>3(\rho-1)$. Since $\Phi'(X_0)=(c-h)e^{-hX_0}>0$, the minimum size grows as $\Theta((X-X_0)^{-1})$ as the cap decreases to its threshold at fixed $h,c,g$.

With no cap, $-\log W=\log(\rho)/((1-\eta)\delta)-\log\delta+O_{\eta,g}(1)$, giving the stated order for $N$. The upper construction chooses $\epsilon$ **after** $n$. It supplies neither a uniform margin nor a uniform absolute signal. As a control, the script uses a rational variation at $h=1/4,c=1/2,g=0$ where $3K=12$. That variation has negative gain at 12 and positive gain at 13. This does not settle optimality at 12.

## Scope of prior work

[Avitan, Factor and Gelbwaser-Klimovsky](https://arxiv.org/html/2603.04567v1) proposed the finite-temperature exclusion, also used in [Gelbwaser-Klimovsky, §II](https://arxiv.org/html/2609.09988v1). [Omega](https://the-omega-institute.github.io/trureturing-mdbook/Problems/avitan-factor-gelbwaser-klimovsky-2026-mpemba-triplet-conjecture.html) and [Petkov](https://hexagonmath.org/pdf/2611.00660v1) already give four-level counterexamples. [Klich et al., Appendix VIII](https://arxiv.org/pdf/1711.05829#page=17) already realize arbitrary centered slow modes under detailed balance. Their rank-one perturbation in these variables has $d_{ij}=1+C f_i f_j$, $C>0$. For the prescribed vector it gives $d_{34}-d_{24}=C f_4(f_3-f_2)<0$, violating a necessary strict sign. The targeted search found no corresponding uniform-margin construction or prescribed-temperature state-count law. Priority remains unverified.
