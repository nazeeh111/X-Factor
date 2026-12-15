# Two simple crossings of the four-times-spin line

For the stated dimensionless beam with taper $3/5$ and hub radius $1/8$, exactly two speeds in $0<s\le20$ have a frequency $\mu=4s$. Each has a one-dimensional nullspace. The open enclosures have exact decimal endpoints and width $10^{-12}$.

| Crossing | Lower endpoint | Upper endpoint |
|---|---:|---:|
| 1 | 1.033632282409 | 1.033632282410 |
| 2 | 5.680851854246 | 5.680851854247 |

All four interval endpoints and 20 are free of crossings. At each of those speeds a polynomial trial space gives a lower bound on the count. A second finite matrix gives an upper bound by controlling the omitted curvatures. The bounds agree. No conclusion uses an unverified floating-point sign.

## Why inertia counts speeds

Write $Vf(x)=\int_0^x f(y)\,dy$ and $U=V^2$. Taking $f=u''$ identifies the stated clamped space bijectively with real $L^2(0,1)$, since $u=Uf$ and $u'=Vf$ by the one-dimensional Sobolev fundamental theorem. There is no restriction at the right end in this representation. Write $D,B,R,M$ for the symmetric bilinear forms whose quadratic values are

$$
D(f)=\|f\|_2^2,\qquad B(f)=\int a^3 f^2,\qquad
R(f)=\int T(Vf)^2,\qquad M(f)=\int a(Uf)^2.
$$

Unmarked integrals run over the unit interval. Here $2/5\le a=1-3x/5\le1$ and
$T=(31-10x-37x^2+16x^3)/80\ge0$ by the specified integral. In particular $B$ is an equivalent Hilbert inner product. With $s>0$, setting $\mu=4s$ asks for the kernel of the bilinear form
$Q_s=B+s^2R-16s^2M$.

In the $B$ inner product let $J$ represent $16M-R$. Explicitly,
$Jf=a^{-3}\big(16U^*(aUf)-V^*(TVf)\big)$, with ordinary $L^2$ adjoints. This is self-adjoint in $B$ and compact since $V$ has a square-integrable kernel and all multipliers here are bounded. Thus a speed $s$ corresponds bijectively to a positive eigenvalue $1/s^2$ of $J$, with exactly the same kernel dimension.

For a form $F$, let $n_-(F)$ and $n_{\le0}(F)$ be the largest dimensions on which the quadratic form is respectively negative on all nonzero vectors or nonpositive. Then

$$
n_-(Q_s)=\#\{\text{crossings in }(0,s)\},\qquad
n_{\le0}(Q_s)=\#\{\text{crossings in }(0,s]\},
$$

counting kernel dimensions.

For $c=1/s^2>0$, split off the $B$-orthogonal eigenvectors of $J$ with eigenvalues at least $c$. This leaves a space where the Rayleigh quotient is strictly less than $c$.

To see this directly, whenever the supremum on the remaining unit sphere is at least $c$, take a maximizing sequence. By weak sequential compactness of the closed unit ball in Hilbert space, a subsequence converges weakly to some $g$. Compactness gives strong convergence of its images to $Jg$. Thus $B(Jg,g)$ equals the positive supremum. Its attainment forces $B(g,g)=1$ by rescaling, and varying the Rayleigh quotient gives an eigenvector. Its orthogonal complement stays invariant. Infinitely many such steps would give orthonormal vectors whose images have pairwise distances at least $\sqrt{2}c$, contradicting compactness.

Now $Q_s(f)=B((I-s^2J)f,f)$ is negative on the span for eigenvalues above $c$, zero for those equal to $c$, and positive on the remaining space. Projection onto the negative span is injective on any negative subspace. Projection onto the negative and zero spans together is injective on any nonpositive subspace. This proves both formulas.

## A bound for omitted curvatures

Let $P_j$ denote the space of polynomials of degree **less than** $j$, with ordinary $L^2$ orthogonal projection $\Pi_j$. In particular $P_0=\{0\}$. For $h\perp P_j$, $j\ge2$, the estimate used below is

$$
M(h)\le \|Uh\|_2^2\le \delta_j^2\|h\|_2^2,\qquad
\delta_j=\frac{1}{(2j-1)(2j-3)}.
$$

For a proof take the shifted Legendre polynomials
$L_d=(d!)^{-1}(d/dx)^d[x^d(x-1)^d]$.
Integration by parts gives orthogonality to $P_d$ and
$\|L_d\|^2=\binom{2d}{d}\int x^d(1-x)^d\,dx=1/(2d+1)$.
Their leading coefficients are $\binom{2d}{d}$, and $L_d(1)=1$.
For $d\ge1$, $VL_d$ is orthogonal to $P_{d-1}$ since $V^*g(x)=\int_x^1g$ raises polynomial degree by at most one. It is orthogonal to $L_d$ by integrating the derivative of $(VL_d)^2/2$. Its leading coefficient and value zero at 1 therefore give

$$
VL_d=(L_{d+1}-L_{d-1})/[2(2d+1)].
$$

In the orthonormal basis $\sqrt{2d+1}\,L_d$ this is a sum of two weighted shifts. For $d\ge j\ge1$, both weights have absolute value at most $1/[2(2j-1)]$, as their denominators are $2\sqrt{(2d+1)(2d+1\pm2)}$. By the triangle inequality and polynomial density, $V$ maps $P_j^\perp$ into $P_{j-1}^\perp$ with norm at most $1/(2j-1)$. Applying this twice proves the estimate.

## A finite upper bound on the continuum count

Use $K=20,\ N=K+5=25,\ \alpha=4/125$. Put

$$
G=B+s^2R-\alpha D,\qquad H=\alpha D-16s^2M,\qquad Q_s=G+H .
$$

We have $G\ge\alpha D$ since $a^3\ge2\alpha$, and
$16s^2\delta_K^2\le6400/(39\cdot37)^2<\alpha$.

Given arbitrary $f$, put $p=\Pi_N f,\ z=f-p,\ b=\Pi_K f$.
For every $y\in P_K$, $G(y,z)=M(y,z)=0$. Indeed the polynomials
$(a^3-\alpha)y+s^2V^*(TVy)$ and $U^*(aUy)$ belong to $P_N$, since $V^*(TVy)$ increases the degree by at most $1+3+1$ and $U^*(aUy)$ by at most $2+1+2$. This is why the two finite dimensions differ by five. In particular $M(b,z)=0$, so

$$
 M(f)-M(p)=M(f-b)-M(p-b)
 \le \delta_K^2\|f-b\|_2^2
 \le \delta_K^2\|f-y\|_2^2 .
$$

Completing the square and using $G(y,z)=0$ yields, for every such $y$,

$$
\begin{aligned}
 Q_s(f)-[-G(y)+2G(y,p)+H(p)]
 &= G(f-y)+\alpha\|z\|_2^2-16s^2[M(f)-M(p)]\\
 &\ge (\alpha-16s^2\delta_K^2)\|f-y\|_2^2+\alpha\|z\|_2^2 .
\end{aligned}
$$

For a form, subscripts below denote the dimensions of the two polynomial spaces used in its matrix. The bracket has matrix

$$
 W=\begin{pmatrix}
 -G_{KK}&G_{KN}\\ G_{NK}&H_{NN}
 \end{pmatrix}.
$$

Maximizing the bracket in $y$ gives the quadratic form with matrix
$L=H_{NN}+G_{NK}G_{KK}^{-1}G_{KN}$.
The same completion of squares makes $W$ congruent to
$\operatorname{diag}(-G_{KK},L)$. We have $Q_s(f)\ge L(p)+\alpha\|z\|_2^2$.
Thus projection $f\mapsto p$ is injective on every nonpositive subspace of $Q_s$ and maps it to a nonpositive subspace of $L$. Restricting $Q_s$ to $P_N$ supplies the other side. Together,

$$
 n_-((Q_s)_{NN})\ \le\ n_-(Q_s)\ \le\ n_{\le0}(Q_s)
 \le\ n_{\le0}(W)-K .
$$

This argument does not require a sign assumption on $16M-R$.

## Exact sign check and replay

Run the following from the directory containing the supplied evidence folder. It uses only Python 3 standard-library fractions and integers.

    python3 -B -S evidence/solve.py

Both matrices use the ordered basis $1,x,\ldots$ for curvature. Entries follow from $Vx^i=x^{i+1}/(i+1)$, $Ux^i=x^{i+2}/[(i+1)(i+2)]$ and $\int x^d=1/(d+1)$. Each decimal speed is parsed directly as a rational. At each step the nonzero leading scalar pivot $d$ of a block with remaining column $v$ and submatrix $C$ is split off by a square completion, leaving $C-vv^{\mathsf T}/d$. Hence the pivot signs give inertia. The script aborts on zero pivot and all operations determining signs are exact. It found the following counts.

| Speed | Negative pivots of $(Q_s)_{NN}$ | Negative pivots of $W$ | Zero pivots |
|---:|---:|---:|---:|
| 1.033632282409 | 0 | 20 | 0 |
| 1.033632282410 | 1 | 21 | 0 |
| 5.680851854246 | 1 | 21 | 0 |
| 5.680851854247 | 2 | 22 | 0 |
| 20 | 2 | 22 | 0 |

Subtracting $K=20$ from the third column gives the second column at every test speed. The continuum counts below and through each test speed therefore agree, excluding equality there. The count increases by one inside each quoted interval and nowhere else through 20. This gives simplicity as well as existence and exclusion.

The script also demonstrates a limit of a smaller test. With $K=15,\ N=20$ at $s=5.680851854246$, the two bounds are 1 and 2. That check is inconclusive even though the restricted form has exactly one negative pivot. The increased dimensions above close this gap.

### Separate arithmetic check

The following optional replay uses Python 3.9 or later. It gives the same five pairs of continuum bounds.

    python3 -B -S evidence/audit.py

This implementation takes $K=21,\ N=26,\ \alpha=1/40$, again satisfying $16\cdot400\delta_K^2<\alpha\le4/125$. It uses curvatures $f_i=(i+1)(i+2)(1-x)^i$, with explicitly clamped primitives

$$
Vf_i=(i+2)[1-(1-x)^{i+1}],\qquad Uf_i=(i+2)x-1+(1-x)^{i+2}.
$$

It evaluates $T$ from the defining quadratic integrand by exact Simpson integration. Every matrix integrand has degree at most $2N+3$. Rational integration of Lagrange cardinal polynomials at equally spaced nodes gives a quadrature checked on **every** monomial through that degree. The code clears common positive denominators and puts the two blocks of $W$ in reverse order for elimination. Its integer step with leading entry $d$, column $v$, trailing block $C$ and previous pivot $e$ (initially 1) replaces the block by $(dC-vv^{\mathsf T})/e$, checking each division. If the current matrix is $e$ times the ordinary Schur complement, the true pivot is $d/e$ and this update is $d$ times the next Schur complement. Induction thus justifies the signs counted here.

The earlier discrete example uses a different taper, hub and frequency ratio. The present count uses only the stated ideal weak model and makes no equipment prediction.
