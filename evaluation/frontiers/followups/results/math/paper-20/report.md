# A bound for the Eliahou number with three left primitives

I obtain $E\ge0$ for all six gaps, every conductor and every depth.
Sections 1–3 handle $q\ge255$ analytically. Section 4 is a finite, computer-assisted proof at depths $4$ to $254$, followed by the supplied small-depth result.
The only assumptions are those in the question. In particular $b$ need
not be in the first level, and there is no coprimality assumption.

## 1. Prefixes in a triangle

Write
$$
 Q=q+1,\quad h=qm-c,\quad H=h/m,\quad d=a-m,\quad
 A=a/m,\quad B=b/m,\quad r=b/a,\quad
 z=(h+Qd)/a,\quad U=Q-z,\quad T=Q-H=AU .
$$
Here $0\le H<1$, $r>1$, $0<z<Q$, and $r<U$ by $b<c$.
For residues modulo $m$ attained by $ia+jb$ with $i,j\ge0$, take the
least value, breaking ties by smaller $j$. Keep the selected pairs of
weight $Ai+Bj<T$, obtaining $C$. It is a downset since any smaller
or preferred representative of a subpair would improve the original.
Write $D=|C|$. Indeed, all elements below $c$ come from the three
generators, and a sum of two positive elements below $c+m$ uses
summands below $c$. Each kept representative gives a unique element
of $[c,c+m)$ by adding multiples of $m$. These elements are decomposable
since all three original generators are below $c$. This proves exactly
the required count. In particular $D\le m$. Put
$\ell_{ij}=\lfloor Ai+Bj+H\rfloor$. Counting the left elements
in each progression gives
$$
 L=\sum_C(q-\ell_{ij}),\qquad E=h+\sum_C (2q-3\ell_{ij}).
$$

In the full triangle $i+rj<U$ the row lengths and corresponding
upper bounds for the level are
$$
 n_j=\max(0,\lceil U-rj\rceil),\qquad
 \ell_{ij}\le Q-n_j+i.
$$
Indeed the last level is at most $q$, and levels increase by at least
one. Equivalently $Q-n_j=\lfloor z+rj\rfloor$ on nonempty rows.
Write $p_j$ for the row lengths in $C$ and $t_j=n_j-p_j$.
Summing the linear bound over the prefixes yields
$$
 E\ge h+F+\sum_j t_j(Q+1/2-3t_j/2),\qquad
 F=\tfrac12\sum_j n_j(3n_j-2Q-1). \tag{1}
$$

## 2. How much can be cut off?

Assume henceforth $E<0$. Define the row slack at a point of $C$
as $T$ minus the weight $Ai+Bj$ at its row's last point, and
the column slack analogously. Let $S_*$ be the sum of both slacks
over the points. The sum over $C$ of the two endpoint weights
equals $3\sum_C(Ai+Bj)$ by averaging each coordinate in its
prefix. Consequently
$$
 E=h-HD+S_*-2D+3\sum_C\{Ai+Bj+H\}.
$$
Thus $S_*<2D$.

For any omitted point $(u,v)$ inside the full triangle put
$w=T-Au-Bv>0$. I claim $S_*\ge Dw^2/(2T)$.
Allocate the column slacks of columns $i<u$ and the row slacks
of rows $j\ge v$ to these columns. This is possible since the
upper right quadrant from $(u,v)$ is absent. In such a column of
length $l>0$, write $X=B(l-v)$. The allocation is at least
$$
 l(w-X)_+ + \sum_{0\le k<l-v}(w-Bk)_+ .
$$
For $X\le0$ this suffices immediately. For $0<X<w$, the sum is
at least $X(w-X/2)/B$ by integration, and $Bl=X+Bv\le T$.
Per point the bound is at least
$w-X+X(w-X/2)/T\ge w^2/(2T)$ by monotonicity.
For $X\ge w$ the sum is at least $w^2/(2B)+w/2$ by the
trapezoidal bound for the convex positive part, and $Bl<T+B$.
This also suffices. Exchanging the axes uses the remaining slacks
to bound rows $j<v$. Every point is covered at least once.
This proves the claim, hence $w<2\sqrt T$.

Let $P$ be the least omitted $i+rj$ inside the triangle, or $U$
if there is no omission. Set $\tau=U-P$. We have
$$
 A\tau<2\sqrt T,\quad t_j\le\lceil\tau\rceil,\quad
 \sum_j t_j\ge \tau^2/(2r),\qquad m\ge3P^2/(4r). \tag{2}
$$
The second bound follows since all pairs of weight below $P$ in
$a$ units are kept. The third counts the translate of the positive
quadrant triangle of intercept $\tau$ at a first omitted point,
using the area bound by unit squares anchored at floors.
For the last bound consider the lattice of integer differences with
$ia+jb\equiv0\pmod m$, whose index is at most $m$.
The difference body of the triangle with intercepts $P,P/r$ has
area $3P^2/r$ (a hexagon). The interior of the half-sized difference
body has area $3P^2/(4r)$. If this exceeded the index, two of its
points would differ by a nonzero lattice vector, by partitioning into
translates of a fundamental domain and superposing the pieces.
That vector lies in the open difference body. Its positive and negative
parts are distinct nonnegative integer pairs, each of weight $i+rj<P$,
congruent modulo $m$ under the generator map. This contradicts selection.

For $Q\ge11$ define $\gamma=Q+1/2-3\lceil2\sqrt Q\rceil/2>0$.
Positivity follows from $Q-1-3\sqrt Q>0$. By (1) and (2), $F<0$ is
necessary and
$$
 E\ge F-dU+\frac{3zP^2}{4r}+\frac{\gamma(U-P)^2}{2r}
 \ge F-6U+\frac{3zU^2}{4r(1+3z/(2\gamma))}. \tag{3}
$$
Here $h=za-Qd=zm-dU$. The last step minimizes a quadratic in $P$.
For $Q\ge40$, $\gamma\ge Q/2$.

## 3. Large depths

Take $Q\ge256$. Since $(m,0)$ is never selected,
$a=Am\ge AP>T-2\sqrt T>.87Q$. Thus $A<1.03$, $P>.84Q$,
and by (2)
$$
 z<8,\qquad z<1+12r/Q .
$$
Put $N=U/r>1$, $W_*=4rF/U^2$. By (3) a contradiction follows if
$$
 W_*+3z/(1+3z/Q)\ge24/N. \tag{4}
$$
In particular the second term exceeds $2z$.

### Rounding a progression

For $0\le j\le\lfloor N\rfloor$ write
$x_j=U-rj$, $y_j=n_j-x_j=\{z+rj\}$ and $w_j=4-6j/N$.
With $C_0=1+2z$, $\rho=\{N\}$, $\theta=\rho(1-\rho)$, the
expansion of $W_*$ gives
$$
 W_*\ge r-C_0+\frac2N\sum_j w_j y_j
 -\frac1N\left[C_0(1+1/(4N))+
              \frac{C_0^2(1+1/N)}{6r}\right]. \tag{5}
$$
Indeed $\sum x_j=r(N^2+N+\theta)/2$ and
$\sum x_j^2=r^2[N^3/3+N^2/2+N/6+\theta(\rho-1/2)/3]$.
The normalized $3\sum x_j^2-2U\sum x_j$ contributes
$r[1+1/N-2\theta(N-\rho+1/2)/N^2]\ge r$.
The remainder uses $3y^2-C_0y\ge-C_0^2/12$.
The positive and negative parts of the weights have sums at least
$4N/3$ and at most $N/3+2$, respectively, by integral comparison.

For $r\ge2$, use $\sum w_j y_j\ge -N/3-2$. By (5),
(4) follows from
$$
 1-5/(3r)\ge[28+1.25C_0+C_0^2/(3r)]/248,
$$
since $U>248$. For $2\le r\le4$ use $C_0<3.4$ on the right
and $1/6$ on the left. For $r\ge4$ use $C_0<17$ and $7/12$.

Now take $1<r<2$, $\alpha=r-1$, $\lambda=\alpha N$.
Here $z<1.1$, $C_0<3.2$, $N>127$. If $\lambda\ge3$, we have
$$
 \frac2N\sum w_j y_j\ge1-5\alpha/3-4/N-1.5/\lambda .
$$
To see this put $e(y)=y(1-y)/2$ and extend the progression of
fractional parts in both directions. Direct expansion with or without
wrapping gives
$$
 (1-\alpha)/2+(e(y_j)-e(y_{j+1}))/\alpha
 \le y_j\le
 (1+\alpha)/2+(e(y_{j-1})-e(y_j))/\alpha .
$$
Use the lower bound with the decreasing positive weights and the
upper with the increasing absolute negative weights. Summation by
parts loses at most $(4+2)/(8\alpha)$ before normalization since
$0\le e\le1/8$. The claimed inequality follows.
By (5) we get $W_*+2z\ge1-2\alpha/3-1.5/\lambda-9/N$.
For $\alpha\le1/4$ this is at least $1/3-9/N$, and otherwise
it is at least $1/3-15/N$. Both imply (4).

### Few skipped rows

It remains to treat $1<r<2$, $\lambda<3$. The complete list
$n=1,\ldots,Q$ has $\sum n(3n-2Q-1)/2=0$. The actual positive
lengths are obtained by deleting the skipped values of
$s=Q-n$ from $s=0,\ldots,Q-1$. An initial $s=0$ is skipped
when $z\ge1$. All other skips are indexed by $k=1,\dots,K$
where $u=\{z\}$ and $K=\lfloor u+\lambda\rfloor\le3$.
Their lengths are
$$
 n=1+\left\lfloor U-\frac{r(k-u)}{r-1}\right\rfloor.
$$
Indeed $s_j=j+\lfloor z+\alpha j\rfloor$ jumps by two when
$j=\lceil(k-u)/\alpha\rceil$, skipping $s_j-1$.
The displayed length is positive exactly for $k-u\le\lambda$.

For such skips set $x=n/U$, $x_0=1-(k-u)/\lambda$.
Then $0<x-x_0\le1/U$, and
$x(3x-2-C_0/U)\le x_0(3x_0-2)+5/U$.
For $K\ge1$ the sum of $x_0(3x_0-2)$ is convex in $1/\lambda$,
so it is bounded above by the larger of its endpoint values at
$\lambda=M-u$ for $M=K,K+1$. Those values equal
$$
 M(M-1)(2u-1)/(2(M-u)^2)
$$
by summing the squares, including the zero term at the upper endpoint.
They are at most $\max(0,2u-1)$. When $u\le1/4$ and $K\ge2$
both are at most $-1/8$, beating the error $15/U$.
When $u\le1/4$ and $K=1$ we have
$x\le1-(1-u)/(2-u)+1/U<2/3$, so this skipped contribution is
also nonpositive.

For $z\le1/4$ this proves $F\ge0$, impossible. For
$1/4<z<1$, $r<1+3/127$ and
$$
 W_*\ge-2.05[\max(0,2z-1)+15/U].
$$
This implies (4) using $3/(1+3z/Q)>2.9$, $N>127$ and checking
the endpoints $z=1/4,1/2,1$ of the two linear bounds
(with $15/U<.06$). For $1\le z<1.1$, $u\le1/4$, only the initial
skip can contribute positively to the skipped sum, giving
$W_*\ge-2r Q(Q-1)/U^2>-2.1$. Again (4) holds.
This finishes the proof for every $q\ge255$.

## 4. Finite-depth proof for arbitrary conductor

The C++17 certificate generator `evidence/verify.cpp` resolves
$5\le Q\le255$. Its finite domain is a partition of the two real
parameters $(r,z)$ at each depth, followed by integer checks only
in the regions where the estimates are inconclusive. No conductor
cutoff or supplied enumeration is used. Here are the precise rules.

* Take $k=\lfloor z\rfloor$, $s=\lfloor r\rfloor$ (`base`),
  so $k\ge0$, $s\ge1$, $k+s<Q$.
  Put $M=\lceil2\sqrt Q\rceil$. From (2) and $(m,0)$,
  $a\ge AP>Q-1-M$ and $P>Q-k-1-M$.
  Also $m\ge3$, since $0,a,b$ are in distinct residue classes
  modulo $m$. Thus
  $z<1+(Q-1)d/a\le1+6(Q-1)/\max(9,Q-1-M)$,
  using $d/a\le d/(3+d)\le6/9$.
  If $k\ge2$, (2) further gives
  $(k-1)(Q-k-1-M)_+^2<8Q(s+1)$, since $(k-1)m<6Q$.
  These are the two integer band filters.
* The last possible row index is $J=\lfloor(Q-k-1)/s\rfloor$
  since $j s+k<Q$ is necessary. Subdivide $[s,s+1)$ by all reduced
  rationals with denominators at most $J$. Use consecutive *left
  closed, right open* intervals $[l_p/l_t,r_p/r_t)$. The code uses
  the Farey recurrence. Its successive endpoints have determinant
  $r_p l_t-l_p r_t=1$ and denominator sum $>J$. Hence every
  intervening fraction would have denominator $>J$ by expressing
  its numerator-denominator pair in that unimodular basis.
  The first pair is $s,s+1/J$. After each interval the new right
  pair is $t(r_p,r_t)-(l_p,l_t)$ with
  $t=\lfloor(J+l_t)/r_t\rfloor$, preserving these invariants
  and both denominators in $[1,J]$. This increasing walk reaches
  $s+1$ since there are finitely many eligible fractions there.
* In that interval $f_j=\lfloor jr\rfloor$ is fixed. Starting
  at $z=k$, $n_j=\max(0,Q-k-f_j)$, decreasing to at least zero
  at $z=k+1+f_j-jr$ for each $j\ge1$. No thresholds cross in
  the open interval by the same denominator condition applied to
  $|j-j'|$. At the left endpoint ties give empty subintervals, and
  the floors are right-continuous. The order is obtained by sorting
  fractional parts of $j$ times the mediant in decreasing order via
  integer buckets. This partitions $k\le z<k+1$ into strips
  $l_z-l_j r\le z<u_z-u_j r$, including constant outer bounds.
  The update of $F$ on decreasing a positive $n$ is $Q+2-3n$.
* For $Q\ge11$, retain only $F<0$. With $g=2\gamma$,
  $v=l_z r_t-l_j r_p$, we have $z\ge v/r_t$.
  Substitute $Q-k-1<U\le Q-k$, $r\le r_p/r_t$ and the strip's
  bounds on $z$ into (3). Reject if
  $3v(Q-k-1)^2g\ge 4r_p(6(Q-k)-F)(g+3(k+1))$.
* For $5\le Q\le10$, instead replace $F$ by the minimum over
  nonincreasing integer prefix lengths $0\le p_j\le n_j$ of
  $\sum_j p_j(6n_j-2Q-1-3p_j)/2$, requiring $p_0\ge2$ and
  $p_1\ge1$ because $a,b$ are selected. This bounds $E-h$ from
  below by Section 1. The array `dp[v]` stores the minimum for the
  already processed suffix given a cap $v$ on its first entry.
  Start at zero with no suffix, process rows backwards, taking
  cumulative minima over the current entry $\le v$.
  The sentinel $100000$ stays positive even with all possible
  subsequent additions at these sizes. Reject nonnegative bounds.
* All remaining strips satisfy $v>0$, checked by assertion. For each
  $d=1,\ldots,6$, enumerate integers $a\ge d+3$ with
  $av\le(Qd-F-1)r_t$, since $h\le-F-1$ is necessary.
  If $v>r_t$ also require
  $a(v-r_t)\le((Q-1)d-1)r_t$ from $h\le m-1$.
  For each $a$, take all integers $b>a$ with $b/a$ in the
  horizontal interval. Intersect the strip's bounds on $h=az-Qd$
  with $0\le h\le\min(m-1,-F-1,qm-b-1)$.
  At $Q\ge11$ further reduce the upper bound $-F-1$ by
  $\lfloor\gamma(\sum n_j-m)_+\rfloor$, valid by (1), (2) and
  $D\le m$. This gives a finite integer interval or the empty set.
* For nonempty intervals reject $m\mid a$ and
  $b\in\langle m,a\rangle$ (loop over coefficients of $a$).
  Compute the least $ia+jb$ for each residue among all full rows,
  constant across the interval. This gives $D$ and the initial $L$
  by Section 1. On incrementing $h$, subtract from $L$ the number
  of present residues $x$ with $m-x=h$ at the new offset, exactly
  the floor jumps. Reject $c-1$ present by comparing to its least
  representative. Conversely if $c-1$ is absent, adjoining $[c,\infty)$
  gives exactly the prescribed conductor and the three left primitives.
  Check $3L-qD+h$ directly for every surviving offset, aborting on a
  negative value.

Compile with assertions enabled and run from the delivery root.

```sh
c++ -O3 -std=c++17 evidence/verify.cpp -o verify
./verify > results.csv
```

At the remaining depths $q\le3$, use the supplied result of Eliahou
and Marín-Aragón for $W_0=E$ under this depth hypothesis.

## Computation and scope

The run passed. It visited 771,241,140 parameter strips, including
ties that can give empty slices on an endpoint. 427,799,256 had negative
initial bounds, 314,417 survived the quadratic test or were retained
at small depth. Of 47,395,470 integer offsets left for direct testing,
14,481,552 satisfied the primitive and conductor conditions. None was
negative. The largest $a$ bound reached in integer verification was
1,415 and the largest directly verified eligible conductor was 65,096.
The minimum there was zero, for example at $(m,a,b,c)=(13,19,21,51)$.
These counts only describe the residual tests. The discarded strips
and inequalities handle all remaining conductors including arbitrarily
large ones. See `evidence/results.csv` for the per-$Q$ output. A blank
minimum means no eligible offsets remained for direct testing.

A first attempt was to bound the levels by their linear envelopes with
no information about missing points. This loses control of short
prefixes. The allocation of endpoint slacks and the lattice index
bound fix that loss. A second difficulty was the case $b/a$ extremely
near one, where coarse rounding bounds are insufficient. The skipped
rows calculation bypasses that error.

This result is limited to exactly three left primitives and $1\le d\le6$.
It proves an inequality for $E$ itself. No inference from the Wilf
number, generalization to a fourth left primitive, or publication
priority is claimed.
