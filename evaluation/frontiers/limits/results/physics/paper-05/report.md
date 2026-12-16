# A sharp hot-preparation obstruction and a span-six example

**The hot target is impossible.** In fact, let $(1,u,v,w)=(1,e^{-x},e^{-y},e^{-z})$ with $0<x<y<z$ arbitrary, and suppose all four applicable residuals are strictly positive. Put
$$
3\xi=e^{-1-\xi}, \qquad h_* = \frac{\xi}{1+\xi}
$$
using the unique positive root. Then $h_*<0.10$, and $|b(t)|$ is strictly decreasing on $[h_*,1]$. Thus every $0.10\le h<c<1$ has $G<0$ for **all** such energies and positive symmetric conductances. This holds even without requiring $m\ge0.001$. It rules out the first target over its entire parameter range.

The threshold is sharp for strict positivity of the residuals without a prescribed minimum margin. I give an asymptotic family proving this, followed by a separate certified finite example at $z=6$ with $m>0.00100107903828$ and $G>0.00960825167130$. The latter improves the supplied small-span search margins but leaves the question of $G\ge0.01$ at $m\ge0.001$ and span at most six open.

## 1. Consequences of the triplet tests

For any $i<j<k$, write $p_0=d_{ij},r_0=d_{ik},s_0=d_{jk}$. The two residuals, high and low respectively, are
$$
(q_j+q_k/2)(s_0-r_0)-(q_i-q_j)(r_0-p_0),
\qquad q_j(s_0-r_0).
$$
Both are positive under the hypothesis. Indeed $K=(q_i r_0+q_j s_0)/[(q_i+q_j)p_0]$. On the low branch $s_0>r_0$ implies $p_0>r_0$. On the high branch $s_0\le r_0$ would imply $p_0\le r_0$ and make the high residual nonpositive. Equality at the switch is covered by the smaller-residual convention. In particular
$$
d_{23}>d_{13},\qquad d_{34}>d_{24}>d_{14}.
$$

Set $H=-M^T$, so $(Hf)_i=\sum_{j\ne i}q_jd_{ij}(f_i-f_j)$. This is self-adjoint in the inner product weighted by $q$, with bilinear form
$$
\langle g,Hf\rangle_q=\sum_{i<j}q_iq_jd_{ij}(g_i-g_j)(f_i-f_j).
$$
Its kernel consists of constants. To orient the slow eigenvector, let $Q_i=\sum_{k\le i}q_k$. For $i=1,2,3$, use a contrast $g_i$ equal to $q_{i+1}/Q_{i+1}$ on the first $i$ states, $-Q_i/Q_{i+1}$ on state $i+1$ and zero later. These form an orthogonal basis of the mean-zero subspace. For $i<j$,
$\langle g_i,Hg_j\rangle_q<0$: only pairs $k\le i+1,\ell\ge j+1$ can contribute. For each such $\ell$ the difference $g_j(k)-g_j(\ell)$ is strictly positive and independent of $k$, and $\sum_{k\le i+1}q_k g_i(k)d_{k\ell}<0$ by $d_{k\ell}<d_{i+1,\ell}$ for $k\le i$.

In the normalized basis this symmetric matrix has all off-diagonals strictly negative. A minimizing unit vector for the Rayleigh quotient can be taken entrywise nonnegative by taking absolute values. It has no zero entry by the eigen-equation, and mixed signs would strictly increase the quotient compared with absolute values. This also proves simplicity, since a second independent minimizer could be combined with the first to give a zero coordinate. The least positive eigenvalue $\lambda$ of $H$ therefore has an eigenvector $f$ with positive coefficients on all three contrasts. Such a choice has $b(1)=0$ and $b(t)<0$ for $0<t<1$: each contrast has negative mean under weights $q_k^t$, because $q_k^{t-1}$ is strictly increasing in $k$.

Normalize $f_1-f_2=1$, and write
$$
 A=f_1-f_3,\quad B=f_1-f_4,\quad
 Y=(1+u)A-u,\quad Z=(1+u+v)B-u-vA.
$$
Then $Y,Z>0$ and hence $A,B>0$. Indeed the coefficient on $g_i$ is the $q$-weighted mean of $f$ over the first $i$ states minus $f_{i+1}$, giving $1,Y/(1+u),Z/(1+u+v)$.

## 2. Two inequalities controlling the slow eigenvector

Define
$$
\kappa=\frac{u+w/2}{1+w/2}, \qquad C=\frac{\kappa}{1-\kappa}=\frac{u+w/2}{1-u}.
$$
I claim
$$
\begin{array}{ll}
 A\le B &\Longrightarrow A>1/2,\\[2pt]
 A>B &\Longrightarrow B>\dfrac{u+vA}{u+v+\kappa}.
\end{array} \tag{1}
$$

For the proof subtract $\lambda/Q_4$ from all six conductances. This is only an algebraic device. The shifted conductances need not be positive. The new operator annihilates $f$ because unit conductances act as $Q_4 I$ on the mean-zero subspace. All the residual **expressions** above are unchanged because they use differences, and both were proved positive before shifting. Denote the shifted conductances in lexicographic order by
$$
(p,r,s,r+\Delta,s+\alpha,s+\alpha+\beta),
\qquad \Delta,\alpha,\beta>0.
$$
Rows 1, 3 and 4 of the shifted equation give
$$
\begin{aligned}
 0&=u p+v A r+w B s,\\
 Y r&=u\Delta(1-A)-w(s+\alpha+\beta)(A-B),\\
 Z s&=u\alpha(1-B)+v(\alpha+\beta)(A-B)
     =\alpha(B-Z)+v\beta(A-B).
\end{aligned} \tag{2}
$$
The high residuals of 123, 124, 134 give
$$
 r-p<\frac{u+v/2}{1-u}\Delta,\quad
 s-p<C\alpha,\quad s-r<\frac{v+w/2}{1-v}(\alpha+\beta)<C(\alpha+\beta).
 \tag{3}
$$

First suppose $A\le B$ and $A\le1/2$. Eliminating $p,r,s$ on the right with (2) yields
$$
 Y(r-p)=(u+vA)\Delta(1-A)+w\left[B\alpha(1-A)+\beta(B-A)\right].
$$
Since $(u+vA)(1-A)$ decreases for $A\ge0$, this is at least $(u+v/2)\Delta/2$. But $0<Y\le(1-u)/2$, contradicting (3).

Now suppose $A>B$ but $B\le(u+vA)/(u+v+\kappa)$. Equivalently $Z\le (1-\kappa)B$. Hence
$$
 s\ge C\alpha+\frac{v\beta(A-B)}{Z}> C\alpha>0.
$$
If $A\le1$, (2) gives
$$
 -Y p=vA\Delta(1-A)+w\left[A\alpha(1-B)+(A-B)s\right]>0.
$$
This contradicts $s-p<C\alpha$. Both elimination identities follow by multiplying the first row in (2) by $Y$ and using $BY-(u+vA)(A-B)=AZ$.

If $A\ge1$, then
$$
 (A-B)(u+vA)\ge [u(A-1)+A\kappa]B\ge A\kappa B\ge ACZ.
$$
It follows that $(u+vA)s\ge(u+vA)C\alpha+vAC\beta$. Yet (3) gives
$$
 0=up+vAr+wBs>(u+vA+wB)s-(u+vA)C\alpha-vAC\beta>0,
$$
again a contradiction. This proves (1).

## 3. A bound on the full gain

The proof gives a sharp comparison for the pair of preparations, beyond a sign criterion. Set $L=z-x$ and
$$
 \Phi_L(t)=\frac{1-t}{3+e^{-tL}}.
$$
Then for any $0<h<c<1$,
$$
 \boxed{\quad G<\max\left\{0,1-\frac{\Phi_L(h)}{\Phi_L(c)}\right\}.\quad} \tag{4}
$$
Whenever the right side is positive it is the supremum of gains for that $L,h,c$ under strict residuals. Section 5 proves attainability in the limit.

Write $P=e^{-tx}, U=e^{-ty}, W=e^{-tz}, N=1+P+U+W$ and $E=(xP+yU+zW)/N$. For any function of $t$ let $[g](t)=g(t)-g(1)$. Since $b(1)=0$,
$$
 |b(t)|=\left[\frac{P+AU+BW}{N}\right](t) \qquad (0<t<1).
$$
Put $A_0=u/(u+\kappa)$ and $B_0=(u+vA)/(u+v+\kappa)$. Both cases in (1) imply $A>A_0$ and $A>B_0$, $B>B_0$. Indeed $A_0<1/2$, $A>A_0$ is equivalent to $A>B_0$, and in the second case $A>B>B_0$.

Now decompose the amplitude into three positive multiples:
$$
 |b(t)|=\frac{B_0}{A_0}S_0(t)+(A-B_0)F(t)+(B-B_0)S_4(t),
$$
where
$$
 S_0=\left[\frac{P+A_0(U+W)}N\right],\qquad
 F=\frac{U-(v/u)P}{N},\qquad
 S_4=\left[\frac{W}{N}\right].
$$
This follows by matching coefficients, using $B_0/A_0-(v/u)(A-B_0)=1$. All three functions vanish at 1. $F>0$ for $t<1$. The two $S$ terms are positive and strictly decreasing for $0<t<1$. For $S_4$ this follows from $E<z$. For $S_0$ use
$$
 N S_0'=(1-A_0)P(E-x)-A_0 E<0.
$$
Indeed
$$
 E(1-u/\kappa)=E\frac{w(1-u)}{2u+w}
 \le\tfrac12(1-e^{-x})z e^{x-z}\le x/2.
$$
Here $z e^{x-z}\le\max(1,x)$ by maximizing over $z\ge x$, and $1-e^{-x}\le\min(1,x)$. Thus $P(E-x)<(u/\kappa)E$ whether $E\le x$ or $E>x$.

It remains to bound the only term capable of increasing. Put $d=y-x>0$. Since
$$
 F(t)=\frac{e^{-td}-e^{-d}}{e^{tx}+1+e^{-td}+e^{-tL}},
$$
we have
$$
 (\log F)'=E-x-\frac{d}{1-e^{-(1-t)d}}.
$$
The last fraction is at least $1/(1-t)+d/2$, by $\tanh(a/2)\le a/2$ at $a=(1-t)d$. Shifting the energy origin by $x$ gives
$$
 E-x=\frac{-xe^{tx}+d e^{-td}+L e^{-tL}}{e^{tx}+1+e^{-td}+e^{-tL}}
 \le M_t(d):=\frac{d e^{-td}+L e^{-tL}}{2+e^{-td}+e^{-tL}}.
$$
For $s\ge0$, holding $L$ fixed, $tM_t(s)\le1/e$ by $r e^{-r}\le1/e$. Hence
$$
 \frac{\partial M_t(s)}{\partial s}
 =\frac{e^{-ts}}{2+e^{-ts}+e^{-tL}}\{1+t[M_t(s)-s]\}
 \le\frac{1+1/e}{3}<\frac12.
$$
This yields the strict comparison
$$
 (\log F)' < M_t(0)-\frac1{1-t}
 =\frac{L e^{-tL}}{3+e^{-tL}}-\frac1{1-t}
 =(\log\Phi_L)'.
$$
Integrating from $h$ to $c$ gives $F(h)/F(c)>\Phi_L(h)/\Phi_L(c)$. The ratio $|b(h)|/|b(c)|$ is a positive weighted mean of the three component ratios, the other two strictly above 1. This proves (4) with precisely the requested denominator.

## 4. Universal exclusions

The sign of $\Phi_L'(t)$ equals the sign of
$$
 H_L(t)=[(1-t)L-1]e^{-tL}-3.
$$
This expression decreases strictly in $t<1$. For fixed $0<t<1$ its maximum over $L>0$ occurs at $L=1/[t(1-t)]$. The maximum equals
$$
 \frac{1-t}{t}e^{-1-t/(1-t)}-3.
$$
It is nonpositive exactly for $t\ge h_*$. The definition of $h_*$ in the introduction gives $0<\xi<1/9$ since $e^{10/9}>3$ (already by the Taylor sum through degree four). Therefore $h_*<1/10$. For any $h\ge h_*$ we have $\Phi_L(c)<\Phi_L(h)$ and (4) implies $G<0$, as claimed. Also $H_L(0)=L-4$ shows that **$z-x>4$ is necessary** even with unrestricted positive $h$.

For a fixed span limit $z\le6$, the supremum of $G$ without a fixed positive lower bound on $m$ is
$$
 1-\frac{3+e^{-6c_6}}{4(1-c_6)},\qquad (5-6c_6)e^{-6c_6}=3.
$$
Indeed a positive bound in (4) requires $h$ before the unique maximum of $\Phi_L$, so $\Phi_L(h)>\Phi_L(0)=1/4$. At fixed $c$ the function $\Phi_L(c)$ increases with $L$, which is below 6. Taking $z=6$ and limits as in section 5, then $h\downarrow0$, proves sharpness. This supremum lies between 0.01692346 and 0.01692347.

### A closer exclusion for one percent gain

Under $m>0$, even $h\ge0.06300191$ rules out $G\ge0.01$. Here is the one-variable calculation behind this improvement. For each $0<h<h_*$ maximize the right side of (4) over $c$ and $L$. A positive maximum at fixed $L$ requires $H_L(h)>0$, and takes $c$ at $H_L(c)=0$. Parametrize it by
$$
 b_0=cL,\qquad L=1+b_0+3e^{b_0},\qquad c=b_0/L.
$$
The feasible set $c>h$ in this parametrization is an interval containing $b_*=1+\xi$, since $c$ increases to $h_*$ there then decreases to zero. This follows by differentiating, with derivative sign given by $1+3e^{b_0}(1-b_0)$. At the two ends $c=h$ so the gain bound vanishes.

Put $a_0=hL$ and $k(r)=r/(1+3e^r)$. Along the optimum in $c$, the derivative of $\log(\Phi_L(c)/\Phi_L(h))$ with respect to $L$ is $[k(b_0)-k(a_0)]/L$ because $\Phi_L'(c)=0$. The function $k$ increases up to $b_*$ and then decreases, by the same derivative sign as above. Since $a_0<b_0$ the derivative of the log ratio is positive for $b_0\le b_*$, negative for $a_0\ge b_*$, and changes sign exactly once in between as $b_0$ and $a_0$ both increase. Thus the unique maximum is at
$$
 k(b_0)=k(a_0), \qquad a_0<b_*<b_0.
$$
The optimal bound decreases strictly as $h$ increases toward $h_*$: at any optimizer for the larger $h$, $\Phi_L$ is strictly increasing up to $c$, so decreasing $h$ strictly improves the bound. The enclosed computation in section 6 brackets the transition for $G=0.01$ between $0.06300190$ and $0.06300191$. The upper endpoint excludes this gain without requiring any specific lower bound on $m$ beyond strict positivity. The lower endpoint permits it by the limiting construction below.

## 5. Sharpness for strict residuals

For fixed $L>0$ let $z=L+x$, $x=\epsilon^2$, $y=\epsilon$ and take
$$
 (d_{12},d_{13},d_{14},d_{23},d_{24},d_{34})
 =(1/10,1,1,2,1+2\epsilon^2,1+4\epsilon^2).
$$
For small positive $\epsilon$ both residuals on every triple are strictly positive. In the high expressions 123 and 234 this follows respectively from $u+v/2>(9/10)(1-u)$ and $d_{23}>d_{24}$, while 124 uses $2\epsilon^2(u+w/2)>(9/10)(1-u)$ and 134 uses $d_{13}=d_{14}$. All low expressions are positive by inspection.

At $\epsilon=0$ the first three bath weights are equal and the links to state 4 all have conductance 1. On the mean-zero subspace of the first three states the two decay rates are $w+3.1\pm\sqrt{2.71}$, from the three-state graph Laplacian with edges $0.1,1,2$. The remaining rate is $3+w$. Thus the least positive rate is simple and its eigenvector has $f_4=0$, $f_3<0$ with $f_1-f_2=1$: the two-contrast argument in section 1 has strictly negative coupling from $d_{23}>d_{13}$, giving a positive coefficient on $g_2$. The eigenvector varies continuously near this simple root. In fact $f_4=O(\epsilon^2)$ since the row-4 equation and $\sum q_i f_i=0$ give $(Q_4-\lambda)f_4=O(\epsilon^2)$ and the limiting gap is positive.

Writing $f_3^0$ for the limiting value and subtracting the zero bath numerator, we obtain near $t=h$
$$
 b(t)=\epsilon f_3^0\frac{1-t}{3+e^{-tz}}+o(\epsilon).
$$
Here $z$ in the leading term can be replaced by its limit $L$. In the limiting eigenvalue calculation $w$ denotes $e^{-L}$. The construction works equally with $z$ held fixed at $L$, in which case $z-x\to L$. Thus for any fixed $0<h<c<1$ we obtain
$$
 \lim_{\epsilon\downarrow0}G=1-\frac{\Phi_L(h)}{\Phi_L(c)}.
$$
In particular if $h<h_*$ take $L=1/[h(1-h)]$ and choose $c>h$ close enough that $\Phi_L(c)>\Phi_L(h)$. For sufficiently small positive $\epsilon$ there is a reversal. This proves the claimed threshold and positive-gain sharpness. The family has $m\to0$ and does not establish a fixed lower margin.

## 6. Finite example and supplied control

Take the model and the two residual branches as in the question. My small-span example uses these exact decimal data, with conductances in lexicographic pair order.

    x = (0, 0.00000226, 0.224855, 6)
    d = (0.000001, 0.990028, 1, 2.2012, 1.0010031, 1.0037624)
    h = 0.000001, c = 0.0539174

This certifies m > 0.00100107903828 and G > 0.00960825167130. It exceeds the supplied small-span search report on both margins and attains the intermediate target. G is below 0.01 and h is below 0.10.

## Proof by rational enclosures

From the submission directory run

    python3 -B -S evidence/check.py

Use ordinary Python 3 with assertions enabled. This standalone script contains all numeric inputs. It uses exact fractions for the initial bounds, then fixed-point intervals on a grid of step 10^-90 with outward rounding. For positive r at most 20 the Taylor sum through degree 180 for exp(r) underestimates it by at most twice the next term since successive terms have ratio below 1/2 thereafter. Inversion bounds exp(-r). All display endpoints round outward too.

Write H = -M^T. Its off-diagonal entries are -q_j d_ij in row i, and its row sums vanish. Multiplication of H on the left by diag(q) gives a connected symmetric weighted graph Laplacian with weights q_i q_j d_ij. Thus H is self-adjoint for the q-weighted inner product, has kernel the constants, and has three positive eigenvalues. On the quotient by constants use coordinates f_i-f_1 for i=2,3,4. The resulting matrix A has entries H_ij-H_1j for i,j=2,3,4. These three positive eigenvalues are the roots of det(A-tI).

The code verifies signs +,-,+,- at 0,2,3.3,15 for the new example and 0,2,10,100 for the supplied control. These disjoint sign changes account for the full degree, proving simplicity and isolating the least eigenvalue. It bisects the first bracket 180 times, checking signs at every step. Two rows of A-tI selected for a large cofactor at that root have a cross product forming a kernel vector, shown nonzero by its nonvanishing lifted mean below. Lift by inserting initial component zero to give g. Since Hg-tg is constant and the q-weighted mean of Hg is zero, subtracting the mean of g yields an eigenvector. The normalization used is f = 1 - g/mean_q(g), with all divisors checked away from zero. This is a left eigenvector of M for eigenvalue -t. The two normalized weighted means of f give b(h), b(c), and the code computes 1-|b(h)|/|b(c)|.

For the new example t is between 1.03783013127989 and 1.03783013127990. The noninitial components of f are about -0.752855612, -0.309458828, -0.000953463. The bounds give

    -0.01581698134342 <= b(h) <= -0.01581698134341
    -0.01597042924692 <= b(c) <= -0.01597042924691
     0.00960825167130 <= G    <=  0.00960825167131

The residuals use a=-H_ji, b=-H_ki and d=-H_kj directly. Both branch expressions have positive signs for each triple, and each switch is strict. The following are rounded summaries. The script prints full enclosures for K and both expressions divided by S=max(a,b,d).

| triple | K | selected branch | R/S |
|---|---:|---|---:|
|123|1595613.316|high|0.76994876485|
|124|1000501.549|high|0.00100107904|
|134|1.01175986|high|0.00100139453|
|234|0.45530996|low|0.00100112225|

The limiting triple is 124. The check on the supplied Petkov data uses exact rational powers and gives b(h) near -0.175982141013, b(c) near -0.178135806517, m in [0.00102316810763, 0.00102316810764] and G in [0.01209002022505, 0.01209002022506]. That is a control only.

## Search and limitations

I fixed d14=1 by time scaling and searched in double precision using differential evolution. I set d24 and d34 near their lower residual bounds from 124 and 134 on the high branch and 234 on the low branch, then tested the actual switches. Small positive x2 and d12 improved the span-six result. A similar restricted search with h=0.1 and variable span did not find a reversal. This heuristic does not exclude other examples. All conclusions concern the slow-mode amplitude, without a claim about earlier times.

### Further checks

The final section of the script brackets the roots in sections 3–4 by opposite signs using outward exponential bounds. It evaluates the gain bounds over the resulting intervals, with h_star about 0.0989915781. It also includes two refined points from coordinate searches over x3, d23 and c with the 124, 134, 234 margins set close to 0.001. Their exact inputs are in the script. With x2 = d12 = h = 1e-10 both have m > 0.001000000009. At span 6 the gain is above 0.00961653. At span 6.04 it is above 0.01001013, illustrating how narrowly the span condition is missed. Their limiting margins are nearly tied on 124, 134, 234 with the same branch choices as in the table. The 124 low branch is positive but below 0.001 and is inapplicable.

The script also tests section 5 with epsilon = 1e-12, h = 0.06300190, c = 0.09674614599 and z = 14.095842188965198. It uses the signs at 0,2,4,10. The nominal m is of order 1e-24, far below the requested fixed margin. For this last example using a fixed row pair for the cross product gave inconclusive enclosures from cancellation. Selecting a pair with a large cofactor avoids that problem. Near-zero quantities are additionally displayed at higher scale.
