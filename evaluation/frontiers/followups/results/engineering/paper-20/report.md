# Two simple crossings of the four-times-spin line

For the stated dimensionless weak problem, with taper \(3/5\) and hub radius \(1/8\), the complete list in \(0<s\le 20\) is

| Open interval for \(s\) | Nullspace dimension |
|---|---:|
| \((1.033632282409,\ 1.033632282410)\) | 1 |
| \((5.680851854246,\ 5.680851854247)\) | 1 |

All printed endpoints are exact rationals. Each interval has width \(10^{-12}\). There is no crossing at 20. No conclusion uses an unverified floating-point sign. These statements concern only the ideal model.

The polynomial trial space below corresponds to degree 21 in displacement. A finite count by itself would give only one direction of the required estimate. The additional bound here controls every omitted curvature by its weighted energy and computes its entire coupling to that finite space. The earlier comparison in the question uses a different taper, hub and harmonic, so its two crossings supply no count or numerical input for this case.

## 1. Proof of the counting rule

Let \(Jf(x)=\int_0^x f(y)\,dy\) on real \(L^2(0,1)\), with \(J^*f(x)=\int_x^1 f(y)\,dy\) in ordinary \(L^2\). Curvature \(f=u''\) is a bijective coordinate on the specified clamped space, since \(u=J^2 f\), \(u'=Jf\) by the one-dimensional Sobolev fundamental theorem. Thus all test curvatures are allowed. The free-end conditions are already encoded in the weak problem.

Write
\[
 a=1-3x/5,\qquad T=31/80-x/8-37x^2/80+x^3/5.
\]
Indeed \(T(1)=0\) and \(T'=-(1/8+x)a\), so \(T\ge0\). Substituting \(\mu=4s\) gives the form
\[
 Q_s(f,g) = \int_0^1 \big[a^3 fg+s^2 T(Jf)(Jg)-16s^2a(J^2 f)(J^2 g)\big]\,dx .
\]
A crossing is equivalent to \(Q_s(f,g)=0\) for all \(g\), with \(f\ne0\).

Equip \(L^2\) with inner product \((f,g)_D=\int a^3 fg\). This norm is equivalent to the ordinary one since \(2/5\le a\le1\). Using coefficients as multiplication operators, set
\[
 K=a^{-3}\big[16(J^*)^2 a J^2-J^*TJ\big].
\]
Then \(Q_s(f,g)=((I-s^2 K)f,g)_D\). The integral kernel of \(J\) is square integrable, hence \(J\) is compact, and the multipliers are bounded. Thus \(K\) is compact and the displayed symmetric form gives self-adjointness in the weighted inner product.

By the compact self-adjoint spectral theorem each positive eigenvalue \(\lambda\) gives exactly the speed \(\lambda^{-1/2}\) with the same eigenspace dimension, and conversely. This correspondence is independent of any branch labeling. For \(s>0\) the counts \(C_{<}(s)\) and \(C_{\le}(s)\) of crossings strictly below and through \(s\), with multiplicity, are the numbers of eigenvalues strictly above and at least \(1/s^2\), respectively. Both are finite. Equivalently, these counts are the maximal dimensions of subspaces on which \(Q_s\) is negative definite and nonpositive, respectively. Indeed, take the corresponding eigenvector spans. On their weighted orthogonal complements the form is respectively nonnegative and positive definite by the same spectral decomposition. A larger subspace would meet the relevant complement nontrivially.

## 2. Quantitative bound on every omitted curvature

Take \(N=20\) and split \(f=p+z\) by **ordinary** \(L^2\) orthogonality, with \(p\) of degree \(<N\) and \(z\) orthogonal to those polynomials. Let \(E_m\) denote the orthogonal complement of polynomials of degree \(<m\), so \(z\in E_N\).

For the shifted Legendre polynomials \(L_i(x)=P_i(2x-1)\), the functions \(\phi_i=\sqrt{2i+1}\,L_i\) form an orthonormal basis. For \(i\ge1\),
\[
 J\phi_i=\frac{\phi_{i+1}}{2\sqrt{(2i+1)(2i+3)}}-
          \frac{\phi_{i-1}}{2\sqrt{(2i+1)(2i-1)}} .
\]
For completeness, \(L_i=(d/dx)^i[x^i(x-1)^i]/i!\) gives orthogonality to lower powers by parts, leading coefficient \(\binom{2i}{i}\), and squared norm \(\binom{2i}{i}\int_0^1x^i(1-x)^i\,dx=1/(2i+1)\). Polynomials are dense. For \(i\ge1\), \(J L_i\) is orthogonal to degrees below \(i-1\) by applying \(J^*\) to a test polynomial, and orthogonal to \(L_i\) since \(\int (J L_i)L_i=(\int L_i)^2/2=0\). Its leading coefficient and its value zero at 1, where \(L_j(1)=1\), give \(J L_i=(L_{i+1}-L_{i-1})/[2(2i+1)]\).

On \(E_m\) for \(m\ge1\), each of the two shifts in the formula for \(J\phi_i\) has norm at most \(1/[2(2m-1)]\) by orthonormality. Thus \(J E_m\subset E_{m-1}\) and \(\|Jw\|_2\le\|w\|_2/(2m-1)\) there. Applying this twice yields
\[
 \|J^2 z\|_2\le \frac{\|z\|_2}{39\cdot37}.
\]
Use \(T\ge0\), \(a\le1\), and \(s\le20\). Throughout the entire range,
\[
 Q_s(z,z)\ge\int a^3z^2-\delta\|z\|_2^2\ge\alpha\int a^3z^2,\qquad
 \delta=\frac{6400}{(39\cdot37)^2}=\frac{6400}{2082249},\quad \alpha=\frac{9}{10}.
\]
The last inequality follows from \(\delta\le(1-\alpha)(2/5)^3\).

## 3. Finite matrices giving both directions of the count

Let \(e_i=x^i\) for \(0\le i<N\), and \(p=\sum_i c_i e_i\). With \(s\) fixed, define
\[
 r_i=a^3e_i+s^2 J^*(T J e_i)-16s^2(J^*)^2(a J^2 e_i),
 \qquad G_{ij}=\int r_i e_j=Q_s(e_i,e_j).
\]
Since \(r_i\) has degree at most \(i+5\), its ordinary projection \(h_i\) onto \(E_N\) is exactly
\[
 h_i=\sum_{m=N}^{N+4}(2m+1)L_m\int L_m r_i .
\]
Thus \(Q_s(p,z)=\int h z\), \(h=\sum_i c_i h_i\). There is no truncation error in this coupling.

For \(0\le x\le1\), the series for \((1-3x/5)^{-3}\) has nonnegative coefficients with sum \(125/8\). Replacing \(x^j\) for \(j\ge2\) by \(x^2\) shows
\[
 a^{-3}\le 1+(9/5)x+(513/40)x^2\le 1+2x+13x^2=:P(x).
\]
Completing the square gives \(2hz+\alpha a^3z^2\ge-h^2/(\alpha a^3)\ge-P h^2/\alpha\) pointwise. Thus
\[
 Q_s(p+z,p+z)\ge c^{\mathsf{T}} G c+\int(2 h z+\alpha a^3 z^2)
 \ge c^{\mathsf{T}} B c,\qquad
 B_{ij}=G_{ij}-\alpha^{-1}\int P h_i h_j .
\]

Write \(n_-\) and \(n_{\le0}\) for negative and nonpositive matrix inertia. Restricting to the trial polynomials gives the left bound in
\[
 \boxed{n_-(G)\ \le\ C_{<}(s)\ \le\ C_{\le}(s)\ \le\ n_{\le0}(B).}
\]
For the right bound, projection onto \(p\) is injective on any nonpositive subspace of \(Q_s\), because \(Q_s(z,z)>0\) for every nonzero \(z\in E_N\). Its image is a nonpositive subspace of \(B\) by the displayed estimate. Its dimension cannot exceed \(n_{\le0}(B)\), by projection onto the nonpositive eigenspace of that real symmetric matrix.

## 4. Exact sign certificate and conclusion

Run from the directory containing the supplied evidence folder, with Python 3.8 or newer and its standard library.

~~~sh
python3 -B -S evidence/solve.py
~~~

Every speed and polynomial coefficient used in this endpoint calculation is rational. The code forms the polynomials in ascending powers, using \(\int x^j=1/(j+1)\), ordinary antiderivatives at the two endpoints, and the Rodrigues expansion
\[
 L_m=\sum_{j=0}^m(-1)^{m-j}\binom{m}{j}\binom{m+j}{j} x^j .
\]
It also verifies that \(r_i-h_i\) has degree \(<N\) and that the first \(N\) moments of \(h_i\) vanish. For each symmetric matrix \(M=G,B\), eliminate in order from index 0 to 19. At pivot \(d=M_{ii}\ne0\), replace the trailing upper triangle by \(M_{jk}-M_{ij}M_{ik}/d\) for \(i<j\le k\). Each step is a congruence by completing a square, splitting off the scalar \(d\). Hence the negative pivot count is the negative inertia. The calculation rejects any zero pivot, and none occurred. The arithmetic uses arbitrary precision integers and fractions, so its rounding error is zero.

| \(s\) | Negative pivot indices of \(G\) | Negative pivot indices of \(B\) | \(C_{<}(s)=C_{\le}(s)\) |
|---:|:---|:---|---:|
| 1.033632282409 | none | none | 0 |
| 1.033632282410 | 12 | 12 | 1 |
| 5.680851854246 | 0 | 0 | 1 |
| 5.680851854247 | 0, 17 | 0, 17 | 2 |
| 20 | 0, 1 | 0, 1 | 2 |

Equality of the bounds excludes a crossing at each tested endpoint, including 20. Each of the two indicated intervals contributes exactly one dimension and thus exactly one simple crossing. Since the total through 20 is two, the rest of the range has none.

## 5. Second check and limit of a coarser estimate

An alternative exact implementation uses a different basis, form assembly, and sign calculation. Run

~~~sh
python3 -B -S evidence/crosscheck.py
~~~

It evaluates \(Q_s(L_i,L_j)\) from the original weak form using the integration recurrence above, \(J L_0=(L_0+L_1)/2\), and multiplication
\[
 xL_i=\tfrac{1}{2} L_i+\frac{i+1}{4i+2} L_{i+1}+\frac{i}{4i+2} L_{i-1}
\]
with the last term omitted at \(i=0\). This identity follows by orthogonality, leading coefficients, and reflection \(L_i(1-x)=(-1)^i L_i(x)\). In these coordinates the retained block gives \(G\) and \(C_{im}=Q_s(L_i,L_m)\) for \(N\le m<N+5\) gives the coupling. The correction subtracted from \(G\) is \(C W C^{\mathsf{T}}\) with
\[
 W_{mn}=\alpha^{-1}(2m+1)(2n+1)\int P L_m L_n .
\]
Scaling each whole matrix by a positive common denominator, the script uses fraction-free elimination to check successive leading principal minors. The pivot signs equal signs of ratios of consecutive minors, starting with the empty minor 1. Changing the basis from powers to \(L_i\) preserves each leading minor's sign by triangular congruence. The second calculation gives the same table.

One attempted simplification loses the endpoint certificate. Using only \(P=125/8\), the maximum of \(a^{-3}\), gives negative indices \(0,1,19\) for \(B\) at 20 while \(G\) has \(0,1\). This leaves room for a third crossing in the bound. The last line of the second check reproduces this failure. The quadratic majorant in Section 3 retains enough spatial information to close the gap.
