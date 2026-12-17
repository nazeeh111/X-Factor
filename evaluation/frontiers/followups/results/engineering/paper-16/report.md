# Certified crossing count for the weak beam model

For the ideal weak form with the given taper and hub radius there are **exactly
two crossings in \(0<s\le 20\)**, each of nullity one. They lie respectively in
the open intervals
\[
 (1.033632,\ 1.033633),\qquad (5.680851,\ 5.680854).
\]
The widths are \(0.000001\) and \(0.000003\). All decimals in this certificate
are exact rationals. In particular \(s=20\) is excluded.

## From inertia to crossing counts

Take \(a(x)=1-3x/5\) and \(T(x)=\int_x^1(1/8+y)a(y)\,dy\).
On the real \(H^2(0,1)\) space with \(u(0)=u'(0)=0\), set
\(A(u,v)=\int_0^1 a^3u''v''\) and
\[
B(u,v)=16\int_0^1 a u v-\int_0^1 T u'v',\qquad Q_s=A-s^2 B.
\]
Use \(A\) as the inner product. The map \(u\mapsto u''\)
onto \(L^2\) has inverse \(f\mapsto \int_0^x(x-y)f(y)\,dy\), and \(2/5\le a\le 1\).
Thus this is a Hilbert space. Bounded sets in it are relatively compact in
\(C^1\) since the first derivatives are uniformly bounded and uniformly \(1/2\)-Hölder by
Cauchy–Schwarz, and \(u(0)=0\). The bounded symmetric form \(B\) is represented by
a self-adjoint operator \(K\) via \(A(Ku,v)=B(u,v)\). It is compact since
\(\|Ku\|_A=\sup_{\|v\|_A=1}|B(u,v)|\le C\|u\|_{C^1}\).

At \(s>0\) the crossing condition is precisely \(Ku=s^{-2}u\), with
positive frequency \(4s\). Put \(\lambda=s^{-2}\), and let \(E_{>}\) and \(E_{=}\)
be the spans of eigenvectors for eigenvalues respectively greater than and
equal to \(\lambda\). They are orthogonal by self-adjointness. Their direct
sum is finite dimensional, since otherwise an infinite orthonormal sequence
of eigenvectors would have images separated by at least \(\sqrt2\lambda\),
contradicting compactness.

For clarity, the form \(Q_s\) is strictly positive on the orthogonal
complement \(F\) of this sum. Indeed \(F\) is invariant under \(K\). If some
nonzero vector there had nonpositive form, then
\(\rho=\sup_{u\in F,\ \|u\|_A=1} A(Ku,u)\ge\lambda>0\). On \(F\) let
\(P=\rho I-K\). This is positive semidefinite, hence
\(\|Pu\|_A^2\le\|P\|\,A(Pu,u)\) by Cauchy–Schwarz for \(A(P\cdot,\cdot)\).
Along a maximizing unit sequence \(u_j\) we have \(Pu_j\to0\). Compactness
yields a convergent subsequence of \(Ku_j\), so \(\rho u_j=Ku_j+Pu_j\)
converges along it. The resulting unit limit of \(u_j\) would be a
\(\rho\)-eigenvector in \(F\), a contradiction.

Thus \(Q_s\) is negative definite on \(E_{>}\), vanishes on \(E_{=}\), and
is positive definite on \(F\), with no mixed terms among these spaces.
The maximal strictly negative and maximal nonpositive dimensions are
\[
 n_-(Q_s)=\dim E_{>},\qquad n_{\le}(Q_s)=\dim E_{>}+\dim E_{=} .
\]
The displayed dimensions are attained, and projection onto the indicated
space is injective on any subspace of the corresponding sign. Each positive
eigenvalue \(\kappa\) gives just one speed \(\kappa^{-1/2}\), with the same
nullity. Hence the two dimensions count crossings before and through \(s\),
respectively. No positivity of \(B\) is needed.

## A finite bound on both sides

Divide the interval into \(N\) equal elements of length \(h=1/N\). Locally use
\(x_i=ih,\ x=x_i+ht,\ 0\le t\le 1\), with dots denoting derivatives in \(t\). In local
integrals evaluate \(a,T\) at \(x_i+ht\). Multiplying the global form by \(h^3>0\)
gives a sum of local forms
\[
 q(p,v)=\int_0^1 \left[
 a^3\ddot p\ddot v + s^2 h^2 T\dot p\dot v -16s^2 h^4 a p v
 \right]\,dt.
\]
Write any admissible \(u=p+w\), where \(p\) is the piecewise cubic matching \(u,\dot u\)
at all nodes. These interpolants are conforming by continuity of value and slope.
The two root degrees of freedom are zero and both tip degrees of freedom are
retained. On each element \(w,\dot w\) vanish at both ends. In particular \(\ddot w\)
is orthogonal to every affine polynomial.

On the reference element \(\|w\|_2^2\le \|\ddot w\|_2^2/12\), by integrating
\(|w(t)|^2\le (t^3/3)\|\ddot w\|_2^2\), obtained from the inverse formula above.
Since \(T\ge0\) and \(a\) is decreasing,
\[
 q(w,w)\ge \gamma_i\|\ddot w\|_2^2,\qquad
 \gamma_i=a(x_{i+1})^3-\tfrac{4}{3}s^2h^4 a(x_i).
\]
Below we check all \(\gamma_i>0\). With \(J f(t)=\int_0^t f(z)\,dz\), define
\[
 r(p)=a^3\ddot p-s^2h^2 J(T\dot p)-16s^2h^4 J^2(ap),
 \qquad R(p)=r(p)-\Pi_1 r(p),
\]
where \(\Pi_1\) is the \(L^2(0,1)\) orthogonal projection onto the affine polynomials.
The four zero traces give
\(\langle J f,\ddot w\rangle=-\langle f,\dot w\rangle\) and
\(\langle J^2 f,\ddot w\rangle=\langle f,w\rangle\). Thus
\(q(p,w)=\langle R(p),\ddot w\rangle\). Completing a square now yields
\[
 h^3 Q_s(u,u)\ \ge\ \sum_i \left[q(p,p)-\frac{\|R(p)\|_2^2}{\gamma_i}
   +\gamma_i\left\|\ddot w+\frac{R(p)}{\gamma_i}\right\|_2^2\right].
\]
Let \(H\) be the matrix of \(\sum_i q(p,p)\), and \(L\) that of the first
two terms in brackets. Consequently
\[
 n_-(H)\ \le\ n_-(Q_s)\ \le\ n_{\le}(Q_s)\ \le\ n_{\le}(L).
\]
The first inequality uses the conforming trial space. For the last inequality
interpolation is injective on any nonpositive subspace since a nonzero pure
remainder has strictly positive energy. Its image is nonpositive for \(L\).
This accounts for all functions outside the finite space.

## Exact finite certificate

For the two meshes here one can also see positivity uniformly. Set
\(y=a(x_{i+1})\ge2/5\). For \(N\ge8\) and \(0<s\le20\),
\[
\gamma_i\ge y^3-\frac{25}{192}(y+3/40)\ge 413/192000,
\]
since the middle expression increases on \([2/5,1]\).

In ascending powers of \(t\) use the four Hermite polynomials
\[
 1-3t^2+2t^3,\quad t-2t^2+t^3,\quad 3t^2-2t^3,\quad -t^2+t^3
\]
for the left and right pairs \((u,h u')\). Use
\(T(x)=31/80-x/8-37x^2/80+x^3/5\) by direct integration. All integrals are
polynomial and each monomial \(t^j\) integrates to \(1/(j+1)\).
The projection takes the first two moments \(\int r,\int tr\) to the constant
and linear coefficients by multiplication by
\(\left(\begin{smallmatrix}4&-6\\-6&12\end{smallmatrix}\right)\), the inverse
Gram matrix. For each pair \(P_j,P_k\) of basis polynomials the local entries are
\(q(P_j,P_k)\) and \(q(P_j,P_k)-\langle R(P_j),R(P_k)\rangle/\gamma_i\).
Add at the corresponding global node indices in order from root to tip,
dropping the clamped pair. Each matrix then has size \(2N\).

In each successive upper triangle with first pivot \(d\), first row tail \(b^T\)
and trailing symmetric block \(C\), replace the trailing block by
\(C-bb^T/d\). This is congruence to the direct sum of \(d\) and that new block,
as seen by completing a square. All pivots below are nonzero, so the negative
pivot count gives both negative and nonpositive dimensions for that matrix.
The table records every negative pivot position (one-based). Unlisted positions
are positive.

| \(N\) | \(s\) | \(H\) | \(L\) | continuum count before and through \(s\) |
|---:|---:|:---|:---|---:|
|8|1.0336|none|none|0|
|8|1.0337|16|16|1|
|8|5.6805|14|14|1|
|8|5.6813|14, 16|14, 16|2|
|8|20|9, 15|9, 13|2|
|32|1.033632|none|none|0|
|32|1.033633|64|64|1|
|32|5.680851|56|56|1|
|32|5.680854|56, 64|56, 64|2|
|32|20|40, 63|40, 63|2|

The two pivot counts agree at each test speed. The inertia inequalities therefore
show that no test speed is a crossing. Each mesh on its own proves two crossings
through 20. In the finer table the cumulative count increases by one across each
stated interval. This gives one crossing of multiplicity one in each and leaves
none elsewhere. Even the smaller certificate independently meets the width
requirement with intervals \((1.0336,1.0337)\) and \((5.6805,5.6813)\).

## Reproduction and scope

In a fresh directory containing the supplied evidence, run

~~~sh
python3 -B -S evidence/check.py
~~~

The script uses only Python 3 standard-library integer and Fraction arithmetic.
It recomputes both matrices and both pivot lists, checking positive remainder
bounds, moment cancellation, nonzero pivots and agreement with the table.
No conclusion uses a floating-point sign. The approximation error is bounded
at each test speed by the explicit residual correction in \(L\).

A second, optional check recomputes the matrices using the original mixed
terms and repeats the inertia calculation in reverse order.

~~~sh
python3 -B -S evidence/audit.py
~~~

On each element use the five polynomials \(b_k=t^{k+2}(1-t)^2,\ 0\le k\le4\),
with all four traces zero. Their second derivatives are independent by
distinct degrees and span the degree-at-most-six polynomials orthogonal to
affines, a space of dimension five. Since \(R(P_j)\) belongs to that space,
define \(D_{jk}=q(P_j,b_k)=\langle R(P_j),\ddot b_k\rangle\) and
\(G_{km}=\langle\ddot b_k,\ddot b_m\rangle\). The Gram matrix of the four
residuals is \(DG^{-1}D^T\), by expansion in this basis.
Thus eliminating the last five coordinates from the augmented matrix
\[
 \begin{pmatrix} H_i&D\\ D^T&\gamma_i G\end{pmatrix}
\]
gives precisely the required local \(L_i\), where \(H_i\) is the local trial
matrix. The audit forms this block by direct rational quadrature, using
Simpson's rule to integrate the quadratic defining \(T\). For the outer
integrals the code solves and verifies all monomial moment equations up to
degree 12 on 13 equally spaced points. This suffices since the maximum
degrees are 7 in \(H_i\), 12 in \(D\) and 12 in \(G\). It checks entrywise
equality with the first assembly and matching counts under reverse elimination
at all ten tests.

An initial implementation mistakenly added the single antiderivative in
the residual. The direct check caught the mismatch. The formula above has
the minus sign from one integration by parts, and all entries and pivot counts
were recomputed after correction.

The exploratory search used integer test speeds followed by rational bisection
of the finite counts. Near the second crossing the coarse forms sometimes
give unequal counts, for example at \(5.681\) on eight elements where the counts are 1 and 2.
Such a test by
itself is inconclusive. The proof uses only the stated endpoint checks and
requires no monotonicity of the corrected matrix or empirical convergence.
The earlier calculation used other parameters and supplies no signs or counts
for this proof. These results concern only the specified mathematical model.
