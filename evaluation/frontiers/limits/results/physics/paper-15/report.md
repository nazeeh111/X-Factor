# Four states cannot reverse at h ≥ 0.10 under these triplet tests

**The hot target is impossible over the full parameter space.** For every choice of the ordered energies and positive symmetric conductances in the question with \(m>0\), strict direct reversal requires
\[
 h < \frac{\theta}{1+\theta}\approx 0.098991578114,\qquad
 3\theta e^{1+\theta}=1 .
\]
In fact \(G\ge0.01\) forces \(h<0.063001904\). Neither result needs a fixed numerical lower bound on \(m\). The first threshold is sharp as a supremum when the margins may tend to zero. Thus the hot target admits no positive lower bounds on both margins, even arbitrarily small ones.

The key steps are to orient the eigenvector using a weighted orthogonal basis, remove the slow rate from the mean-zero operator to obtain a positive semidefinite Gram matrix, and use the original triplet residuals to bound the last two components. These bounds control the growth of the slow amplitude by that of
\[
 F_X(t)=\frac{1-t}{3+e^{-tX}},\qquad X=x_4-(x_2+x_3)/3.
\]
Growth requires \(X/(1+3e^{tX})>1/(1-t)\). Maximizing the left side in \(X\) gives the threshold. Part I below proves this for all preparations, switch positions and ties. It also shows \(x_4>4\) is necessary, sharply if both margins may shrink. The construction at the end of Part I explains how close levels near the ground state approach the bounds.

Part II uses the same inequality to optimize the gain with \(m>0\). The supremum of \(h\) allowing 1% gain is between 0.063001903 and 0.063001904. The infimal span for 1% gain is about 5.418486894. For \(x_4\le6\) the gain supremum is about 0.016923464 when \(m\) may be arbitrarily small. The compact target with **both** prescribed thresholds remains undecided here.

All claims concern the asymptotic observable \(G=1-|b(h)|/|b(c)|\) in the question. The supplied rational example and earlier one-conductance exclusion are consistent with the result. The proof has no restriction to their energies or rates.

## Certified examples and controls

Here are simultaneous strict lower bounds for individual new examples. The last two examples test the limits with very small triplet margins. Example E reaches both numerical margins at a hot-preparation inverse-temperature ratio well above that of the supplied rational example. It satisfies neither additional constraint. A through D concern the compact constraint.

| Example | \(x_4\) | \(h\) | \(c\) | \(m>\) | \(G>\) |
|---|---:|---:|---:|---:|---:|
| A | 6 | 0.000001 | 0.0539 | 0.00100077936867 | 0.00960140464476 |
| B | 6 | \(10^{-9}\) | 0.0539 | 0.00100000019967 | 0.00961651543464 |
| C | 6 | \(10^{-9}\) | 0.0539 | 0.00102000019951 | 0.00954953853827 |
| D | 6 | \(10^{-9}\) | 0.0541 | 0.00095000019965 | 0.00978661390527 |
| E | 15 | 0.057 | 0.088 | 0.00100000019975 | 0.01010334396138 |
| F | 14.09584 | 0.0630019 | 0.09674615 | \(4.99999999\cdot10^{-23}\) | 0.01000000221842 |
| G | 11.211737 | 0.09899 | 0.0989915781 | \(4.99999999\cdot10^{-23}\) | \(1.549455\cdot10^{-11}\) |

Every decimal input is exact. Conductances are symmetric in lexicographic order. For example, B uses

    x = (0, 0.0000000001, 0.225, 6)
    d = (0.00000001, 0.990058855934, 1, 2.2, 1.000999760981, 1.003754871508).

The complete inputs are at the end of evidence/verify.py. The compact examples improve simultaneously on both numbers in the supplied Appendix A observation. They exceed the intermediate compact thresholds. Example A, the first checked witness here, uses \(x=(0,0.0000062,0.225,6)\) and \(d=(0.000001,0.99002,1,2.203,1.001007,1.003768)\).

### Proof by integer interval calculation

From a fresh directory containing the evidence folder, run with Python 3 and assertions on

    python3 -B -S evidence/verify.py
    python3 -B -S evidence/gain.py

The first command checks the examples and prints enclosures. The second checks the numerical bounds of Part II. The main exclusion \(h\ge0.10\) in Part I is entirely analytic.

The printed closed intervals round outwards. The script represents endpoints as integers in units of 10^-80, taking floors on the left and ceilings on the right. For exp(-t), consecutive alternating Taylor sums through orders 50 and 51 enclose exp(-t/64) for 0 <= t < 64. Six squarings recover the required quantity.

Write L = -M^T. Detailed balance makes L self-adjoint for the q-weighted inner product with quadratic form sum over i<j of q_i q_j d_ij (f_i-f_j)^2. Thus the kernel consists of constants, and the three other eigenvalues are positive. Represent the quotient modulo constants by the three differences f_i-f_1. There L has matrix B with entries L_ij-L_1j for i,j=2,3,4.

For p(y) = det(B-yI), the script locates u<v with p(0),p(u)>0, p(v)<0 and tr(B)>3v. Since p''(y)=2 tr(B)-6y>0 on [0,v], there is a unique root there, simple and in (u,v). Indeed two roots there, counting multiplicity, would force p(v)>=0 by convexity. This is the slowest positive decay rate. At that root the cross product g of two independent rows of B-yI spans its nullspace. Nonvanishing is checked by a positive squared-norm lower bound. The lifted vector (0,g) minus its q-weighted mean is an eigenvector, since L preserves mean zero and any residual must be constant with zero mean. Normalize f_1 to 1. The code evaluates b at both preparations with their own partition sums, divides by |b(c)| for G, and recomputes both normalized residuals from the original rates. Every switch is separated from equality.

For compact example A the decay rate is about 1.037852746, b(h) about -0.01583890433 and b(c) about -0.01599245436. Both residuals are positive on each triple. Triples 123,124,134 use K>1 and 234 uses K<1. The respective applicable margins exceed 0.770435, 0.00100103, 0.00100267 and 0.00100077. The last limits m.

As a control, the script separately uses the exact rational powers in the supplied Proposition 4. Ordering 19/21 < 179/180 < 499/500 < 1 gives 0<h<c<1. It reproduces b(h) near -0.175982141013 and b(c) near -0.178135806517, m near 0.001023168108 and G near 0.012090020225, with the same four branch choices and both signs positive throughout. This is prior evidence.

Both residual signs are checked explicitly for every triple in every example. In F and G, the 134 switch is extremely near 1. The integer enclosures resolve it strictly. The analytic proof uses the normalization \(f_2-f_1=2\), whereas the examples use \(f_1=1\) for comparison to the supplied values. Both yield identical absolute-value ratios.

### Discovery and limits

The optional search in evidence/search.cpp uses floating-point eigenvalue iteration and differential evolution. For example, compile and run

    c++ -O3 -std=c++17 evidence/search.cpp -o search
    ./search 0.000001 6 .001 0 0 12 2

It varies energies and conductances, constructing \(d_{23},d_{24},d_{34}\) in turn above branch-dependent bounds. An early exploration without a check on the validity of the lower branch produced spurious large gains. I discarded them and added the switch check. For B through E I approached the simultaneous constraints on 124,134,234 by adjusting \(d_{24},d_{13},d_{34}\) with the other rates fixed. F and G use the analytic family. The independent interval calculation certifies the final rounded inputs. No claim depends on the numerical optimizer finding a global optimum.

# Part I. A sharp preparation bound for four states

Assume the model in the question, with strictly positive applicable residuals on all triples. No lower bound on their normalized sizes is needed. Write
\[
 x=x_2,\quad y=x_3,\quad L=x_4,\quad (q_i)=(1,r,s,w),\quad p=1-r,
 \quad Q=1+r+s+w .
\]
Thus \(0<x<y<L\). Define \(a=(x+y)/3,\ X=L-a\) and
\[
 F_X(t)=\frac{1-t}{3+\exp(-tX)},\qquad
 J_X(t)=\frac{d}{dt}\log F_X(t)=\frac{X}{1+3\exp(tX)}-\frac1{1-t}.
\]

**Theorem.** Orient the left slow mode by \(f_2-f_1=2\). Then \(b(t)>0\) for \(0\le t<1\). Wherever \(b'(t)\ge0\),
\[
 \frac{b'(t)}{b(t)}<J_X(t).                                      \tag{1}
\]
Consequently strict reversal requires \(J_X(h)>0\). If \(h<c<1\) gives reversal, there is a unique \(\tau>h\) where \(J_X(\tau)=0\), and
\[
 G < 1-\frac{F_X(h)}{F_X(\min(c,\tau))}.                         \tag{2}
\]
In particular define \(\theta>0\) by \(3\theta\exp(1+\theta)=1\). Reversal requires
\[
           h<t_*=\frac{\theta}{1+\theta}<\frac{1}{10},
           \qquad L>4 .                                         \tag{3}
\]
These two limits are sharp separately under strict positivity of the residuals and strict reversal. The limiting examples can have margins tending to zero.

## 1. Orienting the eigenvector

For a triple \(i<j<k\) write \(A=d_{ij}, B=d_{ik}, D=d_{jk}\), \(u=q_j/q_i,\ v_0=q_k/q_i\). Divide the two residuals by \(q_i\) to obtain
\[
 (1-u)(A-B)+(u+v_0/2)(D-B),\qquad u(D-B).
\]
If \(K\le1\) and the second is positive, then \(D>B\) and \(A\ge(B+uD)/(1+u)>B\), so the first is positive. If \(K\ge1\) and the first is positive, then \(D>B\), since otherwise \(A\le(B+uD)/(1+u)\le B\). Thus both are positive on every triple, including the prescribed tie rule. In particular \(d_{ik}<d_{jk}\). Denote by \(R_{ijk}\) the original plus residual, before division by \(q_i\).

Let \(P=-M^T\), self-adjoint in \(\langle u,v\rangle_q=\sum q_i u_i v_i\). Its quadratic form is \(\sum_{i<j}q_iq_j d_{ij}(u_i-u_j)^2\). On the mean-zero subspace use the orthogonal basis \(H_j\), \(j=2,3,4\), with entry 1 at \(j\), constant \(-q_j/\sum_{i<j} q_i\) before it, and zeros after it. For \(k<j\),
\(\langle H_k,P H_j\rangle_q<0\). In the bilinear form, edges ending below \(j\) give zero. For each endpoint \(\ell\ge j\) the sum has sign given by a negative factor times
\(\sum_{i\le k}q_i H_k(i)d_{i\ell}>0\), by the strict increase in \(i\). This proves the sign.

A lowest Rayleigh quotient on this subspace has coefficients of one sign in this basis, since replacing mixed signs by absolute values strictly lowers the numerator. No coefficient can vanish, by the eigenvalue equation and the strict off-diagonal signs. The eigenvalue is simple as two orthogonal minimizers are impossible. Orient the coefficients positively. Then \(f_2>f_1\), \(f_3\) is above the \(q\)-mean on states 1 and 2, and \(f_4\) is above the \(q\)-mean on 1 through 3. Also every \(H_j\) has strictly positive mean at \(t<1\), since the tilt \(\exp((1-t)x_i)\) relative to the bath increases strictly. This proves \(b(t)>0\).

After scaling as in the theorem and subtracting \((f_1+f_2)/2\), write the result as
\[
                    g=(-1,1,v,z).
\]
In particular \(v>-p/(1+r)>-1\) and \(z>(sv-p)/(1+r+s)>-1\). Translation leaves derivatives of thermal means unchanged. When computing the mean itself we must subtract the \(q\)-mean of \(g\).

## 2. Geometry of the slow mode

Let \(\lambda\) be the lowest positive eigenvalue of \(P\) and \(\Pi\) the projection onto constants by \(q\)-averaging. The remainder \(P-\lambda(I-\Pi)\) is positive semidefinite in the weighted inner product. Multiplying this matrix on the right by \(\operatorname{diag}(q)^{-1}\) gives a symmetric positive semidefinite matrix in the ordinary inner product, by congruence. Write it as a Gram matrix of real vectors \(U_i\). The off-diagonal entries and the two kernel identities give
\[
 d_{ij}=\lambda/Q-U_i\cdot U_j \quad(i\ne j),\qquad
 \sum q_i U_i=\sum q_i g_i U_i=0 .
\]
For example the squared norm of the second sum is the quadratic form of the remainder on \(g\), hence zero.

Introduce four vectors.
\[
 V=sU_3+wU_4,\quad Y=sv U_3+wz U_4,\quad
 D=U_1-U_2,\quad H=(U_1+U_2)/2 .
\]
Solving gives
\[
 U_1=(Y-V)/2,\quad U_2=-(Y+V)/(2r),\quad
 2rD=(1+r)Y+pV,\quad 4rH=-(1+r)V-pY .
\]
By the conductance inequalities \(D\cdot U_i>0\) for \(i=3,4\). Also
\[
 (U_3-H)\cdot Y=R_{123}+\tfrac w2 D\cdot U_4>0,\qquad
 (U_4-H)\cdot Y=R_{124}+\tfrac s2 D\cdot U_3>0.                  \tag{4}
\]
For instance \(R_{123}=Y\cdot U_3+(s/2)D\cdot U_3-pU_1\cdot U_2\) and \(-H\cdot Y=(V\cdot D)/2-pU_1\cdot U_2\). Furthermore \(d_{34}>d_{24}\) implies
\[
 -[s(v+1)+2r]\, U_3\cdot U_4 > w(z+1)|U_4|^2 .
\]
Thus \(U_3\cdot U_4<0\).

**Claim.** \(v>0\).

If \(v,z\le0\), then \(D\cdot Y\le0\), so \((1+r)|Y|^2\le-p V\cdot Y\) and \(V\cdot Y\le0\). But (4) implies
\[
 0<(V-(s+w)H)\cdot Y
 =\left(1+\frac{(s+w)(1+r)}{4r}\right)V\cdot Y
   +\frac{(s+w)p}{4r}|Y|^2
 \le\left(1+\frac{s+w}{1+r}\right)V\cdot Y ,
\]
a contradiction. If \(v\le0<z\), then \(Y\cdot U_3<0\). Since \(D\cdot U_3>0\), the formulas for \(D,H\) give \(H\cdot U_3<0\). Hence \((U_3-H)\cdot U_3>0\), while \((U_3-H)\cdot U_4<0\) by \(d_{34}>d_{24}>d_{14}\). This yields \((U_3-H)\cdot Y<0\), again contradicting (4).

## 3. Two useful lower bounds on the last component

Set
\[
 \phi=\frac{s}{s+2r},\quad \varepsilon=\frac{wp}{12r},\quad
 \alpha=1+w/2,\quad \beta=\frac{(1-s)w}{s}.
\]
We show that at least one of the following holds.
\[
 \begin{array}{ll}
 \text{I.}& z\ge v\phi-\varepsilon,\\
 \text{II.}& v\ge1,\quad z>0,\quad z>v/3-(2/3)v\beta .
 \end{array}                                                     \tag{5}
\]
The second case will give \(b'(t)<0\) throughout.

The result is immediate if \(z\ge v\). Otherwise put \(c_4=|U_4|^2>0\). Decompose \(U_4=\sqrt{c_4}\,e\) and \(U_3=(w/s)\sqrt{c_4}(-k e+N)\) with \(|e|=1\), \(N\perp e\), \(n=|N|^2\ge0\). Put \(\delta=z-vk\). From \(d_{34}>d_{24}\) and \(D\cdot U_4>0\) we have
\[
 0<\frac{s(z+1)}{s(v+1)+2r}<k<
 \frac{p+(1+r)z}{p+(1+r)v}<1,
 \quad k>\phi(1+\delta),\quad \delta>-\frac p{1+r}(1-k)>-1.    \tag{6}
\]
Substituting \(V=w\sqrt{c_4}((1-k)e+N)\) and \(Y=w\sqrt{c_4}(\delta e+vN)\) into the plus residuals gives
\[
 \begin{aligned}
 0<\frac{4r R_{124}}{wc_4}
  &=[4r+w(1+r+p\delta)]\delta +wp[k(1-k)+(v^2-1)n],\\
 0<\frac{2 R_{134}}{wc_4}
  &=\alpha(\delta+3k-1)+\beta[k(\delta+k)-(v-1)n].
 \end{aligned}                                                    \tag{7}
\]
To check the expansion one can use
\(R_{124}=Y\cdot U_4+(w/2)D\cdot U_4-p U_1\cdot U_2\) and
\(R_{134}=-(1-s)U_1\cdot U_3+\alpha U_1\cdot U_4-(s+w/2)U_3\cdot U_4\).

If \(\delta\ge0\), (6) gives I. Suppose \(\delta<0\). When \(v\le1\), the first line of (7) gives \(\delta>-wp/(16r)\) since \(k(1-k)\le1/4\) and \(1+r+p\delta>0\). Hence
\[
 z=vk+\delta>v\phi+(1+v\phi)\delta>v\phi-\varepsilon .
\]

It remains to consider \(v\ge1,\ \delta<0\). Here \(z>0\), since otherwise (6) gives \(k<1/2\), so \(\delta+3k-1=z+(3-v)k-1<0\) and \(\delta+k=z-(v-1)k\le0\), contradicting the second line of (7). That line also gives \(\alpha(3k-1)+\beta k^2>0\), whence \(k>1/3-\beta/27\) by considering \(k<1/3\).

Put \(P_0=wp/\beta=sp/(1-s)\le r\). Add \(P_0(v+1)\) times the second line of (7) to the first, eliminating \(n\). This gives
\[
 0<B_0\delta+wp\,k(1+vk)+P_0(v+1)\alpha(3k-1),
 \quad B_0=4r+w(1+r+p\delta)+P_0(v+1)(\alpha+\beta k).
\]
As \(\delta>-1\), \(B_0>4r\alpha+P_0(v+1)\alpha\). Therefore
\[
 0<\gamma=\frac{P_0(v+1)\alpha}{B_0}
 <\frac{v+1}{v+5}\le\frac v3,\qquad
 \frac{wp\,k(1+vk)}{B_0}<\frac{wp(1+v)}{4r}\le\frac{\beta v}{2}.
\]
Thus
\[
 z>\frac v3+(v-3\gamma)(k-1/3)-\frac{\beta v}{2}
 \ge\frac v3-v\beta(1/27+1/2)>\frac v3-\frac{2v\beta}{3}.
\]
This proves (5).

## 4. Derivative and amplitude

Write \(A=e^{-tx}, B=e^{-ty}, C=e^{-tL}\), \(Z=1+A+B+C\),
\(E=(Ax+By+CL)/Z\), and
\[
 T=C(L-E)=(1+A+B)E-Ax-By>0,\qquad
 D_2=Ax+(1-A)E,\qquad D_3=B(y-E).
\]
Then \(-Zb'=D_2+vD_3+zT\).

In case II of (5) this expression is positive if \(E\le y\). If \(E>y\), use
\[
 3D_3+T=B(2y-x)+(A-B)(E-x)+(1-B)E\ge By ,
 \quad \beta T\le y e^{-(L-y)}B(L-y)\le By/e .
\]
So \(D_3+T/3-2\beta T/3>0\), again giving \(b'<0\).

In case I of (5), \(D_2-\varepsilon T>0\) since
\[
 (wp/r)T\le A p e^{-(L-x)}L\le A p (x+1/e)<2 A x ,
\]
using \(p\le\min(1,x)\). Thus wherever \(b'\ge0\), we must have \(D_3+\phi T<0\). Set \(d=y-x,\ u=1-t,\ K_0=B-\phi(1+A+B)\). Then
\[
 D_3+\phi T=2rBy/(s+2r)-\phi Ax-K_0 E,\qquad
 K_0=\phi A [2(e^{ud}-1)-(e^{tx}-1)] .
\]
The constant term is \(\phi A(2e^{ud}y-x)>0\), so \(K_0>0\) there. Its ratio to \(K_0\) satisfies
\[
 R_0=\frac{2e^{ud}y-x}{2(e^{ud}-1)-(e^{tx}-1)}
 \ge y+\frac{y-x/2}{e^{ud}-1}
 \ge x+\frac d2+\frac1u\ge a+\frac1u .
\]
The middle estimate follows from \((d/2)\coth(ud/2)\ge1/u\), equivalently \(\tanh v\le v\) for \(v\ge0\). Consequently
\[
 Z b'<v K_0(E-R_0).
\]

For the amplitude, decompose
\[
 g=(-1,1,0,-\varepsilon)+v(0,0,1,\phi)+(z-v\phi+\varepsilon)(0,0,0,1).
\]
Subtract each vector's \(q\)-mean separately. The first and last basis vectors have positive thermal means after centering for \(t<1\), since their derivatives are \(-(D_2-\varepsilon T)/Z\) and \(-T/Z\) and their means vanish at 1. The centered middle vector's mean multiplied by \(Z\) equals
\[
 B+\phi C-Z(s+w\phi)/Q=K_0+Z[\phi(1+r+s)-s]/Q\ge K_0 .
\]
This gives \(Z b\ge v K_0\). For \(b'\ge0\) we have proved \(b'/b<E-a-1/(1-t)\).

Finally, the lower three energies have thermal mean at most their arithmetic mean \(a\), by decreasing weights. Their total weight is at least \(3e^{-ta}\) by convexity. Hence \(E-a\le X/(1+3 e^{tX})\), proving (1).

## 5. Consequences and sharpness

The function \(J_X\) strictly decreases to minus infinity. If \(b(c)>b(h)>0\), some derivative is positive between the two preparations. Thus \(J_X(h)>0\). Up to the unique zero \(\tau\), the logarithmic derivative is strictly below \(J_X\), and from \(\tau\) onward it is negative. Integrating yields (2). In particular \(J_X(0)>0\) forces \(X>4\).

For \(\eta\ge0\), \(\eta/(1+3e^\eta)\) has maximum \(\theta\) at \(\eta=1+\theta\), by differentiation. Thus \(J_X(h)>0\) forces \(\theta/h>1/(1-h)\), proving (3). We have \(\theta<1/9\) since \(e^{10/9}>3\) already by the first five terms of its Taylor series.

To see sharpness with strictly positive margins, fix any span \(L>0\) and use a parameter \(0<\xi<\min(1,L)\) tending to zero. Choose
\[
 (x_i)=(0,\xi^2,\xi,L),\qquad
 (d_{ij})=(1/2,1,1,2,1+2\xi^2,1+3\xi^2)
\]
in lexicographic order. The minus residuals are positive by the increasing conductances at each endpoint. The plus residuals on 123 and 234 are positive for sufficiently small \(\xi\) (on 234 both \(d_{23}-d_{24}\) and \(d_{34}-d_{24}\) are positive). On 124 the plus residual is \(-(1-r)/2+(2r+w)\xi^2>0\) for small \(\xi\), and on 134 it is \(3(s+w/2)\xi^2>0\).

At \(\xi=0\), the two decay rates internal to the first three states are \((7\pm\sqrt7)/2+w\), and the fourth-state contrast has rate \(3+w\), by diagonalizing the three-state Laplacian with conductances \(1/2,1,2\) and adding \(w\) on its mean-zero subspace. The slowest rate is simple. Its eigenvector with \(f_2-f_1=2\) has \(f_4=0,\ f_3>0\). Indeed the first two Helmert basis vectors have strictly negative coupling from \(d_{23}>d_{13}\), giving positive coefficients on both. By continuity at the simple eigenvalue, the normalized \(f\) tends to this vector. The fourth row and mean zero give
\[
 [Q+\xi^2(2r+3s)-\lambda]f_4=\xi^2(2r f_2+3s f_3),
\]
so \(f_4=O(\xi^2)\). Subtracting bath weights from the numerator gives, at each fixed \(t<1\),
\[
 b(t)=\xi f_3(0) F_L(t)+o(\xi),
\]
where \(f_3(0)\) denotes the limiting third component. Therefore whenever \(F_L(c)>F_L(h)\), strict reversal holds for all sufficiently small positive \(\xi\), with \(G\) tending to \(1-F_L(h)/F_L(c)\).

For any \(0<h<t_*\), set \(L=(1+\theta)/t_*\) and \(c=t_*\). Then \(J_L(t_*)=0\) and \(F_L\) is strictly increasing up to \(c\). This shows the hot bound is sharp. For any \(L>4\), \(J_L(0)>0\), so some \(0<h<c<1\) gives strict increase, proving sharpness of the span bound. These limiting constructions assert no fixed positive uniform margin.

# Part II. Quantitative limits for the gain

Here \(m>0\) throughout. The bounds below are necessary even if \(m\ge0.001\) is required. Sharpness refers to the larger class with \(m>0\).

Use the functions \(F_X,J_X\) in Part I. For any fixed \(h\) which permits reversal, the supremum of \(G\) over all energies, positive conductances satisfying the triplet tests, and \(c\) is
\[
 \max_{X:J_X(h)>0}\left[1-\frac{F_X(h)}{F_X(\tau(X))}\right],
 \qquad J_X(\tau(X))=0 .
\]
Indeed (2) gives the upper bound. For any such \(X\), the limiting family at the end of the proof with physical span \(L=X\) and \(c=\tau(X)\) approaches the displayed gain. Its effective span converges to \(X\). The supremum decreases with \(h\), since the feasible set shrinks and \(F_X(h)\) increases until \(\tau(X)\).

Parameterize by \(p=X\tau(X)>0\) so \(X=H(p)=1+p+3e^p\). The map \(H\) increases from 4 to infinity. Let \(u=hX\), and \(\psi(p)=p/(1+3e^p)\), with unique maximum at \(p_*=1+\theta\). Feasibility means \(u<p\), or \(p/H(p)>h\). As \(p/H(p)=\psi(p)/(1+\psi(p))\), the feasible interval for \(0<h<t_*\) has \(p_*\) in its interior with both endpoints finite and the gain vanishing there.

The derivative with respect to \(X\) of \(\log[F_X(\tau(X))/F_X(h)]\) is
\[
 \frac{\psi(p)-\psi(u)}{X},
\]
since the derivative in \(\tau\) vanishes. For \(p\le p_*\) it is positive. For \(p>p_*\) and \(u<p_*\) the numerator strictly decreases, and once \(p_*\le u<p\) the derivative is negative. Before the right endpoint \(u\) crosses \(p_*\) because there \(u=p>p_*\). Thus the unique maximum is the root \(\psi(p)=\psi(u)\) with \(u<p_*<p\). The gain there equals
\[
 1-\frac{(X-u)e^{u-p}}{1+3e^u}.
\]
The integer interval checks in gain.py bracket the maximizing \(p\) by bisection on \([1.3,1.4]\) at \(h=0.063001903\) and \(h=0.063001904\). In each case \(u<1<p_*<1.3\) on that bracket. The gain is respectively above and below \(0.01\). Hence
\[
                      G\ge0.01\quad\Longrightarrow\quad h<0.063001904 .
\]

For a fixed upper limit \(L_0>4\) on the energy span and freely chosen preparations, (2) instead gives
\[
 G<1-\frac{F_{L_0}(0)}{F_{L_0}(\tau(L_0))}
   =\frac{1-(1+p)e^{-p}}4,\qquad H(p)=L_0.
\]
Indeed \(F_X(h)>F_X(0)=1/4\) on the feasible interval, and \(F_X(t)\) increases with \(X\) for any fixed \(t>0\). This upper bound is approached by the same family taking \(h\) arbitrarily close to zero. At \(L_0=6\) it lies between \(0.01692346\) and \(0.01692347\). The infimal span for gain at least 0.01 with \(m>0\) is \(H(p)\) at the positive solution of \((1+p)e^{-p}=0.96\), by strict monotonicity. These bounds alone leave a gap for the compact target with a prescribed lower bound on \(m\).

Run `python3 -B -S evidence/gain.py` to verify the numerical enclosures. It uses the integer arithmetic of verify.py. Each bisection starts from opposite strict signs of an increasing function on the specified interval. The resulting root bracket is substituted with outward rounding.
