# Shared error and the four-measurement gravitation comparison

**The first possible 5% crossing is at a multiple correlation of about 0.507214.** Keeping all 20 measurements gives the strict enclosure
\[
  0.507214001661683081 < r_* < 0.507214001661683082 .
\]
The width is \(10^{-18}\) for the supplied numbers treated as exact. The narrow enclosure measures numerical uncertainty only. The actual cross-covariances remain unknown.

An explicit crossing vector in the stated row order is
\[
 b=\begin{pmatrix}
  7431.879185123771232\\
  2919.719589148678343\\
  19396.840646746379026\\
  7503.311790864801726
 \end{pmatrix}.
\]
These entries are **covariances** in squared file units before the common multiplier. The four pairwise correlations are approximately \((0.3000045,0.0902383,0.4844871,0.0748350)\). For a more easily checked crossing, the integer vector \((7432,2920,19397,7503)^T\) gives \(r\simeq 0.507218110\), \(F\simeq 3.055603650\), \(p\simeq 0.049998297\).

## Model and reference distribution

Let the common covariance multiplier be \(\tau^2>0\), let \(X=x_j\), \(s=\sqrt{S_{jj}}\), and write \(B=e_j b^T\). Here \(j=2\) in one-based numbering, \(X=6675540\), \(s=160\). With \(S,T\) as specified, the Schur complement is
\[
 C=T-B^T S^{-1}B=T-bb^T/s^2
   =T^{1/2}(I-uu^T)T^{1/2},\qquad u=T^{-1/2}b/s.
\]
This uses the isolated apparatus row. Both diagonal blocks have positive pivots in exact elimination. Thus the full matrix is positive definite precisely for \(\|u\|=r<1\).

For **fixed** covariance inputs transform the data to
\[
 Z=\left(S^{-1/2}x,\; C^{-1/2}(y-B^T S^{-1}x)\right).
\]
This is Gaussian with covariance \(\tau^2 I\) and mean \(\mu g\), where \(g=(g_A,g_N)\) is the image of the all-ones vector under the same transformation. The joint residual projection is onto \(g^\perp\), of dimension 19. The archive residual projection is onto \(\{(v,0):v\perp g_A\}\), a 15-dimensional subspace of it. Its squared length is exactly \(Q_A\). The two orthogonal parts of the joint residual therefore give independent \(Q_A/\tau^2\sim\chi^2_{15}\) and \((Q_{20}-Q_A)/\tau^2\sim\chi^2_4\). The common scale cancels, giving
\[
 F(b)=\frac{(Q_{20}(b)-Q_A)/4}{Q_A/15}\sim F_{4,15}.
\]

For a joint value \(q\ge Q_A\) put \(t=Q_A/q=15/(15+4F)\). Under this reference the ratio \(Q_A/Q_{20}\) has the \(\mathrm{Beta}(15/2,2)\) distribution by the independent chi-squares. Integrating its density up to \(t\) gives the upper tail
\[
 p(q)=t^{15/2}(17-15t)/2,\qquad p(q)^2=t^{15}(17-15t)^2/4 .
\]
It decreases with \(q\), so we can compare its square to \(1/400\) entirely in rational arithmetic.

## Controlling the continuum

For a trial mean \(m\) define
\[
 \begin{aligned}
 A(m)&=(x-m\mathbf1)^T S^{-1}(x-m\mathbf1)=Q_A+w(m-m_A)^2,\\
 a(m)&=(X-m)/s,\quad d(m)=T^{-1/2}(y-m\mathbf1),\\
 D(m)&=\|d(m)\|=\sqrt{Q_T+v(m-m_T)^2}.
 \end{aligned}
\]
Here \(Q_T\) is the minimum for the four new observations alone. The weights \(w,v\) are \(\mathbf1^T V^{-1}\mathbf1\) with \(V=S,T\) respectively. The corresponding fitted means are \(\mathbf1^T V^{-1}z/(\mathbf1^T V^{-1}\mathbf1)\).

For every \(b\) with \(r\le R<1\) the unminimized joint objective satisfies
\[
 \begin{aligned}
 G_b(m)&= A(m)+(d-ua)^T(I-uu^T)^{-1}(d-ua)\\
 &\le A(m)+\frac{(D+r|a|)^2}{1-r^2}
 \le A(m)+\frac{(D+R|a|)^2}{1-R^2}=:H_R(m).
 \end{aligned}
\]
The first line follows by applying the block transformation above to the residuals. The largest eigenvalue of the inverse factor is \(1/(1-r^2)\), and the triangle inequality gives the norm bound. In particular, **any single trial mean** gives \(Q_{20}(b)=\min_m G_b(m)\le H_R(m)\) for the entire closed ball, including arbitrary signs and directions.

### Why this bound is sharp for these data

In fact \(\max_{r(b)\le R}Q_{20}(b)=\min_m H_R(m)\) here. The norm \(D\) is positive because the new values are unequal. The nonnegative convex function \(D+R|a|\) has convex square, and \(A\) is strictly convex and coercive. Thus \(H_R\) has a unique minimizer \(m_R\). For these data \(X>\max(m_A,m_T)\) and
\[
 sD'(X)=s v(X-m_T)/D(X)>1
\]
(about 1.06116, checked by squaring). The left derivative of \(H_R\) at \(X\) is \(2w(X-m_A)+2D(X)(D'(X)-R/s)/(1-R^2)>0\). Hence \(m_R<X\) and \(H_R\) is differentiable there.

Choose
\[
 b_R=\frac{sR}{D(m_R)}(m_R\mathbf1-y).
\]
Then \(u=-R d(m_R)/D(m_R)\), so both norm inequalities are equalities at \(m_R\). With this \(b_R\) **held fixed**, \(H_R-G_{b_R}\) is nonnegative and vanishes at \(m_R\). Its derivative there is zero. Thus \(G_{b_R}'(m_R)=H_R'(m_R)=0\), and the positive quadratic \(G_{b_R}\) attains its minimum there too. This proves the equality without assuming a general minimax interchange. For \(R>0\) this maximizing vector is unique since equality at \(m_R\) requires \(r=R\) and antiparallel \(u,d\) with \(a>0\).

For \(R_1<R_2\), evaluate the strict pointwise inequality \(H_{R_1}<H_{R_2}\) at \(m_{R_2}\). This proves that the minimum increases strictly with the radius. It varies continuously since on any \([0,R_0]\) with \(R_0<1\) all minimizers lie in the compact set \(A(m)\le H_{R_0}(m_A)\). It diverges as \(R\to1\) since \(D^2\ge Q_T>0\). Consequently the threshold is attained and is the unique root of \(p(H_R(m_R))=1/20\), starting from the noncrossing zero case below.

## Numerical search and exact certificate

For the numerical search I bisected first on \(m\) between \(\min(m_A,m_T)\) and \(X\), using the sign of
\[
 \tfrac12(1-R^2)H_R'(m)
 =(1-R^2)w(m-m_A)+(D+Ra)\big(v(m-m_T)/D-R/s\big)
 \quad (m<X).
\]
Bisection on \(R\) between 0 and 0.99 using \(p(H_R(m_R))-1/20\) then located contact near \(m_R=6674266.242594095\). The proof of the decimal enclosure requires neither convergence of this search nor precision estimates for its output.

The calculation uses the one-based archive indices, variances equal to squared uncertainties, and listed off-diagonal correlations times the two uncertainties, with all others zero. For the new data the printed uncertainty integers \(n_i\) and correlation integers \(c_{ik}\) give \(\sigma_i=y_i n_i/10^7\) and \(T_{ik}=\sigma_i\sigma_k c_{ik}/100\). The numerical control values are

| Data | Minimum quadratic | Weight | Fitted mean in file units |
|---|---:|---:|---:|
| Archive | 195.678754223 | 0.0006965000471114 | 6674300.395607 |
| New | 25.038374952 | 0.0000499168127094 | 6673611.063586 |

With zero cross-covariance \(Q_{20}=242.850291160\), \(F=0.903998312\), \(p=0.486305598\) approximately. The archive mean in SI is about \(6.6743004\times10^{-11}\). These agree with the supplied summary of Kumar's full-archive comparison. The supplied figure near 0.382 concerns a different archive with the related row removed.

**Lower endpoint.** Take \(R=0.507214001661683081\), \(m=6674266.2425941\), \(K=355.1213658690028242\) exactly. Put
\[
 L=(K-A(m))(1-R^2)-D(m)^2-R^2a(m)^2 .
\]
Exact rational calculations give
\[
 L>55,\qquad L^2-4R^2 a(m)^2D(m)^2>1.7\times10^{-14},\qquad
 p(K)^2-1/400>1.09\times10^{-20}.
\]
The first two inequalities imply \(L>2R|a|D\), hence \(H_R(m)<K\). Every covariance in the ball gives \(p(Q_{20})>0.05\).

**Upper endpoint.** For the first vector displayed above, with \(U=0.507214001661683082\), direct joint fitting gives
\[
 \begin{aligned}
 0.50721400166168308186698 &\le r < 0.50721400166168308186699,\\
 355.12136586900282437914723 &\le Q_{20}<355.12136586900282437914724,\\
 3.05556827590659477626023 &\le F<3.05556827590659477626024 .
 \end{aligned}
\]
Specifically \(U^2-r^2>1.34\times10^{-19}\) and \(1/400-p(Q_{20})^2>5.5\times10^{-21}\). Thus \(r<U<1\) and the comparison crosses strictly. Standard double precision can lose these margins.

**Shorter numerical check.** The same lower-bound calculation at \(R=0.50721\), \(m=6674266\), \(K=355.121\) gives \(L>55\), squared slack above \(0.113\) and \(p(K)>0.05000033\). The integer vector in the introduction crosses below radius \(0.50722\). This pair alone brackets the threshold to width \(10^{-5}\).

**Location of contact.** At the original trial mean \(m_0=6674266.2425941\) the same squared inequality, now using \(U\) and \(K'=355.1213658690028242+10^{-15}\), gives \(H_U(m_0)<K'\). At threshold the minimum exceeds the original \(K=K'-10^{-15}\). Since \(H_{r_*}-A\) is convex and \(H'_{r_*}(m_{r_*})=0\),
\[
 w(m_0-m_{r_*})^2 \le H_{r_*}(m_0)-H_{r_*}(m_{r_*})<10^{-15}.
\]
Thus \( |m_0-m_{r_*}|<0.000002\), which also fixes the signs of every component of the exact maximizing vector.

### Reproduction

Place the supplied observations file in the support directory and both scripts in the evidence directory. From their common parent run the following with Python 3.9 or newer.

```sh
python3 -B -S evidence/solve.py
python3 -B -S evidence/contrast.py
```

The first script parses the decimal tokens as fractions. Its elimination of a covariance \(V=L_0 P L_0^T\) gives positive diagonal pivots \(P\) and transforms the right-hand sides by \(L_0^{-1}\). Thus all quadratic forms, including the separate 20-row witness fit, use rational weighted sums. It also checks the conditional form at the full fitted means, using \(D^2-a^2+(u^Td-a)^2/(1-r^2)\) for the new contribution. The tail and radius tests use squares. The script's decimal outputs are rounded down by integer division, using integer square root for radicals, with error strictly less than one unit in the last place. No displayed approximation enters any decision.

The second script recomputes the endpoints by a different route. For the matrix \(J\) of differences against the first reading,
\[
 Q=(Jz)^T(JVJ^T)^{-1}Jz,
\]
because the rows of \(JV^{1/2}\) span the orthogonal complement of \(V^{-1/2}\mathbf1\) in whitened coordinates. The script evaluates quadratic forms by bordering a matrix \(W\) with a column \(v\), row \(v^T\) and final zero. The determinant divided by \(\det W\) equals \(-v^TW^{-1}v\). It obtains \(1-r^2=\det V_{20}/(\det S\det T)\) from the Schur complement. An initial integer elimination check failed on fractional trial residuals. The version supplied clears residual denominators first and undoes their squared scale. Both exact checks pass.

## Interpretation and limits

By Cauchy–Schwarz, \(r\) is the largest absolute correlation of the older apparatus error with a linear combination of the four new errors (take coefficients proportional to \(T^{-1}b\) for nonzero \(b\)). The calculated threshold concerns this combined dependence. Under the Gaussian model, conditioning the older apparatus error on the four new errors reduces its variance by the fraction \(r^2\), about 25.7% at the threshold. At contact the older apparatus reading lies above the joint mean and all four new readings below it. Positive cross-correlations along the fitted direction make that discrepancy more surprising. Direction matters. Negating the precise witness preserves \(r\) but gives \(p\simeq 0.926608\), failing to cross.

This is an after-the-fact sensitivity calculation under one Gaussian mean and a single unknown scale for the full covariance. The uncertainties and a proposed \(b\) are held fixed in each reference distribution. Selecting a direction from these observations does not give a calibrated 5% test for the selection procedure. No apparatus effect can be inferred from this hypothetical covariance. Physical plausibility would require separate evidence about the common error sources.
