# Counting four-to-one crossings of the tapered beam

**There are exactly two crossing speeds in \((0,20]\), each of multiplicity one.** The following open intervals have exact decimal endpoints and width \(10^{-17}\) each.

| Speed | Lower endpoint | Upper endpoint |
|---|---:|---:|
| First | 1.03363228240901830 | 1.03363228240901831 |
| Second | 5.68085185424694251 | 5.68085185424694252 |

There is no crossing at 20. The proof uses exact rational matrix calculations and a uniform estimate for the infinite-dimensional complement. No conclusion uses an unverified floating-point sign.

The model is the stated real weak problem with \(a(x)=1-3x/5\), \(T(x)=\int_x^1(1/8+y)a(y)\,dy\) and \(\mu=4s\). The supplied background credits Hodges and Rutkowski (1981) with a comparison of finite approximations. The earlier degree-15 example used a different taper, hub and frequency ratio. Its two discrete crossings give no continuum count for the present parameters. The additional step here is a lower comparison valid on the whole function space.

## Reduction and an initial exclusion

Write \(Jf(x)=\int_0^x f(t)\,dt\), so \(J^2 f(x)=\int_0^x (x-t) f(t)\,dt\). The map \(u=J^2 f\) identifies real \(L^2(0,1)\) bijectively with the clamped space, since \(u''=f\) and both initial data vanish. No restriction at the free end has been added. Use the forms

\[
K(f)=\int a^3 f^2,\quad G(f)=\int T(Jf)^2,\quad
M(f)=\int a(J^2 f)^2,\quad D_s=K+s^2(G-16M)
\]

and their symmetric polarizations. A crossing at \(s>0\) occurs exactly when there is a nonzero vector in the kernel of the bilinear form \(D_s\).

As a preliminary continuum check, the weighted Cauchy–Schwarz inequality gives
\[
M(f)\le K(f)\int_0^1\int_t^1
 \frac{a(x)(x-t)^2}{a(t)^3}\,dx\,dt
\le K(f)\int_0^1\frac{(1-t)^3}{3a(t)^2}\,dt\le K(f)/6.
\]
Here \(a(x)\le a(t)\) for \(x\ge t\), and \(a(t)\ge1-t\).
Since \(T\ge0\), there is no crossing for \(0<s<\sqrt{6}/4\), in particular through \(0.5\).

## Why signs count crossings

Use \(K\) as inner product, equivalent to the usual one since \(8/125\le a^3\le1\).
Let \(A\) represent \(16M-G\) in this inner product. It is compact and self-adjoint. Indeed \(J\) maps a bounded set to uniformly bounded, uniformly 1/2-Hölder continuous functions by Cauchy–Schwarz, so is compact into \(L^2\) by Arzelà–Ascoli. The representation uses \(J,J^2\), bounded multipliers and adjoints, then division by \(a^3\). In particular,
\[
 D_s(f,g)=K((I-s^2A)f,g).
\]
Thus there is a crossing at \(s\) precisely when \(\lambda=s^{-2}\) is an eigenvalue of \(A\), with matching eigenspace dimension. Orthogonality in this counting argument means orthogonality for \(K\).

For any \(b>0\), the eigenvectors with eigenvalues at least \(b\) span a finite dimensional space \(E\). Otherwise an orthonormal sequence of such vectors would have images separated by at least \(b\sqrt{2}\), contrary to compactness. On \(E^\perp\) the Rayleigh quotient is strictly below \(b\). Indeed, if the supremum were at least \(b\), take a maximizing unit sequence and a weakly convergent subsequence. Compactness makes the quadratic form converge to its value on the weak limit. The limit must have norm one since scaling up would otherwise improve the positive supremum. Indeed, if the limit is \(z\) and the supremum is \(\rho\), differentiating the quotient at \(z\) along every direction \(v\in E^\perp\) gives \(K(Az-\rho z,v)=0\). Self-adjointness makes \(E^\perp\) invariant, so \(z\) would be an eigenvector there with eigenvalue at least \(b\), a contradiction.

Apply this with \(b=s^{-2}\). The maximal dimension of a subspace on which \(D_s\) is negative definite counts crossings strictly below \(s\). The maximal dimension of a nonpositive subspace counts them through \(s\), including equality. Indeed \(D_s\) is diagonal in an orthonormal eigenbasis of \(E\) and positive definite on the orthogonal complement. Since each diagonal entry is \(1-s^2\lambda\), projection to the span with \(\lambda>b\) is injective on any negative definite subspace, and projection to \(E\) is injective for any nonpositive subspace. Both bounds are attained.

## Bounding all omitted directions

Fix \(n\ge5\) and write \(f=p+w\), where \(p=\sum_{i=0}^{n-1} b_i x^i\) is the **unweighted** \(L^2\) projection onto polynomials of degree below \(n\). Write \(H=G-16M\), \(c=8/125\). Here \(\|\cdot\|\) denotes the unweighted \(L^2\) norm. Use the same symbols for forms and their matrices on the monomial basis of this polynomial space.

### The compact terms

Let \(L_j\) be shifted Legendre polynomials, defined by
\[
 L_j(x)=\frac{1}{j!}\frac{d^j}{dx^j}[x^j(x-1)^j].
\]
Integrating by parts \(j\) times gives
\[
 I_{mj}:=\int_0^1 x^m L_j(x)\,dx=
 \begin{cases}0&m<j,\\ (m!)^2/[(m-j)!(m+j+1)!]&m\ge j .\end{cases}
\]
Indeed, for \(m\ge j\) the remaining integral is \(\binom mj\int_0^1 x^m(1-x)^j dx\), evaluated by repeated integration by parts. The leading coefficient \(\binom{2j}j\) then gives \(\|L_j\|^2=1/(2j+1)\). These orthogonal polynomials are complete by density of polynomials.

For \(j\ge1\),
\[
 JL_j=(L_{j+1}-L_{j-1})/[2(2j+1)] .
\]
To see this, \(JL_j\) is orthogonal to degrees below \(j-1\) by applying \(J^*g(t)=\int_t^1g(x)dx\) to the test polynomial. The coefficient of \(L_j\) is zero since \(JL_j\) vanishes at both ends. Match leading coefficients, then evaluate at 1 using \(L_k(1)=1\) from the definition. On the normalized basis the two shift coefficients have absolute values
\(1/(2\sqrt{(2j+1)(2j+1\pm2)})\).
For a series supported on \(j\ge n\) each shift has operator norm at most \(1/[2(2n-1)]\), by orthogonality within that shift. Using the triangle inequality, then applying the same bound starting at \(n-1\), gives
\[
 \|J^2 w\|\le \frac{\|w\|}{(2n-1)(2n-3)}.
\]
Consequently for \(0\le s\le20\),
\[
 c\|w\|^2+s^2 H(w)\ge d\|w\|^2,\qquad
 d=c-\frac{6400}{[(2n-1)(2n-3)]^2}.
\]
Here we used \(G(w)\ge0\) and \(a\le1\). We choose \(n\) with \(d>0\).

The cross term \(H(p,w)\) is \(\langle q,w\rangle\) for
\[
 q=J^*(T Jp)-16(J^*)^2(a J^2p).
\]
Its degree is at most \(n+4\). Thus only five Legendre coefficients matter. Write \(Z_{ij}=H(x^i,L_j)\) and
\[
 S_{ik}=\sum_{j=n}^{n+4}(2j+1)Z_{ij}Z_{kj}.
\]
Then \(b^T S b\) is exactly the squared norm of the projection of \(q\) onto degrees \(\ge n\). Completing the square gives
\[
 d\|w\|^2+2s^2 H(p,w)\ \ge\ -s^4 b^T S b/d .
\]

### The bending term

A constant lower bound on the entire bending stiffness would lose accuracy even for low modes. Instead split off only \(c\) and let \(W(x)=a(x)^3-c\), nonnegative and positive almost everywhere. Let \(P_W\) denote projection for this weight onto the space of polynomials of degree below \(n-3\). For every such polynomial \(r\), \(Wr\) has degree below \(n\), so \(\int W w r=0\). It follows that
\[
 \int W f^2 \ge \int W (P_W p)^2
 = \int W p^2 - b^T R b .
\]
Here \(R\) is zero except for the last three rows and columns, where its block is the Schur complement of the leading \((n-3)\)-square block in \((\int W x^{i+j})_{0\le i,j<n}\). Indeed, minimizing \(\int W(p-r)^2\) over the first \(n-3\) coefficients gives that Schur complement by completing squares. All eliminated pivots are positive by positive definiteness of the weighted polynomial Gram matrix. Since \(p\perp w\) in the unweighted inner product, this proves
\[
 K(f)\ge b^T(K-R)b+c\|w\|^2 .
\]

### Combining the two comparisons

Define
\[
 F_s=K+s^2 H,\qquad B_s=F_s-R-\frac{s^4}{d}S .
\]
Then \(D_s(p)=b^T F_s b\) and \(D_s(f)\ge b^T B_s b\) for all \(f\). Also \(D_s(w)\ge d\|w\|^2\) for \(p=0\). Therefore, with \(N_{<}(s),N_{\le}(s)\) denoting the two continuum counts,
\[
 n_-(F_s)\ \le\ N_{<}(s)\ \le\ N_{\le}(s)\ \le\ n_{\le0}(B_s).
\]
Here \(n_-\) and \(n_{\le0}\) count strictly negative and nonpositive eigenvalues of real symmetric matrices, respectively. The first bound uses the trial polynomials. For the last bound, projection \(f\mapsto p\) is injective on any nonpositive subspace of \(D_s\) by the strictly positive pure-tail estimate. Its image is nonpositive for \(B_s\). In particular, matching outer counts certify the continuum count and exclude a crossing at the test speed itself.

## Exact calculations and replay

For the main calculation take \(n=24\), so \(d=1399432/22366125\). All indices for matrices start at zero. Directly integrating the tension integrand gives
\[
 T(x)=31/80-x/8-37x^2/80+x^3/5 .
\]
Write \([g]_m=\int_0^1 x^m g(x)dx=\sum_k g_k/(m+k+1)\) for polynomial coefficients \(g_k\). Then
\[
 K_{ij}=[a^3]_{i+j},\qquad
 H_{ij}=\frac{[T]_{i+j+2}-16[a]_{i+j+4}/((i+2)(j+2))}{(i+1)(j+1)} .
\]
For \(n\le j\le n+4\),
\[
 Z_{ij}=-\sum_{k=0}^3 \frac{T_k I_{i+2+k,j}}{(i+1)(i+2+k)}
 -16\sum_{k=0}^1 \frac{a_k I_{i+4+k,j}}{(i+1)(i+2)(i+3+k)(i+4+k)}.
\]
This follows by applying the adjoints in \(q\) to each monomial. In \(J^*x^m\) only \(-x^{m+1}/(m+1)\) survives pairing with \(L_j\). In \((J^*)^2 x^m\) only \(x^{m+2}/((m+1)(m+2))\) survives.

Run the following with a standard Python 3 interpreter from the directory containing the supplied evidence folder. No input files, external libraries or numerical sign tolerances are needed.

```sh
python3 -B -S evidence/solve.py
```

The code uses arbitrary-precision integers and fractions, with decimal strings converted directly to fractions. For each symmetric matrix it uses successive leading pivots \(h\), subtracting \(vv^T/h\) from the remaining block when the rest of the pivot column is \(v\). This step is congruence by completing a square, removing one diagonal entry with sign equal to that of \(h\). Thus the number of negative pivots gives the negative index, and all nonzero pivots certify nonsingularity. The calculation would stop on a zero pivot. Here are the results. The listed pivot positions are one-based, and every other pivot is strictly positive.

| Test speed | Negative pivots of \(F_s\) | Negative pivots of \(B_s\) | \(N_{<}(s)=N_{\le}(s)\) |
|---:|---:|---:|---:|
| 1.03363228240901830 | none | none | 0 |
| 1.03363228240901831 | 17 | 17 | 1 |
| 5.68085185424694251 | 1 | 1 | 1 |
| 5.68085185424694252 | 1, 21 | 1, 21 | 2 |
| 20 | 1, 2 | 1, 2 | 2 |

Subtracting the cumulative counts gives exactly one dimension of crossings in each indicated open interval and zero in every intervening or exterior portion of \((0,20]\). This proves existence and simplicity in each interval without assuming that individual frequency branches are monotone in spin.

## Second calculation and a resolution check

A separate implementation in the same evidence directory replays the bounds with different basis functions, assembly and elimination. It requires only

```sh
python3 -B -S evidence/crosscheck.py
```

This uses \(L_i\) as the basis for \(p\), forming \(G,M\) directly on integrals of these basis functions. In addition to the primitive identity above and \(JL_0=(L_0+L_1)/2\), the multiplication rule is
\[
 xL_i=\tfrac12 L_i+\frac{(i+1)L_{i+1}+iL_{i-1}}{4i+2}
\]
where the summand \(iL_{i-1}\) vanishes at \(i=0\). Orthogonality removes all terms below \(i-1\). The leading term follows by comparing leading coefficients, the diagonal term by reflection \(L_i(1-x)=(-1)^i L_i(x)\), and the remaining coefficient by evaluation at 1.

For clarity, let \(D\) and \(D'\) be diagonal norm-squared matrices \(1/(2i+1)\) for the retained and five subsequent Legendre functions, respectively. Write \(U_{ij}=\int W L_i L_j\) for \(i<n-3,\ j<n\), with \(U_0\) the first \(n-3\) columns, and now \(Z_{ij}=H(L_i,L_j)\) for \(i<n,\ n\le j\le n+4\). The check uses the enlarged matrix
\[
 \begin{pmatrix}
 -U_0 & 0 & U\\
 0 & dD' & s^2 Z^T\\
 U^T & s^2 Z & cD+s^2 H
 \end{pmatrix}.
\]
Eliminating the two auxiliary blocks adds \(U^T U_0^{-1}U\) (the weighted projection Gram matrix) and subtracts \(s^4 Z(D')^{-1}Z^T/d\) from the last diagonal block. Thus the remaining matrix is \(B_s\) in Legendre coordinates, and the enlarged matrix has \(n-3\) additional negative pivots.

The code clears denominators with positive row multipliers, preserving signs of leading principal minors. It then performs integer elimination with exact division. In this recurrence the current table on uneliminated indices equals the preceding leading minor times the ordinary Schur remainder of the scaled matrix, starting with preceding minor 1. The next diagonal entry therefore equals the next leading minor. Multiplying the remaining block by this entry, subtracting the pivot column times its row and dividing by the preceding minor preserves the stated invariant. Sign changes in the leading minors count negative pivots in the original symmetric matrix because successive minor ratios are its pivots up to positive scaling. The code rejects a zero pivot or a division remainder.

The output gives pairs of outer counts in the table's speed order.

```text
16 [(0, 1), (0, 1), (1, 2), (1, 2), (2, 2)]
24 [(0, 0), (1, 1), (1, 1), (2, 2), (2, 2)]
```

With \(n=16\), the endpoints of these very narrow intervals cannot be certified by this comparison. The discrepancy is a useful check that uncertainty from omitted directions is being counted. With \(n=24\) both implementations agree and all bounds close. The result uses no extrapolation in degree. It concerns the stated taper, hub and frequency ratio only and gives no inference for any physical apparatus.
