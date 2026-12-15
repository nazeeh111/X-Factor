# Two continuum crossings of the rotating beam

For the stated weak problem with taper \(3/5\), hub \(1/8\) and \(\mu=4s\),
**exactly two speeds in \((0,20]\)** admit a mode. Each nullspace is
one-dimensional. The disjoint open enclosures are

\[
\begin{split}
1.033632282409 &< s_1 < 1.033632282410,\\
5.680851854246 &< s_2 < 5.680851854247 .
\end{split}
\]

Both widths are \(10^{-12}\). All displayed endpoints are exact rationals.
In particular 20 is excluded as a crossing. The conclusions concern the
ideal dimensionless model only. None uses an unverified floating-point sign.

## Why an inertia gives a continuum count

Write \(Jf(x)=\int_0^x f(y)\,dy\). The clamped \(H^2\) space is isomorphic
to real \(L^2(0,1)\) via \(f=u''\), \(u=J^2f\). This uses precisely the two
conditions at zero and adds no essential condition at the free end.
Use symmetric forms specified by their quadratics

\[
K(f)=\int_0^1 a^3 f^2\,dx,\quad
D(f)=\int_0^1 T\, (Jf)^2\,dx,\quad
M(f)=\int_0^1 a\, (J^2 f)^2\,dx,\quad
Q_s=K+s^2D-16s^2M .
\]

A mode at \(\mu=4s\) corresponds to a nonzero vector in the **bilinear**
kernel of \(Q_s\). Use \(K\) as Hilbert inner product, equivalent to
the usual one since \(2/5\le a\le1\). Let \(B\) represent \(16M-D\)
in this metric. It is compact and self-adjoint. Indeed \(J\) is
Hilbert-Schmidt by its bounded integral kernel, and the two forms factor
via \(J\) or \(J^2\) and bounded weights. Changing the metric multiplies
the representing operator on the left by the bounded inverse of
multiplication by \(a^3\). Each positive speed \(s\) is a crossing exactly
when \(1/s^2\) is an eigenvalue of \(B\), preserving multiplicity.

For any \(b>0\), the span of eigenvectors with eigenvalues \(\ge b\) is
finite-dimensional and on its \(K\)-orthogonal complement the Rayleigh
quotient is \(<b\). To see this, maximize that quotient successively on
orthogonal complements of the selected eigenvectors. Whenever the
supremum is \(\ge b\), a unit maximizing sequence has a weakly convergent
subsequence and \(B\) maps it to a strongly convergent one. Hence the
numerator at the weak limit is the positive supremum. The limit has norm
one, since a smaller norm would allow improvement by normalization.
Variation at the maximizer gives an eigenvector, as each complement is
invariant by symmetry. There can only be finitely many such steps by
compactness, since orthogonal unit eigenvectors with eigenvalues \(\ge b\)
have images separated by at least \(b\). No missing eigenvector at such
an eigenvalue can have a nonzero component in the final complement.

With \(b=1/s^2\), the maximum dimension of a strictly \(Q_s\)-negative
subspace is therefore the crossing count in \((0,s)\), with multiplicities.
The maximum dimension of a \(Q_s\)-nonpositive subspace is the count in
\((0,s]\). Indeed the eigenspaces with eigenvalues \(>b\) or \(\ge b\)
give those dimensions. A larger subspace would intersect their respective
orthogonal complements nontrivially, on which \(Q_s\) is nonnegative or
strictly positive. This works even though \(16M-D\) need not be positive.

## Bounding the omitted functions

Use shifted Legendre polynomials

\[
L_i(x)=\frac1{i!}\frac{d^i}{dx^i}[x^i(x-1)^i]
=\sum_{j=0}^i(-1)^{i-j}\binom{i}{j}\binom{i+j}{j}x^j.
\]

They are orthogonal to lower degrees by \(i\) integrations by parts.
Their squared \(L^2\) norms are \(\binom{2i}{i}\int_0^1 x^i(1-x)^i\,dx
=1/(2i+1)\), and they are complete by polynomial density. For \(i\ge1\),

\[
JL_i=\frac{L_{i+1}-L_{i-1}}{2(2i+1)}.
\]

Testing against degree \(<i-1\) and interchanging integrals gives zero
by orthogonality. Testing against \(L_i\) gives \((JL_i)(1)^2/2=0\).
The leading term gives the indicated coefficient of \(L_{i+1}\), and
\(L_j(1)=1\) from the derivative formula gives the other. Also \(JL_0=x\).

For a tail \(y\) supported at indices \(i\ge N\), \(J\) on the normalized
basis is a sum of two weighted shifts. Each has coefficients of magnitude
\(1/(2\sqrt{(2i+1)(2i\pm1)})\le 1/(2(2N-1))\). The first image has
indices \(\ge N-1\), so in ordinary \(L^2\) norm

\[
\|Jy\|\le\frac{\|y\|}{2N-1},\qquad
\|J^2y\|\le\frac{\|y\|}{(2N-1)(2N-3)}.
\]

Polynomial multiplication of degree \(d\) couples only indices at distance
\(\le d\) by orthogonality. Thus the matrices of \(K,D,M\) have
half-bandwidths at most \(3,5,5\) respectively, since \(T\) has degree
three and \(a\) has degree one. These facts extend to infinite tails
by continuity.

Fix \(N=22\) and \(r=N-5\). Decompose \(f=p+y\) with \(p\) in indices
\(0,\ldots,N-1\) and \(y\) the tail. Write \(p=l+v\) with \(l\) in
indices below \(r\) and \(v\) in the last five retained indices. Set
\(c=1/16\) and let \(I\) denote the ordinary \(L^2\) form. The form

\[
H = K+s^2D-cI \ \ge\ (8/125-c)I > 0
\]

is an inner product since \(T\ge0\). Both \(H(l,y)\) and \(M(l,y)\)
vanish by bandwidth. Let \(P\) be \(H\)-orthogonal projection onto the
first \(r\) indices. Since \(Py=0\),

\[
H(p+y)\ge H(Pp)=H(p)-H(v-Pv).
\]

Writing the first \(N\) matrix of \(H\) in \(l,v\) blocks, the subtracted
term is \(v^\top S v\) in coefficient coordinates, where

\[
S=H_{vv}-H_{vl}H_{ll}^{-1}H_{lv}.
\]

Indeed \(v^\top S v\) is the minimum of \(H(v-l')\) over the low block \(l'\). Also, by
nonnegativity of \(M(v-y)\),

\[
M(p+y)=M(p)+2M(v,y)+M(y)\le M(p)+M(v)+2M(y).
\]

Using \(M(y)\le\|J^2y\|^2\), \(\|p+y\|^2=\|p\|^2+\|y\|^2\) and
\(Q_s=H+cI-16s^2M\), we obtain for every \(f\)

\[
Q_s(f)\ \ge\ Q_s(p)-v^\top S v-16s^2M(v)
+\left[c-\frac{32s^2}{((2N-1)(2N-3))^2}\right]\|y\|^2.
\]

The bracket is at least \(1/16-12800/(43\cdot41)^2>0\) through 20.
This controls the entire missing tail, including its couplings.

Let \(A\) be \(Q_s\) restricted to the first \(N\) modes and \(F\)
the lower matrix obtained by subtracting \(S+16s^2M_{vv}\) on the last
five positions only. Every strictly negative subspace of \(A\) gives
one for \(Q_s\). Every nonpositive subspace of \(Q_s\) projects injectively
to a nonpositive subspace of \(F\) by the last inequality. At speeds
where \(F\) is nonsingular we thus have

\[
\operatorname{neg}(A)
\ \le\ \#(0,s)\ \le\ \#(0,s]\ \le\ \operatorname{neg}(F).
\]

Here \(\operatorname{neg}\) counts negative eigenvalues with multiplicity.
Matching negative indices certify the count and exclude endpoint equality.

## Exact arithmetic and reproduction

In a fresh directory with the evidence files in evidence/ run the first
command for the main check and the second for a separate implementation
of the matrices and sign checks. Both use only Python 3.9+ standard modules.

    python3 -B -S evidence/solve.py
    python3 -B -S evidence/independent.py

The test speeds were chosen using rational bisection on finite restrictions.
Only the five fixed endpoint checks below enter the proof.
The main check forms Gram matrices by direct integration of monomials,
using \(J^d x^i=i!x^{i+d}/(i+d)!\) for \(d=0,1,2\) and expanding the weights.
In particular \(T=31/80-x/8-37x^2/80+x^3/5\). It changes basis using the
displayed binomial coefficients and exact common denominators.
Integer and rational arithmetic has zero rounding error.

At step \(i\), symmetric elimination subtracts \(a_{ij}a_{ik}/a_{ii}\)
from a trailing entry \(a_{jk}\). Completing a square splits off the
pivot by congruence and makes its sign contribute to the inertia.
Bandwidth five is preserved because the affected rows and columns are
all among the next five. The first \(r\) steps on \(H\) produce \(S\).
All pivots used are checked nonzero. The resulting negative pivot counts
are

| Speed | Restriction \(A\) | Lower bound \(F\) |
|---|---:|---:|
| 1.033632282409 | 0 | 0 |
| 1.033632282410 | 1 | 1 |
| 5.680851854246 | 1 | 1 |
| 5.680851854247 | 2 | 2 |
| 20 | 2 | 2 |

The second calculation builds the same entries using shifts for \(J\)
and the recurrence for \(xL_i\) with coefficients
\((i,2i+1,i+1)/(2(2i+1))\) on indices \(i-1,i,i+1\), omitting the first
term at zero. This follows from orthogonality and the leading coefficient
for the upward shift, symmetry for the downward shift, and evaluation
at one. It uses \(T=(1-x)(31+21x-16x^2)/80\). It checks signs with
integer Bareiss elimination on \(A\) and on the augmented matrix

\[
\begin{pmatrix}
-H_{ll} & H_{l,*}\\
H_{*,l} & cI-16s^2(M+\widehat M_{vv})
\end{pmatrix}.
\]

Here the star means all retained indices and the hat embeds a block by
zero extension. In these coordinates \(I\) has entries \(\delta_{ij}/(2i+1)\).
The Schur complement of \(-H_{ll}\) is \(F\), since
\(H-H_{*,l}H_{ll}^{-1}H_{l,*}=\widehat S\) on those indices.
Thus the first \(r\) negative pivots are removed. Positive row scalings
to clear denominators preserve signs of leading principal minors.
The signs of consecutive minor ratios, starting with minor 1 of order
zero, are exactly the symmetric pivot signs.

A useful failed shortcut occurs at \(5.680851854247\). With \(N=16\)
the restriction alone has only **one** negative direction while the
lower matrix allows two. The \(N=22\) check proves that the true count
there is **two**. Thus treating the smaller discrete count as exact
would miss a crossing. The supplied earlier example also has different
parameters. No continuum count is taken from it.

The two unit jumps in the table give exactly one crossing of multiplicity
one in each stated interval. The final count excludes all others in the
requested range.
