# A sharp hot-temperature obstruction for four states

**Result.** Let \(\alpha_*\) be the unique positive root of
\[
 3\alpha_* = e^{-1-\alpha_*},\qquad t_*=\frac{\alpha_*}{1+\alpha_*}.
\]
For all the ordered energies and positive symmetric conductances in the question, **\(m>0\) implies that \(|b(t)|\) is strictly decreasing for \(t_*\le t<1\)**. In particular \(t_*<0.10\). This rules out the hot-preparation target on its entire domain, even with arbitrarily small positive margins. The threshold is sharp for strict reversal with \(m>0\), as a limiting construction below shows. That construction does not keep the two margins bounded away from zero as \(h\) tends to \(t_*\).

I also give a separate small-span example with \(x_4<6\), \(m>0.00100013936\) and \(G>0.00961031878\). The target \(G\ge 0.01\) at small span remains open here. The proof of the hot obstruction is analytic and independent of the numerical search and example.

## 1. Restrictions on the slow left eigenvector

Use the decay operator \(L=-M^\top\) on real functions,
\[
 (Lf)_i=\sum_{j\ne i} q_j d_{ij}(f_i-f_j).
\]
It is self-adjoint in the \(q\)-weighted inner product with quadratic form \(\sum_{i<j}q_iq_jd_{ij}(f_i-f_j)^2\). Its kernel consists of constants. Let \(\lambda\) be its smallest positive eigenvalue, with eigenvector \(f\) of \(q\)-weighted mean zero.

For any triple \(i<j<k\), strict failure of its test gives **both**
\[
 \Delta=d_{jk}-d_{ik}>0,\qquad
 H_{ijk}=(q_i-q_j)(d_{ij}-d_{ik})+(q_j+q_k/2)\Delta>0.
\]
Here \(H\) is the upper-branch residual. On \(K\le1\) the lower residual \(q_j\Delta\) is positive and \((q_i+q_j)(d_{ij}-d_{ik})\ge q_j\Delta\), giving \(H>0\). On \(K\ge1\) the last inequality reverses and \(H>0\) would be impossible for \(\Delta\le0\). This argument includes the specified equality convention. Only the signs have been transferred between branches.

Use the notation
\[
 (q_1,q_2,q_3,q_4)=(1,u,v,w),\quad S=1+u,\quad T=S+v,\quad Q=T+w.
\]
Denote the conductances in lexicographic order by \((a,b,\ell,d,e,k)\), so
\[
 \delta=d-b>0,\qquad \varepsilon=e-\ell>0,\qquad \gamma=k-e>0,
 \qquad B=(b+d)/2,\qquad C=(\ell+e)/2.
\]
The symbol \(b\) without an argument in this section is the conductance \(d_{13}\).

### First restriction

One can orient \(f\) so that
\[
 \tau=(f_1-f_2)/2>0,\qquad g=(f_1+f_2)/2-f_3>0,\qquad p=-f_4>0. \tag{1}
\]

For \(\tau,p\), take the \(q\)-orthogonal basis of the mean-zero space whose \(r\)-th member, \(r=1,2,3\), is 1 on the first \(r\) states, \(-\sum_{i\le r}q_i/q_{r+1}\) on the next, and zero later. Normalize by positive factors. The symmetric matrix of \(L\) in this basis has strictly negative off-diagonal entries. Indeed for \(r<s\), applying \(L\) to member \(s\) on the first \(r+1\) states gives a positive linear combination of the columns \(d_{ij}\) with \(j\ge s+1\). Each such column strictly increases in \(i\) there by \(\Delta>0\), so its inner product with member \(r\) is negative. Perron–Frobenius applied to a sufficiently large scalar identity minus this matrix gives a simple lowest eigenvalue on this space and strictly positive basis coefficients for an oriented eigenvector. The first coefficient gives \(\tau>0\), the last \(p>0\).

For \(g\), put \(j=(f_1+f_2)/2-f_4\). The coordinates \((\tau,g,j)\) determine \(f\) modulo constants. Directly taking these differences of \(Lf\) gives the matrix
\[
 \begin{pmatrix}
 Sa+vB+wC & -v\delta/2 & -w\varepsilon/2\\
 -H_{123}-w\varepsilon/2 & vB+b+ud+wk & w(C-k)\\
 -H_{124}-v\delta/2 & v(B-k) & wC+\ell+ue+vk
 \end{pmatrix}.
\]
If \(B\le k\), all off-diagonal entries are nonpositive and both directions linking the first coordinate to the other two are strictly negative. The same Perron–Frobenius argument for an irreducible nonnegative shifted matrix gives \(g>0\) since \(\tau>0\). The quotient by constants is isomorphic to the mean-zero restriction.

If \(B>k\), increase the last conductance continuously to \(B\) with the others fixed. This preserves all the column inequalities \(\Delta>0\) and \(H_{123},H_{124}\). The simple eigendirection normalized by \(\tau=1\) varies continuously. To obtain \(g>0\) it suffices to exclude a zero while \(k\le B\).

Suppose \(g=0\). Rows two and three give, with \(D=\ell+ue+vk\),
\[
 (-j)w(k-C)=(H_{123}+w\varepsilon/2)\tau>0,\qquad
 (\lambda-wC-D)(-j)=(H_{124}+v\delta/2)\tau.
\]
The Rayleigh quotient of \((1,1,1,-T/w)\) gives \(\lambda\le QD/T\), hence
\[
 \lambda-wC-D\le w(D/T-C)
 =w[v(k-C)-(1-u)\varepsilon/2]/T < wv(k-C)/T.
\]
It would follow that \(T(H_{124}+v\delta/2)<v(H_{123}+w\varepsilon/2)\). Yet the left side minus the right side is exactly
\[
 S H_{124}+v[(1-u)(B-\ell)+u\varepsilon]>0,
\]
since \(B\ge k>\ell\). This proves (1).

### Second restriction

By (1) and centering,
\[
 \begin{split}
 T f&=\tau F_1+gF_2+pF_3,\\
 F_1&=(2u+v,-(2+v),-(1-u),0),\\
 F_2&=(v,v,-S,0),\\
 F_3&=(w,w,w,-T).
 \end{split}                                                     \tag{2}
\]
In particular \(f_1>0\). We need a quantitative bound preventing the fourth component from being too small,
\[
 p>\kappa f_1,\qquad
 \kappa=\frac{(1-u)(1-v)}{D_0},\qquad
 D_0=2u+2v-uv+\tfrac w2(3+u-v).                                 \tag{3}
\]

For its proof scale \(f_1=1\), and write \(r=-f_2,\ s=-f_3\). Both \(r,s>-1\) by (1). We have \(ur+vs+wp=1\) and \(s>(r-1)/2\), whence
\[
 (2u+v)s>1-u-wp.
\]
Set \(A_u=(u+w/2)/(1-u)\), \(A_v=(v+w/2)/(1-v)\), so \(A_u>A_v\). The signs \(H_{124},H_{134}>0\) imply \(a>\ell-A_u\varepsilon\) and \(b>\ell-A_v(\varepsilon+\gamma)\). Row one of \(Lf=\lambda f\) therefore gives
\[
 Q\ell-\lambda
 <uA_u\varepsilon(1+r)+vA_v(\varepsilon+\gamma)(1+s)
 <A_u T\varepsilon+vA_v\gamma(1+s).
\]
Row four gives exactly
\[
 (Q\ell-\lambda)p=\varepsilon[1-(u+v+w)p]+v\gamma(s-p).
\]
As \(\varepsilon,\gamma>0\), combining these displays gives at least one of
\[
 p>\frac1{u+v+w+A_uT},\qquad p>\frac{s}{1+A_v(1+s)}.              \tag{4}
\]
The first right side is \((1-u)/[2u+v+w(3-u+v)/2]\), exceeding \(\kappa\) because its denominator is smaller than \(D_0\). For the second, if \(wp\ge1-u\), (3) is immediate. Otherwise the second expression increases in \(s\), so
\[
 p>\frac{(1-v)(1-u-wp)}
 {(1+w/2)(2u+v)+(v+w/2)(1-u)}.
\]
Here substituting the lower bound on \(s\) and enlarging the resulting denominator only weakens the bound. Moving the term in \(wp\) to the left gives (3).

## 2. Reduction to two inequalities

Put \(x=x_2,\ y=x_3,\ z=x_4\). For \(0<t<1\), write
\[
 A=tx,\quad B=ty,\quad C=tz,\qquad
 P=e^{-A},\quad R=e^{-B},\quad W=e^{-C},\qquad Z_3=1+P+R,\quad Z=Z_3+W .
\]
Here \(B,C\) are now scaled energies. For the vectors (2) write \(N_i=-F_i\cdot(1,P,R,W)\). Explicitly
\[
 \begin{split}
 N_1&=(2+v)(P-u)+(1-u)(R-v),\\
 N_2&=S(R-v)-v(P-u),\\
 N_3&=T(W-w)-w(P-u)-w(R-v).
 \end{split}
\]
All are positive, using \((P-u)/u<(R-v)/v<(W-w)/w\). Hence \(b(t)<0\) in the chosen orientation and \(T|b(t)|=(\tau N_1+gN_2+pN_3)/Z\).

For each \(i\) define
\[
 J_i=-t N_i'/N_i,\qquad
 M_i=N_i[ZJ_i-AP-BR-CW]=-tZ^2 (N_i/Z)'.
\]
Set \(\alpha=t/(1-t)\) and \(L_\alpha(a)=a/(1-e^{-a/\alpha})\). This increasing function gives the scaled logarithmic decay rate of \(P-u,\ R-v\) at arguments \(A,B\), respectively. Thus
\[
 J_1\ge L_\alpha(A),\qquad J_2\ge L_\alpha(B).
\]
Indeed the first is a positive weighted average, and the second subtracts a term of lower decay rate while keeping a positive denominator.

For \(i=1,2\) put \(E_i=Z_3 J_i-AP-BR\). Two cancellations give the stronger bounds
\[
 \begin{array}{ll}
 N_1=(2+R)(P-u)+(1-P)(R-v),&
 N_1 E_1=T[(2+R)AP+(1-P)BR],\\
 N_2=(1+P)(R-v)-R(P-u),&
 N_2 E_2=T[(1+P)BR-RAP].
 \end{array}
\]
These follow by expanding \(J_i N_i=-tN_i'\) in the original expressions for \(N_i\). The same weighted-average argument now gives
\[
 E_1\ge T L_\alpha(A),\qquad E_2\ge T L_\alpha(B).                \tag{5}
\]
Also
\[
 M_i=N_i[E_i-(C-J_i)W]\quad(i=1,2),\qquad
 M_3=Q W(CZ_3-AP-BR)>0.
\]
By (2)–(3), \(p>r_1\tau+r_2 g\), where
\[
 r_1=\kappa(2u+v)/T,\qquad r_2=\kappa v/T .
\]
Consequently, to show \(\tau M_1+gM_2+pM_3>0\), it suffices to prove \(M_i+r_i M_3\ge0\) for \(i=1,2\).

Suppose to the contrary that \(M_i+r_i M_3\le0\) for one such \(i\). Then \(M_i<0\), and \(C>J_i\). Since \(E_i>0\), we have \(M_3> QW Z_3(C-J_i)\). With \(U_i=e^{-1-J_i}\), it follows that
\[
 E_i < (C-J_i)W\left(1-\frac{r_i Q Z_3}{N_i}\right)
 \le U_i\left(1-\frac{r_i Q Z_3}{N_i}\right).                    \tag{6}
\]
The parenthesis must be positive, and \(\max_c (c-J_i)e^{-c}=U_i\).

## 3. Exclusion of (6) for \(t\ge t_*\)

Throughout this section \(\alpha\ge\alpha_*\), where \(0.109<\alpha_*<1/9\) by substitution. Two elementary bounds will be useful:
\[
 L_\alpha(A)\ge \alpha+A/2,\qquad
 (1+u)L_\alpha(A)\ge 2\alpha-\min(\alpha A,3\alpha^2/4).           \tag{7}
\]
For the first use \(L_\alpha(A)=A[1+\coth(A/(2\alpha))]/2\). For the second put \(s=A/\alpha\), so \(u=e^{-A-s}\). Then
\[
 (1+u)L_\alpha(A)=A\coth(s/2)-\frac{A(1-e^{-A})}{e^s-1}.
\]
The first term is at least \(2\alpha\). The last is at most \(\alpha A\) and at most \(\alpha^2 s^2/(e^s-1)\). To bound this ratio use
\[
 (e^s-1)/s^2\ge 1/s+1/2+s/6+s^2/24>4/3 .
\]
For \(s\le1\) the first two terms suffice. For \(s\ge1\) use \(1/s+s/6\ge2/\sqrt6\) and \(s^2/24\ge1/24\).

### Common consequences of (6)

For \(\alpha\ge1/3\), \(E_i\ge\alpha>e^{-1-\alpha}\ge U_i\) is already a contradiction. For \(1/6\le\alpha\le1/3\), (5)–(7) give \(E_i\ge 2\alpha-3\alpha^2/4\ge5/16>e^{-7/6}\ge U_i\). Hence \(\alpha<1/6\), or \(t<1/7\).

Let \(a_i=A\) for \(i=1\) and \(a_i=B\) for \(i=2\). Then \(E_i,J_i\ge L_\alpha(a_i)\), so (6) implies
\[
 L_\alpha(a_i)<e^{-1-L_\alpha(a_i)},\qquad L_\alpha(a_i)<0.28.
\]
In fact \(a_i<0.26\), since \(L_\alpha\) increases with its argument and with \(\alpha\), and \(L_{0.109}(0.26)>0.28\). Thus \(P>3/4\), and also \(R>3/4\) if \(i=2\).

On the other hand
\[
 (C-0.109)e^{-C}>E_i\ge 2\alpha-3\alpha^2/4>0.209.
\]
Since \((0.43-0.109)e^{-0.43}<0.209\) and the function is increasing up to \(C=0.43\), we get \(C>0.43\). Therefore \(w/u=e^{-(C-A)/t}<e^{-1.19}<1/3\). This improves (3) by bounding its denominator,
\[
 \frac32(2u+v)-D_0>
 (u-v)(1/2-u/6)+uv>0.                                           \tag{8}
\]

### Case \(i=1\)

We have \(N_1\le3(1-u)\), \(Z_3>7/4\), \(Q>T\), so (8) gives
\[
 \frac{r_1 Q Z_3}{N_1}>\frac7{18}(1-v).
\]
For \(v\le1/2\), using \(U_1\le e^{-1-\alpha_*}=3\alpha_*\), (5)–(7) show
\[
 \frac{E_1}{U_1}\ge
 \frac{(2+v)\alpha_*-3\alpha_*^2/4}{3\alpha_*}
 \ge \frac{23}{36}+\frac v3\ge 1-\frac7{18}(1-v).
\]
Here \((2+v)\alpha-3\alpha^2/4\) is increasing in the range used. For \(v\ge1/2\), (7) gives
\[
 E_1\ge (2+v)\alpha + A(v/2-\alpha)\ge(2+v)\alpha,
\]
so \(E_1/U_1\ge(2+v)/3\ge1-7(1-v)/18\). Both contradict (6).

### Case \(i=2\)

Now \(Z_3>5/2\) and \(y=B/t<3\). We first prove
\[
 \frac{E_2}{U_2}\ge\frac T3 P_0(y),\qquad P_0(y)=1+y/2+0.07y^2.    \tag{9}
\]
The expression \(L_\alpha(B)=ty/(1-e^{-(1-t)y})\) increases in \(t\). At \(t=t_*\) it equals \(\alpha_* H\) with \(s=y/(1+\alpha_*)\), \(H=s/(1-e^{-s})\). For \(0<s<4\), \(H\ge(1+s/4)^2\). Indeed
\[
 e^s\le \left(\frac{1+s/4}{1-s/4}\right)^2
\]
follows by taking logs and using \(\operatorname{atanh}(r)\ge r\) for \(0\le r<1\). Using (5) and the defining equation for \(\alpha_*\), we obtain
\[
 E_2/U_2\ge T\alpha_*H e^{1+\alpha_* H}
 \ge (T/3) H[1+\alpha_*(H-1)].
\]
Substitute \(H\ge 1+s/2+s^2/16\). The last product after \(T/3\) is at least \(1+y/2+(1+5\alpha_*)y^2/[16(1+\alpha_*)^2]\). The quadratic coefficient exceeds \(0.07\), proving (9).

If \(u\le2v\), then \(D_0<(15/2)v\) by (8) and \(N_2\le(1+u)(1-v)\). Thus
\[
 \frac{r_2 Q Z_3}{N_2}>\frac{1-u}{3(1+u)}.
\]
Since \(y=-\log v\ge2(1-v)/(1+v)\) and \(v\le u\), (9) gives
\[
 E_2/U_2\ge \frac{2T}{3(1+v)}
 \ge 1-\frac{1-u}{3(1+u)} .
\]
This contradicts (6).

If \(u>2v\), then \(T>1+3e^{-y}\). The function \(e^{-y}P_0(y)\) is convex for \(y\ge0\), with second derivative \(e^{-y}(0.14+0.22y+0.07y^2)\). Its tangent at 2 gives
\[
 (1+3e^{-y})P_0(y)\ge P_0(y)+3e^{-2}(5.28-1.5y)
 > 3.0592-0.085y+0.07y^2>3 .
\]
Here \(y<3\) and \(e^{-2}>0.13\). Now (9) contradicts (6) again.

This completes the proof that \((|b(t)|)'<0\) throughout the claimed interval. All decimal inequalities used in the proof are loose rational estimates. For a direct check of exponentials at positive arguments \(r\le3\), sum through degree 16 and bound the remaining tail by \(r^{17}/[17!(1-r/18)]\).

## 4. Sharpness for strict reversal

Fix any \(0<h<t_*\). Put \(z=1/h+1/(1-h)\). For sufficiently small \(\eta>0\) use
\[
 x_2=\eta^2,\quad x_3=\eta,\quad x_4=z,\qquad
 d=(1/2,1,1,2,1+2\eta^2,1+3\eta^2).
\]
All lower residuals are positive. The four upper residuals are
\[
 -\tfrac12(1-u)+u+v/2,\quad
 -\tfrac12(1-u)+2\eta^2(u+w/2),\quad
 3\eta^2(v+w/2),\quad
 (u-v)(1-2\eta^2)+(v+w/2)\eta^2.
\]
They too are positive for small \(\eta\), since \(1-u\le\eta^2\).

In the limit \(\eta=0\) the first three states have equal \(q\), and the fourth couples equally to them. The two contrast modes supported on the first three have decay rates \(w+\lambda_\pm\), with \(\lambda_\pm=(7\pm\sqrt7)/2\) from the three-state Laplacian with edge weights \((1/2,1,2)\). The remaining positive rate is \(3+w\). The slow eigenvalue is simple and its eigenvector has \(f_4=0,\ f_1=1,\ f_3=-1/(5-\lambda_-)<0\), using the third row and \(f_1+f_2+f_3=0\).

Continue this eigenvector with \(f_1=1\). Its entries remain bounded and converge by simplicity. The fourth equation and centering give
\[
 (Q-\lambda)f_4=2u\eta^2(f_2-f_4)+3v\eta^2(f_3-f_4).
\]
As \(Q-\lambda\) tends to \(3-\lambda_->0\), \(f_4=O(\eta^2)\). Subtracting the bath weights from the numerator of \(b(t)\) now gives, for every fixed \(0<t<1\),
\[
 \lim_{\eta\downarrow0}\frac{|b(t)|}{\eta}
 =\frac{1}{5-\lambda_-}\frac{1-t}{3+e^{-tz}}.
\]
The right side has positive derivative at \(t=h\) precisely when
\[
 (z-1/(1-h))e^{-hz}>3/(1-h),
\]
which holds by the choice of \(z\) and \(h/(1-h)<\alpha_*\). Choose a fixed \(c>h\) sufficiently close to \(h\) so that the limiting value increases. Then \(G>0\) for all sufficiently small positive \(\eta\), proving sharpness. These are strict counterexamples with no fixed lower bound on \(m\). In particular they cannot evade the hot obstruction.

---

# Reversal at energy span below six

I obtain a new small-span example with **m > 0.00100013936085** and **G > 0.00961031878834**. These improve on the two quoted small-span search values. This point falls short of G = 0.01 and uses a very hot preparation.

Use exact decimal inputs. Set energies to minus the natural logarithms of

    q = (1, 0.9999999, 0.7988, 0.002479).

In lexicographic order (12, 13, 14, 23, 24, 34) take the symmetric conductances

    d = (0.000001, 0.9901, 1, 2.2, 1.001, 1.003756).

Set h = 0.00001 and c = 0.054. The two rate units are fixed by q1 = 1 and d14 = 1. The span is in (5.99990002592908, 5.99990002592909). All rates are strictly positive and all energies distinct. Reversibility follows from q_j M_ij = q_i q_j d_ij.

## Independent check

Run `python3 -B -S evidence/certify.py` from the directory containing evidence. Only Python standard libraries are needed. The proof uses fractions and closed intervals with rational endpoints. The displayed decimal intervals in its output round outward.

For each triplet the code computes K and both signed residuals from the original off-diagonal rates, in exact arithmetic. At these inputs both signs are positive in each case. Triplets 123, 124 and 134 use K > 1, with margins near 0.76960637, 0.00100013936 and 0.00101306836. For 234, K < 1 and the margin is about 0.00100067865. The limiting triple is 124. No equality at the switch occurs.

Let L = -M^T, so that (Lf)_i is the sum of q_j d_ij (f_i - f_j) over j other than i. Acting modulo constants on coordinates g_i = f_i - f4 for i = 1,2,3, L has matrix A_ij = L_ij - L_4j. Its three roots are the three nonzero decay rates. Indeed L kills constants and this coordinate change is invertible upon retaining f4. The code proves the roots simple and positive by isolating three disjoint intervals of strict determinant sign change for the cubic det(A - s I). They are near 1.03798, 2.80528, 4.70534. At the smallest root take the cross product of the first two rows, append zero, subtract its q-weighted mean and divide by its first coordinate. Nonvanishing of the denominator over the full enclosing interval certifies a nonzero cross product. The quotient eigen-equation lifts to the full one since q^T L = 0 and the centering kills any constant residual. This gives the left eigenvector for M, normalized to f1 = 1, with remaining entries near -0.75294, -0.30928 and -0.00095110. The checker also tests residual enclosures against zero.

For the energy bounds reduce 1/q by powers of two to y in [1,2], then bound log y by the odd-power series in t = (y-1)/(y+1), through t^59. The positive tail is bounded above by 2t^61/(61(1-t^2)). For both preparations 0 <= t_preparation x_i <= 1, so the alternating exponential sums of orders 25 and 24 bracket the weights. Rational interval arithmetic then gives

    -0.01579410574267 <= b(h) <= -0.01579410574266
    -0.01594736500419 <= b(c) <= -0.01594736500418
     0.00961031878834 <= G    <=  0.00961031878835.

The denominator for G is |b(c)| throughout. This only compares slow amplitudes. There is no assertion about every time or distance.

## Control and search

The same computation on the supplied Petkov case uses the supplied rational weights directly. It gives b(h) near -0.1759821410132, b(c) near -0.1781358065168, m near 0.00102316810763 and G near 0.01209002022505. Its span exceeds 15 and h is near 0.0200. Those checks reproduce prior evidence.

For discovery I normalized d14 = 1, varied energy ratios and positive conductances, and derived lower bounds on each of d23, d24 and d34 in that order by solving the two linear residual inequalities separately in the last rate for fixed earlier rates in each triple. I then tried differential evolution on the remaining parameters and slack above these bounds with a floating point eigensolver. A search at h = 0.1 did not give a reversal. The numerical search provides no exclusion or optimality guarantee. The rational certificate above stands independently of discovery.
