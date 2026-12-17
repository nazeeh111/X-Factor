# A hot-preparation obstruction for four levels

**Claim.** For every choice of the ordered energies and positive symmetric conductances of the question with all four applicable residuals strictly positive, the slow-mode magnitude is strictly decreasing on \([1/10,1)\). Thus the first target is impossible even without quantitative lower bounds on \(m\) and \(G\). There is no restriction on the span or the rate scale. This is a statement about the asymptotic mode only.

The exact threshold for **strict** reversal under merely \(m>0\) is the unique \(\tau\in(0,1)\) satisfying
\[
 \frac{1-\tau}{\tau}e^{-1/(1-\tau)}=3
 \qquad (\tau\simeq 0.0989915781).
\]
Every \(h\in(0,\tau)\) is attainable for some choice of parameters, while every \(h\ge\tau\) is excluded. The construction proving sharpness allows both margins to become small.

For the second target I also obtain an example at span 6 with \(m>0.0010000705\) and \(G>0.0096157156\). It improves on the supplied short-span numerical values but falls short of 0.01. The obstruction proved here does not exclude the second target.

## Proof of the obstruction

Write \((q_1,q_2,q_3,q_4)=(1,z,u,w)\), \(Z=1+z+u+w\), so \(1>z>u>w>0\). For a generic ordered triple let \(A_0=d_{ij}, B_0=d_{ik}, D_0=d_{jk}\), \(v=q_j/q_i\), \(p=q_k/q_i\). Both branch rules imply
\[
 D_0>B_0,\qquad (v+p/2)(D_0-B_0)\ge (1-v)(B_0-A_0).
\tag{1}
\]
In fact the high-branch residual divided by \(q_i\) is exactly the left side minus the right side of the second inequality. If \(D_0\le B_0\) on that branch, the switch condition gives \(A_0\le B_0\), impossible. On the low branch strict failure gives \(D_0>B_0\), and the switch gives \(A_0>B_0\). This argument also covers equality at the switch.

Use the following differences, which allow arbitrary common rate offsets.
\[
\begin{array}{lll}
 A=d_{12},&P=d_{13}-A,&Q=d_{14}-A,\\
 R=d_{23}-d_{13},& S=d_{24}-d_{14},&T=d_{34}-d_{14}.
\end{array}
\]
Here \(R,S,T\) denote differences, distinct from the triplet residual. By (1),
\[
 R>0,\quad T>S>0,\quad
 P\le \frac{z+u/2}{1-z}R,\quad
 Q\le k S,\quad Q-P\le k' T,
\quad k=\frac{z+w/2}{1-z},\quad k'=\frac{u+w/2}{1-u}<k.
\tag{2}
\]
The last bound on \(Q-P\) uses triple 134. The strict ordering \(T>S\) uses 234.

### Slow eigenvector and rate constraints

Set \(L=-M^\top\), so \((Lf)_i=\sum_{j\ne i}q_j d_{ij}(f_i-f_j)\). It is self-adjoint in the inner product weighted by \(q\) with the positive Dirichlet form \(\sum_{i<j}q_iq_j d_{ij}(f_i-f_j)^2\). On the orthogonal complement of constants use the orthogonal basis
\[
 (1,-1/z,0,0),\qquad (1,1,-(1+z)/u,0),\qquad
 (1,1,1,-(1+z+u)/w).
\]
The three cross terms of the form, before normalizing this basis, are
\[
 -(1+z+u)R-wS,\qquad -ZS,\qquad -Z[T+z(T-S)].
\]
Thus in the normalized basis the smallest eigenvalue is simple with eigenvector coordinates all strictly positive after a sign choice. Indeed replacing coordinates by their absolute values can only decrease the Rayleigh quotient, strictly if two nonzero signs differ. A nonnegative minimizer cannot have a zero entry by its eigenvector equation, and two such eigenvectors cannot be orthogonal.

Normalize the resulting mode as \(f=(1,-a,-b,-c)\), using lower-case letters here for mode parameters only. Its mean vanishes, so \(za+ub+wc=1\). Positivity of the three basis coefficients gives
\[
 1+a>0,\quad H=(1+z+u)b+wc>0,\quad c>0.
\]
It also implies \(1+b>0\) by comparing components 1 and 3. Put
\[
 J=z(1+a)=1+z-ub-wc,\quad D=1+z+u-wc=J+u(1+b),\quad
 B=(1+z)b+wc-u b^2=bJ+wc(1+b).
\]
In particular \(D,J>0\). If \(\lambda\) is the eigenvalue of \(L\), component 1 gives
\(\delta=\lambda-AZ=uP(1+b)+wQ(1+c)\).
Using this in components 3 and 4 yields
\[
\begin{aligned}
 BP-wc(1+b)Q &= zR(a-b)+wT(c-b),\\
 -uc(1+b)P+c D Q &= zS(a-c)+uT(b-c).
\end{aligned}
\tag{3}
\]
The second left side is also \(c(ZQ-\delta)\).

We will need the following comparison, valid for **any** \(0<U<V\).
\[
 u b U + w c V\ \ge\ r(uU+wV),
\qquad r=\frac{1-z}{2z+3u/2+3w}.
\tag{4}
\]

**Case 1, \(b\le c\).** The identity \(BD-wu c(1+b)^2=JH\) gives \(B>0\). Eliminating \(Q\) in (3) gives
\[
 JH P=z(a-b)[D R+w(1+c)S]+wJ(T-S)(c-b).
\]
For \(a>b\), this gives \(P>0\) and
\[
 (1+z)b+wc\ge B\ge JH/D\ge z(a-b)R/P\ge z(a-b)(1-z)/(z+u/2).
\]
For \(a\le b\), the first expression is positive and the last one nonpositive, so their comparison still holds. Substituting \(za=1-ub-wc\) gives
\[
 F b+Ewc\ge 1-z,\qquad F=2z+(3-z)u/2,\quad E=1+u/2.
\]
Thus \(c\ge(1-z)/(F+Ew)\). In \(ubU+wcV\), substituting the lower bound for \(b\) leaves coefficient \(w(V-uEU/F)>0\) on \(c\) because \(F>uE\). Substituting the lower bound for \(c\) now gives at least \((uU+wV)(1-z)/(F+Ew)\), proving (4).

**Case 2, \(b\ge c\).** We prove \(c\ge c_* = 1/(Z-1+Z k)\). This implies (4) since \(c_*=(1-z)/(2z+u+w+w Z/2)\ge r\). Suppose to the contrary that \(c<c_*\). Write \(N=1-(Z-1)c>cZk\). The second equation in (3) reads
\[
 c(ZQ-\delta)=S N+u(T-S)(b-c)>0.
\tag{5}
\]
If \(a\ge b\), adding (3) with multipliers \(u,w\) gives
\[
 J(ubP+wcQ)=z[uR(a-b)+wS(a-c)]\ge0.
\]
Consequently \(Q>0\), since \(Q\le0\) would give \(P\ge0\), contradicting (5) in the form (3). Also \(\delta\ge w Q(1-c/b)\ge0\), by using \(uP\ge -wcQ/b\) in its definition. Now (5) is impossible since \(c(ZQ-\delta)\le c Z k S<S N\).

If \(a<b\), then \(b\ge1/(Z-1)\) by the mean equation and \(c\le b\). The left side of (5) is bounded by
\[
 cJ Q+cu(1+b)(Q-P)\le cDk S+cu(1+b)k'(T-S).
\]
Here we used (2) and \(D=J+u(1+b)\). Since \(N>cZk\ge cDk\), (5) forces \(b-c<c(1+b)k'\). Hence
\[
 c>\frac{b}{1+(1+b)k'}\ge\frac1{Z-1+Zk'}>c_*,
\]
again impossible. This completes (4).

### Thermal comparison

Let \(t\in[\tau,1)\), \(s=1-t\), \(X=x_2\), \(Y=x_3-X\), \(W=x_4-X\). Let \(Z_t=\sum_i q_i^t\) and \(\mu=\sum_i x_i q_i^t/Z_t\). Write \(b_f(t)\) for the question's slow-mode amplitude. For each of the three basis vectors above, the dot product with \((q_i^t)_i\) is negative since \(q_i^t/q_i=e^{s x_i}\) is strictly increasing. Hence \(b_f(t)<0\). With \(D_i=(x_i-\mu)e^{s x_i}\), differentiation of the normalized amplitude gives
\[
 Z_t b_f'(t)=D_2-D_1+u b(D_3-D_2)+wc(D_4-D_2).
\tag{6}
\]

We have \(0<D_3-D_2<D_4-D_2\). Indeed the mean energy of the first three levels is at most \(m_0=(x_2+x_3)/3\) by decreasing weights. Their partition sum is at least \(3e^{-t m_0}\) by convexity. Therefore, with \(d=x_4-m_0\),
\[
 \mu\le m_0+\frac{d}{1+3e^{td}} \le m_0+1/s .
\]
The last step follows because the maximum over \(d\ge0\) of \((sd-1)e^{-td}\) occurs at \(d=1/(st)\) and equals \((s/t)e^{-1/s}\). This is strictly decreasing in \(t\), from infinity to zero. In particular \(1/11<\tau<1/10\), since \(10e^{-11/10}>3>9e^{-10/9}\). Both signs follow by summing the exponential series through order four, bounding the positive tail by the fifth term times \(1/(1-x/6)\) for exponent \(x\). For any \(y>x\ge0\),
\[
 \frac{ye^{sy}-xe^{sx}}{e^{sy}-e^{sx}}
 =\frac1s+\frac{\int_x^y v e^{sv}\,dv}{\int_x^y e^{sv}\,dv}
 \ge \frac1s+\frac{x+y}{2}.
\]
The weighted average bound follows by pairing points symmetric about the midpoint. Apply this to adjacent levels 2,3 and 3,4, whose midpoints exceed \(m_0\).

By (4), the right side of (6) is at least the same expression with \(b=c=r\), \(a=a_0=(1-(u+w)r)/z\). This is the derivative comparison for the auxiliary vector \((1,-a_0,-r,-r)\). To check its sign put
\[
 p=e^{-Y}=u/z,\quad l=e^{-W}=w/z,\quad
 y=e^{-tX},\quad v=e^{-tY},\quad j=e^{-tW},\qquad
 \kappa=\frac{a_0-r}{1+r}
 =1+\frac{(1-z)(p/2+2l)}{1+z(1+3p/2+3l)} .
\]
For this auxiliary vector, multiply the derivative of the normalized amplitude by \(Z_t^2/[y(1+r)]\). By expanding the six pairs of levels the result is
\[
 X(1+\kappa+v+j)+(vY+jW)(1-y\kappa).
\tag{7}
\]
Since \((1-z)/(1+z)=\tanh(X/2)\le X/2\), we have
\[
 (y\kappa-1)/X\le (p/2+2l)/2.
\]
Use \(vYp,vYl,jWl\le1/e\) (as \(W>Y\)) and \(jWp\le 1/(te)\le 11/e\). Then
\[
 (vY+jW)(y\kappa-1)/X\le (1/2+2+11/2+2)/(2e)=5/e<2.
\]
But \(1+\kappa+v+j>2\), proving (7) strictly positive. Thus \(b_f'(t)>0\), and \(b_f(t)<0\) means \(|b_f(t)|\) strictly decreases. This excludes \(G>0\) for every \(\tau\le h<c<1\).

### Sharpness for strict margins

Fix \(0<h<\tau\), let \(d=1/[h(1-h)]\), and take, in lexicographic pair order,
\[
 x=(0,\epsilon^2,\epsilon,d),\qquad
 (d_{ij})=(1/2,1,1,2,1+\epsilon^2,1+2\epsilon^2).
\]
For sufficiently small positive \(\epsilon\), 123, 124 and 134 use the high branch and 234 the low branch by direct substitution. For 123 the high residual divided by \(q_1\) tends to \(3/2\). For 124 it is \((z+w/2)\epsilon^2-(1-z)/2>0\) since \(1-z<\epsilon^2\). For 134 it is \((u+w/2)2\epsilon^2>0\), and the low test on 234 is strict by \(d_{34}>d_{24}\).

At \(\epsilon=0\), consider the three-dimensional zero-mean space. With all conductances 1 the operator there is \(ZI\). The perturbation is the Laplacian on the first three levels with signed edge weights \(-1/2\) on 12 and \(1\) on 23. It vanishes on the contrast between the first three levels and the fourth. The two other eigenvalues of the perturbation are \((1\pm\sqrt{7})/2\) by direct expansion. The lower one \(\nu=(1-\sqrt7)/2\) is strictly negative and simple. An eigenvector with first entry 1 then has entries 2 and 3 equal to \(1+2\nu\) and \((1+2\nu)/(1-\nu)\), respectively, both negative, and fourth entry zero. These values follow from rows 1 and 3 of the perturbation.

The normalized mode and its eigenvalue converge to these limits by simplicity (equivalently take unit eigenvectors of the symmetrized operator and pass to subsequences). In particular \(b\to b_0=-(1+2\nu)/(1-\nu)>0\), where \(-b\) is the third component. Also \(c=O(\epsilon^2)\) for the fourth component \(-c\). Indeed \(ZQ-\delta=Z d_{14}-\lambda\to-\nu>0\) and the right side of the second equation in (3) is \(O(\epsilon^2)\). Using the zero-mean identity,
\[
 -Z_t b_f(t)=e^{s x_2}-1+ub(e^{s x_3}-e^{s x_2})+wc(e^{s x_4}-e^{s x_2}).
\]
For each fixed \(0<t<1\) this proves
\[
 \lim_{\epsilon\downarrow0}|b_f(t)|/\epsilon=b_0\frac{1-t}{3+e^{-td}}.
\]
The limit function has strictly positive derivative at \(h\), since \(((1-h)d-1)e^{-hd}>3\) by the definition of \(\tau\). Choose a fixed colder inverse ratio just above \(h\) where the limit function is strictly larger. For all sufficiently small positive \(\epsilon\) the same strict comparison holds for the two actual magnitudes. This proves sharpness without using tied energies in the examples.

An explicit instance near the threshold uses the conductance formulas above with ε = 10⁻¹⁰, the first three energies as above, and the fourth energy rounded to the exact decimal 11.211737. At h = 0.09899 and colder ratio 0.09899157, the interval script below gives 4.9999 × 10⁻²¹ ≤ m ≤ 5.0000 × 10⁻²¹ and 1.54919023410011 × 10⁻¹¹ ≤ G ≤ 1.54919023410012 × 10⁻¹¹. These are strict margins only.

## Separate short-span certificate

All displayed inputs here are exact decimals. In lexicographic edge order take
\[
 x=(0,0.0000001,0.22462,6),\qquad
 d=(0.0000008,1,1.010058,2.22216,1.011068,1.01385),
 \qquad h=0.000001,\quad c=0.053937 .
\]
Run `python3 -B -S evidence/verify.py` in a fresh directory containing the evidence folder. It needs only Python 3 and its standard library. The supplied Petkov control gives \(m\in[0.0010231681076394,0.0010231681076395]\), \(G\in[0.0120900202250567,0.0120900202250568]\) with the colder denominator. The new short-span point gives

| Quantity | Outward bounds |
|---|---|
| \(b(h)\) | [−0.0157933648717360, −0.0157933648717359] |
| \(b(c)\) | [−0.0159467038419636, −0.0159467038419635] |
| \(m\) | [0.0010000705001605, 0.0010000705001606] |
| \(G\) | [0.0096157156831427, 0.0096157156831428] |

For all three data sets the script checks both residuals on every triple, certifies the high branch for 123, 124 and 134 and the low branch for 234, and finds both residuals positive throughout. Triple 234 limits the short-span margin. On 124 its inapplicable low-branch margin is below 0.001. Neither spectral simplicity nor the branch decision depends on a rounded sign.

The script uses integer interval arithmetic with outward rounding to multiples of \(10^{-62}\). For the short-span data it encloses \(e^{-v}\) by raising alternating Taylor bounds on \(e^{-v/16}\) to power 16. The control uses rational powers directly. The operator \(-M^\top\) on the quotient by constants in coordinates \(f_i-f_4\) is the three by three matrix with entries \(L_{ij}-L_{4j}\) for \(i,j\le3\). Three disjoint strict sign changes of its cubic determinant isolate three simple positive roots. The cross product of two rows at the first root is nonzero by the normalization test, and hence spans the kernel. Subtracting the weighted mean lifts it to the eigenvector with zero bath mean, then the script normalizes \(f_1=1\). These existence arguments supply the justification for the interval calculations.

The exploratory search used floating-point differential evolution with lower bounds on conductances from each branch and a symmetric eigensolver. It did not attain 0.01 at span 6, and optimizing with \(h=0.1\) returned negative gains. These search outcomes have no exclusion force. The hot obstruction is analytic and the separate numerical example can be verified independently of how it was found.
