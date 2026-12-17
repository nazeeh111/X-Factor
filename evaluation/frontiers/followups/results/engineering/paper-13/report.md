# Continuum crossing certificate for the tapered beam

**Result.** The ideal weak model has exactly **two** distinct crossing speeds in \((0,20]\). Each has nullity one. The following open intervals have width \(10^{-12}\), with endpoints interpreted as exact decimals.

| Crossing | Lower endpoint | Upper endpoint |
|---|---:|---:|
| 1 | 1.033632282409 | 1.033632282410 |
| 2 | 5.680851854246 | 5.680851854247 |

There is no endpoint equality, including at 20. The argument uses the specified real clamped \(H^2\) space, \(a=1-3x/5\), hub radius \(1/8\) and frequency ratio 4. It makes no equipment prediction. The earlier finite-space example has different parameters and supplies no numerical bound here. The new step is to bound the infinite-dimensional index from above by retaining a guaranteed fraction of the bending energy of every omitted function, together with three finite weighted projections.

## Spectral counting

Write \(Jf(x)=\int_0^x f(y)\,dy\). The clamped space is parametrized bijectively by \(z=u''\in L^2(0,1)\) via \(u=J^2z\). This imposes no extra trace condition at the free end. Write \(\|g\|_w^2=\int_0^1 w g^2\) and omit the subscript for unit weight. At \(\mu=4s\), the form to test for a kernel is
\[
 Q_s(z)=\|z\|_{a^3}^2+s^2\|Jz\|_T^2-16s^2\|J^2z\|_a^2 .
\]
The kernel here and below means the kernel of the polarized bilinear form. Use the \(a^3\) inner product, equivalent to the usual one since \(m=(2/5)^3\le a^3\le1\). Define \(C\) by
\[
 \langle Cz,y\rangle_{a^3}
 =16\langle J^2z,J^2y\rangle_a-\langle Jz,Jy\rangle_T .
\]
This defines a compact self-adjoint operator. Indeed \(J\) has a square-integrable kernel, so \(J\) and \(J^2\) are compact into ordinary \(L^2\), also with the equivalent domain norm. Each term gives a compact operator by composing the corresponding map with multiplication by a bounded real weight and its adjoint map. Thus \(Q_s\) represents \(I-s^2C\).

Each positive eigenvalue \(\lambda\) of \(C\) contributes exactly one speed \(1/\sqrt\lambda\) with the same multiplicity. The compact self-adjoint spectral theorem now identifies the count through \(s>0\) with the maximal dimension of a subspace where \(Q_s\le 0\), and the count strictly below with the corresponding strict negative index (strict on nonzero vectors). In fact the eigenvectors for \(\lambda\ge 1/s^2\) span a finite-dimensional nonpositive subspace with strictly positive orthogonal complement. The strict version uses \(>\) in that cutoff, giving a nonnegative complement. The upper dimension bounds follow by projection onto the respective finite-dimensional spaces. This handles a possibly indefinite \(C\).

## Controlling the omitted functions

Fix \(N\ge5\) and split \(z=p+r\) by ordinary orthogonal projection onto polynomials of degree \(<N\). By Fubini, the ordinary \(L^2\) adjoint \(J^*\) maps a polynomial to its integral from the argument to 1. Hence \(Jr\) annihilates polynomials of degree \(\le N-2\), and \(J^2r\) those of degree \(\le N-3\).

For \(N\ge 2\),
\[
 \|J^2r\|\le d_N\|r\|,\qquad d_N=\frac{1}{(2N-1)(2N-3)}.
\]
Indeed, in the orthonormal shifted Legendre basis \(e_n=\sqrt{2n+1}P_n(2x-1)\), for \(n\ge 1\),
\[
 Je_n=\frac{e_{n+1}}{2\sqrt{(2n+1)(2n+3)}}-
       \frac{e_{n-1}}{2\sqrt{(2n+1)(2n-1)}} .
\]
The sum of the norms of these two weighted shifts restricted to indices \(\ge N\) is at most \(1/(2N-1)\). Apply this twice, decreasing the cutoff by one.

For completeness, set \(\ell_n=e_n/\sqrt{2n+1}=(d/dx)^n[x^n(x-1)^n]/n!\). Integration by parts \(n\) times shows orthogonality to lower degrees and
\[
 \int_0^1\ell_n^2=\binom{2n}{n}\int_0^1x^n(1-x)^n\,dx=\frac{1}{2n+1},
\]
using the leading coefficient \(\binom{2n}{n}\) of \(\ell_n\). Polynomial density gives completeness. For \(n\ge1\), \(Je_n\) has degree \(n+1\) and is orthogonal to degrees \(\le n-2\) by the adjoint identity. Its component along \(e_n\) vanishes since \(\int e_n=0\) and \(\int (Je_n)e_n=[(Je_n)(1)]^2/2\). Comparing leading coefficients gives the stated \(e_{n+1}\) coefficient (also valid for \(n=0\)). Integrating by parts gives the \(e_{n-1}\) coefficient as minus the \(e_n\) coefficient of \(Je_{n-1}\).

Denote weighted orthogonal projection on polynomials of degree \(\le k\) by \(P_{w,k}\). Put \(W=a^3-m\). All three weights \(W,T,a\) are positive almost everywhere. In the following projections, adding the corresponding omitted function \(r,Jr,J^2r\) does not change the projection, since multiplication by the weight raises the test degree by at most \(3,3,1\), respectively.
\[
 A=P_{W,N-4}p,\quad B=P_{T,N-5}Jp,\quad D=P_{a,N-4}J^2p .
\]
Therefore
\[
 \begin{aligned}
 \|z\|_{a^3}^2&\ge m\|p\|^2+m\|r\|^2+\|A\|_W^2,\\
 \|Jz\|_T^2&\ge\|B\|_T^2,\\
 \|J^2z\|_a^2
 &=\|D\|_a^2+\|J^2p-D+J^2r\|_a^2\\
 &\le 2\|J^2p\|_a^2-\|D\|_a^2+2d_N^2\|r\|^2 .
 \end{aligned}
\]
The last line uses the squared triangle inequality with factor 2 on each term and \(a\le1\).

It follows for every \(0<s\le20\) that
\[
 Q_s(p+r)\ge L_s(p)+(m-12800d_N^2)\|r\|^2,
\]
where
\[
 L_s(p)=m\|p\|^2+\|A\|_W^2+s^2(\|B\|_T^2+16\|D\|_a^2-32\|J^2p\|_a^2).
\]
When the tail coefficient is positive, projection onto \(p\) is injective on any nonpositive subspace of \(Q_s\) and its image is nonpositive for \(L_s\). In the other direction any strictly negative subspace of the trial form \(U_s(p)=Q_s(p)\) is valid in the whole continuum. Thus if both finite forms are nonsingular and have the same negative index, that index counts both strictly below and through \(s\), proving the absence of a crossing exactly at \(s\).

## Exact finite certificate

Set \(N=20\), giving \(d_N=1/1443\) and
\[
 m-12800d_N^2=15057992/260281125>0 .
\]
For a polynomial \(w=\sum_b w_b x^b\), use the moment matrix
\[
 G_{ij}(w)=\int_0^1 x^{i+j}w(x)\,dx
          =\sum_b\frac{w_b}{i+j+b+1},\qquad i,j\ge0 .
\]
Here \(T=31/80-x/8-37x^2/80+x^3/5\), obtained by integrating the prescribed load, and \(W=1-m-9x/5+27x^2/25-27x^3/125\).

Take \(p\) in the basis \(x^i\), \(0\le i<N\). For each of
\[
 (w,b,k)=(W,0,N-4),\ (T,1,N-5),\ (a,2,N-4)
\]
compute the Gram matrix of \(J^b p\) and the Gram matrix of its residual after projection by \(P_{w,k}\). The former takes entries \(G_{i+b,j+b}(w)\) scaled by \(i!/(i+b)!\) and \(j!/(j+b)!\). For the latter, before taking those scaled entries, eliminate indices \(0,\ldots,k\) from the leading \((N+b)\)-square moment matrix and set the eliminated rows and columns to zero. Indeed, writing the original matrix as
\(\left(\begin{smallmatrix}H&F\\F^t&D_0\end{smallmatrix}\right)\)
with \(H\) the leading \((k+1)\)-square block, the coefficients of the projected high monomials are \(H^{-1}F\) by orthogonality, so the residual Gram block is \(D_0-F^tH^{-1}F\). All such \(H\) are positive definite. If the three residual matrices in order are \(E,V,Z\), then
\[
 L_s=U_s-E-s^2(V+16Z),
\]
by Pythagoras.

The following command reproduces the calculation from a fresh directory containing the supplied evidence folder.

```
python3 -B -S evidence/solve.py
```

The program uses exact rational arithmetic throughout, parsing each speed as a rational directly from its decimal string. For a symmetric matrix it takes the first diagonal entry \(b\) as pivot, then subtracts from the trailing block the outer product of the remaining first column with itself divided by \(b\), iterating in original order. Each step is a congruence isolating \(b\), by completing the square. The program requires every pivot nonzero. Negative pivot positions, numbered from 1 after matrix assembly, give the following reproducible certificate. All other pivots are positive.

| Exact speed | Trial \(U_s\) negatives | Lower \(L_s\) negatives | Count below and through |
|---:|:---:|:---:|---:|
| 1.033632282409 | none | none | 0 |
| 1.033632282410 | 13 | 13 | 1 |
| 5.680851854246 | 1 | 1 | 1 |
| 5.680851854247 | 1, 18 | 1, 17 | 2 |
| 20 | 1, 2 | 1, 2 | 2 |

The equal counts below and through each endpoint exclude equality there. Differencing the counts proves one crossing per reported interval with multiplicity one, and none elsewhere in the range. All signs used are exact. The search used trial-form bisection to select test decimals, with the two-sided certification performed separately at the listed points. No inference depends on a floating-point sign or on mesh convergence.

## Checks and limitations

As a control, the last lines of the program repeat the test at \(5.680851854247\) with \(N=14\), corresponding to deflections of degree at most 15. At that speed the trial index is only 1, while the lower form has index 2. This coarser calculation fails to certify the second crossing through that endpoint. The \(N=20\) certificate above resolves the discrepancy. Neither the search nor the count makes any assertion beyond speed 20.

A second implementation reproduces every negative pivot position of the main certificate, deriving moments directly from the load and using an enlarged integer matrix. Run it with

    python3 -B -S evidence/crosscheck.py

It uses \(u_i=x^{i+2}\), a positive diagonal rescaling of the first basis, and speeds \(s=n/d\) with \(d=10^{12}\). For example, writing \(M_k=\int_0^1 x^k a(x)\,dx\), the tension moment is \((M_{k+1}/8+M_{k+2})/(k+1)\) by reversing the order of integration. All integrals are multiplied by one positive common denominator. The trial matrix represents \(d^2U_s\) up to that factor. To check \(d^2L_s\), the enlarged form starts with
\[
 d^2m\|p\|^2-32n^2\|J^2p\|_a^2,
\]
then adds three expressions \(2c\langle g,v\rangle_w-\|v\|_w^2\), with independent auxiliary polynomials \(v\) of degree at most \(k\), for
\[
 (c,g,w,k)=(d,p,W,N-4),\ (n,Jp,T,N-5),\ (4n,J^2p,a,N-4).
\]
Eliminating these \(17+16+17=50\) negative directions first contributes \(c^2\|P_{w,k}g\|_w^2\) from each block by completing the square, leaving exactly \(d^2L_s\). The integer code uses fraction-free elimination, checking every quotient used for moments and pivot updates. If the active block equals \(b\) times the usual Schur complement, with \(b\) the previous leading determinant (initially 1), its next diagonal value \(h\) is the next leading determinant. Updating each remaining entry as \((h A_{jk}-A_{ij}A_{ik})/b\), with \(i\) the pivot index, leaves \(h\) times the next Schur complement. Thus the sign changes between successive nonzero leading determinants give the negative pivot positions. Both computations use only the Python 3 standard library.
