# Exactly two crossings for the ideal tapered beam

The speeds in \(0<s\le20\) at which \(\mu=4s\) are enclosed as follows.
The endpoints are exact decimals and each open interval has width \(10^{-12}\).

| Lower endpoint | Upper endpoint | Crossings | Kernel dimension |
|---:|---:|---:|---:|
| 1.033632282409 | 1.033632282410 | 1 | 1 |
| 5.680851854246 | 5.680851854247 | 1 | 1 |

There is no crossing at \(20\) or elsewhere in the specified range
outside these intervals. The proof bounds the continuum count from
both sides at just five speeds. No conclusion uses floating-point signs.
This concerns the ideal weak model only.

## Counting in the full function space

Let \(J f(x)=\int_0^x f(t)\,dt\). Every admissible displacement is uniquely
\(u=J^2 f\) with real \(f\in L^2(0,1)\) by the two conditions at zero,
and conversely every such \(f\) is allowed. Thus no extra tip conditions
are imposed. Define
\[
 A(f,g)=\int a^3 f g,\qquad
 D(f,g)=\int T (J f)(J g)-16\int a (J^2 f)(J^2 g),\qquad
 Q_s=A+s^2D .
\]
Integrals without limits run from 0 to 1. Here \(a=1-3x/5\) and
\(T=31/80-x/8-37x^2/80+x^3/5\), obtained by integrating
\((1/8+y)a(y)\) from \(x\) to 1. At positive speed \(s\) the requested
frequency \(4s\) corresponds exactly to the kernel of the bilinear form
\(Q_s\), including equality of dimensions.

Since \(c=8/125\le a^3\le1\), \(A\) is an equivalent Hilbert inner product.
The operator \(K\) defined by \(A(Kf,g)=-D(f,g)\) is self-adjoint in this
inner product and compact. Indeed \(J\) has square-integrable kernel
\(\mathbf 1_{t<x}\), hence is a norm limit of finite-rank operators
(approximate the kernel in \(L^2\) by rectangular step functions and
use Cauchy–Schwarz). Both terms defining \(K\) are compositions of
compact integrations and bounded operators, including multiplication
by \(a^{-3}\).

By the compact self-adjoint spectral theorem the strictly negative
index of \(Q_s\) counts the eigenvalues of \(K\) greater than \(s^{-2}\),
with multiplicities. In fact \(Q_s(f,f)=A((I-s^2 K)f,f)\), so the span
of those eigenvectors is negative definite and its orthogonal complement
is nonnegative. The maximal dimension of a nonpositive subspace adds
the eigenspace at equality, by the same argument with a strictly
positive complement. Indeed projection onto the indicated finite
eigenspace sum must be injective on any such subspace, by the sign
on its orthogonal complement. A positive eigenvalue
\(\lambda\) contributes precisely at \(s=\lambda^{-1/2}\). Thus these
dimensions are the numbers \(N_{<}(s),N_{\le}(s)\) of crossings strictly
before and through \(s\), respectively, counting kernel dimensions.

As an elementary check near zero, Cauchy–Schwarz applied to
\(u(x)=\int_0^x(x-t)f(t)\,dt\) gives
\[
 \int a u^2\le A(f,f)\int_0^1\frac{\int_t^1 a(x)(x-t)^2\,dx}{a(t)^3}\,dt
 \le A(f,f)\int_0^1\frac{(1-t)^3}{3a(t)^2}\,dt\le A(f,f)/6 .
\]
Here \(a(x)\le a(t)\) for \(x\ge t\), and \(a(t)\ge1-t\).
With \(T\ge0\), this proves strict positivity through \(s=3/5\).

## Bounding what lies outside the polynomial space

Use the shifted Legendre polynomials
\[
 P_j(x)=\frac1{j!}\left(\frac{d}{dx}\right)^j[x^j(x-1)^j]
       =\sum_{k=0}^j(-1)^{j-k}\binom jk\binom{j+k}k x^k .
\]
Integration by parts shows orthogonality to all lower degrees and
\(\|P_j\|_2^2=\binom{2j}j\int x^j(1-x)^j\,dx=1/(2j+1)\).
Their span is dense by polynomial density in \(L^2\).
Write \(f=p+r\) with \(p=\sum_{i=0}^{n-1}z_iP_i\) and \(r\) orthogonal
in ordinary \(L^2\) to this trial space. Use \(n=20\), giving
displacements up to degree 21.

### Integration on the remainder

The ordinary adjoint \(J^*v(x)=\int_x^1v(t)\,dt\) raises polynomial
degree by at most one, so \(JP_j\) is orthogonal to degrees below
\(j-1\). For \(j\ge1\) it is also orthogonal to \(P_j\) since
\(\int P_j JP_j=[(JP_j)^2/2]_0^1=0\). Comparing the leading coefficient
and the value at zero gives
\[
 JP_j=\frac{P_{j+1}-P_{j-1}}{2(2j+1)}\quad(j\ge1),\qquad
 JP_0=(P_0+P_1)/2 .
\]
On the span of normalized modes of index \(j\ge m\ge1\), this is a sum
of two shifts with coefficients of absolute value
\(1/(2\sqrt{(2j+1)(2j+1\pm2)})\). Each shift has norm at most
\(1/(2(2m-1))\) by orthogonality. The image has indices at least \(m-1\).
By continuity, applying the bound twice gives
\[
 \|J^2 r\|_2\le\frac{\|r\|_2}{(2n-1)(2n-3)},\qquad
 c\|r\|_2^2+s^2D(r,r)\ \ge\ \delta\|r\|_2^2,\qquad
 \delta=c-\frac{16s^2}{[(2n-1)(2n-3)]^2}.
\]
This uses \(T\ge0\) and \(a\le1\). At \(n=20\) and \(s\le20\),
\(\delta\ge8/125-6400/(39\cdot37)^2>3/50\).

### Curvature term

Ordinary orthogonality need not eliminate the mixed term for \(a^3\).
Set \(B(f,g)=\int(a^3-c)fg\). This is positive definite since
\(a^3-c>0\) almost everywhere. For every polynomial \(w\) of degree
at most \(n-4\), \(B(w,r)=0\) by the cubic degree of the weight.
Expanding \(A(f,f)\) and using \(B(p-w+r,p-w+r)\ge0\) gives
\[
 A(f,f)\ge A(p,p)+c\|r\|_2^2-B(p-w,p-w).
\]
Let \(A_n,B_n,D_n\) denote the respective matrices on the first \(n\)
polynomials. Partition \(B_n\) after its first \(n-3\) indices as
\(\left(\begin{smallmatrix}B_{00}&B_{01}\\B_{10}&B_{11}\end{smallmatrix}\right)\).
Minimizing \(B(p-w,p-w)\) freely over the first \(n-3\) coefficients
of \(p-w\), with its last three fixed, gives \(z^{\mathsf T}\bar H z\).
Here \(\bar H\) is zero except for its bottom right block
\[
 H=B_{11}-B_{10}B_{00}^{-1}B_{01}.
\]
This follows by completing the square with \(B_{00}>0\).
Only three trial coefficients incur this curvature correction.

### Remaining mixed term and the two finite matrices

Write \(D_{ik}=D(P_i,P_k)\). Applying the ordinary adjoint to both
terms in \(D(p,r)\) gives the inner product of \(r\) with
\(J^*(T Jp)-16(J^*)^2(a J^2p)\), a polynomial of degree at most \(n+4\).
Consequently \(D(p,r)=\langle g_p,r\rangle_{L^2}\) with
\[
 g_p=\sum_{k=n}^{n+4}(2k+1)\Big(\sum_{i<n}z_iD_{ik}\Big)P_k,\qquad
 \|g_p\|_2^2=z^{\mathsf T}Rz,\qquad
 R_{ij}=\sum_{k=n}^{n+4}(2k+1)D_{ik}D_{jk}.
\]
These five modes account for the entire mixed term of \(D\).
Define the symmetric matrices
\[
 U=A_n+s^2D_n,\qquad L=U-\bar H-\frac{s^4}{\delta}R .
\]
The previous estimates and a final completion of the square give
\[
 Q_s(p,p)=z^{\mathsf T}Uz,\qquad
 Q_s(f,f)\ge z^{\mathsf T}Lz+
       \delta\left\|r+\frac{s^2}{\delta}g_p\right\|_2^2 .
\]
In particular every nonpositive subspace for \(Q_s\) projects
injectively onto a nonpositive subspace for \(L\). A vector with zero
projection would have \(p=0\) and \(Q_s(f,f)\ge\delta\|r\|_2^2\).
Conversely the trial space supplies all the strictly negative
directions counted by \(U\). Denoting matrix eigenvalue counts by
\(\nu\), we obtain the continuum bounds
\[
 \boxed{\ \nu_-(U)\le N_{<}(s)\le N_{\le}(s)\le\nu_{\le0}(L)\ } .
\]

## Exact arithmetic and results

From a fresh directory containing the supplied `evidence/` folder, run
the following with standard Python 3.8 or later.

```sh
python3 -B -S evidence/solve.py
python3 -B -S evidence/crosscheck.py
```

The first script suffices for the proof. It forms the polynomials above,
takes primitives term by term, and integrates products using
\(\int x^k=1/(k+1)\). It uses arbitrary-size integers and exact
fractions throughout, including decimal speed conversion.
For each symmetric elimination pivot \(d\) with adjoining column \(v\)
and trailing block \(W\), congruence by completing the square separates
\(d\) and \(W-vv^{\mathsf T}/d\). This computes \(H\) by partial
elimination and counts negative pivots by full elimination. Every pivot
is checked to be nonzero, so neither final matrix has a zero eigenvalue.

| \(s\) | Negative pivots of \(U\) | Negative pivots of \(L\) | \(N_{<}(s)=N_{\le}(s)\) |
|---:|:---|:---|---:|
| 1.033632282409 | none | none | 0 |
| 1.033632282410 | 12 | 12 | 1 |
| 5.680851854246 | 0 | 0 | 1 |
| 5.680851854247 | 0, 17 | 0, 17 | 2 |
| 20 | 0, 1 | 0, 1 | 2 |

Pivot indices follow \(P_0,\ldots,P_{19}\), starting at zero. The matching outer bounds force equality
throughout the boxed inequality and exclude all five endpoints.
Subtracting the counts yields the two intervals stated above. Each
increase is one, proving simplicity. The last row excludes additional
crossings up to and including 20.

A coarser attempt at \(n=10\) gave bounds 2 and 4 at \(s=20\), also
reproduced in the first script. Such a gap cannot resolve the count.
The candidate intervals were found by rational bisection of trial
indices and then certified separately at their endpoints. Neither
discrete convergence nor the earlier example with different taper,
hub and harmonic enters the certification.

## Independent arithmetic check

The second script repeats the bounds at \(n=20,24\), with the weaker
uniform \(d=3/50\) in place of \(\delta\). It computes products directly
in Legendre coordinates using
\[
 xP_j=\tfrac12 P_j+\frac{(j+1)P_{j+1}+jP_{j-1}}{2(2j+1)}
\]
with \(jP_{j-1}\) omitted for \(j=0\). Orthogonality rules out
other modes, reflection about \(1/2\) gives the diagonal, and leading
coefficients and symmetry give the two adjacent coefficients.

Let \(M\) and \(M_t\) be the diagonal ordinary Gram matrices on
indices \(0,\dots,n-1\) and \(n,\dots,n+4\), respectively. Let \(C\)
be the \(n\)-by-5 mixed block of \(D\) and \(B_0\) the first \(n-3\)
rows of \(B_n\). Alongside \(U\) the script tests the bordered matrix
\[
 \begin{pmatrix}
 -B_{00}&0&B_0\\
 0&d M_t&s^2 C^{\mathsf T}\\
 B_0^{\mathsf T}&s^2 C&cM+s^2 D_n
 \end{pmatrix}.
\]
Eliminating the first two blocks adds \(n-3\) negative pivots and
leaves the lower matrix with \(d\) replacing \(\delta\), since
\(B_0^{\mathsf T} B_{00}^{-1}B_0=B_n-\bar H\) and
\(CM_t^{-1}C^{\mathsf T}=R\).

This implementation clears denominators by a positive common factor
and uses integer elimination. If the active block \(Z\) is \(b\) times
the true current Schur block, starting with \(b=1\) after scaling,
the pivot has sign \(\operatorname{sign}(Z_{kk}b)\).
Replacing the trailing entries by
\((Z_{kk}Z_{ij}-Z_{ik}Z_{kj})/b\) gives \(Z_{kk}\) times the next
Schur block, so the new \(b\) is \(Z_{kk}\). The script checks every
division for zero remainder and every pivot for nonvanishing.
Both cutoffs independently reproduce the five count pairs.
