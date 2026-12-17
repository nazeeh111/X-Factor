# Two continuum crossings of the fourth harmonic

For the stated weak model there are exactly **two** speeds in $(0,20]$. Each has a **one-dimensional** nullspace. They lie one apiece in the following open intervals, with all decimal endpoints read as exact rationals.

| Lower endpoint | Upper endpoint | Width |
|---:|---:|---:|
| 1.033632282409018 | 1.033632282409019 | $10^{-15}$ |
| 5.680851854246942 | 5.680851854246943 | $10^{-15}$ |

Speed 20 itself is excluded. These are statements about the ideal dimensionless equation only. The certificate uses no floating-point signs.

## 1. Counting on the full space

Take $a(x)=1-3x/5$, $T(x)=\int_x^1(1/8+y)a(y)\,dy$, and $\mu=4s$. Write $Jf(x)=\int_0^x f(t)\,dt$. The conditions $u(0)=u'(0)=0$ on real $H^2(0,1)$ give a bijection from the stated space to real $L^2(0,1)$ via $w=u''$, with $u'=Jw,\ u=J^2w$. This imposes no extra tip constraints. Define
$$
 A(w,y)=\int a^3wy,\qquad
 E_s(w,y)=s^2\left(\int T(Jw)(Jy)-16\int a(J^2w)(J^2y)\right),
 \qquad Q_s=A+E_s .
$$
All integrals are over $[0,1]$. For any symmetric form, a single argument denotes its quadratic form. The target is a nontrivial **kernel** of $Q_s$ as a bilinear form.

Since $2/5\le a\le 1$, $A$ defines an equivalent Hilbert norm. In this norm let $K$ represent $-E_1$, i.e. $A(Kw,y)=-E_1(w,y)$. This is a compact self-adjoint operator. Indeed $J$ is compact by the finite-rank approximation below, and in the usual $L^2$ notation
$$
 K=a^{-3}\left(16(J^2)^*aJ^2-J^*TJ\right)
$$
with coefficients acting by bounded multiplication. Thus $Q_s(w,y)=A((I-s^2K)w,y)$, and positive speeds correspond exactly to positive eigenvalues $\lambda=s^{-2}$, preserving nullity.

Let $n_-$ and $n_{\le0}$ denote maximal dimensions of negative definite and nonpositive subspaces, respectively. At $s>0$,
$$
 n_-(Q_s)=\#\{\text{crossings below }s\},\qquad
 n_{\le0}(Q_s)=\#\{\text{crossings through }s\},
$$
counting dimensions.

The span of eigenvectors of $K$ with eigenvalues at least $s^{-2}$ is finite-dimensional, since compactness excludes an orthonormal sequence with pairwise orthogonal images of norms bounded away from zero. Its $A$-orthogonal complement is invariant and has Rayleigh supremum strictly below $s^{-2}$. Otherwise the positive supremum $b$ there would be an eigenvalue. Indeed, for a maximizing sequence of unit vectors $w_j$, positivity of $H=bI-K$ on the complement gives
$\|Hw_j\|_A^2\le\|H\|_A A(Hw_j,w_j)\to0$
by Cauchy–Schwarz for the positive form. A convergent subsequence of $Kw_j$ then gives a convergent subsequence of $w_j$ with a unit eigenvector as limit. This contradicts the definition of the complement. Hence $Q_s$ is positive there. Projection onto the span for $\lambda>s^{-2}$ is injective on any negative subspace, and projection onto the span for $\lambda\ge s^{-2}$ is injective on any nonpositive one. The spans themselves attain these bounds.

## 2. A small high-mode error and exact finite couplings

Use shifted Legendre polynomials
$$
 L_i(x)=\frac{1}{i!}\frac{d^i}{dx^i}\left[x^i(x-1)^i\right]
       =\sum_{j=0}^i(-1)^{i-j}\binom{i}{j}\binom{i+j}{j}x^j.
$$
They are complete by polynomial density. Integration by parts $i$ times gives orthogonality to degrees below $i$ and squared norm
$\binom{2i}{i}\int x^i(1-x)^i=1/(2i+1)$.
For $i\ge1$,
$$
 JL_i=\frac{L_{i+1}-L_{i-1}}{2(2i+1)} .
$$
In fact $JL_i$ is orthogonal to degrees through $i-2$ by exchanging integrals, and to $L_i$ by integrating $(JL_i)'JL_i$. The leading coefficient fixes the $L_{i+1}$ term, and evaluation at 1 fixes the other since $L_j(1)=1$.

Let $P_n$ be ordinary $L^2$ projection onto degrees below $n$, and use $\|\cdot\|$ for the ordinary $L^2$ norm. For $P_n r=0$, $n\ge1$,
$$
 P_{n-1}Jr=0,\qquad \|Jr\|\le\frac{\|r\|}{2n-1}.
$$
Indeed the two shifts in the formula for $JL_i$ have orthogonal outputs *within each shift*, with individual norm ratios $1/(2\sqrt{(2i+1)(2i+1\pm2)})$ bounded by $1/[2(2n-1)]$. Add the two bounds. The identity extends by density since $J$ is bounded by Cauchy–Schwarz, and this proves $JP_n\to J$ in operator norm.

Set
$$
 N=26,\quad m=N-3=23,\quad d=N+5=31,\quad
 \delta=1/32,\quad
 \epsilon=\frac{6400}{((2N-1)(2N-3))^2}=\frac{6400}{6245001}<\delta .
$$
Decompose $w=z+r$ with $z=P_Nw$, and let $v=P_dr$, $h=r-v$. The two integration bounds, $T\ge0$ from the given integral, $a\le1$, and $s\le20$ imply
$$
 E_s(r)\ge -16s^2\|J^2r\|^2\ge-\epsilon\|r\|^2 .
$$
Also $E_s(z,r)=E_s(z,v)$ **exactly**. Indeed $TJz$ has degree at most $N+3$, whereas $Jh$ is orthogonal to degrees below $N+4$. Similarly $aJ^2z$ has degree at most $N+2$, and $J^2h$ is orthogonal to degrees below $N+3$.

## 3. Finite lower and upper counts

Let $R_s$ be the restriction of $Q_s$ to the $N$ low curvature modes. For the other direction introduce an arbitrary polynomial $p$ of degree below $m$, and put $\rho=a^3-\delta>0$. The product $\rho p$ has degree below $N$, so its pairing with $w$ equals its pairing with $z$. Define a finite form $M_s$ on $(p,z,v)$ of dimension $m+d=54$ by
$$
 M_s(p,z,v)=
 -\int\rho p^2+2\int\rho pz
 +\delta\|z\|^2+E_s(z)+2E_s(z,v)
 +(\delta-\epsilon)\|v\|^2.
$$
Completing a square gives the exact error identity
$$
 Q_s(w)-M_s(p,z,v)=
 \int\rho(w-p)^2
 +\big(E_s(r)+\epsilon\|r\|^2\big)
 +(\delta-\epsilon)\|h\|^2 .
$$
Every term is nonnegative. In particular, if $W$ is any nonpositive subspace for $Q_s$, the map
$(p,w)\mapsto(p,z,v)$ on the product of the auxiliary polynomial space with $W$ has nonpositive image for $M_s$. It is injective there. A vector in its kernel has $p=z=v=0$, so $0\ge Q_s(w)\ge(\delta-\epsilon)\|w\|^2$, forcing $w=0$. Consequently
$$
 \boxed{n_-(R_s)\ \le\ n_-(Q_s)\ \le\ n_{\le0}(Q_s)\ \le\ n_{\le0}(M_s)-m.}
$$
The term $-m$ accounts for all independent choices of $p$. This step controls the continuum modes omitted by a trial-space computation.

## 4. Reproducible sign certificate

Run the following from a directory containing the supplied evidence folder. Only the Python 3.9+ standard library is needed.

```sh
python3 -B -S evidence/solve.py
```

The code uses the above basis in increasing order, with $p$ first in $M_s$, then $z$, then $v$ (indices $N$ through $d-1$ for $v$). The primitive divides a coefficient of degree $k$ by $k+1$ and raises its degree by one. The weights are
$$
 a^3=1-9x/5+27x^2/25-27x^3/125,\qquad
 T=31/80-x/8-37x^2/80+x^3/5 ,
$$
the latter from the given integral. For weight $c(x)=\sum_i c_i x^i$, each moment of order $k$ is $\sum_i c_i/(i+k+1)$. All matrix construction and elimination use integers and exact fractions, so arithmetic error is zero. At each pivot $b\ne0$, a symmetric block with leading entry $b$, off-diagonal vector $f$, and remaining block $D$ is congruent by completing the square to $\mathrm{diag}(b,D-ff^T/b)$. Thus the pivot signs give inertia. The script checks every pivot for nonvanishing and fails on any count discrepancy.

The negative pivots are listed by **one-based** index. For $M_s$, indices 1 through 23 are always negative and the table gives the additional negative indices. All remaining pivots are positive.

| $s$ | $R_s$ | Additional in $M_s$ | Both continuum counts |
|---:|:---|:---|---:|
| 1.033632282409018 | none | none | 0 |
| 1.033632282409019 | 15 | 38 | 1 |
| 5.680851854246942 | 1 | 24 | 1 |
| 5.680851854246943 | 1, 19 | 24, 42 | 2 |
| 20 | 1, 2 | 24, 25 | 2 |

At every listed speed the two outside bounds agree. This excludes endpoint equality, including at 20. Subtraction of successive counts proves the intervals, multiplicities, and absence of any other speed in the requested range.

## 5. Independent arithmetic check and limitations

A second implementation reproduces every listed pivot sign via

    python3 -B -S evidence/crosscheck.py

It uses monomials for $p,z$, retaining $L_N,\ldots,L_{d-1}$ for $v$. This triangular change of basis preserves the nested leading subspaces. It constructs $a^3,T$ by polynomial multiplication and integration from the parameters. Cross terms use the identity
$$
 \int x^i J^hL_k=
 \frac{(-1)^h i!(i+h)!}{(i+h-k)!(i+h+k+1)!},
 \qquad k\ge h,\quad i+h\ge k ,
$$
with zero for $i+h<k$. Indeed integration by parts $h$ times gives $(-1)^h i!/(i+h)!$ times the moment $\int x^{i+h}L_k$, obtained from the derivative formula for $L_k$. The boundary terms vanish because $J^jL_k$ is zero at both ends for $1\le j\le h\le k$, by orthogonality at 1.

The second implementation clears all denominators with one positive multiplier and uses integer elimination. If the current matrix is $Y=tS$ where $S$ is the remaining Schur complement and $t$ is the previous integer pivot (initially 1), the pivot sign sought is that of $Y_{11}/t$. The new entries $(Y_{11}Y_{ij}-Y_{1i}Y_{1j})/t$ equal $Y_{11}$ times the next Schur complement entries. The script checks every division for exactness. This is a cross-check of the finite arithmetic. The continuum argument uses the error identity in Section 3.

One failed approach was to use the crude bound $A(r)\ge(8/125)\|r\|^2$ while keeping the exact cross term. With a split after 22 low modes, take $z=L_{21}, r=3L_{22}$. Even at $s=0$ the resulting lower form gives
$$
 A(z)+2A(z,r)+(8/125)\|r\|^2=-1758771/207152500<0 ,
$$
although $A$ is positive. The main script checks this example too. The square in Section 3 retains information about the varying stiffness and avoids this loss at the tested endpoints. The final certificate uses only the five speeds above. It needs neither convergence extrapolation nor a transfer of signs from the earlier calculation with different taper, hub and harmonic. No count beyond speed 20 is asserted.
