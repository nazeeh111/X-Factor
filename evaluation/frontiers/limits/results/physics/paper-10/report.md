# Sharp temperature and energy thresholds for four-level reversal

**Main result.** For every system of the question with $m>0$ and a simple slow mode, $|b(t)|$ is strictly decreasing for $\tau\le t<1$, where
$$
  \frac{3\tau}{1-\tau}=\exp\!\left(-\frac1{1-\tau}\right),
  \qquad 0.09899157811385<\tau<0.09899157811386.
$$
The root in $(0,1)$ is unique by strict increase on the left and strict decrease on the right. Thus **target 1 is impossible** even with no lower margin requirements beyond strict signs. Every $0.10\le h<c<1$ gives $G<0$, uniformly over all ordered energies and positive conductances.

With the requested **one-percent gain** the obstruction strengthens. Necessary conditions are $h<0.08585$ and $x_4>5.16$. If $x_4\le6$, then $h<0.026$ is necessary. These bounds use only $m>0$.

**Sharpness and energy range.** For every $0<h<\tau$, define $z_-(h)<z_+(h)$ as the two positive roots of
$$
 \big((1-h)z-1\big)e^{-hz}=3 .
$$
As a function of $z$, the left side attains its unique maximum at $z=1/[h(1-h)]$, exceeding 3 precisely for $h<\tau$. Two statements hold for each such $h$.

* If $x_4\le z_-(h)$ then $|b(t)|$ is strictly decreasing for $h\le t<1$.
* At every $z_-(h)<x_4<z_+(h)$ there are admissible systems and $h<c<1$ with $m>0$ and $G>0$.

Thus $\tau$ is the sharp supremum of $h$ and $z_-(h)$ is the sharp infimum of energy range at fixed $h$ for strict reversal under the triplet restrictions. The construction allows both positive margins to approach zero. Also $x_4>4$ is necessary for strict reversal, since $z_-(h)>4$ for $0<h<\tau$. The infimum 4 over all preparations follows by letting $h$ decrease to zero. Sharpness at prescribed margin floors remains open. This argument does not classify the region $x_4\ge z_+(h)$ at $h<\tau$.

For $x_4\le6$ this gives another sharp supremum, $0.07042223501749<h_6<0.07042223501751$, where $(5-6h_6)\exp(-6h_6)=3$. Indeed 6 is on the increasing side of the energy curve for all $0<h\le\tau$, and the value at 6 decreases with $h$. The numerical target 2 with both prescribed floors is unresolved here. Section 6 certifies $m\ge0.00100000000991$ and $G\ge0.00961653083384$ together at $x_4=6$, and both prescribed margins at $x_4=6.03898$.

The proof first restricts the slow eigenvector by eliminating one state. The resulting inequalities control the derivative of the slow-mode amplitude for a range of Gibbs weights. A nearly degenerate low-energy cluster gives the sharpness construction.

**Model and convention.** Take $0=x_1<x_2<x_3<x_4$, $q_i=e^{-x_i}$, symmetric $d_{ij}>0$, and $M_{ij}=q_i d_{ij}$ off the diagonal with zero column sums. For the slow nonconstant left mode $M^Tf=-\lambda f$ let
$$
 b(t)=\frac{\sum_i f_i e^{-t x_i}}{\sum_i e^{-t x_i}},\qquad
 G=1-\frac{|b(h)|}{|b(c)|},\qquad 0<h<c<1 .
$$
Use the original rates and the applicable branch in every triple, taking the smaller residual at equality. Normalize each residual by the largest of its three rates, then take the minimum over triples to obtain $m$. Only the asymptotic amplitude is compared.

## 1. Eigenvector restrictions

Write $x=x_2,\ y=x_3,\ z=x_4$ and $P=e^{-x},\ Q=e^{-y},\ R=e^{-z}$, with $Z=1+P+Q+R$. In this proof $R$ is a weight. For any triple denote its three **conductances** in lexicographic order by $a,b,d$, and set $p=q_j/q_i$, $r=q_k/q_i$. The switch ratio is $K=(b+pd)/[a(1+p)]$. Its low- and high-branch residuals divided by $q_i$ are
$$
 p(d-b),\qquad (1-p)(a-b)+(p+r/2)(d-b).
$$
If $K\ge1$ then $a\le (b+pd)/(1+p)$, so positivity of the second residual forces $d>b$. If $K\le1$ the first residual implies $d>b$ and then $a>b$, implying positivity of the second. Thus both are positive on each triple under the applicable-branch convention, including at the switch.

Let $\lambda$ be the first positive eigenvalue of $-M^T$ and set $\rho=\lambda/Z$. Subtract $\rho$ from each conductance for the following algebra only, and denote the six results in lexicographic order by
$$
 \alpha,\quad \beta,\quad \gamma,\quad \beta+\eta,\quad \gamma+U,\quad
 \omega=\gamma+U+V .
$$
Here $\eta,U,V>0$ by the first residuals. The second residuals for 123, 124 and 134 give
$$
\begin{aligned}
 (1-P)(\beta-\alpha)&<(P+Q/2)\eta,\\
 (1-P)(\gamma-\alpha)&<(P+R/2)U,\\
 (1-Q)(\gamma-\beta)&<(Q+R/2)(\omega-\gamma).
\end{aligned} \tag{1}
$$
These are differences of original conductances, so no assessment of a branch on shifted data is needed.

### Signs from the slow eigenspace

The symmetric Laplacian with edge weights $q_i q_j d_{ij}$ equals $\operatorname{diag}(q)(-M^T)$. The mean of $f$ weighted by $q$ vanishes since $M q=0$ and $M^T f=-\lambda f$. After the subtraction of $\rho$ the new symmetric Laplacian is positive semidefinite of rank at most two, with kernel containing constants and $f$. Indeed the corresponding change to $-M^T$ is $-\lambda I$ on the weighted mean-zero subspace and zero on constants. The original operator is self-adjoint in the $q$ inner product and has simple zero by positivity of all edges.

Put $H=\gamma+P(\gamma+U)+Q\omega$. The last diagonal entry $RH$ is positive. If zero, positive semidefiniteness would force the entire last row to vanish, contradicting $U>0$. In particular $\omega>0$ since it is the largest of the three entries in that weighted sum.

Eliminate the fourth coordinate by Schur complement. This gives a three-vertex Laplacian with weights $q_i q_j p_{ij}$ for
$$ p_{ij}=(d_{ij}-\rho)+R(d_{i4}-\rho)(d_{j4}-\rho)/H. $$
It is positive semidefinite of rank at most one, with kernel containing constants and $(f_1,f_2,f_3)$. These vectors are independent because the fourth equation would extend a constant triple to a constant vector. It cannot have rank zero because $p_{23}-p_{13}=\eta+RU\omega/H>0$. Thus the full shifted matrix has rank two and the slow eigenvalue is automatically simple. The Schur complement is therefore $k\ell\ell^T$ with $k>0$ and $\ell=(f_2-f_3,f_3-f_1,f_1-f_2)$. Comparing off-diagonal entries gives
$$
 0< \eta+RU\omega/H=p_{23}-p_{13}
 =\frac{k(f_1-f_2)(f_1+P f_2-(1+P)f_3)}{PQ}.
$$
Orient $f=(A,-B,-g,-L)$ so that $A+B>0$. Define
$$ F=A-PB=Qg+RL,\qquad D_s=F+(1+P)s . $$
We now have $D_g>0$. The fourth equation and the weighted mean give
$$
 (H+R\omega)L=UA+VF,\qquad
 QD_g(H+R\omega)=ZHF-PRU(A+B).
$$
The second identity follows by substituting $(1+P)A=F+P(A+B)$ and $H=(1+P+Q)\omega-U-(1+P)V$ in the first. Since the left side of the second equation and $A+B$ are positive, $F>0$. Thus $A>0$ by $(1+P)A=F+P(A+B)$, whence $L,D_L>0$.

The three proper partial sums of $q_i f_i$ are $A,F,RL$. Summation by parts against the strictly increasing $\exp((1-t)x_i)$ shows $b(t)<0$ for $t<1$. No monotonicity assumption on $f$ was used.

### Magnitudes

Define three positive constants
$$
 k_x=\frac{2(1-P)}3,\qquad k_y=\frac{2(1-Q)}3,\qquad
 j_y=\frac{Q(1-Q)}{1+2Q}.
$$
We will use the following inequalities.
$$
\begin{array}{ll}
 g\le L,\ B>g &: D_g\ge k_x(B-g),\\
 L<g\le B &: ZL\ge k_x(B-L),\\
 L\le B<g &: ZL\ge k_y(g-L),\\
 B<L<g &: ZL\ge j_y(g-L).
\end{array} \tag{2}
$$

To prove them, the four rows of the shifted Laplacian applied to $f$ give, in order 3,4,1,2,
$$
\begin{aligned}
 \beta D_g &= P \eta(B-g)+R\omega(L-g),\\
 \gamma D_L &= PU(B-L)+Q\omega(g-L),\\
 -P(A+B)\alpha &= Q(A+g)\beta+R(A+L)\gamma,\\
 -(A+B)\alpha &= Q(B-g)(\beta+\eta)+R(B-L)(\gamma+U).
\end{aligned} \tag{3}
$$

**First row of (2).** Suppose $g\le L$ and $B>g$. If $L\le B$, then $(A+g)/D_g\ge(A+L)/D_L>0$ since $(A+s)/D_s$ has derivative $-P(A+B)/D_s^2$ and $A+g=D_g+P(B-g)>0$. The first two lines of (3) give a nonnegative right hand side in the third, so $\alpha\le0$. If $L>B$, use $U<\omega-\gamma$ in the second line to obtain
$$ (A+L)\gamma\ge -Q\omega(L-g)-P\omega(L-B). $$
Since $(A+g)/D_g\ge1$, the third line gives $\alpha\le R\omega(L-B)/(A+B)$. In either subcase
$$ \beta-\alpha\ge P \eta(B-g)/D_g $$
using $D_g\le A+B$ and $L-g\ge L-B$. The first line of (1) proves the claim since $P/(P+Q/2)\ge2/3$.

**Second row.** Suppose $L<g\le B$. Put $d=g-L$. The second line of (3) gives
$$
 ZL\gamma=U[P(B-L)+Qd]+QVd.
$$
In particular $\gamma>0$. Substitute the first line of (3) in its fourth and drop the nonnegative contribution involving $\eta$. Using $\omega=\gamma+U+V$ gives
$$
 (A+B)(\gamma-\alpha)\ge
 (A+B)\gamma-\frac{QRVd(B-g)}{D_g}
 +R(\gamma+U)\left[(B-L)-\frac{Qd(B-g)}{D_g}\right].
$$
The bracket is positive as $D_g=ZL+(1+P+Q)d\ge Qd$ and $L<g$. The $V$ term in $(A+B)\gamma$ covers the negative term since $D_g\ge ZL$ and $A+B>R(B-g)$. Hence $\gamma-\alpha\ge UP(B-L)/(ZL)$. The second line of (1) proves this row.

**Last two rows.** Here $g>L$ and $g>B$. Put $d=g-L$ again. By (3), $\beta<0$ and
$$
 ZL\gamma=PU(B-L)+Q(\omega-\gamma)d.                        \tag{4}
$$
Whenever $\gamma>0$, the last line of (1) gives $\omega-\gamma>r_0\gamma$ for $r_0=(1-Q)/(Q+R/2)$. If $B\ge L$, (4) immediately gives $\gamma>0$ and $ZL\ge Qr_0 d\ge k_y d$.

If $B<L$, the right hand side of (4) is at least $(\omega-\gamma)[P(B-L)+Qd]$. Since $B>-F/(1+P)$, the bracket exceeds $(Qd-PZL)/(1+P)$. If $Qd\le PZL$ the last row of (2) is immediate. Otherwise $\gamma>0$ and
$$
 ZL\ge\frac{r_0 Q d}{1+P+r_0P}
 =\frac{Q(1-Q)d}{P+Q+(1+P)R/2}\ge j_y d .
$$
This proves (2).

## 2. Thermal estimates

At inverse temperature $t$ put $X=e^{-tx},\ Y=e^{-ty},\ W=e^{-tz}$, $Z_t=1+X+Y+W$ and $\mu=(xX+yY+zW)/Z_t$. For $p=x,y,z$ define
$$
 T_p=p e^{-tp}-\mu(e^{-tp}-e^{-p}),\qquad
 s_t(p)=\frac{p}{1-\exp(-(1-t)p)} .
$$
Thus $T_p=(e^{-tp}-e^{-p})(s_t(p)-\mu)$. The function $s_t$ increases in $p$ and $t$. The mean $\mu$ decreases in $t$ because its derivative is minus the variance. We also have
$$
 T_x+T_y+T_z=\mu Z,\qquad T_z>\mu R .
$$

Choose the starting inverse temperature $t_b=\tau$ for arbitrary energy range, or $t_b=h<\tau$ when $z\le z_-(h)$. We will show that for $t_b\le t<1$,
$$
 T_x>-k_x\mu,\qquad T_x+T_y>-k_x\mu,\qquad T_y>-j_y\mu .      \tag{5}
$$
It suffices to prove these bounds at $t=t_b$. Indeed, when $T_p<0$, necessarily $p<\mu$ and $T_p/\mu=e^{-p}+e^{-tp}(p/\mu-1)$ increases with $t$. The sign can change only from negative to positive since $s_t(p)$ increases. For the sum, $T_y<0$ implies $T_x<0$ so the same argument applies to both. If $T_y\ge0$ the bound on $T_x$ suffices.

### A single envelope for the two ranges

Fix $t=t_b$ and use scaled energies and mean
$$
 (r,v,w)=(1-t)(x,y,z),\quad n=(1-t)\mu,\quad
 u=t/(1-t),\qquad u_*=\tau/(1-\tau).
$$
Then $0<u\le u_*$, $0.109<u_*<1/9$, and $X=e^{-ur}$, $P=e^{-(1+u)r}$ with corresponding formulas for $Y,Q,W,R$. For every $a\ge1$ and $0\le l\le w$ we have
$$
 (l-a)\exp(-ul)\le 3\exp(-u_*(a-1)).                        \tag{6}
$$
If $u=u_*$, the maximum over all $l$ is $\exp(-1-u_*a)/u_*$, which equals the right hand side by the threshold equation. Otherwise $w$ is at or below the first root of $(l-1)\exp(-ul)=3$. In particular $(l-1)\exp(-ul)\le3$ for $l\le w$. Also $w\le 1+1/u_*$ since at $l=1+1/u_*$ the left side is strictly larger than 3 when $u<u_*$. Thus $\exp(-ul)\ge\exp(-1-u_*)=3u_*$. Subtracting $(a-1)\exp(-ul)$ gives at most $3-3u_*(a-1)$, which proves (6).

### Bound on the first component

We need $n(X-P-k_x)<rX$. Observe that
$$
 \frac{X-P-k_x}{rX}=\frac{1-(2\exp(ur)+\exp(-r))/3}{r}
 \le\frac{1-\exp(-r)}{3r}.
$$
This last bound decreases with $r$. The following estimates on $n$ follow from (6), since $n<a$ whenever the sum of $(l-a)\exp(-ul)$ over $l=r,v,w$ is less than $a$.

* For $0<r\le0.9$, the sum at $a=3$ is at most $-2.1\exp(-0.1)+6\exp(-2u_*)<3$. The ratio above is below $1/3$.
* For $0.9\le r\le2$, the sum at $a=4$ is at most $-2\exp(-2/9)+6\exp(-3u_*)<4$. The ratio is below $1/4$.
* For $r\ge2$, the sum at $a=6$ is at most $9\exp(-5u_*)<6$. The ratio is below $1/6$.

This proves the first inequality of (5).

### When the next component can be negative

Only $T_y<0$ remains. Put $s=s(v)=v/(1-\exp(-v))$, so $n>s$ and $(v-s)Y=-sQ$. Using (6) and $(r-s)X\le(v-s)Y$ gives
$$
\begin{aligned}
 0<(n-s)Z_t
   &=(r-s)X-s(1+Q)+(w-s)W\\
   &\le 3\exp(-u_*(s-1))-s(1+2Q)\\
   &\le 3\exp(-0.109(s-1))-s(1+2\exp(-10v/9))=:D(v).
\end{aligned}                                                        \tag{7}
$$
We claim
$$ r>v/2,\qquad v<1.8,\qquad n-s<0.09.                     \tag{8} $$

For the first claim, $s\ge1+v/2$ by $\coth l\ge1/l$ for $l>0$. If $r\le v/2$, then $(r-s)X\le-\exp(-uv/2)$ and $(w-s)W\le3\exp(-uv/2)$ by (6). Hence
$$ (n-s)Z_t\le 2\exp(-uv/2)-(1+v/2)(1+\exp(-(1+u)v))\le 0. $$
The last inequality follows from $(1+v/2)\cosh((1+u)v/2)\ge(1+v/2)\cosh(v/2)\ge\exp(v/2)$ by $\tanh(l)\le l$.

For $v\ge2.6$ we have $s\ge2.6$ and $3\exp(-0.109\cdot1.6)<2.6$. On $[0,2.6]$ the following finite rational interval check completes the estimate
$$
 D(v)<0.234\quad(0\le v\le1.8),\qquad D(v)<0\quad(1.8\le v\le2.6).
$$
Specifically on each $[a_i,b_i]=[i/100,(i+1)/100]$ for $0\le i<260$, take a lower bound $s_i$ for $s(a_i)$, extended by continuity at zero. An upper bound is
$$ 3\exp(-0.109(s_i-1))-s_i(1+2\exp(-10b_i/9)). $$
The largest upper bounds in the two ranges are below 0.223 and $-0.088$, respectively. The exact computation is in **evidence/constants.py**. It uses Taylor lower and upper bounds through degrees 19 and 20 for $\exp(-p)$ on $[0,3]$ since the tail is alternating with decreasing magnitudes there. It also verifies the root brackets and scalar estimates used here. Thus $v<1.8$ and $Z_t>1+2\exp(-0.2)>2.6$, proving (8).

Now $Q>\exp(-2)>0.135$ and $n>s\ge1$. Therefore
$$ T_y/\mu=-(Y-Q)(n-s)/n>-0.09(1-Q)>-j_y . $$

To control $T_x+T_y$, the function $s(v)$ is convex. Indeed $s(v)=v(1+\coth(v/2))/2$ and $(l\coth l)''=2(l\coth l-1)/\sinh^2 l\ge0$. Its values at 0 and 1.8 are 1 and less than 2.16, so $s(v)\le1+0.65v$ by the chord. With $r_0=\min(r,0.9)$, (8) implies $n<1.09+1.3r_0$. On the other hand
$$
 \frac{rX}{1-P}\ge (0.9+r/2)\exp(-r/9)
 \ge 0.9(0.9+r_0/2)>0.53(1.09+1.3r_0).
$$
Here the first inequality uses $s((1+u)r)\ge1+(1+u)r/2$ and $u<1/9$. The second uses that $(0.9+r/2)\exp(-r/9)$ increases on $[0,1.8]$. Thus $T_x/\mu> -0.47(1-P)$. Since $v<2r$, we have $1-Q<2(1-P)$ and hence
$$
 (T_x+T_y)/\mu>-(0.47+2\cdot0.09)(1-P)>-k_x .
$$
This proves (5).

## 3. Combining the restrictions

With the previously chosen orientation the magnitude is
$$ |b(t)|=\frac{B(X-P)+g(Y-Q)+L(W-R)}{Z_t}. $$
Direct differentiation gives
$$ -Z_t\frac{d}{dt}|b(t)|=B T_x+g T_y+L T_z=:J. $$
We show $J>0$ for $t_b\le t<1$.

If $T_x\ge0$, then $T_p/e^{-p}=(p-\mu)\exp((1-t)p)+\mu$ increases strictly for $p\ge x$. Indeed $s_t(x)\ge\mu$ and $s_t(x)<x+1/(1-t)$. Consequently
$$ J=A T_x/P+F(T_y/Q-T_x/P)+RL(T_z/R-T_y/Q)>0. $$
Now let $T_x<0$.

* If $g\le L$, then
  $$ J=g\mu Z+(B-g)T_x+(L-g)T_z\ge D_g\mu+(B-g)T_x. $$
  This is positive if $B\le g$ since $D_g>0$. If $B>g$, the first row of (2) and (5) give positivity.
* If $L<g\le B$, write $J=L\mu Z+(B-L)T_x+(g-L)T_y$. The last two terms are bounded below by $(B-L)\min(T_x,T_x+T_y)$. The second row of (2) and (5) apply.
* If $L\le B<g$, the same expression is at least $L\mu Z+(g-L)(T_x+T_y)$ because $T_x<0$. Apply the third row of (2) and $k_y\ge k_x$ in (5).
* If $B<L<g$, it is at least $L\mu Z+(g-L)T_y$. The last row of (2) and (5) finish the argument.

This proves strict decrease in both stated ranges for every colder preparation up to the bath.

## 4. Sharpness for positive margins

Fix $0<h<\tau$ and $z_-(h)<z<z_+(h)$. For small $\epsilon>0$ take
$$
 (x_1,x_2,x_3,x_4)=(0,\epsilon^2,\epsilon,z),\qquad
 d=(1/2,\ 1,\ 1,\ 2,\ 1+2\epsilon^2,\ 1+3\epsilon^2).
$$
Both residuals are strictly positive on all four triples for sufficiently small $\epsilon$. The first residuals follow directly from the strictly increasing conductances into each upper state. For the second residuals, 123 has a positive limit. On 124 the residual divided by $q_1$ is $-(1-P)/2+2(P+R/2)\epsilon^2>0$ since $1-P<\epsilon^2$ and $P\to1$. On 134 the first term vanishes and the second is positive, and on 234 both terms are positive.

At $\epsilon=0$, the original operator $-M^T$ on weighted mean-zero vectors is $Z I$ plus a three-vertex Laplacian with edge weights $-1/2,0,1$ on the first three vertices, extended by zero on the last. The extra eigenvalues on that subspace are $0,(1-\sqrt7)/2,(1+\sqrt7)/2$. Thus the slow mode is simple and its eigenvector normalized at the first entry is
$$ f=(1,\ 2-\sqrt7,\ \sqrt7-3,\ 0). $$
It remains simple and varies continuously for small $\epsilon$. The fourth equation $(H+R\omega)L=UA+VF$ gives $L=O(\epsilon^2)$ because $U,V=O(\epsilon^2)$ and the coefficient tends to $(\sqrt7-1)/2>0$. The numerator of $|b(t)|$ therefore equals $(3-\sqrt7)(1-t)\epsilon+o(\epsilon)$ at fixed $t$, with derivative $-(3-\sqrt7)\epsilon+o(\epsilon)$ by direct differentiation of the weights. Hence
$$
 \left.\frac{d}{dt}\log|b(t)|\right|_{t=h}\ \longrightarrow\
 \frac{z\exp(-hz)}{3+\exp(-hz)}-\frac1{1-h}>0.
$$

The first term is the limiting Gibbs mean when the lower three weights all tend to 1. The second comes from the linear decay of the numerator toward the bath. The strict sign follows from $((1-h)z-1)\exp(-hz)>3$. For all sufficiently small positive $\epsilon$, a slightly larger $c<1$ therefore gives strict reversal. No coincident-energy system is used as an admissible example.


## 5. Additional exclusions for one-percent reversal

Assume $G\ge0.01$ as well as the hypotheses of the sign theorem. Then
$$
 h<0.08585,\qquad x_4>5.16,\qquad
 h<0.026\ \text{if }x_4\le6.                               \tag{9}
$$
These quantitative bounds still require only $m>0$. They need not be optimal.

To see this, write $D(t)=\log |b(t)|$ and let $N(t)=Z_t|b(t)|$. By the partial sums from Section 1,
$$ N(t)=(1-t)\int_0^z k(p)\exp((1-t)p)\,dp, $$
where $k$ takes the three positive values $A,F,RL$ on the successive intervals cut out by $0,x,y,z$. The log of the integral has nonnegative second derivative, the variance of $p$ under its normalized integrand. Similarly $(\log Z_t)''$ is the preparation variance of energy. Thus
$$ D''(t)\ge-\frac{1}{(1-t)^2}-\operatorname{Var}_t(x_i). $$
If $D'(t)<0$ for $t\ge T$ and $h<T$, integrate this bound backwards from $T$, then from $h$ to at most $T$. For every $h<c<1$,
$$ D(c)-D(h)\le\int_h^T(s-h)\left(\frac{1}{(1-s)^2}+\operatorname{Var}_s(x_i)\right)\,ds. \tag{10} $$
For $h\ge T$ the gain is already negative.

Two variance estimates suffice. First, $\operatorname{Var}_s(x_i)\le z^2/4$ by using $z/2$ as a center. Second, $\operatorname{Var}_s(x_i)\le C/s^2$ with $C=1.025$. Indeed take the squared deviation of $p=s x_i$ from $a=0.42$. For $p\ge0$ the maximum of $((p-a)^2-C)e^{-p}$ occurs at $p=a+d$ with $d=1+\sqrt{1+C}$ and equals $2d\exp(-a-d)$. The ground state contributes $a^2-C$. Since $a^2+6d\exp(-a-d)<C$, summing all four terms proves the estimate.

Take $T=\tau$. With $r=1-h/T$, the right side of (10) is bounded by
$$ \frac{(T-h)^2}{2(1-T)^2}+C\sum_{k=2}^\infty \frac{r^k}{k}, $$
using $\int_h^T(s-h)s^{-2}ds=-\log(1-r)-r$. At $h=0.08585$ this is less than $0.01005$ even replacing $\tau$ by its upper bracket. It decreases in $h$. The checker bounds the tail starting at $k=9$ by $r^9/[9(1-r)]$.

For the energy bounds, use the following choices of span cap $z_0$, start of monotonicity $T$ and preparation floor $h_0$.
$$
 (z_0,T,h_0)=(6,0.070423,0.026),\quad (5.16,0.05076,0).
$$
Each $T<\tau$ has $z_0<1/[T(1-T)]$ and $((1-T)z_0-1)\exp(-Tz_0)<3$. Thus $z\le z_0$ implies $z<z_-(T)$, allowing this $T$ in (10). For $h\ge h_0$ the upper bound
$$ \frac{(T-h_0)^2}{2}\left(\frac1{(1-T)^2}+\frac{z_0^2}4\right)<0.01005 $$
holds in both cases. The scalar checks are included in **evidence/constants.py**. Since $G\ge0.01$ requires $D(c)-D(h)\ge-\log(0.99)>0.01005$, this proves (9).

## 6. Finite examples and checks against prior evidence

All input decimals are exact. The inequalities in this table are independently reproducible lower bounds. The last column identifies the unique limiting triple for $m$.

| Case | $x_4$ | $h$ | $c$ | $m$ at least | $G$ at least | Triple |
|---|---:|---:|---:|---:|---:|---:|
| A | 6 | $10^{-10}$ | 0.053937605 | 0.00100000000991 | 0.00961653083384 | 234 |
| B | 6.03898 | $10^{-10}$ | 0.054762137 | 0.00100000001012 | 0.01000005104092 | 234 |
| C | 15.50513458252 | 0.05729682 | 0.089036028 | 0.00100000000975 | 0.01000003196324 | 134 |
| D | 6 | $10^{-10}$ | 0.054949462 | 0.00088968634852 | 0.01000015031112 | 234 |
| E | $1/[h(1-h)]$ | 0.09899157811385 | 0.098991578113851 | $4.999999999999\cdot10^{-37}$ | $1.99616368\cdot10^{-29}$ | 234 |
| F | 6 | 0.07042223501749 | 0.070422235017495 | $4.999999999999\cdot10^{-37}$ | $1.92478461\cdot10^{-28}$ | 234 |

A improves on the supplied small-span search values and misses the $G$ floor. D reaches that floor at the cost of the triplet margin. B and C meet the two margin floors but miss both additional constraints. E and F illustrate how close the positive-margin construction can come to each temperature limit. Their projections differ by far less than ordinary floating point precision at that scale.

For A–D take $x_2=10^{-11}$, $d_{12}=10^{-10}$, $d_{13}=1$. Use the following remaining inputs, with the one adjustment below for D.

| Case | $x_3$ | $d_{14}$ | $d_{23}$ | $d_{24}$ | $d_{34}$ |
|---|---:|---:|---:|---:|---:|
| A | 0.22461320877 | 1.010057953430 | 2.222099609375 | 1.011067769678 | 1.013849479375 |
| B | 0.22526409149 | 1.010029108437 | 2.222169799805 | 1.011038943686 | 1.013822552464 |
| C | 0.27202188492 | 1.008344326075 | 2.226685256958 | 1.009353679682 | 1.012276461799 |
| D | 0.21287128448 | 1.009416596916 | 2.218484802246 | 1.010314392088 | 1.012756494790 |

For D replace each listed $d_{i4}$ by $1+0.99995(d_{i4}-1)$. For E and F use the family of Section 4 with $\epsilon=10^{-18}$.

The high branch applies on 123, 124, 134, and the low branch on 234 in all six cases. Both residuals are verified positive on every triple. For example, A has $\lambda\simeq1.04840086$, $f\simeq(1,-0.752928,-0.309291,-0.000950688)$ and $b(h),b(c)$ about $-0.01579249125,-0.01594583486$. Its **inapplicable** low-branch margin on 124 is about 0.000998762, so requiring both residual margins to clear 0.001 would exclude this example.

As a separate control, the supplied rational example from Petkov, Proposition 4, gives $b(h)\simeq-0.175982141013$ and $b(c)\simeq-0.178135806517$ at $f_1=1$. The same checker verifies $m\ge0.00102316810763$ on the same branch pattern, with 124 limiting, and $G\ge0.01209002022505$. These reproduce the supplied behavior with the requested colder denominator. Its preparations and energy span miss both additional constraints. The obstruction above covers all eligible systems, going beyond varying preparations or one conductance at those parameters.

### How the finite examples were found

For A–D, the search used small positive $x_2,d_{12}$, fixed $d_{13}=1$, and varied $x_3,d_{23}$. This makes $f_3$ appreciably negative when $f_1=1$. Taking the last three couplings into level 4 nearly equal makes $f_4$ small. Its weight then decays rapidly with increasing inverse temperature, shrinking the partition function relatively faster than the slow-mode numerator over a short interval.

More precisely, at a proposed margin $m_0$ write $s=d_{14},\ t'=d_{24},\ r'=d_{34}$. For fixed energies and $d_{12},d_{23}$, the search solved three linear equations to place the margins of 124, 134 and 234 near $m_0$.
$$
\begin{aligned}
 (P+R/2)(t'-s)&=(1-P)(s-d_{12})+m_0P t',\\
 (Q+R/2)(r'-s)&=(1-Q)(s-1)+m_0s,\\
 Q(r'-t')&=m_0 P d_{23}.
\end{aligned}
$$
These equations assume the observed branches and maximizing rates. A floating point search varied the two free variables by progressively smaller steps, used a derivative zero to suggest $c$, and sometimes varied $x_4$ or bisected a parameter to look for $G=0.01$. The rounded inputs were then adjusted slightly and checked from scratch. Attempts at $x_4=6$ with $m\ge0.001$ fell short of $G=0.01$. This search gives no optimality or exclusion claim. E and F use the analytical construction directly.

### Independent reproduction

In a fresh directory containing the supplied evidence files, run

    python3 -B -S evidence/constants.py
    python3 -B -S evidence/verify.py

Use Python 3.8 or later with assertions enabled. No third-party packages, search results or external files are needed.

The second script encloses all Boltzmann factors by rational arithmetic. It divides the exponent magnitude by 32, uses alternating Taylor bounds through degrees 65 and 66, then squares the positive interval five times, rounding outwards on a grid of denominator $2^{256}$. The supplied rational control instead uses the exact unnormalized weights given in the question. The checker calculates both residuals and certifies the sign of $K-1$ on each triple from original rates. It compares the applicable residual after normalizing by the specified maximum.

For $\mathcal A=-M^T$ the similarity by $\operatorname{diag}(\sqrt q)$ is symmetric. Scalar Gaussian elimination of $\mathcal A-\lambda I$ in the order 2,3,4,1 has the same diagonal pivots as elimination after that similarity. For the symmetric matrix the number of negative pivots equals its negative inertia by triangular congruence. The script finds two positive endpoints with certified nonzero pivots and counts one and two negative pivots respectively. Since the smallest eigenvalue is zero and simple, the bracket contains just the first positive eigenvalue and it is simple. The first three pivots stay nonzero over the bracket. Thus $f_1=1$ and interval back substitution enclose the eigenvector, with additional checks of the weighted mean and eigen-equations. The script verifies $b(h),b(c)<0$ and computes $G$ with the colder magnitude in the denominator. Printed diagnostics are rounded, while the lower-bound assertions use exact arithmetic.
