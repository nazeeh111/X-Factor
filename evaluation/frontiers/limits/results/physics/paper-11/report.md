# A sharp hot-preparation obstruction and a short-span example

**Theorem.** Define $\rho>0$ by $e^{-1-\rho}=3\rho$ and set $h_*=\rho/(1+\rho)$. Then

$$
 0.09899157811385 < h_* < 0.09899157811386 .
$$

For every four-state process in the question with strictly positive applicable residuals, $|b(t)|$ is strictly decreasing on $h_*\le t<1$. Thus **the entire hot target is impossible**, even if one only asks for $m>0$ and $G>0$. This covers all positive conductances satisfying the strict triplet tests, all ordered energies and all $h<c<1$ with $h\ge 1/10$. No numerical search bound on a conductance or energy enters the result. The threshold is sharp for strict reversal with $m>0$. Section 4 constructs examples for every fixed $0<h<h_*$, without promising uniform positive margins there.

**With the requested margins**, Section 6 proves the stronger exclusion $G<0.01$ for $h\ge0.06374$, requiring only $m>0$. For comparison, a certified point at $h=0.05728$ attains both margins. Another does so at span 6.0391. At span exactly 6, I verify $m>0.001$ with $G>0.0096165274$. The one-percent question at span at most 6 remains open here.

The defining equation has just one positive solution by monotonicity. The rational bounds in this report, including $109/1000<\rho<1/9$, can be reproduced with the two commands below. They require standard Python 3, with assertions enabled, and no external files beyond the evidence directory.

```sh
python3 -B -S evidence/polynomial.py
python3 -B -S evidence/check.py
```

The key step is to bound how little of the slow vector can lie along the contrasts involving levels 3 and 4. These bounds compensate for the rapid temperature dependence of the partition function. The analytic reduction occupies Sections 1 and 2. Section 3 finishes with a finite coefficient check.

## 1. A restriction on the slow direction

Let $z=q_2, w=q_3, r=q_4$, so $1>z>w>r>0$. Write $P=1+z$, $T=P+w$, $Q=T+r$, $J=Q/T$. Write the conductances as

$$
 d_{12}=D,\quad d_{13}=A,\quad d_{23}=A+\delta,\quad
 d_{14}=C,\quad d_{24}=C+\beta,\quad d_{34}=C+\beta+\gamma .
$$

For any triple $i<j<k$ let $Z=q_j/q_i$, $R=q_k/q_i$, $s=d_{ij}$, $v=d_{ik}$, $\Delta=d_{jk}-v$. Dividing the two residuals by $q_i$ gives

$$ (1-Z)(s-v)+(Z+R/2)\Delta,\qquad Z\Delta. $$

In the high-$K$ branch, $s-v\le Z\Delta/(1+Z)$, so positivity forces $\Delta>0$. In the low-$K$ branch the reversed inequality together with $\Delta>0$ gives positivity of the first expression too. Hence both expressions are positive, including at a switch under the prescribed rule. We will use $\delta,\beta,\gamma>0$ and

$$
 A-D<\ell\delta,\qquad C-D<j\beta,\qquad C-A<k(\beta+\gamma),\qquad
 \ell=\frac{z+w/2}{1-z},\quad j=\frac{z+r/2}{1-z},\quad k=\frac{w+r/2}{1-w}.
 \tag{1}
$$

Here $\ell>j>k$. Consider $L=-M^\top$, i.e. $(Lf)_i=\sum_{a\ne i}q_a d_{ia}(f_i-f_a)$. It is self-adjoint in the $q$-weighted inner product. Constants form its kernel by the positive-edge quadratic form. An orthogonal basis of the orthogonal complement is

$$
 \phi_1=(z,-1,0,0)/P,\quad
 \phi_2=(w,w,-P,0)/T,\quad
 \phi_3=(r,r,r,-T)/Q .
$$

The cross terms $\langle\phi_i,L\phi_j\rangle_q$ for $ij=12,13,23$ respectively are

$$
 -\frac{zw}{P}(\delta+r\beta/T),\qquad -\frac{zr}{P}\beta,\qquad
 -\frac{rw}{T}(\beta+P\gamma).
$$

They are strictly negative. A minimum Rayleigh quotient on this three-dimensional space is attained with coefficients of one sign, since taking absolute values can only decrease the numerator and leaves the denominator unchanged. Mixed signs would strictly decrease it, and any zero coefficient with all others nonnegative and at least one positive contradicts that component of the eigen-equation. Thus the lowest eigenvalue there is simple (two independent eigenvectors would give a nonzero combination with a zero coefficient). We may write the slow left eigenvector in the form $f=\phi_1+u\phi_2+v\phi_3$ with $u,v>0$.

Set

$$
 U=Pu/T,\quad V=Tv/Q,\quad g=rV/T,\quad
 a_0=(z+wU)/P,\quad b_0=(1-wU)/P .
$$

Then $f=(F,-Y,-W,-V)$ where $F=a_0+g$, $Y=b_0-g$, $W=U-g$. In particular $F+Y=1$, $F+W=a_0+U>0$ and $F=zY+wW+rV$. No assumption on the signs of $Y,W$ is required. Define $s_0=U/a_0$ and $d=(1-z)/3$. We claim the following two lower bounds.

$$
 s_0>\frac{d}{z+wd},\qquad
 \frac{JV}{a_0}>\frac{2(1-z)(1-w)}{9(z+wd)} .
 \tag{2}
$$

### First bound

Put $H=Y-W=(1-TU)/P$. If $Lf=\lambda f$, subtracting row 2 from row 1 gives

$$
 \lambda=PD+wA+rC+w\delta H+r\beta(Y-V).
$$

Taking $(\text{row 1}+z\,\text{row 2})/P-\text{row 3}$ and eliminating $\lambda$ gives

$$
 T(A-D)U=T a_0\delta H+r\beta H(F+V)+r\gamma(V-W). \tag{3}
$$

In fact the latter row combination before elimination equals
$(TA+rC)u-(zT/P)\delta H-r[(z/P)\beta(Y-V)+(\beta+\gamma)(V-W)]=\lambda u$.

We show $a_0 H<\ell U$. It is automatic for $H\le0$. If $H>0$ and $V\ge W$, use (3) and (1). Otherwise $Y>W>V>0$. Elimination between rows 1 and 2 also gives

$$
 w(A-D)W+r(C-D)V=F[w\delta H+r\beta(Y-V)].
 \tag{4}
$$

To see this, subtract the constant conductance $D$ from all pairs in the eigen-equation, subtracting $QD$ from its eigenvalue since $\sum q_i f_i=0$. Multiply row 1 by $Y$, row 2 by $F$ and add, using $F+Y=1$. Now the left side of (4) is less than $\ell U(w\delta+r\beta)$ by (1), while the right side is at least $a_0 H(w\delta+r\beta)$.

Since $H=[1-(z+w)s_0]/(P-ws_0)$ and $P-ws_0=z/a_0>0$, this proves

$$
 s_0>\frac{1}{z+w+P\ell}
 =\frac{1-z}{2z+w(3-z)/2}
 \ \ge\ \frac{1-z}{3z+w(1-z)}=\frac{d}{z+wd}.
$$

The last comparison uses $z>w(1+z)/2$.

### Second bound

Subtract $C$ from all conductances instead. Rows 1 and 4, with signs chosen to have the same eigenvalue factor, give

$$
 (QC-\lambda)F=z(C-D)+w(C-A)(F+W),\qquad
 (QC-\lambda)V=z\beta(Y-V)+w(\beta+\gamma)(W-V).
$$

Multiply the first by $V$, substitute (1) as upper bounds, and equate the original product to the second times $F$. Using $zb_0+wU=a_0$, $Y-V=b_0-JV$, $W-V=U-JV$, we obtain

$$
 \beta\{Fa_0-V[J(z+w)F+zj+wk(a_0+U)]\}
 +w\gamma\{FU-V[JF+k(a_0+U)]\}<0.
$$

At least one brace is negative. Since $JF\ge a_0$ and $zj+wk(a_0+U)\le jTa_0$, it follows that

$$
 \frac{JV}{a_0}>
 \min\left\{\frac{1}{z+w+Tj},\ \frac{s_0}{1+k(1+s_0)}\right\}.
$$

Multiply by $z+wd$. The first entry becomes $(z+wd)(1-z)/(2z+w+Tr/2)\ge 2(1-z)/9$ since $T\le3$, $r<w<z$. In the increasing second entry replace $s_0$ by $s_*=d/(z+wd)$ for a lower bound. The resulting expression is

$$
 \frac{d(1-w)}{1+r/2+(w+r/2)s_*}\ \ge\ \frac{2d(1-w)}{3},
$$

because $ws_*\le d/(1+d)=(1-z)/(4-z)$ and $1+z/2+3(1-z)/(2(4-z))\le3/2$. This proves (2).

## 2. A scalar temperature inequality suffices

For $t<1$, every $\phi_i$ has a strictly negative projection on the Gibbs preparation at $t$. Indeed the weights relative to $q$ are strictly increasing with energy, and each contrast has weighted sum zero with positive entries below its one negative entry. Thus $b(t)<0$ in our orientation.

Set $n=1/t$, $p=tx_2$, $q=tx_3$, $y=tx_4$ (bare $q$ here is a scalar), $a=e^{-p}$, $b=e^{-q}$, $c=e^{-y}$. The letters $a,b,c$ in this calculation denote weights. The projection $b(t)$ is always written with its argument. Put

$$
 Z=1+a+b+c,\quad \mu=(pa+qb+yc)/Z,\quad
 D_2=(p-\mu)a+\mu z,\quad D_3=(q-\mu)b+\mu w,\quad E=(y-\mu)c>0.
$$

Differentiate the normalized projection. The identity $D_2+D_3=T\mu-E$ gives

$$
 tZ b'(t)=Y D_2+W D_3+V(E+\mu r)
 =b_0D_2+U D_3+JV E.
$$

The first two terms on the right, divided by $a_0$, are
$(1-ws_0)D_2/z+s_0 D_3$. As a linear expression in $s_0$ it is strictly increasing for $1<n\le 1+1/\rho$. Indeed $D_3-(w/z)D_2$ has the sign of

$$
 p+\frac{q-p}{1-\exp(-(n-1)(q-p))}-\mu
 \ \ge\ \frac{p+q}{2}+\frac{1}{n-1}-\mu.
$$

The inequality follows from $\tanh x\le x$ for $x\ge0$. For $l=(p+q)/2+\rho$,

$$
 Z(\mu-l)=-l-\rho(a+b)-(q-p)(a-b)/2+(y-l)c
 \le -(1/2-\rho)(p+q)-3\rho+e^{-1-\rho}<0
$$

by $a+b\ge 2-p-q$ and $\max_y (y-l)e^{-y}=e^{-1-l}$. Hence (2) gives

$$
 \frac{(z+wd)tZ b'(t)}{a_0(1-z)}
 >
 \mathcal F:=\frac{D_2}{1-z}+\frac{D_3}{3}+\frac{2(1-w)}9 E .
 \tag{5}
$$

## 3. Positivity of the scalar expression

If $p\ge 1/2$, then $Z(\mu-p)\le -p+2e^{-1-p}<0$. Both $D_2,D_3$ are positive. Otherwise $1/2<a<1$. Write $1+1/\rho=10+\kappa$ where $0<\kappa<1$. Then
$$
 z=a^n\ge a^{10+\kappa}\ge a^{10}-\kappa a^9(1-a)=:\zeta>0
$$
by $a^\kappa\ge1+\kappa\log a\ge1-\kappa(1-a)/a$. Put $S=1+a+\cdots+a^9+\kappa a^9$, so $1-\zeta=(1-a)S$. Since the derivative of $D_2/(1-z)$ with respect to $z$ is $[pa+\mu(1-a)]/(1-z)^2>0$, replace $z$ by $\zeta$ for a lower bound. The expression is affine in $w\in[0,b]$, so it suffices to use $w=0,b$.

Set $N=1+a+b$, $X=pa$, $Y_*=qb$, $M_*=X+Y_*$. Then $E=N\mu-M_*$. At the substituted values, $9\mathcal F=\mathcal D-\mu\mathcal C$, with

$$
 \mathcal D=\left(\frac9{1-\zeta}-2(1-w)\right)X+(1+2w)Y_*,
 \quad
 \mathcal C=9\frac{a-\zeta}{1-\zeta}+3(b-w)-2(1-w)N .
$$

Here $\mathcal C>0$. Indeed $(a-\zeta)/(1-\zeta)=1-1/S>a/(1+a)$, so $\mathcal C>9a/(1+a)-2-2a+b+w(2a+2b-1)\ge0$ for $1/2\le a\le1$.

For $L=\mathcal D/\mathcal C>0$, the condition $\mu<L$ follows if $NL-M_*>e^{-1-L}$, since $(y-L)e^{-y}\le e^{-1-L}$. Use $e^{-1-L}=3\rho e^{\rho-L}\le 3\rho/(1+L-\rho)$ from $e^x\ge 1+x$. It suffices to check

$$
 \mathcal H=N\mathcal D-\mathcal C M_*>0,\qquad
 \mathcal H[(1-\rho)\mathcal C+\mathcal D]-3\rho\mathcal C^2>0.
 \tag{6}
$$

The bounds
$$
 X\ge X_0=2a(1-a)/(1+a),\qquad
 0\le Y_*\le 279/1000+(28/100)b
$$
follow from $-\log a\ge 2(1-a)/(1+a)$ and $\max_q(q-.28)e^{-q}=e^{-1.28}<.279$. The checker bounds the needed exponentials from the positive series through order 24 with a geometric upper bound on the remainder. It also brackets $\rho$ by bisection of $3\rho e^{1+\rho}=1$.

Both $\mathcal D$ and $\mathcal H$ increase in $X$ (the latter coefficient is $9(1+b+\zeta)/(1-\zeta)-3(b-w)>0$). At $X=X_0$ check only the two endpoints for $Y_*$. The first expression in (6) is affine there. Once positive, its product with $(1-\rho)\mathcal C+\mathcal D$ is increasing if the slope of $\mathcal H$ in $Y_*$ is nonnegative, and concave otherwise. Thus endpoints suffice for (6), after which increasing $X$ preserves both inequalities.

**Finite polynomial certificate.** The script `evidence/polynomial.py` checks (6) over a box containing all the parameters used in this step. At each of the four endpoint pairs $(w,Y_*)$, put $B=1000(1+a)\rho S$. Multiply the left sides of (6) by $B$ and $B^2$, respectively, at $X=X_0$. Both results are polynomials since $\rho S=\rho(1+a+\cdots+a^9)+(1-9\rho)a^9$. For example,

$$
 B\mathcal D=18000\rho a-4000(1-w)a(1-a)\rho S+(1+2w)Y_*B.
$$

For each polynomial of degrees $(i,j,k)$ in the three variables, make the substitutions

$$
 a=\frac{1/2+u}{1+u},\qquad b=\frac{v}{1+v},\qquad
 \rho=\frac{109/1000+s/9}{1+s}
$$

and clear the denominator by $(1+u)^i(1+v)^j(1+s)^k$. All coefficients are nonnegative, with strictly positive constant term, by exact integer and rational arithmetic. For clarity, the expansion replaces a monomial factor $a^d$ by $(1/2+u)^d(1+u)^{i-d}$ and likewise in the other variables. This proves positivity on the full open box, with no grid or numerical tolerance. The numbers of positive coefficients for the two polynomials are respectively $(48,276),(48,276),(48,456),(72,460)$, taking $w=0$ before $w=b$ and the low endpoint of $Y_*$ before the high endpoint in each case.

Equations (6) and (5) now give $b'(t)>0$ in the chosen orientation. As $b(t)<0$, this proves the obstruction.

The earlier exclusion in the question covered a particular conductance segment of the supplied Petkov example. The proof here uses no such family restriction. A direct optimization at $h=0.10$ had only produced negative gains approaching zero as the two temperatures approached each other. That failed search was a prompt to examine the slow direction and does not enter the proof.

## 4. Sharpness for strict reversal

Fix $0<h<h_*$, set $\Lambda=(1+\rho)/h$ and take a small positive $\varepsilon$. Use

$$
 x=(0,\varepsilon^2,\varepsilon,\Lambda),\qquad
 (d_{12},d_{13},d_{14},d_{23},d_{24},d_{34})
 =(1/2,1,1,2,1+2\varepsilon^2,1+3\varepsilon^2).
$$

All four low-branch residuals are positive. For the high branches the three inequalities in (1) are strict for small $\varepsilon$ because $\ell\to\infty$, $j\beta\to2+e^{-\Lambda}$ and $C-A=0$. For 234, $d_{23}>d_{24}$ and $d_{34}>d_{24}$ suffice. In particular every applicable test fails strictly, though the least margin tends to zero.

At $\varepsilon=0$ the three lower energies coincide. On the subspace of vectors supported on those states with sum zero, $L$ in the operator notation of Section 1 acts as the three-vertex Laplacian with edge weights $1/2,1,2$ plus $rI$, where $r=e^{-\Lambda}$. Its two rates are $r+(7\pm\sqrt7)/2$ by direct expansion. The remaining contrast with state 4 has rate $3+r$. Thus the slow rate is isolated and simple, and the limiting slow vector with $f_1-f_2=1$ has $V=0$, $W=(\sqrt7-2)/3=:W_0>0$ (substitute into the first row difference from Section 1). Continuity follows from simplicity and the nonzero normalization, or by solving a nonsingular minor near this limit. The row 4 equation in Section 1 then gives $V=O(\varepsilon^2)$ since $QC-\lambda$ stays bounded away from zero.

For each fixed $t<1$, using stationarity to subtract the bath weights from the numerator gives

$$
 \lim_{\varepsilon\downarrow0}\frac{|b(t)|}{\varepsilon}
 =W_0\frac{1-t}{3+e^{-t\Lambda}} .
$$

The logarithmic derivative of the right side at $h$ is $-1/(1-h)+\Lambda/(3e^{h\Lambda}+1)=-1/(1-h)+\rho/h>0$. Choose a fixed $c>h$ sufficiently close to $h$ that the limiting expression increases strictly from $h$ to $c$. The same strict comparison holds for all sufficiently small positive $\varepsilon$. This proves sharpness without using any inadmissible coincident energies for the actual examples.

## 5. Certified examples and margins

### A simple span-6 example

All decimals specifying the example are exact. In lexicographic order take

- energies `0 .000001 .225 6`
- conductances `.000001 1 1.01 2.225 1.011012 1.0138`
- preparations `h=.0000001`, `c=.054`.

The applicable-branch margin exceeds **0.00100056873895077** and the relative gain exceeds **0.00961115738274868**. Both residuals are positive for every triple. In fact both exceed 0.001 after normalization. Thus this improves on the supplied short-span numerical observation and meets the intermediate short-span criterion. It falls short of a 0.01 gain.

| Triple | K (approx.) | High-K residual / scale | Low-K residual / scale |
|---|---:|---:|---:|
|123|1612499.69|0.770377830|0.550561797|
|124|1010506.00|0.001001218|0.001000977|
|134|1.01168714|0.001014092|0.003004318|
|234|0.45494374|0.110933772|0.001000568|

The first three use the high-K branch and 234 uses the low-K branch. None straddles 1. With the normalization f1 = 1, the slow decay rate is about 1.048294134, the other three entries of f are approximately −0.752728154, −0.309662134, −0.000953288, and the two b values are in
`(-.015835894486723,-.015835894486722)` and
`(-.015989572787264,-.015989572787263)`.
The high fourth state contributes little to the numerator but a rapidly changing weight to the denominator. This is a comparison of slow modes only.

### Additional points

Each row below specifies a separate process. The last two columns are strict lower bounds, rounded down. All input numbers are exact, including the powers of ten. In every row $x_1=0$. The separate table gives the six conductances in lexicographic order.

| Point | $x_2$ | $x_3$ | $x_4$ | $h$ | $c$ | $m$ exceeds | $G$ exceeds |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 1e−7 | .272 | 15.5 | .05728 | .089 | .00100058382835 | .01000974094146 |
| B | 1e−8 | .22528 | 6.0391 | 1e−8 | .05478 | .00100005271625 | .01000102450477 |
| C | 1e−10 | .22461319 | 6 | 1e−10 | .0539376 | .00100000066764 | .00961652742182 |
| D | 1e−20 | 1e−10 | 11.212 | .09899 | .0989915 | 4.9999999994e−21 | 1.545224e−11 |
| E | 1e−10 | .22818271 | 6 | 1e−10 | .0536264 | .00103500638478 | .00950022261813 |

| Point | $d_{12}$ | $d_{13}$ | $d_{14}$ | $d_{23}$ | $d_{24}$ | $d_{34}$ |
|---|---:|---:|---:|---:|---:|---:|
| A | 1e−6 | 1 | 1.0083 | 2.226 | 1.009310 | 1.012234 |
| B | 1e−6 | 1 | 1.0100283 | 2.22217 | 1.0110382 | 1.013822 |
| C | 1e−10 | 1 | 1.01005795 | 2.2220992 | 1.011067767 | 1.01384948 |
| D | .5 | 1 | 1 | 2 | 1.00000000000000000002 | 1.00000000000000000003 |
| E | 1e−10 | 1 | 1.01025578 | 2.2232051 | 1.01130119 | 1.01419201 |

A and B attain the two numerical margins while missing both extra constraints. C and E illustrate the tradeoff at span 6. D illustrates strict reversal close to the sharp threshold, with very small margins. All use the high branch for 123, 124 and 134 and the low branch for 234. Both residuals are strictly positive for every triple. For B and C the inapplicable low branch on 124 falls below .001 after normalization. The near-switch case 134 for D has $K-1>1.499999\times10^{-20}$ by the enclosures. There is no assumption of optimality for any finite example.

### Interval verification

Run `python3 -B -S evidence/check.py` in a directory with the supplied evidence subdirectory. It uses only standard Python 3. The independent control calculation on the supplied rational example gives m between .00102316 and .00102318 and G between .0120900 and .0120901, with b values near −.175982141 and −.178135807 as expected. It uses the exact rational preparation weights there.

For all new points, every exponential exp(−x) is bounded by reciprocating the positive series for exp(x) through degree 150 with a tail bounded above by its first omitted term times 1/(1−x/152). This is valid for the nonnegative arguments used. All other interval calculations use integer endpoints in units of 10^−52, with outward rounding. The checker forms A = −M transposed, whose off-diagonal row i column j is −q_j d_ij. Its row sums vanish, so det(A−sI) has the known root 0. Sign changes in disjoint positive intervals establish three further roots. The brackets are $(1,2),(2.5,3),(4,5)$ for the simple span-6 example, $(.5,1.5),(2.5,3),(4,5)$ for A, B, C and E, and $(2,2.5),(3,3.5),(4,5)$ for D. Degree four then gives simplicity and ordering. The first positive bracket is refined by 88 certified bisections. The bottom three rows of A−sI determine the vector after fixing f1, since the interval determinant of their last three columns excludes zero. Cramer's rule encloses its remaining entries. At the true root the remaining equation follows by singularity. The checker evaluates both projections with their separate partition functions, uses |b(c)| as denominator and reconstructs a,b,d directly from the original rates for both normalized residuals. Each K interval is on just one side of 1.

For discovery I used floating point differential evolution with a symmetric eigensolve in the contrast basis. In each triple I treated the largest-index pair conductance as bounded below by the two affine residual tests on their respective branches. I optimized the gain with a margin floor and rounded promising points. The search repeatedly approached $x_2,d_{12},h\to0$ for the short-span target and I did not find the requested .01 gain there under the .001 floor. Point D was constructed from the limiting mechanism in Section 4. The verification is independent of the search or its floating point accuracy. The fixed energies and conductances above differ from the previously excluded family.


## 6. A stronger bound when a one-percent gain is required

**Quantitative corollary.** Under the same strict triplet assumptions, $G<0.01$ whenever $h\ge 0.06374$. This number is a sufficient cutoff for the one-percent criterion. The sharp threshold in the theorem was for any strict reversal.

Here are the modifications to the proof, independently optional for the main theorem. Take $1/16\le t\le h_*$ and set $g_t=t/(1-t)$, $R_0=11/100$, $\Delta=R_0-g_t>0$. I will prove

$$
 t\frac{d}{dt}\log |b(t)| < R_0-\frac{t}{1-t}.
 \tag{7}
$$

Use the notation of Sections 2 and 3, with $\mu'=\mu-\Delta$. Replace $D_2,D_3$ by $D_2',D_3'$ formed using $\mu'$ but keep $E=(y-\mu)c$ unchanged. Directly,

$$
 tZ b'(t)-\Delta Z b(t)
 = b_0D_2'+U D_3'+V\left[JE+\Delta\left(c-\frac rT(1+a+b)\right)\right].
$$

The last correction is positive since $c/r$ exceeds each of $1,a/z,b/w$. The slope argument in Section 2 holds for the primed quantities since $\mu'<(p+q)/2+g_t$. Also, in (2) we can improve the constant $2/9$ to $6/25$ if $b\le1/2$. In fact then $w=b^n\le 1/1024$. In the proof of (2), $2z+w+Tr/2\le z(4+w/2)$ by $T\le 2+w$, and $1+r/2+(w+r/2)s_*\le 1+1/2048+3/8<25/18$ by $ws_*\le 1/4$. These imply the claimed improvement for both entries of the minimum.

Thus to prove (7) it suffices to establish

$$
 \frac{D_2'}{1-z}+\frac{D_3'}3+K_0(1-w)E>0,
 \qquad
 K_0=\begin{cases}6/25& b\le1/2,\\ 2/9& b>1/2.\end{cases}
$$

If $\mu'\le p$ this is immediate, including the earlier case $p\ge1/2$. Otherwise $\mu'>0$ so the reduction to a lower bound on $z$ still applies. Partition $10\le n\le16$ into $k\le n\le k+1$ for $k=10,\ldots,15$ (the actual $n$ is at least $1+1/\rho$). Use $\kappa=n-k=1/g_t-(k-1)$ and $S=1+a+\cdots+a^{k-1}+\kappa a^{k-1}$, so $z\ge\zeta=1-(1-a)S>0$ as before. Write $f_0=9K_0$ and $A_*=9(1-1/S)+3(b-w)$. The new scalar expression times 9 after replacing $z$ is $\mathcal D-\mu\mathcal C$ with

$$
 \mathcal C=A_*-f_0(1-w)N,
 \qquad
 \mathcal D=\left[\frac9{1-\zeta}-f_0(1-w)\right] X
 +[3-f_0(1-w)]Y_*+\Delta A_* .
$$

These are affine in $w$, so again check $0,b$. Always $\mathcal D>0$. If $\mathcal C\le0$ the desired sign is immediate. Otherwise use (6) with $\rho$ there replaced by $R_0$ since $e^{-1-R_0}<3R_0$. The same endpoint reasoning works since $\mathcal D$ increases in both $X$ and $Y_*$ and the coefficient of $X$ in $\mathcal H$ is unchanged in form. For $b\ge1/2$ use the upper endpoint $Y_*=.502-.31 b$ from $(q+.31)e^{-q}\le e^{-.69}<.502$. For $b\le1/2$ keep the previous upper endpoint.

The rate check in `evidence/polynomial.py` uses the same coefficient method as Section 3. The three variables now range over $a\in(1/2,1)$, the two half intervals for $b$, and $1/k\le g_t\le \min(1/(k-1),11/100)$. In the code, `S` in the rate calculation is $g_t S$ and the common scale for $\mathcal C,\mathcal D,\mathcal H$ is $100000(1+a)g_t S$. The second test in (6) is further multiplied by 100 to clear the denominator of $R_0$. The implementation uses $(l+hu)/(d(1+u))$ for any interval $[l/d,h/d]$, with the same nonnegative coefficient argument. It checks positive coefficients at power zero in the first variable for each combination of extreme powers in the other two, so closed interval endpoints for $b,g_t$ are covered too. All 96 polynomial checks pass. This gives $tZ b'(t)-\Delta Z b(t)>0$, hence (7) since $b(t)<0$.

Finally let $t_0=R_0/(1+R_0)=11/111>h_*$. For $0.06374\le h<h_*$ integrate (7) up to the smaller of the colder preparation and $h_*$. Any further increase in $t$ decreases $|b(t)|$ by the theorem. Extending the upper-bound integral to $t_0$ only increases it, as the integrand is positive there up to $t_0$. Consequently

$$
 1-G\ge (h/t_0)^{11/100}\frac{1-h}{1-t_0}
 \ge (0.06374/t_0)^{11/100}\frac{1-0.06374}{1-t_0}>0.99.
$$

The middle inequality is monotonicity on $h<t_0$ and the last is checked by raising to the hundredth power in rational arithmetic. For $h\ge h_*$ the stronger main theorem already applies.
