# Fourfold crossings of the ideal tapered beam

**Result.** Exactly two speeds in $(0,20]$ give a frequency $\mu=4s$. Both have nullspace dimension one.

| Crossing | Strict lower bound | Strict upper bound |
|---|---:|---:|
| First | 1.033632282409 | 1.033632282410 |
| Second | 5.680851854246 | 5.680851854247 |

All endpoints are exact rationals. The widths are $10^{-12}$. In particular 20 is excluded. This result concerns the stated ideal weak problem with $a=1-3x/5$ and hub radius $1/8$. It makes no equipment prediction. The earlier degree-15 observation involved different parameters and supplies no premise here.

The key to the proof is to bound the dimension of **every** continuum nonpositive subspace. The curvature is split by ordinary polynomial projection. A second projection, in a different weight, controls the bending energy. Only five tail coefficients can couple to the retained curvatures in the other terms.

## Continuum counting principle

Let $Y=L^2(0,1;\mathbb R)$, $(If)(x)=\int_0^x f(t)\,dt$, and $y=u''$.
Then $u=I^2y$ bijects $Y$ with the given clamped space, by the fundamental theorem for Sobolev functions in one dimension. No condition on the free end is added. Define quadratic forms, also denoting their polarizations by the same letters,

$$
 A(y)=\int a^3y^2,\quad G(y)=\int T(Iy)^2,\quad M(y)=\int a(I^2y)^2,\quad
 F_s=A+s^2(G-16M).
$$

Unmarked integrals use Lebesgue measure on $[0,1]$, and $\|\cdot\|$ denotes the ordinary $L^2$ norm. The crossing condition for $s>0$ is exactly the existence of nonzero $y$ with $F_s(y,w)=0$ for every $w\in Y$.

Use $A$ as the inner product, equivalent to the ordinary one since $8/125\le a^3\le 1$. The symmetric form $16M-G$ is represented in this inner product by a compact self-adjoint operator $K$. Indeed, $I$ has a square-integrable kernel, hence is compact, the weights are bounded, and converting the ordinary Riesz representative to the $A$-representative just multiplies by $a^{-3}$.
Since $F_s(y,w)=A((\mathrm{Id}-s^2K)y,w)$, the compact self-adjoint spectral theorem shows that the crossings are precisely $s=1/\sqrt{\lambda}$ for positive eigenvalues of $K$, with multiplicity equal to eigenspace dimension. In particular the maximal dimensions of negative definite and nonpositive subspaces of $F_s$ respectively count crossings in $(0,s)$ and $(0,s]$. Indeed the relevant eigenvectors for $\lambda>s^{-2}$ or $\lambda\ge s^{-2}$ give such subspaces, and a larger subspace would meet the orthogonal complement, where the corresponding strict or weak sign is impossible. Both counts are finite.

## Two direct bounds

For $0\le t\le x\le1$, one has $x-t\le x(1-t)$ and $(1-t)^{2/3}\le1-2t/3\le a(t)$ by concavity. Thus weighted Cauchy–Schwarz gives

$$
 |u(x)|^2 \le A(y)\int_0^x (x-t)^2/a(t)^3\,dt\le x^3 A(y),
 \qquad M(y)\le(13/100)A(y).
$$

Since $T>0$ on $[0,1)$, $G$ is strictly positive on nonzero vectors. So there is no crossing through $s=5/\sqrt{52}>0.5$.

At $s=10$, on the ordered curvature basis $1,x$, direct polynomial integration with
$T=31/80-x/8-37x^2/80+x^3/5$ gives

$$
 F_{10}\big|_{\operatorname{span}\{1,x\}}=
 \begin{pmatrix}-35719/1000 & -11968357/1260000 \\
 -11968357/1260000 & -64579/25200\end{pmatrix},
 \qquad \det=2080360683551/1587600000000>0.
$$

Negative definiteness yields **at least two continuum crossings counted with multiplicity strictly before 10**. These bounds use exact signs and are independent of the earlier discretization with other parameters.

## Proof of the two-sided certificate

Write $H=G-16M$, $m=8/125$, $r=a^3-m$, and let $P_j$ denote polynomials of degree at most $j$. Take $n=20$ for the certificate. Denote ordinary $L^2$ projection onto $P_{n-1}$ by $P$ and write

$$
 y=p+q,\qquad p=Py,\qquad q=(1-P)y.
$$

### 1. Tail bound

The shifted Legendre polynomials

$$
 L_k(x)=\frac{1}{k!}\frac{d^k}{dx^k}\{x^k(x-1)^k\}
       =\sum_{j=0}^k(-1)^{k-j}{k\choose j}{k+j\choose j}x^j
$$

have squared norms $1/(2k+1)$. Indeed integration by parts $k$ times gives orthogonality to lower degrees and squared norm ${2k\choose k}\int x^k(1-x)^k\,dx=1/(2k+1)$. They are complete by density of polynomials. For $k\ge1$,

$$
 IL_k=\frac{L_{k+1}-L_{k-1}}{2(2k+1)}.
$$

To see this, $I^*f(t)=\int_t^1f(x)\,dx$ raises polynomial degree by one, so $IL_k$ is orthogonal to degrees below $k-1$. It is orthogonal to $L_k$ by integrating the derivative of $(IL_k)^2/2$. The leading coefficient gives the coefficient of $L_{k+1}$, and $IL_k(1)=0,\ L_j(1)=1$ give the other.

On the normalized basis $\sqrt{2k+1}L_k$, the two shifts have absolute coefficients $1/(2\sqrt{(2k+1)(2k\pm1)})$. For inputs supported on $k\ge N\ge1$ each shift therefore has norm at most $1/[2(2N-1)]$. By the triangle inequality, $\|If\|\le \|f\|/(2N-1)$ for such inputs, and the output starts at $N-1$ or higher. Applying this twice gives

$$
 \|I^2q\|\le\frac{\|q\|}{(2n-1)(2n-3)}.
$$

Since $G\ge0$ and $a\le1$, for $0<s\le20$,

$$
 m\|q\|^2+s^2H(q,q)
 \ \ge\ \left(m-\frac{6400}{(2n-1)^2(2n-3)^2}\right)\|q\|^2
 \ \ge\ \delta\|q\|^2,\qquad \delta=1/20 .
$$

This bound also holds for the diagnostic $n=16$.

### 2. Bending energy and tail coupling

Let $w$ be the projection of $p$ onto $P_{n-4}$ for the inner product with weight $r$. This is well defined since $r>0$ almost everywhere. For $v\in P_{n-4}$, $rv\in P_{n-1}$, so $\int rqv=0$. Thus $w$ is also the weighted projection of $y$, and

$$
 A(y)\ge m\|p\|^2 + m\|q\|^2+\int r w^2.
$$

Let

$$
 h_p=I^*(T Ip)-16(I^*)^2(a I^2p),\qquad g_p=(1-P)h_p .
$$

Then $H(p,q)=\langle g_p,q\rangle$. Both terms in $h_p$ have degree at most $\deg p+5$, since $T$ is cubic and $a$ linear. Consequently $g_p$ lies in the span of $L_n,\ldots,L_{n+4}$, with no other tail terms.

The upper trial form $U_s(p)=F_s(p)$ is the exact restriction. Define the lower form

$$
 D_s(p)=m\|p\|^2+\int rw^2+s^2 H(p,p)-\frac{s^4}{\delta}\|g_p\|^2 .
$$

Combining the bounds and completing the square yields

$$
 F_s(y)\ge D_s(p)+\delta\|q+(s^2/\delta)g_p\|^2 .
$$

On any nonpositive subspace for $F_s$, projection to $p$ is injective, since $p=0$ implies $F_s(y)\ge\delta\|q\|^2$. Its image is nonpositive for $D_s$. With $N_{<},N_{\le}$ the two continuum counts and $\nu$ the finite-dimensional sign counts, this proves

$$
 \nu_-(U_s)\le N_{<}(s)\le N_{\le}(s)\le \nu_{\le0}(D_s).
$$

This comparison controls omitted directions, even if a crossing happens exactly at a test speed.

### 3. Finite arithmetic

Use curvatures $x^i$, $0\le i<n$. A weight $b$ has moments $b[j]=\int b(x)x^j\,dx$, obtained by dividing each coefficient of $x^k$ by $j+k+1$ and summing. Thus

$$
 A_{ij}=(a^3)[i+j],\quad R_{ij}=A_{ij}-\frac{m}{i+j+1},\qquad
 H_{ij}=\frac{T[i+j+2]-16a[i+j+4]/((i+2)(j+2))}{(i+1)(j+1)} .
$$

The last formula applies for all nonnegative indices. The matrix of $\|g_p\|^2$ is

$$
 E_{ij}=\sum_{k=n}^{n+4}(2k+1)C_{ik}C_{jk},
 \qquad C_{ik}=H(x^i,L_k),
$$

using the polynomial expansion above and the reciprocal squared Legendre norms.

Partition $R$ into blocks of sizes $n-3$ and $3$, and form
$S=R_{22}-R_{21}R_{11}^{-1}R_{12}$.
Then $\int r(p-w)^2$ has matrix $\operatorname{diag}(0,S)$. Indeed, for fixed last three coefficients it minimizes the $R$-quadratic form over all first $n-3$ coefficients by weighted orthogonality. Completing the square gives exactly $S$. Therefore the matrices to test are

$$
 U=A+s^2H,\qquad L=U-\operatorname{diag}(0,S)-s^4 E/\delta ,
$$

where $L$ represents $D_s$.

For each matrix, successively remove its first row and column by the update
$B'_{ij}=B_{ij}-B_{i0}B_{0j}/B_{00}$ for $i,j>0$.
Completing the square splits off the pivot $B_{00}$ by congruence. This computes $S$ after $n-3$ steps on $R$, and the entire inertia after $n$ steps on either test matrix. All pivots are nonzero. Here are the **one-based negative pivot positions**, with all other pivots positive.

| $s$ | $L$ | $U$ | $N_{<}(s)=N_{\le}(s)$ |
|---|---|---|---:|
| 1.033632282409 | none | none | 0 |
| 1.033632282410 | 13 | 13 | 1 |
| 5.680851854246 | 1 | 1 | 1 |
| 5.680851854247 | 1, 18 | 1, 18 | 2 |
| 20 | 1, 2 | 1, 2 | 2 |

Thus each open interval contains exactly one crossing with multiplicity one, and the remaining parts of $(0,20]$ contain none. All numerical signs used in this proof are exact. There is no quadrature, rounding allowance or unverified floating-point sign.

## Reproduction and limits

Run this from a directory containing the supplied evidence, with standard Python 3.9 or later.

    python3 -B -S evidence/certify.py

The program evaluates rational moments and pivots using arbitrary-precision integers and fractions. The decimal endpoints enter as strings. It first prints the separate trial matrix entries and determinant, then a diagnostic run and the certificate. The dimension-16 attempt at these same endpoints failed to separate the counts. For example, at 5.680851854247 the lower form has two negative pivots while the trial form has only one. The dimension-20 test resolves every sign required for the comparison. No convergence trend or root finder is needed to infer the result.

### Second arithmetic check

    python3 -B -S evidence/audit.py

This separate implementation constructs $T$ from the load, generates the shifted Legendre basis by the three-term recurrence, checks its Gram matrix and integrates polynomial products directly. It tests $U$ and a bordered matrix for the lower form. To describe that matrix, take all entries in the Legendre basis. Let $D$ and $D_h$ be the ordinary Gram matrices of $L_0,\ldots,L_{n-1}$ and $L_n,\ldots,L_{n+4}$ respectively. Let $J$ index the first $n-3$ low coordinates. In the notation of the finite arithmetic section, now with $C_{ik}=H(L_i,L_k)$, the bordered matrix is

$$
 W=\begin{pmatrix}
 -R_{JJ}&0&R_{J,:}\\
 0&\delta D_h&s^2 C^\top\\
 R_{:,J}&s^2 C&mD+s^2H
 \end{pmatrix}.
$$

The Schur complement of its first two blocks is $L$, since the weighted projection term has matrix $R_{:,J}R_{JJ}^{-1}R_{J,:}$ and $E=C D_h^{-1}C^\top$. The eliminated blocks contribute exactly $n-3$ negative and five positive pivots.

After positive common scaling to integers, the script uses fraction-free Bareiss elimination to compute leading minors, testing every division for zero remainder. Equivalently, at each step the current block is the ordinary remaining Schur complement times the preceding leading minor. The multiply-subtract update divided by that preceding minor preserves this identity, starting with the empty minor 1. Thus sign changes between successive leading minors give exactly the negative pivots. The results reproduce all five rows of the table after removing the two auxiliary blocks. The pivot positions agree because the degree-ordered change of basis is triangular and every leading minor changes by a positive square factor.
