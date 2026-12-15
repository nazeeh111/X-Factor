# The Eliahou number with three left primitives and first gap at most six

**Theorem.** Suppose the only primitive elements strictly below the
conductor $c$ of a numerical semigroup are $m<a<b$, with $m$ the
multiplicity. If $1\le a-m\le6$, then
$$
 E=3L-qD+qm-c\ \ge\ 0.
$$
Here $q=\lceil c/m\rceil$, $L$ counts all elements below $c$ including
zero, and $D$ counts distinct decomposables in $[c,c+m)$. This proves
the stated three-left-primitive restriction of Bacher's Conjecture 6.7
on nonnegativity. No divisibility condition on $c$ or coprimality
condition on the three generators is required.

The proof replaces the generated portion by prefixes of lattice rows.
A negative value would force the prefixes to fill almost the entire
triangle. The residues then force a large multiplicity, which controls
the effect of the first gap. Sections 1–3 give a written proof for
$q\ge255$. Section 4 provides a finite computer-assisted proof for
$2\le q\le254$ with no conductor bound. These are all possible
depths since $m<c$. Sections 5–6 report independent checks and scope.

## 1. Prefixes in a triangle

Write
$$
 Q=q+1,\quad h=qm-c,\quad H=h/m,\quad d=a-m,\quad
 A=a/m,\quad B=b/m,\quad r=b/a,\quad
 z=(h+Qd)/a,\quad U=Q-z,\quad T=Q-H=AU .
$$
Use $\{x\}$ for fractional part and $x_+=\max(x,0)$. Here
$0\le H<1$, $r>1$, $0<z<Q$, and $r<U=(c+m)/a$ by $b<c$.
For residues modulo $m$ attained by $ia+jb$ with $i,j\ge0$, take the
least value, breaking ties by smaller $j$. Keep the selected pairs of
weight $Ai+Bj<T$, obtaining $C$. It is a downset since any smaller
or preferred representative of a subpair would improve the original.
We have $D=|C|$. Indeed, repeated decomposition expresses all elements
below $c$ using the three generators. Any sum of two positive elements
whose total is below $c+m$ has both summands below $c$.
Each kept representative gives a unique element
of $[c,c+m)$ by adding multiples of $m$. These elements are decomposable
since all three original generators are below $c$. Conversely every
decomposable in the block is obtained this way by reducing its expression
to the chosen representative of its residue. In particular $D\le m$.
Put $\ell_{ij}=\lfloor Ai+Bj+H\rfloor$. The number of integers
$t\ge0$ with $tm+ia+jb<c$ is $q-\ell_{ij}$ on $C$, so
$$
 L=\sum_C(q-\ell_{ij}),\qquad E=h+\sum_C (2q-3\ell_{ij}).
$$

In the full triangle of nonnegative integer pairs $i+rj<U$ the row
lengths and corresponding upper bounds for the level are
$$
 n_j=\max(0,\lceil U-rj\rceil),\qquad
 \ell_{ij}\le Q-n_j+i.
$$
Indeed the last level is at most $q$, and levels increase by at least
one. Equivalently $Q-n_j=\lfloor z+rj\rfloor$ on nonempty rows.
Write $p_j$ for the row lengths in $C$ and $t_j=n_j-p_j$ for the
numbers omitted from the full rows.
For each row the sum of $2q-3\ell_{ij}$ over its kept prefix is at
least $p_j(6n_j-2Q-1-3p_j)/2$. Substituting $p_j=n_j-t_j$ gives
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
prefix. Indeed the two weights together at $(i,j)$ are
$A(i_{\rm last}+i)+B(j_{\rm last}+j)$, where each last coordinate
sums to twice the corresponding coordinate sum. Consequently
$$
 E=h-HD+S_*-2D+3\sum_C\{Ai+Bj+H\}.
$$
Since $h-HD=H(m-D)\ge0$, we need $S_*<2D$.

For any omitted point $(u,v)$ inside the full triangle put
$w=T-Au-Bv>0$. I claim $S_*\ge Dw^2/(2T)$.
Allocate the column slacks of columns $i<u$ and the row slacks
of rows $j\ge v$ to these columns. This is possible since the
upper right quadrant from $(u,v)$ is absent. In such a column of
length $l>0$, write $X=B(l-v)$. The allocation is at least
$$
 l(w-X)_+ + \sum_{0\le k<l-v}(w-Bk)_+ .
$$
Here the column endpoint has weight $Ai+B(l-1)$, and a row with
$j=v+k$ cannot reach column $u$, giving the two bounds respectively.
For $X\le0$ this suffices immediately. For $0<X<w$, the sum is
at least $X(w-X/2)/B$ by integration, and $Bl=X+Bv\le T$.
Per point the bound is at least
$w-X+X(w-X/2)/T\ge w^2/(2T)$ by monotonicity.
For $X\ge w$ the sum is at least $w^2/(2B)+w/2$ by the
trapezoidal bound for the convex positive part, and $Bl<T+B$.
Indeed $w\le T$ implies $w^2/(2B)+w/2\ge l w^2/(2T)$.
Exchanging the axes uses row slacks of rows $j<v$ and column slacks
of columns $i\ge u$ to give the same per-point bound for rows $j<v$.
No slack has been used twice, and every point is covered at least once.
This proves the claim, hence $w<2\sqrt T$.

Let $P$ be the least omitted $i+rj$ inside the triangle, or $U$
if there is no omission. Set $\tau=U-P$. We have
$$
 A\tau<2\sqrt T,\quad t_j\le\lceil\tau\rceil,\quad
 \sum_j t_j\ge \tau^2/(2r),\qquad m\ge3P^2/(4r). \tag{2}
$$
The second bound follows since the omitted pairs in any row lie in
an interval $P-rj\le i<U-rj$ of length $\tau$. If $\tau>0$,
translating the triangle $i,j\ge0$, $i+rj<\tau$ by a first omitted
point gives only omitted integer pairs, by the downset property.
The number of those pairs is at least the triangle's area, since
flooring each coordinate sends every point to an integer pair
in the triangle. This proves the third bound.

For the fourth, use the centrally symmetric convex hexagon
$$
 R=\{(x,y):x_++ry_+<P,\quad(-x)_++r(-y)_+<P\}.
$$
It has area $3P^2/r$ by summing two triangles and two rectangles
over the quadrants. Partition $R/2$ by the squares
$(i,j)+[0,1)^2$ with integer $(i,j)$. Translate each piece into the
unit square and label it by $ia+jb\pmod m$. If $R/2$ had area
exceeding $m$, two distinct pieces of the same label would overlap
there. The difference of their original points would be a nonzero
integer vector in $R$ by convexity and symmetry, congruent to zero
under the generator map. Its coordinatewise positive and negative
parts would then give two distinct nonnegative integer pairs of weight
$i+rj<P$ with the same residue. This is impossible since all such
pairs were kept in $C$. Therefore $3P^2/(4r)\le m$.

For $Q\ge11$ define $\gamma=Q+1/2-3\lceil2\sqrt Q\rceil/2>0$.
Positivity follows from $Q-1-3\sqrt Q>0$. By (1) and (2), $F<0$ is
necessary and
$$
 E\ge F-dU+\frac{3zP^2}{4r}+\frac{\gamma(U-P)^2}{2r}
 \ge F-6U+\frac{3zU^2}{4r(1+3z/(2\gamma))}. \tag{3}
$$
Here $h=za-Qd=zm-dU$, and the coefficient of each $t_j$ in
(1) is at least $\gamma$. The last step uses $d\le6$ and minimizes
the quadratic at $P=2\gamma U/(2\gamma+3z)$.
For $Q\ge40$, $\gamma\ge Q/2$.

## 3. Large depths

Take $Q\ge256$. Since $(m,0)$ is never selected,
$a=Am\ge AP>T-2\sqrt T>Q-1-2\sqrt Q>.87Q$. Thus
$A=a/(a-d)<1.03$, $P>.84Q$,
and by (2) and $h<m$
$$
 z<1+6Q/a<8,\qquad z<1+6Q/m\le 1+8Qr/P^2<1+12r/Q .
$$
Put $N=U/r>1$, $\Phi=4rF/U^2$. Multiplying (3) by $4r/U^2$
and using $\gamma\ge Q/2$ gives a contradiction if
$$
 \Phi+3z/(1+3z/Q)\ge24/N. \tag{4}
$$
In particular the second term exceeds $2z$.

### Rounding a progression

For $0\le j\le\lfloor N\rfloor$ write
$x_j=U-rj$, $y_j=n_j-x_j=\{z+rj\}$ and $w_j=4-6j/N$.
With $C_0=1+2z$, $\rho=\{N\}$, $\theta=\rho(1-\rho)$, the
expansion of $\Phi$ gives
$$
 \Phi\ge r-C_0+\frac2N\sum_j w_j y_j
 -\frac1N\left[C_0(1+1/(4N))+
              \frac{C_0^2(1+1/N)}{6r}\right]. \tag{5}
$$
Indeed $\sum x_j=r(N^2+N+\theta)/2$ and
$\sum x_j^2=r^2[N^3/3+N^2/2+N/6+\theta(\rho-1/2)/3]$.
The normalized $3\sum x_j^2-2U\sum x_j$ contributes
$r[1+1/N-2\theta(N-\rho+1/2)/N^2]\ge r$.
The mixed term comes from $(6x_j-2U)y_j=Uw_j y_j$ and the
remainder uses $3y^2-C_0y\ge-C_0^2/12$.
Integrating the decreasing positive part and the increasing negative
part in absolute value gives
$\sum (w_j)_+\ge4N/3$ and $\sum(-w_j)_+\le N/3+2$,
where the additional $2$ bounds the last summand.

For $r\ge2$, use $\sum w_j y_j\ge -N/3-2$. By (5),
(4) follows from
$$
 1-5/(3r)\ge[28+1.25C_0+C_0^2/(3r)]/248,
$$
since $U>248$. For $2\le r\le4$ use $C_0<3.4$ on the right
and $1/6$ on the left (right side below $.14$). For $r\ge4$
use $C_0<17$ and $7/12$ (right side below $.30$).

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
For example, $e(y_j)-e(y_{j+1})=
\alpha(y_j-(1-\alpha)/2)-(y_j+\alpha-1)_+$. The other bound
follows by the same expansion backwards.
Use the lower bound with the decreasing positive weights and the
upper with the increasing absolute negative weights. Summation by
parts loses at most $(4+2)/(8\alpha)$ before normalization since
$0\le e\le1/8$. Thus before normalization the lower bound is
$$
 \frac{1-\alpha}{2}\frac{4N}{3}
 -\frac{1+\alpha}{2}\left(\frac N3+2\right)-\frac6{8\alpha},
$$
which implies the claim.
The bracket in (5) is below $5$ for $C_0<3.2$, $N>127$ and $r>1$.
We get $\Phi+2z\ge1-2\alpha/3-1.5/\lambda-9/N$.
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

Each skipped length contributes $-2r x(3x-2-C_0/U)$ to $\Phi$,
where $x=n/U$. For the $K$ noninitial skips set $x_0=1-(k-u)/\lambda$.
Then $0<x-x_0\le1/U$, and
$x(3x-2-C_0/U)\le x_0(3x_0-2)+5/U$ since the derivative of
$3x^2-2x$ is at most $5$ on $[0,1+1/U]$.
For $K\ge1$ the sum of $x_0(3x_0-2)$ is convex in $1/\lambda$,
so it is bounded above by the larger of its endpoint values at
$\lambda=M-u$ for $M=K,K+1$. Those values equal
$$
 M(M-1)(2u-1)/(2(M-u)^2)
$$
by summing the squares, including the zero term at the upper endpoint.
They are at most $\max(0,2u-1)$ since
$M(M-1)\le2(M-u)^2$ for $M\ge2$, while $M=1$ gives zero.
When $u\le1/4$ and $K\ge2$
both are at most $-1/8$, beating the error $15/U$.
When $u\le1/4$ and $K=1$ we have
$x\le1-(1-u)/(2-u)+1/U<2/3$, so this skipped contribution is
also nonpositive.

For $z\le1/4$ this proves $F\ge0$, impossible. For
$1/4<z<1$, $r<1+3/127$ and
$$
 \Phi\ge-2.05[\max(0,2z-1)+15/U].
$$
Since $3/(1+3z/Q)>2.9$ and $15/U<.06$, the left side of (4)
is at least $2.9z-2.05[\max(0,2z-1)+.06]$. At $z=1/4,1/2,1$
this is $.602,1.327,.727$ respectively. Both linear pieces thus
exceed $24/127>24/N$. For $1\le z<1.1$, $u\le1/4$, only the initial
skip can contribute positively to the skipped sum, giving
$\Phi\ge-2r Q(Q-1)/U^2>-2.1$. Again (4) holds.
This finishes the proof for every $q\ge255$.

## 4. Finite-depth proof for arbitrary conductor

The C++17 certificate generator `evidence/verify.cpp` resolves
$3\le Q\le255$. Its finite domain is a partition of the two real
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
  at $z=k$, $n_j=\max(0,Q-k-f_j)$. If positive, it decreases
  by one at $z=k+1+f_j-jr$ for each $j\ge1$. No thresholds cross in
  the open interval by the same denominator condition applied to
  $|j-j'|$. At the left endpoint ties give empty subintervals, and
  the floors are right-continuous. The order is obtained by sorting
  fractional parts of $j$ times the mediant in decreasing order via
  integer buckets. This partitions $k\le z<k+1$ into strips
  $l_z-l_j r\le z<u_z-u_j r$, including constant outer bounds.
  The update of $F$ on decreasing a positive $n$ is $Q+2-3n$.
* Put $v=l_z r_t-l_j r_p$. Since $l_j\ge0$, we have
  $z\ge v/r_t$. For $Q\ge11$, retain only $F<0$ and put
  $g=2\gamma$.
  Substitute $Q-k-1<U\le Q-k$, $r\le r_p/r_t$ and the strip's
  bounds on $z$ into (3). Reject if
  $3v(Q-k-1)^2g\ge 4r_p(6(Q-k)-F)(g+3(k+1))$.
* For $3\le Q\le10$, set $g=0$ and replace $F$ by the minimum over
  nonincreasing integer prefix lengths $0\le p_j\le n_j$ of
  $\sum_j p_j(6n_j-2Q-1-3p_j)/2$, requiring $p_0\ge2$ and
  $p_1\ge1$ because $a,b$ are selected. This bounds $E-h$ from
  below by Section 1. The array entry `dp[u]` stores the minimum for
  the already processed suffix given a cap $u$ on its first entry.
  Start at zero with no suffix, process rows backwards, taking
  cumulative minima over the current entry $\le u$.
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

### Arithmetic and reproducibility

The proof computation uses integers throughout. In `verify.cpp`,
$J\le254$, and both horizontal endpoint numerators are at most
$(s+1)J\le508$. The determinant and mediant products are small.
Both $|F|$ and the absolute sum of its row terms are below
$255^2\cdot511/2<17\cdot10^6$. The small-depth table has
entries of absolute value below 101,000. The quadratic comparison
and the bound on $a$ use 64-bit products. For example
$0\le v\le255^2$, $g\le511$, so both sides of the comparison
are below $10^{14}$. The program asserts $a<10000$ before the
discrete loops. Then $b<255\cdot10000$, so $j b$ and $(J+1)b$
stay below $651\cdot10^6$. Row and offset arithmetic fits signed
32-bit integers and totals fit signed 64-bit integers. The assertion
on $a$ checks the outcome of the finite bound, without truncating
a search at 10,000. All array sizes and sentinel values use these
bounds. A second build of the proof program with signed overflow
trapping (`-ftrapv`) produced the same CSV.

The primary proof requires only the first build and run. The remaining
commands reproduce additional checks. From a fresh directory containing
`evidence/`, run with assertions enabled. The independent bit-set
implementation uses the compiler builtin `__builtin_popcountll`.

```sh
c++ -O3 -std=c++17 evidence/verify.cpp -o verify
./verify > results.csv
c++ -O3 -std=c++17 evidence/crosscheck.cpp -o crosscheck
./crosscheck > crosscheck.csv
c++ -O3 -std=c++17 evidence/small.cpp -o small
./small > small.csv
c++ -O3 -std=c++17 evidence/geometry.cpp -o geometry
./geometry
python3 evidence/check.py results.csv crosscheck.csv small.csv
```

## 5. Outcomes and independent checks

The proof run completed. These counts include the known small depths,
which were checked anew.

| Stage | Count |
|---|---:|
| Parameter strips visited | 771,241,180 |
| Negative initial lower bound | 427,799,265 |
| Remaining after the quadratic test where applicable | 314,426 |
| Integer offsets left for direct testing | 47,398,292 |
| Eligible offsets after testing primitives and conductor | 14,483,133 |
| Eligible offsets with negative $E$ | 0 |

The largest $Q$ reaching direct tests was 55. The largest upper
bound on $a$ in those tests was 1,415 and the largest eligible
conductor directly evaluated was 65,096. These are properties of
the remaining tests. The estimates cover all discarded parameter
regions, including unbounded conductors. The output in
`evidence/results.csv` gives the counts by $Q$ and a witness
$(m,d,b,c)$ attaining each **residual** minimum. A blank minimum
means that no eligible offsets remained for direct testing.

* `crosscheck.cpp` is a second implementation of Section 4.
  It sorts all reduced fractions directly, processes each strip
  in increasing $U$ order by the residues at the right endpoint
  approached from below, and enumerates the small downsets by recursion.
  It enumerates conductors $c$ directly for the residual tests. To count,
  it forms the bounded monoid by shifting an integer bit set by
  $x,2x,4x,\ldots$ for each generator $x$. Binary expansion gives
  exactly all nonnegative coefficients. Membership before adding
  the second and third generators tests primitivity. In the resulting
  monoid every member of $[c,c+m)$ is decomposable since it exceeds
  each generator. Thus two interval counts and the bit at $c-1$
  suffice. The two implementations agreed at **every** $Q$ on all
  12 shared fields, including counts, residual maxima of $c$, minima
  of $E$, and sums of $L,D,E$.
* `small.cpp` runs a separate unpruned comparison through $c=120$.
  It loops over all $2\le m<a=m+d<b<c\le120$ for all six gaps.
  Boolean additive closure and an explicit table of all pairs of
  positive summands, including equal ones, are compared with a
  calculation from residue minima. This checks admissibility and
  both counts for each tuple. Of 1,502,011 candidates, 49,862
  failed first at $a$, 297,239 at $b$ and 324,484 at the conductor.
  The 830,426 eligible cases include 124,148 with a nontrivial
  common divisor and 798,770 with $m\nmid c$. See
  `evidence/small.csv` for counts by gap.
* The small checks also reject $(5,10,11,32)$, $(13,19,32,51)$ and
  $(13,19,21,53)$ by $a=2m$, $b=m+a$ and $c-1=4m$, respectively.
  They give $(L,D,E)=(33,18,89)$ for $(100,106,138,502)$ with
  common divisor two, $(13,10,0)$ for $(13,19,21,51)$, and
  $(23,15,-1)$ for the supplied gap-seven example $(19,26,27,90)$.
  Thus zero is attained inside the question and extending the gap
  range by one would fail.
* `geometry.cpp` stress-tests Section 2 on every nonempty downset
  of $ia+jb<t$ for $1\le m\le12$, $m\le a\le m+6$,
  $a\le b\le a+5$, and $2m<t\le9m$, all integral. It checks the
  slack and missing-area inequalities for 8,648,023 downsets, and
  the hexagon bound for the 278,232 with distinct residues. This
  uses $T=t/m$ and the least omitted weight, which maximizes $w$.
* `check.py` compares the files and tests 1,638 exact rational
  parameters of Section 3, including threshold equalities and
  perturbations on both sides. The unrestricted conclusion rests
  on the inequalities in that section.

## 6. Nondegeneracy, prior evidence and limits

For each gap, every $c\ge2d+6$ is attainable. Set $m=c-d-3$,
$a=c-3$, $b=c-2$. Then $2m\ge c$ and $c-1$ is absent.
The extra attainable conductors below those thresholds are obtained
by the unpruned small check.

| $d$ | Additional $c<2d+6$ |
|---|---|
| 1, 2 | none |
| 3 | 11 |
| 4 | 13 |
| 5 | 12, 15 |
| 6 | 14, 15, 16, 17 |

In particular every $c\ge8$ occurs for some allowed gap. There
are also examples beyond the supplied prior ranges at every fixed
$q\ge4$ and every allowed $d$. Take any integer $m>100q^3$ and
$$
 a=m+d,\qquad b=2m+qd+1,\qquad c=qm-1 .
$$
Now $2a<b<3m$, so $b$ is primitive. For
$t m+i a+j b=(t+i+2j)m+i d+j(qd+1)$ with $t+i+2j\le q$,
the offset is less than $m-2$. Hence $c-1$ is a gap and the left
elements have $t+i+2j\le q-1$. Distinct pairs $(i,j)$ in this
range have distinct offsets, since $qd+1$ exceeds the full range
of $i d$ even out to $i+2j\le q$. Thus
$$
 L=\sum_{j=0}^{\lfloor(q-1)/2\rfloor}\binom{q-2j+1}{2}\ge13,
 \qquad D=\sum_{j=0}^{\lfloor q/2\rfloor}(q-2j+1).
$$
These give $E=1+\binom{\lceil q/2\rceil+1}{2}$ by summation.
Here $3L<c$ by $L\le q^3$. Also $3a<c+m$, $b<c+m-a$,
$(q-1)b\ge c$, and $c>400$. The gap count $c-L$ exceeds 100.
This demonstrates scope beyond the unconditional and conditional
enumerations and the listed sufficient conditions. For example,
$(6401,6407,12827,25603)$ gives $(L,D,E)=(13,9,4)$.
The script `check.py` directly generates the family for $4\le q\le32$
and all six gaps with $m=100q^3+1$. The proof uses neither a prior
enumeration nor any implication from the Wilf number.

An early attempt to use the linear envelopes alone failed. Even
$(13,19,21,51)$ has full row lengths $(4,3,2,1)$ and no omissions,
but (1) gives only $E\ge-9$ there. This illustrates the need for
exact counts in the remaining small-depth strips. To control short
prefixes at larger depths, the argument uses endpoint slacks and the
hexagon bound. Another obstacle was $b/a$ very near one, where coarse
rounding estimates are too weak. The skipped rows calculation handles
that case.

The result concerns exactly three left primitives. It does not address
more left primitives or claim publication priority.
