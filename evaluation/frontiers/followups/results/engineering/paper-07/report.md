# Certified crossings for the tapered rotating beam

In the stated dimensionless weak model there are **exactly two crossings** in \(0<s\le 20\). Each has a one-dimensional mode space. The endpoints below are exact decimals and the intervals are open.

| Spin speed \(s\) | Width | Multiplicity |
|---|---:|---:|
| \((1.033632282409,\ 1.033632282410)\) | \(10^{-12}\) | 1 |
| \((5.680851854246,\ 5.680851854248)\) | \(2\cdot10^{-12}\) | 1 |

In particular, \(20\) is excluded. No conclusion uses an unverified floating-point sign.

The central step is to bound the quadratic form **from below on every admissible function**. With 16 coefficients for curvature, just five more coefficients capture its entire interaction with the omitted part. We bound the remaining quadratic term by a projected square and a strictly positive multiple of the omitted norm. This gives an upper count alongside the trial-space lower count.

## Proof of the counting rule

Write \(Jw(x)=\int_0^x w(t)\,dt\) on ordinary real \(L^2(0,1)\). Setting \(w=u''\) gives a bijection from \(\{u\in H^2(0,1):u(0)=u'(0)=0\}\) onto \(L^2\), with \(u=J^2w\) and \(u'=Jw\). This uses just the two given traces and imposes no condition at the free end. Use the equivalent Hilbert inner product
\[
 B(w,v)=\int_0^1 a^3 wv,\qquad 2/5\le a=1-3x/5\le 1.
\]
Let
\[
 C(w,v)=16\int_0^1 a(J^2w)(J^2v)-\int_0^1 T(Jw)(Jv),
 \quad Q_s=B-s^2C,\quad Q_s[w]=Q_s(w,w).
\]
Here \(T=31/80-x/8-37x^2/80+x^3/5\ge0\) by the supplied integral. The operator \(K\) defined by \(B(Kw,v)=C(w,v)\) is self-adjoint in \(B\) and compact. Indeed \(J\) has a square-integrable triangular kernel, hence can be approximated in operator norm by finite-rank operators using step kernels. The remaining multipliers, including \(a^{-3}\), are bounded. Thus \(Q_s(w,v)=0\) for all \(v\) is precisely \(Kw=s^{-2}w\) for \(s>0\). The resulting frequency \(4s\) is positive and the bijection preserves the dimension of the mode space.

For \(t=s^{-2}\), the number of crossings through \(s\), counted with the requested multiplicities, is the number of independent eigenvectors with eigenvalues \(\lambda\ge t\). These eigenvectors span a nonpositive space for \(Q_s\) by orthogonality of distinct eigenspaces. Thus any upper bound on the dimension of such a space bounds the inclusive count.

Conversely, if \(Q_s\) is negative definite on a \(k\)-dimensional subspace, there are at least \(k\) eigenvectors with eigenvalues **strictly above** \(t\), hence crossings strictly before \(s\). To see this, after extracting fewer than \(k\) orthonormal eigenvectors, their \(B\)-orthogonal complement is invariant and still meets that negative space nontrivially. There the supremum \(\theta\) of \(B(Kw,w)\) over \(B\)-unit vectors exceeds \(t\) and is attained by an eigenvector. Indeed, on this complement \(D=\theta I-K\) is positive semidefinite. For a maximizing sequence \(w_j\), Cauchy–Schwarz for \(B(D\cdot,\cdot)\) gives
\[
 \|Dw_j\|_B^2\le\|D\|_B B(Dw_j,w_j)\longrightarrow0 .
\]
Compactness of \(K\) gives a convergent subsequence of \(Kw_j\), hence of \(w_j\) since \(\theta>0\). Its limit is the next unit eigenvector. This proves the strict lower count without requiring \(C\) to be positive.

## A bound for the full curvature tail

From here the norm and projections without subscripts use ordinary \(L^2\). Use shifted Legendre polynomials
\[
 P_n(x)=\frac1{n!}\frac{d^n}{dx^n}\big[x^n(x-1)^n\big].
\]
They have leading coefficient \(\binom{2n}{n}\) and \(P_n(1)=1\). Integrating by parts \(n\) times shows orthogonality to lower degrees and gives
\(\|P_n\|^2=\binom{2n}{n}\int_0^1 x^n(1-x)^n dx=1/(2n+1)\).
Polynomial density gives completeness. For \(n\ge1\),
\[
 JP_n=\frac{P_{n+1}-P_{n-1}}{2(2n+1)} .
\]
Indeed \(J^*f(x)=\int_x^1 f(t)\,dt\) raises polynomial degree by at most one, so \(JP_n\) is orthogonal to degrees below \(n-1\). It is also orthogonal to \(P_n\) since \(JP_n(1)=0\). Its leading coefficient and value at 1 give the two displayed coefficients.

On the normalized basis \(\sqrt{2n+1}P_n\), the two shifts in \(J\) have coefficient magnitudes \(1/(2\sqrt{(2n+1)(2n\pm1)})\). On the tail of indices \(n\ge m\ge1\), the two operator norms are each at most \(1/(2\sqrt{4m^2-1})\) by orthogonality within a shift. Their sum bounds the norm of \(J\), whose output starts at index at least \(m-1\). In particular, for \(q\) supported on indices \(n\ge16\),
\[
 \|J^2q\|^2\le\frac{\|q\|^2}{(4\cdot16^2-1)(4\cdot15^2-1)}
 =\frac{\|q\|^2}{919677}.
\]
For all \(0<s\le20\), dropping the nonnegative tension term and using \(a\le1\) gives
\[
 Q_s[q]\ge\int_0^1 a^3 q^2-\frac{6400}{919677}\|q\|^2.
\]
Put \(b=a-1/4\). The identity
\[
 a^3-\tfrac32 b^2=(a-\tfrac12)^3+\tfrac1{32}\ge\tfrac1{32}-\tfrac1{1000}
\]
leaves more than \(1/50\) after subtracting \(6400/919677\). Consequently
\[
 Q_s[q]\ \ge\ \tfrac32\|bq\|^2+\tfrac1{50}\|q\|^2. \tag{1}
\]

## Reducing the two bounds to rational matrices

For any \(w=p+z+r\), split the Legendre expansion into indices \(0\)–\(15\), \(16\)–\(20\) and \(21\) onwards respectively. Take \(q=z+r\). The mixed term \(Q_s(p,r)\) vanishes exactly. In fact its ordinary \(L^2\) pairing against \(r\) uses the polynomial
\[
 a^3 p+s^2\big[J^*(T Jp)-16(J^*)^2(aJ^2p)\big]
\]
of degree at most 20. Also, if \(\Pi\) projects onto degrees at most 19, then \(\Pi(br)=0\) because \(b\) maps every test polynomial of degree at most 19 to degree at most 20 by multiplication. Hence \(\|bq\|\ge\|\Pi(bz)\|\). Combining these facts with (1) gives
\[
 \begin{aligned}
 L_s[p,z]&=Q_s[p]+2Q_s(p,z)+\tfrac32\|\Pi(bz)\|^2+\tfrac1{50}\|z\|^2,\\
 Q_s[w]&\ge L_s[p,z]+\tfrac1{50}\|r\|^2 .
 \end{aligned} \tag{2}
\]
The leading \(16\times16\) block of the matrix of \(L_s\) is exactly the restriction \(Q_s[p]\). Each negative direction of its diagonalization contributes to the strict lower count proved above. If the whole \(21\times21\) matrix has \(j\) negative pivots and every other pivot positive, (2) bounds the inclusive count by \(j\). Indeed, annihilating its \(j\) negative coordinates after congruence diagonalization gives a subspace of codimension \(j\) on which the full \(Q_s\) is strictly positive away from zero, including when only \(r\) is nonzero.

## Exact sign certificate

Use \(P_0,\ldots,P_{20}\) in order. The table gives **all negative pivot positions**, numbered from 1, after symmetric elimination in this order. All remaining pivots are positive.

| \(s\) | Trial block | Full lower bound \(L_s\) | Count both before and through \(s\) |
|---|---|---|---:|
| 1.033632282409 | none | none | 0 |
| 1.033632282410 | 13 | 13 | 1 |
| 5.680851854246 | 1 | 1 | 1 |
| 5.680851854248 | 1, 16 | 1, 16 | 2 |
| 20 | 1, 2 | 1, 2 | 2 |

The rise by one in each interval proves existence and simplicity in each. Equality of the strict and inclusive bounds at all five speeds excludes endpoints. Monotonicity of the count excludes every remaining speed in the range.

To reproduce, run the following from a directory containing the supplied evidence folder. Only Python 3.8 or later with its standard library is needed.

~~~sh
python3 -B -S evidence/solve.py
python3 -B -S evidence/crosscheck.py
~~~

Here is the full arithmetic specification. For \(m_f(d)=\int_0^1 x^d f(x)\,dx=\sum_j f_j/(d+j+1)\) with ascending coefficients \(f_j\), the monomial entry \(Q_s(x^i,x^j)\) is
\[
 m_{a^3}(i+j)+\frac{s^2}{(i+1)(j+1)}
 \left(m_T(i+j+2)-\frac{16m_a(i+j+4)}{(i+2)(j+2)}\right).
\]
Transform by \(P_n=\sum_{k=0}^n(-1)^{n-k}\binom nk\binom{n+k}k x^k\). For indices \(i,j\ge16\) replace that block by
\[
 \tfrac32\sum_{k=0}^{19}(2k+1)\langle P_k,bP_i\rangle\langle P_k,bP_j\rangle
 +\frac{\mathbf1_{i=j}}{50(2j+1)} .
\]
At pivot \(d=C_{kk}\ne0\) update each remaining \(C_{ij}\) to \(C_{ij}-C_{ik}C_{kj}/d\), a completion of the square preserving inertia. The first 16 pivots also apply to the trial block. The program checks every pivot and the tail constant with arbitrary-precision integer fractions. The decimal inputs are parsed exactly, so there is no quadrature or roundoff allowance.

## Cross-checks and limits

The second script rebuilds both coefficient matrices of \(L_s\) by the Legendre integration rule above and the multiplication rule
\[
 xP_n=\tfrac12P_n+\frac{(n+1)P_{n+1}+nP_{n-1}}{2(2n+1)}
\]
with the last term involving \(P_{-1}\) omitted at \(n=0\). This recurrence follows from orthogonality, the leading coefficients and symmetry about \(1/2\). The script checks every entry against the first construction. It then computes integer leading minors after a common positive scaling, using fraction-free elimination. Since each pivot is the ratio of successive leading minors starting with minor 1 of order zero, sign changes reproduce all the pivot positions above.

As a control it also reproduces the supplied earlier example with taper \(1/2\), hub zero, frequency ratio 3 and clamped displacement degree at most 15. At speed 11 the finite matrix has two negative pivots (1 and 3) and no zeros. This checks the discrete calculation only. The earlier example supplied no continuum error bound and used different parameters.

A simpler bound on the current problem was insufficient. Replacing the right side of (1) by \((8/125-6400/919677)\|q\|^2\) is valid using only \(\min a^3\), but produces three negative pivots (1, 2 and 17) in the lower form at 20. It leaves a third crossing undecided. The projected square in (2) closes this gap. The result concerns only the given weak model and makes no equipment prediction.

