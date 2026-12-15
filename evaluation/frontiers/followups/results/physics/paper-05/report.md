# A sharp threshold for the shared-apparatus covariance

With all 20 measurements retained, the least radius allowing a fixed-covariance upper tail at or below 5% satisfies

\[
\boxed{0.50721400166 < r_* < 0.50721400167.}
\]

This infimum is attained. An explicit crossing vector, **using the decimals exactly**, is

\[
 b_w=(7431.879185,\ 2919.719589,\ 19396.840647,\ 7503.311791)^T
\]

in squared data units, before the common scale multiplier. It couples archive row 2 only to the four current rows, in file order. Its radius is about \(0.507214001666215\), and the four pairwise correlations are approximately \(0.30000450,\ 0.09023831,\ 0.48448713,\ 0.07483502\).

Here \(r\) is the largest absolute correlation of the apparatus row's error with a linear combination of the four new errors. This follows by Cauchy–Schwarz, with weights proportional to \(T^{-1}b\) for nonzero \(b\). At the threshold, the fraction of the old row's variance explained by that combination would be \(r_*^2\simeq25.73\%\) under the hypothetical Gaussian covariance. The old row is high while all four new values are below the fitted mean at this crossing. Positive dependence makes these opposing deviations harder to reconcile.

This is **sensitivity to an assumed covariance**. Below the threshold every allowed direction misses the cutoff. At the threshold some direction reaches it. The numbers do not measure shared error, establish a physical mechanism, or imply any particular direction is plausible. Optimizing the direction after seeing the observations does not yield a calibrated 5% test of the selected result. The many digits quantify the mathematical enclosure for the printed inputs only.

## Model, reference and controls

I used the printed archive values and uncertainties, including 77 and 78, with the one-based links as given. \(j=2\), \(s=\sqrt{S_{jj}}=160\). The current standard uncertainties \(y_i n_i/10^7\) are \(154.8284944,202.2228363,250.2238875,626.6544204\). I formed each covariance from the pair of uncertainties and its correlation, using the printed hundredths for the current block. The data unit is \(10^{-17}\ {\rm m^3\,kg^{-1}\,s^{-2}}\).

For a fixed positive definite unscaled covariance \(V=V(b)\), suppose the joint normal vector has mean \(\mu\mathbf1\) and covariance \(\lambda V\), \(\lambda>0\). All covariance inputs, including the constructed uncertainties, are held fixed under repetition. In either dataset \(Q\) is the sum of squared contrasts for any basis of zero-sum rows orthonormal in the covariance inner product of the unscaled block. Indeed, whitening turns least squares into orthogonal projection off the whitened constant vector. Extend 15 such archive rows by four zero coordinates. They remain orthonormal in \(V\) and belong to the 19-dimensional joint contrast space. Complete them with four further orthonormal rows. The 19 contrast values divided by \(\sqrt{\lambda}\) are independent standard normals. Thus \(Q_A/\lambda\) and \((Q_{20}-Q_A)/\lambda\) are independent chi-squares of 15 and 4 degrees of freedom. Their mean-square ratio, increment over archive, is the specified \(F_{4,15}\).

For \(q=Q_{20}\), write \(z=Q_A/q=15/(15+4F)\). Under the null the ratio of the first chi-square to the sum is beta with parameters \(15/2,2\). Integrating its density up to \(z\) gives the upper tail
\[
 p(q)=z^{15/2}\bigl[1+(15/2)(1-z)\bigr].
\]
This decreases with \(q\). For rational inputs one compares \(p(q)^2\) directly with \(1/400\). The exact checks give
\[
 355.1213658690028< q_{\rm crit}<355.1213658690029,
 \qquad F_{\rm crit}\simeq 3.055568275906595.
\]

The archive mean is \(6674300.395607055\) in file units and \(Q_A\simeq195.678754222969\). With \(b=0\) the joint \(Q\) is \(242.850291160113\), \(F\simeq0.903998312013\) and \(p\simeq0.486305598\). As a separate control only, omitting row 2 and using 14 denominator degrees of freedom gives \(p\simeq0.382286489\). Both agree with the supplied approximate prior comparisons.

## A bound for the full ball and a crossing

At a trial mean \(m\) define
\[
 A(m)=(x_{-j}-m\mathbf1)^T S_{-j,-j}^{-1}(x_{-j}-m\mathbf1),\quad
 v=T^{-1/2}(y-m\mathbf1),\quad C(m)=v^Tv,\quad
 a=(x_j-m)/s,\quad u=T^{-1/2}b/s .
\]
Use the symmetric positive square root. The other 15 archive rows form an independent block. Conditioning the old apparatus row on the new rows leaves unscaled variance \(s^2(1-\|u\|^2)\), so the Schur complement gives both the positive definiteness test \(\|u\|=r(b)<1\) and
\[
 Q_{20}(b)=\min_m D(m,b),\qquad
 D(m,b)=A(m)+C(m)+\frac{(a-u^Tv)^2}{1-\|u\|^2}.
\]
For **every** \(m\) and **every** \(\|u\|\le t<1\), Cauchy–Schwarz gives \(|a-u^Tv|\le |a|+t\sqrt C\). Since \(1-\|u\|^2\ge 1-t^2\),
\[
 Q_{20}(b)\le D(m,b)\le
 H(m,t):=A(m)+\frac{a^2+C(m)+2t|a|\sqrt{C(m)}}{1-t^2}.
\]
In particular no search over directions is needed for the lower certificate.

Take \(L=0.50721400166,\ U=0.50721400167,\ m=6674266.2425941\). Then \(a=7.960983786875\), \(A\simeq133.11390872974029\), \(C\simeq46.46564265016215\). In the cross term only, replace \(\sqrt C\) by the exact upper bound \(N=6.816571179864708763035591\), checked by squaring. Using unrounded \(A,C\), this yields
\[
 H(m,L) < A+\frac{a^2+C+2LaN}{1-L^2}
 < 355.121365868247 < q_{\rm crit}.
\]
The corresponding lower bound on all tails in the ball exceeds \(0.05000000000069\).

For \(b_w\) I directly fitted the full \(20\times20\) covariance. Exact comparisons give
\[
\begin{aligned}
 0.507214001666215038 &< r(b_w)<0.507214001666215039<U<1,\\
 355.121365871039 &< Q_{20}(b_w)<355.121365871040,\\
 F(b_w)&\simeq 3.055568275945621,\qquad p(b_w)<0.04999999999813.
\end{aligned}
\]
Together these checks provide a gap below \(10^{-11}\) independently of the accuracy of the search.

## Why the bound is sharp and how the direction was found

Write \(A=A_0+w_o(m-m_o)^2\), \(C=C_0+w_y(m-m_y)^2\) by fitting the two blocks. Here \(C_0>25\), and both fitted means lie below \(x_j\). For fixed \(t\), \(H\) is coercive and strictly convex. It equals \(A+C+(|a|+t\sqrt C)^2/(1-t^2)\), with \(\sqrt C\) a norm of an affine vector, and squaring convex and increasing on nonnegative arguments. At \(x_j\) its left derivative divided by two is
\[
 w_o(x_j-m_o)+
 \frac{w_y(x_j-m_y)-t\sqrt{C(x_j)}/s}{1-t^2}>0,
\]
since \(w_y(x_j-m_y)\simeq0.09628636>\sqrt{C(x_j)}/s\simeq0.09073671\), verified by exact squaring. The unique minimizer \(m_t\) thus lies below \(x_j\), where \(H\) is differentiable.

Set \(b_t=st(m_t\mathbf1-y)/\sqrt{C(m_t)}\). At \(m_t\), \(u=-t v/\|v\|\), so \(D(m_t,b_t)=H(m_t,t)\). Holding \(b_t\) fixed, \(H-D\) has a differentiable minimum of zero there. Thus \(D\) has derivative zero there too, and since it is a strictly convex quadratic in \(m\), it is minimized there. This proves
\[
 \max_{r(b)\le t}Q_{20}(b)=\min_m H(m,t).
\]
The right side is continuous (the coercive lower bound \(A\) keeps minimizers bounded locally in \(t\)) and strictly increasing (compare both radii at the larger radius's minimizer, using \(C>0\)). It starts below the critical value and diverges as \(t\uparrow1\) because \(H\ge C_0/(1-t^2)\). Its unique critical crossing is the exact \(r_*\) and \(b_{r_*}\) attains it. Any vector attaining that crossing at the minimum radius must give equality in the bound at \(m_{r_*}\). Since \(a>0\) there and \(C>0\), equality forces the same antiparallel direction in the whitened coordinates.

I bisected the mean derivative and then the radius numerically. The approximate mean was \(6674266.242594095\). Rounding the resulting covariance to four decimals failed, giving \(p\simeq0.050000000370246\). The six-decimal witness above succeeds. Only the rational checks determine the enclosure.

## Reproduction and numerical guarantees

From a fresh directory containing the supplied support/ and the submitted evidence/, run

    python3 -B -S evidence/certificate.py
    python3 -B -S evidence/contrasts.py
    python3 -B -S evidence/locate.py

The first script is the certificate. It reads JSON decimals as fractions, checks symmetry and positive elimination pivots, and computes inverse inner products by elimination. For each data block \(Z\) it uses \(w=\mathbf1^TV^{-1}\mathbf1\), \(m_0=\mathbf1^TV^{-1}Z/w\), \(Q_0=Z^TV^{-1}Z-wm_0^2\). It also checks the conditional expression against the full fit at the fitted mean. All decisions use rational inequalities, including squared tails and squared radii. Integer square root of \(\lfloor10^{2d}q\rfloor\) divided by \(10^d\) bounds \(\sqrt q\) from below with error less than \(10^{-d}\). The script adds one last-place unit for the upper bound \(N\). Display truncation does not enter the tests.

The second script independently checks the endpoints with fractions. It computes the archive and witness \(Q\)'s by subtracting row 1 from every other observation and using the covariance of those differences. These differences form a full contrast basis, so the inverse covariance quadratic form equals the residual sum of squares. For the uniform bound it replaces \(\sqrt C\) by \(N\) in the intact square \((a+L\sqrt C)^2\), a slightly looser bound which still suffices. The last script reproduces the optional approximate search.
