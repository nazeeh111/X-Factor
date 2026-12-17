# Independent count from the boundary value problem

This calculation checks the submissions' model parameters, scope and rounding independently. The differential-equation proof was developed during review. No submitted proof gains a missing step from it. Only the ideal dimensionless beam enters.

## A scalar analytic function

Put \(q=(s/20)^2\). Set \(v=u'\), \(p=a^3u''\) and \(h=p'-400qTv\).
Integrating the supplied weak equation against compactly supported tests in the distributional sense gives
\[
 u'=v,\qquad v'=a^{-3}p,\qquad p'=h+400qTv,\qquad h'=6400qau.
\]
Here \(h'\in L^2\) gives \(h\in H^1\) by taking a primitive and a constant, then \(p\in H^1\). These identities bootstrap to classical solutions because \(a>0\) and all coefficients are smooth. Integration by parts now leaves the free-end term \(p(1)\phi'(1)-h(1)\phi(1)\). Thus both \(p(1),h(1)\) vanish. Conversely this system with those conditions and \(u(0)=v(0)=0\) satisfies the weak equation.

Form the two solution columns with starting pairs \((p,h)=(1,0),(0,1)\). The nullity at \(q\) is the nullity of the terminal two-by-two matrix with rows \(p,h\). Write its determinant as \(F(q)\). This determinant depends analytically on \(q\), also seen by the series below. A simple zero forces matrix rank one because a zero matrix would have determinant derivative zero.

Let \(X,Y,Z,V,D\) be the minors of rows \(uv,up,uh,vh,ph\), in that order. The \(vp\) minor equals \(Z\) since both start at zero and their derivatives are \(V\). Differentiating gives
\[
 X'=a^{-3}Y,\quad Y'=2Z+400qTX,\quad Z'=V,\quad
 V'=a^{-3}D-6400qaX,\quad D'=400qTV-6400qaY.
\]
At \(x=0\) only \(D\) is nonzero, with value 1. The target function is \(F(q)=D(1,q)\). No polynomial approximation of the beam's displacement or energy is used.

## Rational recurrence

The checker computes Taylor polynomials in \(x\), with coefficients in \(\mathbb Q[q]\). It multiplies the first and fourth equations by \(a^3\), puts the terms \((1-a^3)X'\) and \((1-a^3)V'\) on the right and uses \(a(x)=1-3x/5\) directly. The coefficients of \(T\) come from the integral of the prescribed load. The degree in \(q\) in row \(r\) is at most \(r\), by the first-order system.

For any state component \(w\), store \(w_r=r!5^r[x^r]w\). A term \(c x^j q^k y^{(d)}\) on the right of its derivative contributes
\[
 c5^{j+1-d} n^{\underline j}q^k y_{n-j+d}
\]
to \(w_{n+1}\) when \(0\le j\le n\), where \(n^{\underline j}=n!/(n-j)!\) and \(d\) is 0 or 1. Terms with \(d=1\) have \(j\ge1\). Thus only previous rows enter. All multipliers are checked for integrality. The code adds the rows of \(D\) through \(N=1280\) with common denominator \(N!5^N\) to obtain \(P(q)\).

As a separate recurrence check it solves the original two four-component columns by direct rational convolution, expanding \(a^{-3}\) by the binomial series. It forms all six minors coefficient by coefficient through \(x^{14}\) for \(q=0,1/8,1,-3/5,2\) and compares to the reduced system. This check is auxiliary.

## Uniform truncation error, including derivatives

Use the weighted maximum norm with divisors \(1,6,48,768,4608\) on the five minors. For power series in \(q\), first take sums of absolute values of coefficients of each component. For \(0\le x\le R=6/5\), a coefficientwise scalar majorant of the absolute row sums in these scaled coordinates is
\[
 M(x)=6(1-3x/5)^{-3}+16+\frac{400}{6}\sum_{j=0}^3|T_j|x^j+
 \frac{6400}{768}(1+3x/5).
\]
Indeed each scaled derivative term fits its corresponding summand by the ratios of the divisors. Multiplication by \(q\) shifts coefficient indices without changing their absolute sum. Since \(3R/5<1\), the scalar series \(\exp(\int_0^x M)\) is convergent through \(R\). Its coefficients, divided by 4608 for the initial norm, dominate those of the scaled system by induction in \(x\) using the unmodified differential equation. This proves convergence and bounds \(D\) itself after multiplication back by 4608.

Write \(D(x,q)=\sum d_{rk} x^r q^k\). Exact integration gives
\[
 \sum_{r,k}|d_{rk}|R^r \le \exp\left(\int_0^R M\right)
 =\exp(938641/6125)<3^{154}.
\]
Since \(k\le r\), this also gives absolute convergence for \(F\) on the disk \(|q|<R\) and justifies termwise differentiation through \(q=1\). Therefore on \(0\le q\le1\),
\[
 |F(q)-P(q)|\le E=3^{154}R^{-N-1}<10^{-26}.
\]
The tail sum weighted by \(r^2\) is at most \((N+1)^2 E\) since \(r^2 R^{-r}\) decreases for \(r\ge N+1\). These are absolute error bounds. Exact integer Horner evaluation uses the rational speeds as printed, with output rounded outwards in units of \(10^{-22}\) by one extra unit at each end. Neither an empirical precision comparison nor a floating-point sign enters.

## Testing the full speed range

For an integer \(1\le b\le N\), let \(j=2\) when \(b=1\) and \(j=1\) otherwise. With \(F(q)=\sum f_k q^k\), for \(q>0\) consider
\[
 q^{b+1-j}\frac{d}{dq}\left(\frac{F'(q)}{q^{b-1}}\right)
 = \sum_{k\ge j} k(k-b) f_k q^{k-j}.
\]
When \(j=2\) the degree-one contribution vanishes. Write \(v_k=k(k-b)[q^k]P\). The following exact expression is a simultaneous lower bound for the displayed function on \(0<q\le1\),
\[
 v_j+\sum_{k>j}\min(0,v_k)-(N+1)^2 E.
\]
Indeed \(0<q^{k-j}\le1\), and each tail contribution from row \(r>N\) has \(k\le r\), so \(k|k-b|\le r^2\). No root multiplicity information or spectral count from the papers is assumed in this test.

The first case tested, \(b=1\) (printed as h in the log), already succeeds. The displayed differential expression then equals \(F''(q)\). The exact bound rounded down to six decimal places is \(4822.790127\). In particular, \(F\) is strictly convex on the entire interval. Terms in the truncated Taylor polynomial do change signs again at higher degrees. Dropping their negative contributions without the explicit lower bound above would be unjustified.

The full list of outward enclosures is in [shooting.txt](shooting.txt). The four tightest bracket endpoints and the upper speed limit give the following bounds in units of \(10^{-22}\).

| Exact speed | Lower bound on \(10^{22} F\) | Upper bound on \(10^{22} F\) |
|---|---:|---:|
| 1.03363228240901830 | 29404 | 29407 |
| 1.03363228240901831 | −160590 | −160587 |
| 5.68085185424694251 | −346836 | −346833 |
| 5.68085185424694252 | 1277628 | 1277631 |
| 20 | 5287595404485773402924666681 | 5287595404485773402924666684 |

The two sign changes force two distinct roots. There cannot be three, since Rolle's theorem would force two stationary points while \(F'\) is strictly increasing. The derivative vanishes between the roots, so it cannot vanish at either root. Consequently both kernels have dimension one. The speed change of variable is strictly increasing on the required interval, and speed 20 has strict positive determinant. This proves a separate count on the entire continuum, including the endpoint. Every submitted enclosure contains the corresponding certified narrow interval.
