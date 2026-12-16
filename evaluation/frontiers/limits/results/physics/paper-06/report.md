# Thermal reversal in four levels has strict temperature and span limits

**Claim.** For every choice of the ordered energies and positive symmetric conductances of the question with all four applicable residuals strictly positive, the slow-mode magnitude is strictly decreasing on \([1/10,1)\). Thus the first target is impossible even without quantitative lower bounds on \(m\) and \(G\). There is no restriction on the span or the rate scale. This is a statement about the asymptotic mode only.

The exact threshold for **strict** reversal under merely \(m>0\) is the unique \(\tau\in(0,1)\) satisfying
\[
 \frac{1-\tau}{\tau}e^{-1/(1-\tau)}=3
 \qquad (\tau\simeq 0.0989915781).
\]
Every \(h\in(0,\tau)\) is attainable for some choice of parameters, while every \(h\ge\tau\) is excluded. The construction proving sharpness allows both margins to become small.

**The second target is also impossible.** The analytic reduction and exact rational inequalities below give \(G<0.0097\) whenever \(x_4\le6\) and \(m\ge0.001\), uniformly over both preparation temperatures. A separate verified example at span 6 has \(m>0.00100000002951\) and \(G>0.00961653059915\). This improves on the supplied short-span numerical values and brackets the supremum for this constrained range.

**At one percent gain**, even if the triplet margin is only required to be positive, \(h<0.063001904\). A verified point attains \(h=0.0630019\) at a very small triplet margin. Requiring both numerical margins, I certify one example at \(h=0.05729686618\) and another with \(x_4=6.038974957564\).

The first obstruction and its sharpness have a written proof independent of computation. To reproduce the second obstruction and all numerical examples in a fresh directory containing the evidence folder, run
```sh
python3 -B -S evidence/span.py
python3 -B -S evidence/verify.py
```
Only Python 3.8 or later and its standard library are required.

## Conventions and proof strategy

Assume finite real energies \(0=x_1<x_2<x_3<x_4\), positive symmetric conductances and the probability-column generator \(M_{ij}=e^{-x_i}d_{ij}\) for \(i\ne j\), with column sums zero. I use the original triplet rates throughout, normalizing each applicable residual by the largest of its three rates and taking the minimum to form \(m\). At a switch both inequalities must hold for a lower bound on this minimum. Write \(t_c\) for the colder inverse-temperature ratio, so \(0<h<t_c<1\) and
\[
 b_f(t)=\frac{\sum_i f_i e^{-t x_i}}{\sum_i e^{-t x_i}},\qquad
 G=1-\frac{|b_f(h)|}{|b_f(t_c)|}.
\]
The key observation is that strict triplet failure forces all three cross terms in a weighted contrast basis to be negative. This fixes the signs of the slow-mode coordinates. The eigenvector equations then bound how small the fourth component can be. For the temperature obstruction this suffices to control the derivative. For the span obstruction, separating off decreasing contributions leaves one simple profile that could produce a gain. The margin constraints prevent it from contributing enough.

## Proof of the temperature obstruction

Write \((q_1,q_2,q_3,q_4)=(1,z,u,w)\), \(Z=1+z+u+w\), so \(1>z>u>w>0\). For a generic ordered triple let \(A_0=d_{ij}, B_0=d_{ik}, D_0=d_{jk}\), \(v=q_j/q_i\), \(p=q_k/q_i\). Both branch rules imply
\[
 D_0>B_0,\qquad (v+p/2)(D_0-B_0)\ge (1-v)(B_0-A_0).
\tag{1}
\]
In fact the high-branch residual divided by \(q_i\) is exactly the left side minus the right side of the second inequality. If \(D_0\le B_0\) on that branch, the switch condition gives \(A_0\le B_0\), impossible. On the low branch strict failure gives \(D_0>B_0\), and the switch gives \(A_0>B_0\). This argument also covers equality at the switch.

Separate the common conductance offset by writing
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

Normalize the resulting mode as \(f=(1,-a,-b,-c)\), where the scalar \(c\) denotes a mode parameter, distinct from the colder ratio \(t_c\). Its mean vanishes, so \(za+ub+wc=1\). Positivity of the three basis coefficients gives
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
But \(1+\kappa+v+j>2\), proving (7) strictly positive. Thus \(b_f'(t)>0\), and \(b_f(t)<0\) means \(|b_f(t)|\) strictly decreases. This excludes \(G>0\) for every \(\tau\le h<t_c<1\).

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

An explicit instance near the threshold uses the conductance formulas above with ε = 10⁻¹⁰, the first three energies as above, and the fourth energy set independently to the exact decimal 11.211737. At h = 0.09899 and colder ratio 0.09899157, the interval script below gives 4.9999 × 10⁻²¹ ≤ m ≤ 5.0000 × 10⁻²¹ and 1.54919023410011 × 10⁻¹¹ ≤ G ≤ 1.54919023410012 × 10⁻¹¹. These are strict margins only.

## The span-six obstruction

The following is a separate proof, using the same mode constraints and two small exact inequality checks. For any ordered energies with \(x_4\le6\) and applicable margin \(m\ge m_0=1/1000\), I obtain
\[
                    G<0.0097 .
\]
Run `python3 -B -S evidence/span.py` to replay the two checks below. They bound continuous regions and use neither a grid of test points nor a numerical eigensolver.

### Reduction to a two-gap thermal profile

Keep \(X,Y,W,p,l,v,j\) from the thermal comparison. In particular \(0<Y<W\le6\), \(p=e^{-Y}\), \(l=e^{-W}\), \(v=e^{-tY}\), \(j=e^{-tW}\). In this section \(a,b,c\) again mean the three mode parameters. For the two preparation ratios use \(h<t_c\). Write
\[
 D_t=e^{tX}+1+v+j,\qquad
 A_t=(e^X-e^{tX})/D_t,\quad B_t=(v-p)/D_t,\quad C_t=(j-l)/D_t.
\]
The exact magnitude is \(A_t+bB_t+cC_t\). Set
\[
 r_s=\frac{1-z}{2z+2u+3w}.
\]
Three facts let us separate off strictly decreasing parts.

1. \(A_t+r_s(B_t+C_t)\) strictly decreases on \([0,1)\). Use (7) with \(r_s\) replacing \(r\). Then \(\kappa=1+(1-z)(p+2l)/(1+z(1+2p+3l))\), and
\[
 (vY+jW)(y\kappa-1)/X\le (vY+jW)(p+2l)/2
 \le 5/(2e)+3j<2+2j\le 1+\kappa+v+j.
\]
Here \(y=e^{-tX}\), \(W\le6\), and \(p\le1\). As before (7) gives the positive derivative of the signed amplitude, hence the displayed positive magnitude decreases.
2. For \(0\le k_0\le l/p\), \(C_t-k_0B_t\) is positive and strictly decreases. Indeed \((j-l)/(v-p)>l/p\), and the logarithmic decay rates of the two numerators are \(W/(1-e^{-(1-t)W})\) and \(Y/(1-e^{-(1-t)Y})\), respectively, the former larger by monotonicity. Thus the numerator of the difference decays at a relative rate at least that of \(j-l\), exceeding \(W\). The relative decay rate of \(D_t\) is less than \(W\).
3. Both cases in the proof of (4) give \(c>r_s\). If \(b\le r_s\), then Case 1 there gives \((r_s-b)/(c-r_s)\le Ew/F<w/u=l/p\). Hence the remaining part \((b-r_s)B_t+(c-r_s)C_t\) is then also decreasing.

Suppose \(G\ge0.0097\) and put \(q_*=0.9903\). Thus the magnitude at \(h\) is at most \(q_*\) times the one at \(t_c\). Removing a positive decreasing summand preserves this inequality, strictly. Consequently \(b>r_s\), and for **any**
\[
 0\le\beta\le(c-r_s)/(b-r_s)
\]
the profile \(B_t+\beta C_t\) must satisfy that comparison. Setting \(X=0\) in its denominator preserves it too, since the factor \(D_t/(2+v+j)\) is increasing. Define the new profile
\[
 P_t=(v-p+\beta(j-l))/(2+v+j).
\]
The sign of \(P'_t\) is that of
\[
 (1-\beta)(W-Y)-Y(2+p+\beta l)e^{tW}
             -W(p+2\beta+\beta l)e^{tY},
\]
obtained by multiplying by \((2+v+j)^2/(vj)\). This expression is strictly decreasing. Since \(P_{t_c}>P_h\), we must have \(P_h\ge P_0\). The resulting necessary condition is \(q_*P_{t_c}\ge P_0\).

For fixed \(Y,t=t_c,\beta\) with \(0\le\beta\le1\), we may increase \(W\) while preserving this condition. Wherever it holds, \(2+v+j<4q_*\) by strict decrease of the numerator with \(t\), and \(P_t>\beta\). To see the latter, \(P_0\) is a weighted average of \(P_t,1,\beta\) with weights \(2+v+j,1-v,1-j\). Now
\[
 \partial_W(q_*P_t-P_0)=
 \frac{q_*[tj(P_t-\beta)+\beta l]}{2+v+j}-\frac{\beta l}{4}>0.
\]
This prevents any loss of the comparison as \(W\) increases.

### First exact check, the profile inequality

The following table lists intervals on which \(q_*P_t<P_0\) for every \(0<t<1\). Endpoints in \(p\) are understood subject to \(0<Y<W\). In each row take \(\beta=\min\{0.03(1-p),\mathrm{cap}\}\).

| \(W\) | \(p\) range | cap |
|---|---|---|
| 5 | [0,1] | 0 |
| 6 | [0,0.6] | 0 |
| 6 | [0.6,0.73] | 0.0025 |
| 6 | [0.73,0.77] | 0.00291 |
| 6 | [0.77,1] | 0.00302 |

For the check put \(\Delta=1-p\), \(C=1-p+\beta(1-l)\), \(r=1-j\), \(d_v=1-v\). Clearing denominators, it suffices to prove positivity of
\[
 0.0388 C+(3.9612-C)d_v+(3.9612\beta-C)r .
\tag{8}
\]
Divide by \(\Delta>0\). With \(s_p=(1-p)/(1+p)\), set
\[
 f(p)=\frac{2(1+s_p^2/3+s_p^4/5)}{W(1+p)},\qquad y_0=\Delta f(p).
\]
Here \(0<y_0\le Y/W\le1\) by the positive series for \(-\log p=2\,\mathrm{arctanh}(s_p)\), and \(f\) decreases in \(p\). Expanding \(1-(1-r)^{y_0}\) yields a polynomial lower bound
\[
 \frac{d_v}{\Delta}\ge
 f(p)\sum_{n=1}^{9}\frac{r^n}{n}\prod_{i=1}^{n-1}(1-y_0/i).
\]
All omitted terms are nonnegative.

For an interval \([p_0,p_1]\), use \(f(p_1)\) in front of the sum and \((1-p_0)f(p_0)\) for \(y_0\) in the products. Write \(D=1-p_0\), \(B_*=\min(0.03,\mathrm{cap}/D)\). Since \(l\le e^{-5}<0.007\) (sum the exponential series through degree 10), lower bounds on \(C/\Delta,\ 3.9612-C,\ (3.9612\beta-C)/\Delta\) are respectively
\[
 1+0.993B_*,\qquad 3.9612-D(1+B_*),\qquad 2.9612 B_*-1 .
\]
The routine `thermal` implements these bounds. It floors the coefficients of the resulting polynomial after scaling by \(10^{18}\), preserving a lower bound for \(0\le r\le1\). The polynomial is convex because its coefficients from degree two on are nonnegative. Bisection on its derivative brackets a minimum including possible endpoints. A tangent at the left bracket endpoint bounds the polynomial from below throughout the bracket. If this bound fails to certify strict positivity, the routine bisects the \(p\)-interval. The five rows finish with respectively 4, 5, 11, 16 and 98 certified intervals.

Applying the first row with \(\beta=0\) and raising \(W\) to 5 if needed gives \(W>5\). Raising it to 6 gives \(p>0.6\) from the second row. Using the remaining rows, the necessary comparison requires
\[
 c<r_s+\beta(b-r_s),\qquad b>c>r_s,\qquad
 0<\beta\le0.00302,\quad\beta\le0.03(1-p).
\tag{9}
\]
Here and below \(\beta\) uses the cap in the applicable row. At a shared endpoint either row is valid.

### How the margin constrains the mode

Normalize \(d_{14}=1\) by a common rate rescaling. Retain the differences in (2) and introduce
\[
 I=Q-P=1-d_{13},\quad V=T-S>0,\quad
 \alpha=1-z,\quad \xi=zb,\quad \chi=zc,\quad
 \eta=za=1-p\xi-l\chi,\quad E_0=\eta-\xi.
\]
For use in the next equations define
\[
 \iota=1+a,\qquad g=p(1+b),\qquad
 N=1-(1+p+l)\chi,\qquad B=(1+z)b+wc-ub^2.
\]
Here \(B\) is the quantity from (3). In these variables (3) reads
\[
 \chi(\iota Q+g I)=NS+p(\xi-\chi)V,\qquad
 E_0 R=\xi\iota Q-BI+l(\xi-\chi)(S+V).
\tag{10}
\]

We first show \(Q>0\) and \(E_0>0\), needed to use the margins quantitatively. By Case 2 of (4) and (9),
\[
 \frac{\alpha}{2+p+3l}\le\chi
       <\frac{\alpha}{2+2p+3l}+\beta\xi .
\]
Consequently
\[
 \alpha<\frac{(2+p+3l)(2+2p+3l)}p\,\beta\xi<15\beta\xi,\qquad
 \chi/\xi<\left(2+\frac{2+3l}{p}\right)\beta<5.4\beta.
\tag{11}
\]
For the bound 15 use \(0.6\le p\le1\) and \(l\le0.007\). The upper function with \(l=0.007\) decreases over this range. Since \(a>-1\), we have \(\xi<(1+z)/p\le10/3\). In particular \(z>0.84,\ \chi/\xi<0.0165,\ \chi<0.055,\ N>0.889\).

Put \(F_0=g+B/\xi=1+p+1/z+l\chi/\xi<3.2\) and \(k'=(u+w/2)/(1-u)=z(p+l/2)/(1-zp)\) as in (2). We claim
\[
 \chi F_0 k'<\min\{N,p(\xi-\chi)\}.
\tag{12}
\]
Indeed, for \(p\le0.83\), \(\chi k'<0.055(0.83+0.0035)/0.17<0.275\). For \(p\ge0.83\), use \(\chi\le\alpha/(2+2p)+0.1(1-p)\) from (9). The denominator \(1-zp=p\alpha+1-p\) then gives
\[
 \chi k'\le(p+0.0035)\max\{1/[p(2+2p)],0.1\}<0.275.
\]
This proves the bound by \(N\). For the other one use \(\chi/\xi<0.162(1-p)\) from (11), so that
\(\chi F_0 k'/\xi<0.162\cdot3.2(p+0.0035)<0.52p\).

Since \(I\le k'(S+V)\) and \(0<g<F_0\), (10) and (12) imply \(Q>0\). Eliminating \(Q\) between (10) gives
\[
 E_0R/\xi=[NS+p(\xi-\chi)V]/\chi-F_0 I+l(1-\chi/\xi)(S+V)>0.
\]
Hence \(E_0>0\) since \(R>0\). This sharpens the domain to
\[
 0<\xi<1/(1+p)\le0.625,\quad 0<\alpha<0.029,\quad 0<Q<1
\]
by (11) and \(d_{12}=1-Q>0\).

### Elimination of the remaining conductances

Let \(d=1-zp,\ K=z(p+l/2),\ A_*=z(1+l/2)\). The margin assumptions on 124, 134 and 234 imply respectively
\[
 A_* S\ge\alpha Q+m_0,\qquad
 d I\le K(S+V)-m_0,\qquad
 \Gamma V\ge m_0(1-I+R),
 \quad\Gamma=2p/(1+p)+l/2 .
\tag{13}
\]
For 124, \(Q>0\) means the high branch holds, and the maximum original rate is at least \(d_{14}=1\). For 134 the same lower bound on the maximum applies. If its low branch holds, \(I<0\) and \(u(S+V)\ge m_0\), which also gives the stated inequality. For 234 divide all rates by \(z\). The low branch gives the stronger coefficient \(\Gamma=p\). On the high branch the residual after division is
\[
 (p+l/2)V+(1-p)(d_{23}-d_{24}),
\]
and the switch gives \(d_{23}-d_{24}\le pV/(1+p)\). This proves the third bound in either case, with \(d_{23}=1-I+R\).

Define
\[
 L_0=Nd-\chi gK,\qquad U_0=p(\xi-\chi)d-\chi gK,\qquad
 M=B+E_0=(1-p\xi)(1+\xi/z).
\]
By (12), \(L_0>U_0>0\) since \(L_0-U_0=(\eta-\chi)d>0\). Using the middle bound of (13) in the first equation of (10) gives
\[
 L_0 S+U_0 V\le\chi(\iota d Q-gm_0).
\tag{14}
\]
If \(\xi U_0>\chi(MK+E_0d)\), the 234 switch must be low and we use \(\Gamma=p\). Indeed, on the high branch, \(R-I-S=d_{23}-d_{24}\le pV/(1+p)\). The second equation of (10) would give \(\xi\iota Q\le M I+E_0(S+V)\), hence \(\xi\iota dQ\le(MK+E_0d)(S+V)\), contradicting (14). Elsewhere the general coefficient of (13) suffices.

For either valid choice of \(\Gamma\), put \(H_0=E_0d\Gamma+m_0MK\). From the second equation in (10),
\[
 E_0(1-I+R)=E_0+\xi\iota Q-M I+l(\xi-\chi)(S+V).
\]
Dropping the last positive term and using (13) therefore gives
\[
 H_0 V\ge m_0[(E_0+\xi\iota Q)d+M m_0-MK S].
\tag{15}
\]
Multiply (14) by \(H_0\), use (15), and divide by \(d Q>0\). The coefficient of \(S/Q\) becomes \(L_0 E_0\Gamma+(\eta-\chi)m_0MK\). The terms in \(m_0^2M/(dQ)\) combine with coefficient \(U_0+\chi gK=p(\xi-\chi)d\). Now use \(S/Q\ge(\alpha+m_0)/A_*\), \(1/Q\ge1\) and drop the positive term \(\chi g m_0 E_0\Gamma/Q\) from the left. The necessary inequality is
\[
\begin{aligned}
 &[L_0 E_0\Gamma+(\eta-\chi)m_0MK]\frac{\alpha+m_0}{A_*}
 + U_0 m_0(E_0+\xi\iota)
 +p(\xi-\chi)m_0^2 M\\
 &\hspace{25mm}\le\chi\iota H_0 .
\end{aligned}
\tag{16}
\]

### Second exact check, the rate inequality

The routine `rates` proves the **strict opposite** of (16). It starts with the last three \(p\)-intervals and caps in the table, \(\xi\in[0,0.625]\), \(\alpha\in[0,0.029]\). It uses \(0\le l\le0.007\) throughout. These are enclosing boxes. They include even some physically impossible choices.

Within a box use subscripts 0 and 1 for lower and upper endpoints. The routine first reduces upper endpoints using \(\alpha\le15\beta\xi\) and \(\xi\le1/(1+p)\), then uses
\[
 0\le\chi\le\min\{0.0165\xi_1,\ \alpha_1/(2+2p_0)+\beta_1\xi_1\},
 \quad\beta_1=\min\{\mathrm{cap},0.03(1-p_0)\}.
\]
It bounds the terms of (16) by endpoint arithmetic on nonnegative factors. Known positive factors such as \(E_0,L_0,U_0\) may have lower bounds clipped to zero. The smaller coefficient \(\Gamma=p\) is used only where the strict test after (14) is certified for the entire box. In code, variables x, a, i, e, k and G with endpoint suffixes correspond to \(\xi,\alpha,\iota,E_0,K,\Gamma\), respectively. All rate-bound arithmetic uses integers in units of \(10^{-18}\), with products and quotients rounded outward. If the lower left side does not exceed the upper right side, a coordinate interval is bisected into two closed intervals sharing the dividing face. The routine returns successfully only after all non-excluded boxes are certified. The last three rows of the table yield 2,899, 4,575 and 58,518 certified boxes, respectively. This contradicts (16), proving the claimed span-six obstruction.


## A stronger hot bound at one percent gain

Here the only margin assumption is \(m>0\). For \(G\ge0.01\), I obtain
\[
                        h< H=0.063001904 .
\]
This is within \(4\times10^{-9}\) of a verified example below. There is no energy restriction.

Use the earlier decomposition \(A_t+bB_t+cC_t\), this time with \(r\) from (4) replacing \(r_s\). For \(t\ge1/16\), the auxiliary magnitude \(A_t+r(B_t+C_t)\) decreases at any span. Indeed in (7) the bound on the adverse term becomes
\[
 (vY+jW)(y\kappa-1)/X\le 9/(4e)+jW/4
 \le 9/(4e)+2j+4e^{-3/2}<2+2j .
\]
For the second inequality, the positive part of \((W/4-2)e^{-tW}\) is bounded by its maximum at \(t=1/16,\ W=24\). The other decomposition arguments still hold. Both cases proving (4) give \(c\ge r\), and if \(b<r\) then \(F(r-b)\le Ew(c-r)\) in Case 1. If \(b=c=r\), the auxiliary magnitude alone already excludes reversal.

Suppose \(h\ge H\) and \(G\ge0.01\). By removing the decreasing parts and setting \(X=0\) in the denominator as before, the profile
\[
 P_t=\frac{e^{-tY}-e^{-Y}}{2+e^{-tY}+e^{-tW}}
\]
must have \(P_h\le0.99P_{t_c}\). Apply the first-three-level mean bound of the thermal comparison to levels \(0,0,Y,W\) with \(D=W-Y/3\). The logarithmic decay rate of the numerator is \(Y/(1-e^{-(1-t)Y})\ge1/(1-t)+Y/2\) by the weighted midpoint inequality. Thus
\[
 \frac{d}{dt}\log P_t
 \le -\frac1{1-t}-\frac Y6+\frac{D}{1+3e^{tD}}
 =\frac{d}{dt}\log F_D(t)-Y/6,\qquad
 F_D(t)=\frac{1-t}{3+e^{-tD}} .
\]
Integration yields \(F_D(h)<0.99 F_D(t_c)\). Since the log derivative of \(F_D\) strictly decreases, it must be positive at \(h\). Therefore \(F_D(H)<0.99F_D(t_c)\).

To rule this out for all \(D>0\), write \(B=1-H\), \(a_*=0.01\), \(k=t_c/H>1\), \(A=(1-a_*)(1-t_c)\), and \(s=e^{-HD}\). We need \(A(3+s)\le B(3+s^k)\). The maximum of \(As-Bs^k\) occurs at \(s=(A/(kB))^{1/(k-1)}\). Put \(v=(1-1/k)/B\in(0,1)\). Then \(A/(kB)=(1-a_*)(1-v)\). Comparing this maximum to \(3(B-A)\) and dividing by \(kB\) gives the sufficient and necessary inequality
\[
 Bv\,[(1-a_*)(1-v)]^{1/(Bv)}
        \le 3[a_*+(H-a_*)v] .
\]
Equivalently we need nonnegativity of
\[
 \Phi(v)=Bv\log\!\left(\frac{3y}{Bv}\right)-\log((1-a_*)(1-v)),
 \qquad y=a_*+(H-a_*)v .
\]
Its derivatives are
\[
 \Phi'=B[\log(3y/(Bv))-a_*/y]+1/(1-v),\qquad
 \Phi''=(1-v)^{-2}-Ba_*^2/(v y^2).
\]
The second derivative strictly increases from negative infinity to positive infinity. At \(0.3\), \(\Phi''>1.57\) and \(\Phi'<-0.13\). On \([0.3,1)\) convexity gives a positive lower tangent from \(v_*=0.3722436557\), where \(\Phi>2\cdot10^{-9}\) and \(|\Phi'|<10^{-10}\). On \((0,0.3]\) the minimum is bounded below by the two endpoint values, both positive. Indeed \(\Phi'\) first decreases then increases and is negative at 0.3, so there is no interior minimum. The limit at zero is \(-\log(1-a_*)>0\).

The routine `check_gain_cutoff` in the example verifier certifies these four pointwise inequalities. For each positive rational log argument \(x\), it uses \(r=(x-1)/(x+1)\) and the first 60 terms of \(2\sum_{n\ge0}r^{2n+1}/(2n+1)\), with absolute tail at most \(2|r|^{121}/[121(1-r^2)]\).

For comparison, the sharpness construction with \(\epsilon=10^{-10}\), fourth energy 14.09584, \(h=0.0630019\) and \(t_c=0.096746147\) gives \(G>0.01000000215863\) and \(m>4.9999\cdot10^{-21}\). The gap of \(4\cdot10^{-9}\) refers to the hot ratio under merely strict triplet failures. It does not give that precision when \(m\ge0.001\) is imposed.


## Separate short-span certificate

All displayed inputs here are exact decimals. In lexicographic edge order take
\[
 x=(0,0.0000001,0.22462,6),\qquad
 d=(0.0000008,1,1.010058,2.22216,1.011068,1.01385),
 \qquad h=0.000001,\quad t_c=0.053937 .
\]
Run `python3 -B -S evidence/verify.py` in a fresh directory containing the evidence folder. It needs only Python 3 and its standard library. The supplied Petkov control gives \(m\in[0.0010231681076394,0.0010231681076395]\), \(G\in[0.0120900202250567,0.0120900202250568]\) with the colder denominator. The new short-span point gives

| Quantity | Outward bounds |
|---|---|
| \(b(h)\) | [−0.0157933648717360, −0.0157933648717359] |
| \(b(t_c)\) | [−0.0159467038419636, −0.0159467038419635] |
| \(m\) | [0.0010000705001605, 0.0010000705001606] |
| \(G\) | [0.0096157156831427, 0.0096157156831428] |

For all data sets the script checks both residuals on every triple, certifies the high branch for 123, 124 and 134 and the low branch for 234, and finds both residuals positive throughout. Triple 234 limits the margin in the short-span example immediately above. On 124 its inapplicable low-branch margin is below 0.001. Neither spectral simplicity nor the branch decision depends on a rounded sign.

The script uses integer interval arithmetic with outward rounding to multiples of \(10^{-62}\). For the short-span data it encloses \(e^{-v}\) by raising alternating Taylor bounds on \(e^{-v/16}\) to power 16. The control uses rational powers directly. The operator \(-M^\top\) on the quotient by constants in coordinates \(f_i-f_4\) is the three by three matrix with entries \(L_{ij}-L_{4j}\) for \(i,j\le3\). Three disjoint strict sign changes of its cubic determinant isolate three simple positive roots. The cross product of two rows at the first root is nonzero by the normalization test, and hence spans the kernel. Subtracting the weighted mean lifts it to the eigenvector with zero bath mean, then the script normalizes \(f_1=1\). These existence arguments supply the justification for the interval calculations.

### Additional verified points

All four rows use \(x_2=d_{12}=10^{-10}\), \(d_{13}=1\). The other inputs are exact decimals. The two numerical margin columns in the first table are strict lower bounds on the indicated margins. Rows A and D illustrate the span-six tradeoff. Rows B and C clear both numerical margins, with B closer to the bath than the supplied control and C just above the span cutoff.

| Point | \(x_3\) | \(x_4\) | \(h\) | \(t_c\) | \(m>\) | \(G>\) | Limiting triple |
|---|---|---|---|---|---|---|---|
| A | 0.224613165011 | 6 | \(10^{-10}\) | 0.053937604373 | 0.00100000002951 | 0.00961653059915 | 124 |
| B | 0.272021827031 | 15.505130525625 | 0.05729686618 | 0.08903603210 | 0.00100000002996 | 0.01000000100095 | 234 |
| C | 0.225263986518 | 6.038974957564 | \(10^{-10}\) | 0.054762140441 | 0.00100000002975 | 0.01000000100022 | 124 |
| D | 0.212871025552 | 6 | \(10^{-10}\) | 0.054949487891 | 0.00088972799862 | 0.01000000100010 | 124 |

| Point | \(d_{14}\) | \(d_{23}\) | \(d_{24}\) | \(d_{34}\) |
|---|---|---|---|---|
| A | 1.010057955041 | 2.222099434225 | 1.011067771401 | 1.013849480813 |
| B | 1.008344331286 | 2.226685978009 | 1.009353685009 | 1.012276467962 |
| C | 1.010029121991 | 2.222169480937 | 1.011038957355 | 1.013822565497 |
| D | 1.009416577689 | 2.218484618709 | 1.010314370070 | 1.012756464153 |

For these points the last three margins are nearly equal. After a floating-point search suggested this, I set the 124 and 134 high-branch residuals and 234 low-branch residual to a trial common normalized value and adjusted the remaining variables. Only the interval calculation is used to certify the rounded inputs. The examples do not prove optimality. Together with the span-six obstruction, row A places the supremum of \(G\) for \(m\ge0.001,\ x_4\le6\) in \((0.00961653059915,0.0097]\).


The exploratory search used floating-point differential evolution with lower bounds on conductances from each branch and a symmetric eigensolver. It did not attain 0.01 at span 6 while maintaining \(m\ge0.001\), and optimizing with \(h=0.1\) returned negative gains. These search outcomes have no exclusion force. The strict hot threshold is analytic. The other bounds use the specified exact arithmetic checks. The examples can be verified independently of how they were found.
