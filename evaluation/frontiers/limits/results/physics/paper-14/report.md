# A sharp hot-preparation threshold for strict reversal

Define $\tau$ by
$$
 e^{-1/(1-\tau)}=\frac{3\tau}{1-\tau},\qquad
 0.098991578113852<\tau<0.098991578113853.
$$
The left side decreases and the right side increases on $[0,1)$, so the root is unique.

**Theorem.** Consider the model in the question with arbitrary allowed energies and positive symmetric conductances, a simple slow mode and strictly positive applicable triplet margins.

1. For every such process $|b(t)|$ decreases strictly on $[\tau,1)$. In particular $G<0$ for $0.10\le h<c<1$. **The first target is impossible over its full parameter range**, even if the desired positive lower bounds on $G,m$ are dropped in favor of strict positivity.
2. For every $0<h<\tau$ some such process has $|b(h)|<|b(c)|$ for a suitable $c\in(h,1)$. This sharpness statement allows arbitrarily small positive margins and has no upper energy cutoff.

The first assertion strengthens the supplied earlier exclusion from a fixed one-dimensional family to the entire parameter space. The compact examples below improve the supplied small-span search figures while falling short of the second target's gain. I have not proved or disproved that second target.

Sections 1–5 prove the exclusion and Section 6 proves sharpness. Section 7 checks the supplied control and new examples. Section 8 gives additional restrictions on the compact problem. The exclusion uses a finite two-variable inequality check. Run `python3 -B -S evidence/exclusion.py` in a fresh directory containing evidence/. The sharpness argument is analytic. All comparisons with prior work are with the background supplied in the question.

## 1. Two strict inequalities on each triple

Write the energies as $(0,y,r,s)$ and the weights as $(1,z,u,v)$. Write the conductances in order 12,13,14,23,24,34 as $A,B,C,D,E,F$. For a generic triple let its ordered conductances be $P,H,J$ and its two upper weights relative to its lowest state be $Z,W$. After division by the lowest state's bath weight the low and high residuals are respectively
$$
 Z(J-H),\qquad (Z+W/2)(J-H)-(1-Z)(H-P).
$$
The high expression is strictly increasing in $P$ and at the switch $P=(H+ZJ)/(1+Z)$ is
$$
 (2Z/(1+Z)+W/2)(J-H).
$$
For the high branch $P$ is at most its switch value, so positive high residual forces $J>H$. For the low branch $J>H$ follows directly, and $P$ is at least the switch value, forcing positive high residual. Hence both inequalities hold on either branch. This also holds at equality. In particular $D>B$ and $F>E>C$.

## 2. Restrictions on the slow eigenvector

Let $L=-M^T$ and let $\lambda>0$ be its smallest nonzero eigenvalue. Use the inner product weighted by $q$. Then $L$ is self-adjoint with quadratic form
$$
 \sum_{i<j}q_i q_j d_{ij}(f_i-f_j)^2.
$$
Write $T=1+z,\ Q=T+u$ and $p=\lambda/(Q+v)$. Subtracting $p$ from every conductance subtracts $\lambda$ times the identity on the mean-zero space and does nothing on constants. Thus the shifted form is positive semidefinite of rank two with kernel spanned by the constants and the slow eigenvector.

Set $S=(C-p)+z(E-p)+u(F-p)$. This is strictly positive. Indeed the fourth diagonal of the shifted form is $vS$ and a zero diagonal in a positive semidefinite matrix would force that entire row to vanish, contrary to $F>E>C$. Also $F-p>S/Q$. For any kernel vector, including after shifting by a constant,
$$
 S f_4=(C-p) f_1+z(E-p) f_2+u(F-p)f_3.
$$
Eliminating coordinate 4 by completing the square gives a positive semidefinite form of rank one on the first three states. It has shifted conductances
$$
 \widetilde d_{ij}-p=d_{ij}-p+
 \frac{v}{S}(d_{i4}-p)(d_{j4}-p),\qquad i<j\le3 .
$$
This follows also from the off-diagonal entries of the Schur complement and its zero row sums. Write this form as the square of $\sum_{i=1}^3 q_i w_i f_i$. Thus $\sum_{i=1}^3 q_i w_i=0$ and $\widetilde d_{ij}-p=-w_i w_j$. The first three entries of a kernel vector obey $\sum_{i=1}^3 q_i w_i f_i=0$.

Use tildes on $A,B,D$ for the three modified conductances. Then
$$
 (w_1-w_2)w_3=\widetilde D-\widetilde B=D-B+v(E-C)(F-p)/S>0 .
$$
Choose the sign with $w_3>0$. If $f_1=f_2$, the kernel relation forces $f_3=f_1$ and hence $f_4=f_1$, impossible. Scale and translate for the moment to $f_1=z/T,\ f_2=-1/T,\ f_3=-\beta$. Solving the two orthogonality relations gives
$$
 w_1=u w_3(\beta-1/T),\qquad w_2=-u w_3(\beta/z+1/T).
$$
In particular $\beta>0$. We claim the stronger bound $\beta>\beta_0=(1-z)/(2T)$.

Suppose instead $\beta\le\beta_0$. Then both $w_1,w_2$ are negative and $\widetilde A<p$. The high expression for the modified first triple equals that for the original triple plus
$$
 \frac vS\left[(z+u/2)(E-C)(F-p)-(1-z)(C-p)(F-E)\right].
$$
This correction is positive if $C\le p$. If $C>p$ then $A\le\widetilde A<p$, and the high inequality for 124 gives
$$
 (z+v/2)(E-C)>(1-z)(C-A)>(1-z)(C-p).
$$
Together with $u>v$ and $F-p>F-E$ this again makes the correction positive. So the modified high expression is strictly positive. But on dividing by $u w_3^2$ it is
$$
 (z+u/2)\beta T/z
 -(1-z)(1/T-\beta)(1+u/T+u\beta/z).
$$
This convex quadratic is negative at zero and zero at $\beta_0$, a contradiction.

Finally write $f_4=-\gamma$. Then
$$
 \gamma=\frac{z(E-C)/T+u(F-p)\beta}{S}>\frac{u\beta}{Q}.
$$
Thus $\delta=\gamma-u\beta/Q>0$. The slow eigenvector has its third entry below the arithmetic mean of the first two and its fourth entry below the conditional bath mean of the first three in this orientation.

## 3. Quantitative control of entry four

For this section only, set $e=E-C>0$ and $g=F-E>0$. Then
$$
 S=Q(C-p)+(z+u)e+ug,\qquad
 \delta S=\frac{ze}{T}+\frac{u\beta}{Q}(e+Tg).
$$

**Case I, $\beta_0\le\beta\le1/T$.** We have $w_1\le0$, $w_2<0$, hence $\widetilde A\le p$. When $C>p$ this implies $A\le p$. By the high inequality for 124,
$$
 (1-z)(C-p)<(z+v/2)e.
$$
This also holds trivially when $C\le p$. Substituting this into $S$ and $\beta\ge\beta_0$ into $\delta S$ gives
$$
 S<\frac{2z+u+Qv/2}{1-z}e+ug,\qquad
 \delta S\ge \frac{(2z+u)e+u(1-z)g}{2Q}.
$$
Since $Qv\le2z+u$, it follows that
$$
 \delta\ge \delta_0:=\frac{1-z}{3Q}.
$$

**Case II, $\beta\ge1/T$.** We have $w_1\ge0$, hence $\widetilde B\le p$. When $C>p$ this implies $B\le p$. By the high inequality for 134, or trivially when $C\le p$,
$$
 (1-u)(C-p)<(u+v/2)(e+g).
$$
Consequently
$$
 S<\frac{z+2u+Qv/2}{1-u}(e+g),\qquad
 \delta S\ge \frac{u\beta}{Q}(e+g).
$$
Using $v\le u$ gives
$$
 \delta\ge\beta\delta_1,\qquad
 \delta_1:=\frac{u(1-u)}{Q[z+(2+Q/2)u]} .
$$

## 4. Positive contributions to the amplitude

Return to the bath-mean-zero vector by subtracting its full bath mean. The overall scale cancels in $G$. Let
$$
 a=e^{-ty},\quad b=e^{-tr},\quad d=e^{-ts},\quad Z=1+a+b+d.
$$
Here $b$ without an argument denotes the third weight. Introduce the functions
$$
 H_R=\frac{(2+u)(a-z)+(1-z)(b-u)}{2Q},\quad
 H_B=\frac{b-u+zb-ua}{Q},\quad
 H_D=H_R+\tfrac12 H_B=\frac{a-z+b-u}{Q}.
$$
The negative slow amplitude for our normalization is
$$
 -b(t)=\frac{H_\beta}{Z}+\delta C_*,\qquad
 H_\beta=H_R+(\beta-\beta_0)H_B,\qquad C_*=\frac dZ-\frac{v}{Q+v}.
$$
Indeed, before centering, the first three entries equal a constant vector plus half of $(1,-1,0)$ plus $(\beta-\beta_0)(0,0,-1)$. For each component extend entry four by the conditional bath mean, then include the final decrement $\delta$ in entry four. This gives the formula by direct averaging. All the displayed $H$ functions and $C_*$ are positive for $0\le t<1$, since $a>z$, $b>u$, $zb>ua$ and the highest state's occupation decreases with $t$. In particular $|b(t)|=-b(t)$.

For $x\ge0$ set
$$
 D_x(t)=\frac{x}{1-\exp(-(1-t)x)},\qquad D_0(t)=1/(1-t)
$$
where the latter denotes the continuous extension. This function increases with both $x$ and $t$, by differentiation and $\exp(w)\ge 1+w$. The negative log derivative of $e^{-tx}-e^{-x}$ for $x>0$ is $D_x(t)$. That of $zb-ua$ is $r+(r-y)/(\exp((r-y)(1-t))-1)\ge D_r(t)$ since $x/(\exp((1-t)x)-1)$ decreases in $x$. Thus $-H'_B/H_B\ge D_r$.

For each index $i=R,D$, define
$$
 P_R=(2+u)\phi_y(t),\qquad P_D=a-z,\qquad
 \phi_y(t)=\frac{a-z}{1-z},\qquad
 w_i=\frac{b-u}{P_i+b-u},\qquad
 k_i=(1-w_i)D_y+w_i D_r.
$$
Here the weights $w_i$ are unrelated to the earlier rank-one factors. We have $-H'_i/H_i=k_i$ exactly. Define also
$$
 \rho_R=\frac{237}{1000},\qquad
 \rho_D=\min\left\{\frac{1-z}{6(1-u)},\
           \frac u{2T[z+(2+Q/2)u]}\right\}.
$$

To prove strict decrease it suffices to treat functions of the form $H/Z+\Delta C_*$ for which
$$
 -H'/H\ge k_i,\qquad \Delta/H\ge\rho_i,\qquad i=R\ \text{or}\ D .
$$
To see the reduction, first consider Case I. The expression $H_\beta$ interpolates linearly from $H_R$ to $H_D$ since $1/T-\beta_0=1/2$. Use $\Delta=\delta_0$ at both endpoints. Any excess $\delta-\delta_0$ multiplies a strictly decreasing function. For $R$,
$$
 \frac{\delta_0}{H_R}=\frac{2}{3[(2+u)\phi_y(t)+b-u]}
 \ge\frac{2}{3[2(1-t)+1]}\ge\frac{237}{1000}\quad(t\ge\tau).
$$
Here $\phi_y(t)\le 1-t$ by the tangent bound $z^t\le 1-t+tz$. For $D$ use $H_D\le2(1-u)/Q$, which gives $\delta_0/H_D\ge(1-z)/(6(1-u))$.

In Case II use $H=H_\beta=H_D+(\beta-1/T)H_B$ and $\Delta=\delta$. We have $-H'/H\ge k_D$ by weighted averaging since $D_r\ge k_D$. Also $T H_D-H_B=a-z>0$, so $H_\beta\le \beta T H_D$. Hence
$$
 \frac{\delta}{H_\beta}\ge\frac{\delta_1}{T H_D}
 \ge\frac{u}{2T[z+(2+Q/2)u]}\ge\rho_D.
$$

## 5. A uniform two-variable inequality

Let $\mu=(ya+rb+sd)/Z$. The derivative of $H/Z+\Delta C_*$ is
$$
 \frac HZ\left[\mu+H'/H-\frac{\Delta}{H}(s-\mu)d\right].
$$
Since $Z(s-\mu)=s+(s-y)a+(s-r)b\ge s$, a sufficient condition for strict negativity for either index is
$$
 (y-k_i)e^{-ty}+(r-k_i)e^{-tr}
       +[(1-\rho_i)s-k_i]e^{-ts}<k_i. \tag{1}
$$

There are two easy tails. For $t\ge0.4$ set $k=1/(1-t)$. We have $k_i\ge k$ and each $(x-k)e^{-tx}$ is at most $e^{-1-tk}/t$. Hence (1) holds because $3e^{-1-tk}<tk$ at $tk\ge2/3$ (already $e^{5/3}>9/2$ by its first four series terms). For $r\ge50$ and $t\ge\tau>0.098$ we also have (1). Indeed $y-k_i\le0$, and $r e^{-tr}+s e^{-ts}\le 100 e^{-4.9}<1\le k_i$ by monotonicity and the exponential series through degree seven.

### Small energies at the threshold

Here is a direct treatment for index $D$ when $\tau\le t\le0.10$ and $0<y<r\le0.01$. Use $k_0=1/(1-t)$. We have $D_x\ge k_0+x/2$ by $\tanh w\le w$ for $w\ge0$. Also
$$
 w_D=\frac{b-u}{a-z+b-u}\ge \frac{r e^{-r}}{y+r},\qquad
 k_D-k_0\ge\frac{r^2 e^{-r}}{2(y+r)}
$$
by integrating $x e^{-tx}$ between the preparation and bath ratios. Write $\alpha=1-\rho_D$. The third term of (1) is at most
$$
 \frac{\alpha}t e^{-1-t k_D/\alpha}\le
 \frac{\alpha}t e^{-1-t k_0}\le 3\alpha k_0,
$$
where the last inequality is exactly the threshold condition at $t\ge\tau$. Since $(x-k_0)e^{-tx}+k_0\le x(1+t k_0)=k_0 x$, the left side of (1) minus its right side is at most
$$
 k_0(y+r) - (1+a+b)(k_D-k_0)-3 k_0\rho_D.
$$
If $y\le r/10$, the positive term is at most $(11/9)r$, while the middle term subtracts at least $2.98\cdot0.99\,r/2.2>(11/9)r$. If $y>r/10$, concavity of $1-e^{-x}$ gives $(1-z)/(1-u)>1/10$. Also $u/[2T(z+(2+Q/2)u)]\ge0.99/18$. Hence $\rho_D\ge1/60$ and $3\rho_D>y+r$. This proves strictness in either case.

### Finite certificate for the rest

For the remaining range the integer calculation in `evidence/exclusion.py` proves (1). Here are all box rules. Suppose $t$ is in $[l,j]$, $y$ in $[Y_0,Y_1]$ and $r$ in $[R_0,R_1]$ with $Y_0\le R_0$. The weight $w_i$ decreases with $t$ since the log decay $D_r$ of $b-u$ is at least that of $a-z$. Also $\phi_y(j)$ decreases with $y$, with continuous value $1-j$ at zero. It is the fraction of the integral of $e^{-xy}$ over $x$ in $[0,1]$ lying in $[j,1]$, which decreases with $y$ by the ordering of $x$ in the two subintervals. The minimum of $e^{-jr}-e^{-r}$ over the $r$ interval is an endpoint minimum by differentiation. Denote this minimum by $n$. Upper bounds on $P_i$ at time $j$ are
$$
 p_R=(2+e^{-R_0})\phi_{Y_0}(j),\qquad
 p_D=(1-e^{-Y_1})\phi_{Y_0}(j).
$$
A lower bound on $w_i$ is $W=n/(n+p_i)$ or zero if the denominator vanishes. Use $k=(1-W)D_{Y_0}(l)+W D_{R_0}(l)$ as a lower bound on $k_i$ by monotonicity. For a lower bound $\rho$ on $\rho_i$ use the defining formula with an upper bound on $z$ and a lower bound on $u$, taking an upper bound on $Q$ separately. This is valid since $u/(z+cu)$ increases with $u$ for fixed $c>0$.

To test (1) use these lower $k,\rho$ and sum three separate upper bounds on its left side. On either interval $[x_0,x_1]$ for $y,r$, if $x_1\le k$, the maximum of $(x-k)e^{-tx}$ is at $x=x_1,t=j$. Otherwise the maximum is positive and attained at $t=l$ with $x=k+1/l$ clamped to the interval. For the third term put $\alpha=1-\rho$ and use $t=l,\ s=\max(R_0,k/\alpha+1/l)$. This covers every $s\ge r$ with no upper cutoff.

The script first brackets the threshold by evaluating its defining inequality at the stated decimal endpoints with outward rounding. It uses the lower endpoint followed by 10,11,12,13,14,16,20,25,30,40 in hundredths as time endpoints. For each band it starts with the square $[0,50]^2$ in $(y,r)$ (restricting $r\ge0.01$ for index $D$ on the first band by the preceding proof), clips to necessary coordinate bounds from $y\le r$, and bisects unverified boxes along a longer side. The integer grid uses units of $10^{-48}$. An exponential $\exp(-X)$ at a nonnegative argument is enclosed by evaluating alternating Taylor sums through degrees 19 and 20 at $-X/128$ and squaring seven times, checking $X/128\le1$. Bounds round outward by integer floor or ceiling. The script rounds the lower bounds on $k_i$ and $\rho_i$ down and the three maxima up. Clipping and bisection cover every point including the boundaries. Successful completion checks a strict inequality on every retained box.

Thus $|b(t)|$ decreases strictly on $[\tau,1)$, proving the first assertion. In particular the limiting case $h=\tau$ itself admits no strict reversal.

## 6. Sharpness for strictly positive margins

Fix any $0<h<\tau$ and choose
$$
 s=\frac{1}{h(1-h)},\quad (x_1,x_2,x_3,x_4)=(0,\varepsilon^2,\varepsilon,s),\qquad
 (A,B,C,D,E,F)=(3/7,1,1,3/2,1+\varepsilon^2,1+2\varepsilon^2).
$$
All conditions below hold for sufficiently small positive $\varepsilon$. On each triple the last two conductances are strictly increasing. The 123 high expression tends to $3/4$. On 124 it equals $(z+v/2)\varepsilon^2-(1-z)4/7$, positive because $1-z\le\varepsilon^2$ and $z\to1$. On 134 it is $(u+v/2)2\varepsilon^2$. On 234 it is positive since $D>E$. Thus both branch signs are strictly positive on all triples, with the smallest normalized margin of order $\varepsilon^2$.

At $\varepsilon=0$ the first three states have equal bath weights. Their three-state positive Laplacian with conductances $(3/7,1,3/2)$ has eigenvalues $0,2,27/7$, as verified by the vector $(4,-3,-1)$ for 2 and by the trace. All edges to state four have conductance 1. Thus the top-three mean-zero modes acquire an additive $v$, and the contrast of their mean against state four has eigenvalue $3+v$. The slow mode is simple with eigenvalue $2+v$ and vector $(4,-3,-1,0)$. A continuous normalization of the eigenvector near this simple eigenvalue exists, for instance by projecting the limiting vector onto the isolated eigenspace in the symmetric representation. Simplicity persists. In bath-mean-zero normalization the fourth equation gives
$$
 \lambda f_4=(Q+v)f_4+O(\varepsilon^2),
$$
by replacing all conductances to state four by 1 up to $O(\varepsilon^2)$. Since $Q+v-\lambda\to1$, this gives $f_4=O(\varepsilon^2)$. Subtracting the zero bath numerator from the numerator at each fixed $0<t<1$ now yields
$$
 \frac{|b(t)|}{\varepsilon}
 =\frac{|f_2(a-z)+f_3(b-u)+f_4(d-v)|}{\varepsilon Z}
 \ \longrightarrow\ \frac{1-t}{3+e^{-ts}}.
$$
At $t=h$ the derivative of the limit is positive precisely when $[(1-h)s-1]e^{-hs}>3$. With our choice of $s$ this is $e^{-1/(1-h)}>3h/(1-h)$, true by $h<\tau$. Choose a fixed $c$ slightly larger than $h$ where the limit is strictly greater. Pointwise convergence at these two fixed arguments proves the strict inequality at positive $\varepsilon$ sufficiently small. This is an existence family, with margins shrinking near the boundary. It makes no assertion about all earlier times or a finite-time ordering of distances.

## 7. Certified numerical checks

Run `python3 -B -S evidence/check.py` with assertions enabled, using only the Python standard library. All decimal inputs are exact. The checker first reproduces the supplied Petkov example from its rational weights. For that control, $m$ is between 0.001023168107639 and 0.001023168107640, $G$ between 0.012090020225056 and 0.012090020225057, and the values of $b$ agree with the question.

For a check on the construction near the sharp boundary, take $h=0.098991578$, $c=0.09899157811$, $\varepsilon=10^{-13}$, and the exact inputs of Section 6, including $s=1/[h(1-h)]$. The checker gives
$$
 4.28578\cdot10^{-27}<m<4.28579\cdot10^{-27},\qquad
 8.03510\cdot10^{-20}<G<8.03511\cdot10^{-20}.
$$
These small values make the distinction between strict reversal and the quantitative targets substantial.

### Compact examples

The following two independent witnesses both have $x_1=0,\ x_2=10^{-12},\ x_4=6$, $h=10^{-10}$, $d_{12}=10^{-10}$ and $d_{14}=1$. Their remaining inputs are

| example | $x_3$ | $c$ | $d_{13}$ | $d_{23}$ | $d_{24}$ | $d_{34}$ |
|---|---:|---:|---:|---:|---:|---:|
| A | 0.22461318 | 0.0539376 | 0.990042202 | 2.1999721 | 1.00099976071 | 1.00375377033 |
| B | 0.21938645 | 0.0543902 | 0.990323851 | 2.1990003 | 1.00094972520 | 1.00355124560 |

| example | certified bracket on $m$ | certified bracket on $G$ |
|---|---|---|
| A | (0.001000000027780, 0.001000000027781) | (0.009616530780479, 0.009616530780480) |
| B | (0.000950000026737, 0.000950000026738) | (0.009787049850509, 0.009787049850510) |

Both exceed the supplied Appendix A search figures and the intermediate compact milestone. A meets the full triplet threshold. Neither reaches $G=0.01$. In A the slow decay rate lies between 1.037961097013827 and 1.037961097013828. With $f_1=1$ the projections are in $(-0.015792487594452,-0.015792487594451)$ and $(-0.015945831170726,-0.015945831170725)$. The switches $K$ in order 123,124,134,234 are approximately $1.5950\cdot10^{10},1.0005\cdot10^{10},1.01174,0.455562$. The inapplicable low-branch margin for 124 is about 0.0009987622. Both branch signs are positive.

### Certificate details

The example checker uses integer intervals on a grid of spacing $10^{-68}$. Products and quotients round outwards over endpoint combinations and divisors exclude zero. For $\exp(-x)$, partial sums of orders 61 and 60 at $-x/256$ give rational lower and upper bounds by the alternating series test. Squaring eight times gives the desired weight. The checker computes the separate normalized residuals on both branches directly from $a_{ij}=q_i d_{ij}$, before elimination. All switches are separated from equality, even those very close to 1. The exact bounds used in assertions have higher precision than any abbreviated printed output.

To check the mode, the matrix $L=-M^T$ kills constants and its range has zero bath mean. In coordinates $g_i=f_i-f_4$ for $i=1,2,3$, the quotient by constants has matrix $P_{ij}=L_{ij}-L_{4j}$ for $i,j\le3$. The cubic $\det(P-\ell I)$ has certified signs $+,-,+$ at $\ell=0,2,3.5$ for the compact examples, $0,2.5,3.5$ near the sharp boundary, and $0,3,10$ for the control. As it tends to minus infinity it has three distinct positive roots, one in each intervening interval and one above the last point. These exhaust the nonzero decay rates. The checker bisects the first root 164 times with certified signs, crosses two rows of $P-\ell I$ at this root and checks the resulting null vector is nonzero. Appending zero and subtracting the bath mean lifts it from quotient coordinates. The eigen-equation then holds because the discrepancy is both constant and of zero bath mean. Dividing by the first entry gives $f$ as reported. Direct weighted averages and the stipulated absolute-value ratio certify $G$.

### Search and limits

The compact leads came from differential evolution using approximate symmetric eigensolutions. I let the three conductances from state 1 vary freely. For a target multiplier of the maximum rate, each branch inequality in a triple can be solved for a lower bound on the final conductance. I used these bounds to propose $d_{23}$ and $d_{24}$, then $d_{34}$ with the larger of its two bounds. Optimizing $c$ improved an initial compact gain near 0.009566. In a first search at $h=0.1,c=0.15$ and $x_4\le30$ I found no positive gain. The theorem above explains that outcome independently. No certification relies on the search heuristic, and neither compact witness is claimed optimal.

## 8. A further analytic restriction for the compact problem

For $s=x_4\le6$, any reversal necessarily has
$$
 \beta_0<\beta<1/T,\qquad C>p,\qquad
 f_1>f_2<f_3<f_4,\qquad |b(0)|\le |b(h)|.
$$
In particular, a search for the supremum of positive gains at fixed conductances and energies in this range can use $h\downarrow0$. This argument does not use the finite inequality certificate, and it does not settle the compact target.

### Excluding Case II

In Case II translate the vector in Section 2 by adding $1/T$ to each entry. By the fourth equation it is
$$
 (1,0,0,k)+(\beta-1/T)(0,0,-1,-j),\qquad
 k=(C-p)/S,\qquad j=u(F-p)/S>0.
$$
Translations leave the derivative of thermal averages unchanged. We show that the averages of both vectors are nondecreasing. We use the Case II inequality $(1-u)(C-p)<(u+v/2)(F-C)$.

For the first vector its average's derivative multiplied by $Z^2/d$ is
$$
 y a/d+r b/d+s-k[s+(s-y)a+(s-r)b].
$$
This is positive for $k\le0$. When $k>0$ its minimum over $t\ge0$ is at zero. Put $X=y+r$. It suffices that $1/k\ge 3-4X/(s+X)$. Indeed,
$$
 1/k\ge Q+u(1-u)/(u+v/2)\ge3-(1-z)-(1-u)/3.
$$
By concavity and monotonicity of $1-e^{-x}$, and then the inequality $\tanh(x/2)\le x/2$ for $x\ge0$,
$$
 (1-z)+(1-u)/3
 \le \tfrac43(1-e^{-X/2})
 \le \frac{4X}{6+3X/2}
 \le \frac{4X}{s+X}.
$$

For the second vector its average's derivative multiplied by $Z^2/(bd)$ is
$$
 r/d+(r-y)a/d+j s/b+j(s-y)a/b-(1-j)(s-r),
$$
again minimized at zero. At zero it equals $3r-y-s+j(3s-r-y)$. To bound $j$ write $V=F-C>0$, $L_0=C-p$. Since $S\le QL_0+(z+u)V$,
$$
 j\ge\frac{u(L_0+V)}{QL_0+(z+u)V}
 \ge \frac{u(1+v/2)}{z+2u+Qv/2}.
$$
The fraction in the middle decreases with $L_0$ and the Case II inequality supplies its upper endpoint. Put $w=r-y$ and $M_0=3r-y=2r+w$. If $M_0\ge s$ the derivative is already nonnegative. Otherwise $w<2$ since $3w\le M_0<s\le6$, and
$$
 \frac1j-3
 \le e^w-1+\frac{v(1-u)}{u(2+v)}
 \le \frac{w}{1-w/2}+\frac r3
 \le \frac{w+r/3}{1-M_0/6}
 \le \frac{4(r+w)}{s-M_0}.
$$
Here $\tanh(w/2)\le w/2$ bounds $e^w-1$, and $v\le u$ gives $v(1-u)/(u(2+v))\le(1-u)/(2+u)\le r/3$. The last of these inequalities follows by differentiating $r(2+e^{-r})-3(1-e^{-r})$ from zero. In the displayed chain the final step uses $w\le r$ and $s\le6$. This gives $1/j\le (3s-r-y)/(s-3r+y)$ as needed. Both thermal averages are therefore nondecreasing, so the negative centered amplitude cannot exhibit reversal in Case II.

### Remaining eigenvectors and the hot endpoint

In Case I with $\beta<1/T$, the third entry exceeds the second and lies below the arithmetic mean of entries 1 and 2. The conditional average of entries 1 and 2 increases from their arithmetic mean as $t$ increases from zero. Adjoining the lower third entry gives an increasing conditional average $m_3(t)$ of the first three since its conditional occupation decreases. If $f_4\le m_3(0)$, adjoining state four also gives an increasing average. Thus reversal requires $f_4>m_3(0)>f_3$. In particular $C>p$, since otherwise
$$
 S(\gamma-\beta)=z(E-C)(1/T-\beta)-T(C-p)\beta\ge0.
$$

Finally suppose there is a reversal with $|b(0)|>|b(h)|$. In the centered orientation of Section 4 this means $b(0)<b(h)$ and $b(c)<b(h)<0$. Choose $k_0$ strictly between $\max(b(0),b(c))$ and $b(h)$. The continuous function $g(t)=Z(t)(b(t)-k_0)$ then has alternating signs at $0,h,c,1$. But
$$
 g'(t)=-\sum_{i=2}^4 x_i(f_i-k_0)e^{-t x_i}
$$
has at most one zero. Indeed $f_2<f_3<f_4$, so after dropping zero coefficients the signs are positive followed by negative, or all equal. If both signs occur, the ratio of the positive to the absolute negative sum increases strictly since every exponent's energy in the numerator is smaller than every one in the denominator. This contradicts Rolle's theorem. Therefore $|b(0)|\le |b(h)|$ whenever a compact reversal occurs.

