# Shared error and the 20-point gravitation comparison

Keeping BIPM-14 and all four NIST determinations in the 20-point comparison, a multiple correlation near **0.5072** can suffice. The **minimum** radius giving a fixed-covariance upper tail at or below 5% satisfies

\[
\boxed{0.507214001661 < r_* < 0.507214001662}.
\]

The gap is \(10^{-12}\). An explicit crossing vector, in the order of the four newer measurements and in **squared** file units before the common multiplier, is

\[
b_+= (7431.87918513,\ 2919.71958915,\ 19396.84064675,\ 7503.31179087)^T .
\]

Take these finite decimals exactly. Its radius is about \(0.507214001661835\), and its four pairwise correlations with BIPM-14 (archive row 2) are approximately \((0.3000045,0.0902383,0.4844871,0.0748350)\). A simpler witness with more numerical margin is \((7432,2920,19397,7503)^T\), giving \(r\simeq0.50721811\) and \(p\simeq0.04999830\).

The radius is the maximum correlation of the row-2 error with a linear combination of the four new errors. Indeed, maximizing \(a^Tb/(s\sqrt{a^TTa})\) over nonzero \(a\), with \(s=\sqrt{S_{jj}}=160\), gives \(r\) by Cauchy–Schwarz. At the threshold the corresponding squared multiple correlation is about \(0.25727\). Direction matters. Reversing \(b_+\) keeps its radius and gives \(p\simeq0.92661\). The older apparatus value is high relative to all four new values, so positive error correlations can make that discrepancy more surprising.

This is a sensitivity threshold chosen after seeing the data. A genuine 5% test using the reference below would need covariance inputs fixed independently of the outcomes. Searching for a favorable direction does not give a calibrated 5% discovery. The calculation neither estimates the shared apparatus error nor establishes that the crossing covariances are physically plausible.

## The fixed-covariance reference

Write the covariance as \(\lambda V_b\), with \(\lambda>0\) unknown, \(C=e_j b^T\), and \(V_b\) having blocks \(S,C,C^T,T\). Assume joint Gaussian observations with one common mean. Hold all covariance inputs fixed under repetition, including the uncertainties computed from the printed newer estimates.

For fixed \(b\), transform the data to
\[
\left(S^{-1/2}x,\ (T-C^TS^{-1}C)^{-1/2}(y-C^TS^{-1}x)\right).
\]
This invertible transformation gives covariance \(\lambda I\). Apply the same map to the all-ones vector to obtain the mean direction \(g\). In these coordinates \(Q_{20}\) is squared projection length onto \(g^\perp\), of dimension 19. The 15-dimensional subspace
\[
E=\{(v,0):v\perp S^{-1/2}\mathbf1_{16}\}
\]
lies in \(g^\perp\), and projection onto it has squared length \(Q_A\). The remaining four orthogonal coordinates give \(Q_{20}-Q_A\). Both sets of projected coordinates have mean zero, and Gaussian orthogonality gives independence. Dividing the two squared lengths by \(\lambda\) therefore gives independent chi squares with 15 and 4 degrees of freedom, respectively. Hence \(\big[(Q_{20}-Q_A)/4\big]/(Q_A/15)\sim F_{4,15}\).

For observed \(q=Q_{20}\), set \(u=15/(15+4F)=Q_A/q\). The ratio of the 15-degree chi square to the sum has the beta law with parameters \((15/2,2)\). Integrating its density up to \(u\) gives the **upper** F tail
\[
p(q)=u^{15/2}(17-15u)/2 .
\]
It decreases with \(q\ge Q_A\). Comparing \(p(q)^2=u^{15}((17-15u)/2)^2\) to \(1/400\) uses only rational arithmetic when \(q,Q_A\) are rational.

## A bound over every direction

Let \(A=\mathbf1^TS^{-1}\mathbf1\), \(X=\mathbf1^TS^{-1}x/A\). The unminimized archive sum at mean \(m\) is \(Q_A+A(m-X)^2\). Define
\[
d=(x_j-m)/s,\qquad z=T^{-1/2}(y-m\mathbf1),\qquad
N=\|z\|,\qquad w=T^{-1/2}b/s .
\]
Here \(d,z,N\) depend on \(m\), and \(\|w\|=r(b)\). Archive row \(j\) is independent of the other archive rows. After scaling it and whitening the new block, their joint covariance up to \(\lambda\) is
\(\left(\begin{smallmatrix}1&w^T\\w&I\end{smallmatrix}\right)\).
Thus \(r<1\) suffices and is necessary for positive definiteness. Conditioning that row on the new block, or completing the square, gives the full unminimized sum
\[
D_b(m)=Q_A+A(m-X)^2-d^2+N^2+\frac{(d-w^Tz)^2}{1-\|w\|^2}.
\]
For any \(0\le \rho<1\) and **every** \(\|w\|\le\rho\), we have \(|d-w^Tz|\le |d|+\rho N\) and \(1-\|w\|^2\ge1-\rho^2\). Consequently at any trial mean,
\[
Q_{20}(b)=\min_t D_b(t)\ \le\ D_b(m)\ \le\
H_\rho(m):=Q_A+A(m-X)^2+\frac{(N+\rho|d|)^2}{1-\rho^2}.
\tag{1}
\]
One well-chosen \(m\) suffices for a global exclusion. No assumption about the optimizer or the signs of \(b\) is necessary for (1).

## Certificate for the two endpoints

I used the one-based links in the archive, including standard uncertainties 77 and 78 for its fifth and sixth rows. The new standard uncertainties from the supplied integer multipliers are \(154.8284944,202.2228363,250.2238875,626.6544204\). I multiplied each correlation by its two standard uncertainties, dividing the newer correlation integers by 100 first. The exact calculations below use the resulting rational matrices.

The archive gives \(X\simeq6674300.395607055\), \(A\simeq0.0006965000471113861\), \(Q_A\simeq195.678754222968875\). With \(b=0\) the fit gives \(Q_{20}\simeq242.85029116\), \(F\simeq0.90399831\), \(p\simeq0.48630560\). This agrees with the stated full-archive mean near \(6.674300\times10^{-11}\) SI and tail near 0.486. The quoted 0.382 uses a different archive that excludes the apparatus row.

* **Lower endpoint.** Use \(\rho=L=0.507214001661\) and \(m_0=6674266.242594\) in (1). Take \(K=6.816571179384930192\). Squaring verifies \(K^2>(y-m_0\mathbf1)^TT^{-1}(y-m_0\mathbf1)=N(m_0)^2\). Replace \(N\) by \(K\) in \(H_L(m_0)\) to obtain a rational upper bound \(q_U\). Every \(r(b)\le L\) then has \(p(Q_{20}(b))\ge p(q_U)>0.05000000000028\).
* **Upper endpoint.** Direct calculation gives \(0.5072140016618348802<r(b_+)<0.5072140016618348803<0.507214001662<1\). Fitting the full \(20\times20\) covariance gives \(p(Q_{20}(b_+))<0.04999999999994\).

The 5% critical F value lies in \([3.05556827590659477,3.05556827590659478]\) by the same squared-tail check. These intervals are rounded outwards. The first row evaluates the bound and the second uses the actual refitted covariance.

| Quantity | \(q\) | \(15(q-Q_A)/(4Q_A)\) | \(p(q)\) |
|---|---|---|---|
| \(q_U\) | [355.12136586869588496, 355.12136586869588497] | [3.05556827590071256, 3.05556827590071257] | [0.05000000000028322, 0.05000000000028323] |
| \(Q_{20}(b_+)\) | [355.12136586907103423, 355.12136586907103424] | [3.05556827590790195, 3.05556827590790196] | [0.04999999999993705, 0.04999999999993706] |

The crossing is attained at a minimum radius because the set of crossings inside the closed ball of radius \(r(b_+)<1\) is nonempty and compact by continuity. This also gives the strict lower inequality for \(r_*\).

## Why the bound is sharp and how to find the direction

There is an exact scalar characterization here. Write \(N(m)^2=P+B(m-Y)^2\), using the same fit as for the archive with \((T,y)\) in place of \((S,x)\), so \(B,Y,P\) correspond to \(A,X,Q_A\). In particular \(P>0\). Each \(H_\rho\) is strictly convex and coercive since \(N+\rho|d|\) is nonnegative and convex, and \(A>0\).

For these data its unique minimizer \(m_\rho\) lies strictly between \(c=\max y=6674021\) and \(x_j=6675540\). To check this, for \(m<x_j\) use
\[
H_\rho'(m)/2=A(m-X)+
\frac{(N+\rho d)(N'-\rho/s)}{1-\rho^2},
\qquad N'=B(m-Y)/N.
\]
At \(x_j\) the left derivative is positive since \(x_j>X\) and \(sN'(x_j)>1\). At \(c\), exact comparisons give \(A(X-c)>0.19\), \(N(c)<6\), \(d(c)<10\), \(0<sN'(c)<0.6\). The second term at \(c\) is nonpositive for \(\rho\ge0.6\). For smaller radii it is at most \(12(0.6/160)/(1-0.6^2)<0.071\). Thus \(H_\rho'(c)<0\).

Now take
\[
b_\rho=\rho s\,\frac{m_\rho\mathbf1-y}{N(m_\rho)} .
\]
Its corresponding \(w=-\rho z/N\) at \(m_\rho\) gives equality in the pointwise bound on \(D_b\). Holding \(b_\rho\) fixed, the difference \(H_\rho-D_{b_\rho}\) is nonnegative, vanishes at \(m_\rho\) and is differentiable near it. Its derivative is zero there, so \(D_{b_\rho}'(m_\rho)=H_\rho'(m_\rho)=0\). Positive definiteness makes \(D_{b_\rho}\) a strictly convex quadratic. This proves
\[
\max_{r(b)\le\rho} Q_{20}(b)=H_\rho(m_\rho).
\]
For \(\rho>0\), any maximizer must attain equality in (1) at \(m_\rho\). Since \(d,N>0\) there, equality forces \(\|w\|=\rho\) and \(w^Tz=-\rho N\). Hence the maximizing vector is unique and has four positive entries, even though both signs were allowed.

This maximum is continuous by minimization on the fixed compact interval \([c,x_j]\). It is strictly increasing, since \(H_\rho(m)\) increases strictly with \(\rho\) for each \(m\), including at the larger radius's minimizer. It grows without bound since \(N^2\ge P>0\). Thus \(r_*\) is exactly the unique root of \(p(H_\rho(m_\rho))=0.05\).

## Reproduction and numerical limits

From a directory containing `support/observations.json` and the submitted `evidence/`, run

```sh
python3 -B -S evidence/check.py
python3 -B -S evidence/solve.py
```

The first command is the proof check. It parses decimal correlations as fractions, checks positive pivots of symmetric matrices by exact elimination, evaluates the bound and independently fits the full covariance for the witnesses. It compares squared radii and squared tails exactly. The displayed brackets use floors of scaled rationals or integer square roots of their floors.

The second command is optional discovery code. It bisects first for the stationary mean at a given radius and then for the crossing radius. It found \(m_*\simeq6674266.242594095\) and \(r_*\simeq0.507214001661683\). Rounding the candidate coordinates upward to eight decimal places suggested \(b_+\). Such rounding does not by itself guarantee a crossing. The first command verifies the resulting vector and bounds without relying on any search digits. Both searches converged without failed cases. All precision claims concern only the fixed printed inputs and specified model.
