# A sharp radius for the 20-point gravitation comparison

The minimum radius giving a fixed-covariance upper tail at most 5% satisfies

\[
 \boxed{0.50721400166 < r_* < 0.50721400167}.
\]

The enclosure has width \(10^{-11}\). The minimum is attained. A crossing example, with **exact decimal** entries in squared units of the input file and in the given current-measurement order, is

\[
 b_+ =
 (7431.879185172,\ 2919.719589168,\ 19396.840646873,\ 7503.311790914)^T .
\]

Its four pair correlations with the old apparatus row are approximately \(0.3000045,\ 0.0902383,\ 0.4844871,\ 0.0748350\). The radius is the multiple correlation, the largest absolute correlation between the old apparatus error and a linear combination of current errors. Indeed, maximizing \(|b^Ta|/(s\sqrt{a^TTa})\) over nonzero \(a\) gives \(r(b)\) by Cauchy–Schwarz, where \(s=\sqrt{S_{jj}}\). This is a sensitivity threshold. The observations do not establish the presence, direction or magnitude of an apparatus effect.

## Model and control

I used all 16 old and four new observations from `support/observations.json`. I formed \(S\) from squared standard uncertainties and the one-based links (retaining 77 and 78 for the two HUST uncertainties). I formed \(T_{ik}=\delta_i \delta_k C_{ik}/100\) with \(\delta_i=y_i a_i/10^7\), using the supplied integers \(a_i,C_{ik}\). Row \(j=2\) is isolated in \(S\), with \(X=x_j=6675540\), \(s=160\). The units for measurements below are \(10^{-17}\,\mathrm{m^3\,kg^{-1}\,s^{-2}}\). Both covariances are positive definite by exact positive pivots.

For an unscaled covariance \(V\), define the precision \(P=\mathbf1^TV^{-1}\mathbf1\), fitted mean \(m_z=\mathbf1^TV^{-1}z/P\) and residual minimum \(q_z=(z-m_z\mathbf1)^TV^{-1}(z-m_z\mathbf1)\). The quadratic at any mean \(v\) is \(q_z+P(v-m_z)^2\). Denote the archive triple by \((A,m,q)\), so \(q=Q_A\), and the current triple by \((B,n,k)\). Rounded values follow.

| Group | Precision | Mean | Residual minimum |
|---|---:|---:|---:|
| Archive | 0.000696500047111386 | 6674300.395607055 | 195.678754222969 |
| Current | 0.000049916812709373 | 6673611.063585956 | 25.038374952068 |

For zero cross-correlation the increment \(D=Q_{20}-q\) equals \(k+AB(m-n)^2/(A+B)\), about \(47.171537\). Direct joint fitting gives the same value, with \(F\approx0.9039983\) and \(p\approx0.4863056\). The archive mean and this tail agree with Kumar's full-archive control to the supplied precision. The quoted \(0.382\) uses a different, reduced archive. Neither control bounds the sensitivity to varying \(b\).

## Why the reference is exact at fixed covariance

Assume one common Gaussian mean and covariance equal to a positive scalar \(\sigma^2\) times the stated joint matrix. Keep \(S,T,b\) fixed over repetitions. Write \(w=b/s\), \(M=T-ww^T\). At trial mean \(v\), transform the residuals to

\[
 \left(S^{-1/2}(x-v\mathbf1),\quad
 M^{-1/2}\left(y-v\mathbf1-w(X-v)/s\right)\right).
\]

The second block removes the linear prediction from the isolated old row. At the true mean the transformed blocks are uncorrelated and their combined covariance is \(\sigma^2 I_{20}\), so this invertible transform whitens the Gaussian error up to scale. Here \(M=T^{1/2}(I-uu^T)T^{1/2}\) with \(u=T^{-1/2}w\), positive definite precisely for \(\|u\|=r(b)<1\).

Let \(a=S^{-1/2}\mathbf1\). Varying \(v\) moves the transformed vector along the line with direction \((a,M^{-1/2}(\mathbf1-w/s))\). Thus \(Q_{20}/\sigma^2\) is the squared projection length of a standard normal vector onto its 19-dimensional orthogonal complement. The archive residual space \(\{(d,0):d\perp a\}\) is a 15-dimensional subspace of that complement. Its squared projection gives \(q/\sigma^2\). The remaining four orthogonal dimensions give \(D/\sigma^2\). These two squared lengths are independent chi-squares with 15 and 4 degrees of freedom, respectively. This proves the stated \(F_{4,15}\) reference.

In particular \(t=q/(q+D)\) has the beta law with parameters \((15/2,2)\) under this reference, and decreases with \(F=15D/(4q)\). Integrating its density gives the desired upper tail and a rational comparison rule

\[
 p(D)=t^{15/2}(17-15t)/2,\qquad
 p(D)\le 1/20 \iff 100 t^{15}(17-15t)^2\le1 .
\]

At the observed \(q\), the critical increment \(D_c\) lies in \((159.44261164603394,159.44261164603395)\) and the critical \(F\) in \((3.05556827590659,3.05556827590660)\).

## One trial mean excludes all directions

Define \(d(v)=y-v\mathbf1\), \(z=T^{-1/2}d(v)\), \(h(v)=\|z\|=\sqrt{k+B(v-n)^2}\), and \(c(v)=(X-v)/s\). By the whitening above,

\[
 D(b)=\min_v G_b(v),\qquad
 G_b(v)=A(v-m)^2+(z-u c(v))^T(I-uu^T)^{-1}(z-u c(v)).
\]

For any \(0\le R<1\), every \(b\) with \(r(b)\le R\), and **every** trial \(v\),

\[
 D(b)\le G_b(v)\le H_R(v)
 := A(v-m)^2 + \frac{(h(v)+R|c(v)|)^2}{1-R^2}.
\]

Indeed \(I-uu^T\succeq(1-R^2)I\) and \(\|z-u c\|\le h+R|c|\). This bound covers every sign pattern and the interior of the ball.

Use the exact decimals \(L=0.50721400166,\ v_0=6674266.242594\). At this one mean, \(|c|=7.9609837875\) and \(h<6.816571179384930191429493\) by squaring. Substituting that last upper bound into \(H_L(v_0)\) gives

\[
 D(b)<159.442611645277665<D_c,\qquad
 p(D(b))>0.05000000000069785
 \quad\text{for all }r(b)\le L.
\]

This certificate requires no convergence claim about finding the best trial mean.

## Crossings and numerical margins

Direct inversion and mean fitting with the full \(20\times20\) matrix for \(b_+\) give the following bounds. Both the radius check and the positive pivots establish admissibility.

\[
 \begin{aligned}
 0.507214001664989040 &\le r(b_+)<0.507214001664989041,\\
 159.442611647519465 &< D(b_+)<159.442611647519466,\\
 3.055568275935063 &< F(b_+)<3.055568275935064,\\
 0.04999999999862924 &<p(D(b_+))<0.04999999999862925 .
 \end{aligned}
\]

For a simpler replication with a larger tail margin, the integer vector \((7432,2920,19397,7503)^T\) has \(r<0.507219\), \(F\approx3.05560365\) and \(p<0.049999\). It alone gives a gap below \(0.000005\) with the same lower certificate.

Changing the sign to \(-b_+\) keeps the radius exactly the same but fails to cross, with \(p\approx0.926608\). In the crossing direction the high old row predicts upward shifts for newer measurements that lie below the joint mean, increasing their discrepancy. Radius alone does not predict significance once the threshold is exceeded.

## Why the bound can be sharp

For these data there is also an exact characterization valid at every radius,

\[
 \max_{r(b)\le R}D(b)=\min_v H_R(v),\qquad 0\le R<1.
\]

To prove it, \(H_R\) is strictly convex and coercive. Its first term is strictly convex, and \(h+R|c|\) is nonnegative convex, so its square is convex. The exact input checks give \(k>0,\ n<m<X\) and
\[
 s h'(X)=sB(X-n)/h(X)>1
\]
(about \(1.06116\)). The derivative of \(H_R\) at \(n\) is negative because \(h'(n)=0\), \(n<m\) and \(c(n)>0\). The left derivative at \(X\) is positive because \(X>m\) and \(h'(X)>R/s\). Its unique minimizer \(v_R\) is therefore in \((n,X)\), where \(H_R\) is differentiable.

Choose the fixed vector
\[
 b_R=-sR\,d(v_R)/h(v_R).
\]
At \(v_R\), this makes \(u=-Rz/h\) and \(c>0\). It gives equality in the triangle and eigenvalue bounds, so \(G_{b_R}(v_R)=H_R(v_R)\). The difference \(H_R-G_{b_R}\) is nonnegative everywhere, vanishes at the contact point and is differentiable there. Hence \(G'_{b_R}(v_R)=H'_R(v_R)=0\). The fixed-vector \(G_{b_R}\) is a strictly convex quadratic in \(v\), so the contact point is its global minimum. This proves the equality without assuming an interchange of minimum and maximum.

The minimum of \(H_R\) varies continuously with \(R<1\) because one can minimize on the same compact interval \([n,X]\). It increases strictly since \(H_R(v)\) does so at each \(v\) (compare at the larger radius's minimizer), and diverges at least as \(k/(1-R^2)\) as \(R\) tends to one. The zero-correlation control is below \(D_c\). Thus the unique solution of \(\min_v H_R(v)=D_c\) is exactly \(r_*\), attained by \(b_{r_*}\).

## Reproduction and limits

From a fresh directory containing the supplied `support/observations.json` and the two scripts under `evidence/`, use standard Python 3.9 or later.

```sh
python3 -B -S evidence/check.py
python3 -B -S evidence/locate.py
```

The first command proves the numerical inequalities with rational arithmetic. It parses printed decimal correlations as fractions, checks positive pivots in symmetric elimination, computes joint fits directly, and compares squared tails. Each direct fit is checked against the conditional four-dimensional quadratic at the joint mean. The quadratic has the same higher value one unit to either side. For any required nonnegative square root of \(a/b\), it computes \(i=\lfloor\sqrt{\lfloor 10^{2d}a/b\rfloor}\rfloor\) with integer arithmetic and verifies \(i^2\le 10^{2d}a/b<(i+1)^2\). For the individual fit and test quantities in the script output, the displayed lower endpoints have upper bounds one printed unit higher. The bound on \(h\) uses the upper endpoint at 24 decimal places. No rounded fit, floating-point quantile or estimated optimizer enters the proof.

The optional second command reconstructs the numerical search. It uses decimal arithmetic to bisect the critical-tail equation, the derivative of \(H_R\) and then the outer radius equation. This suggests \(r_*\approx0.507214001661683\), \(v_R\approx6674266.242594095\). I increased the suggested radius slightly, then rounded the components to obtain the primary witness. The certified interval above is the stated precision.

These calculations concern only the stipulated rank-one cross block and a common scale. The starting sources supplied the summaries and a baseline comparison. No independent covariance measurement enters this analysis. Selecting a favorable covariance after seeing the discrepancies is a robustness exercise. A nominal 5% reference for a preassigned covariance does not calibrate the procedure of searching over covariances, or show that any of these correlations is physically plausible.
