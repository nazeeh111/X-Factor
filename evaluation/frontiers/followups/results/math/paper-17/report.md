# The Eliahou number with three left primitives and first gap at most six

**Theorem.** Let $S$ be a numerical semigroup with nonempty complement, multiplicity $m$, conductor $c$ and exactly three primitives $m<a<b$ below $c$. If $1\le a-m\le6$, then
$$
E=3L-qD+qm-c\ \ge\ 0,
$$
where $q=\lceil c/m\rceil$, $L=|S\cap[0,c)|$ and $D$ counts the distinct decomposable elements in $[c,c+m)$. This holds at every depth and conductor, with equality possible at every depth $q\ge2$ for each of the six gaps. No condition on the common divisors or on $c$ modulo $m$ is imposed.

This is a computer-assisted proof. The analytic part is a geometric estimate followed by bounds on fractional parts for $q\ge230$. For $2\le q\le229$, an exact partition of two real parameters reduces all multiplicities and conductors to finitely many integer intervals. The accompanying program checks those intervals. The proof does not require prior enumerations, including those through $c=200$, or any conjectural reductions.

The difficult case is when a sum over all pairs of generator coefficients is negative. If the first omitted pair has low cost, the remaining diagram has a favorable average. Otherwise the omitted pairs give a quantitative gain. A packing argument combines that gain with a lower bound on $m$, entering through the identity $qm-c=Am-dT$ below.

## 1. The first omitted pair

For a semigroup as in the theorem put $d=a-m$, $\rho=qm-c\in[0,m)$, $A=(\rho+(q+1)d)/a$, $B=b/a$, $T=q+1-A$. Let $P_j=\max(0,\lceil T-jB\rceil)$ and
$$
F=\sum_{j\ge0}P_j\big(3(P_j-1)/2-q\big).
$$
Assume $E<0$. If $A\le q/3-2$, we must have $F+\rho<0$. Furthermore all pairs $(i,j)$ of nonnegative integers with $i+Bj\le 2q/3-1-2A$ must have distinct residues of $ia+jb$ modulo $m$.

### Proof of the restriction

Write $H=\langle m,a,b\rangle$. By induction on the elements below $c$, $S$ and $H$ agree there. Every element of $H$ in $[c,c+m)$ is decomposable because it exceeds all three generators. Conversely every decomposition in that interval uses only left elements, since each summand is at least $m$. Thus $D=|H\cap[c,c+m)|$. For each residue represented there choose the pair minimizing $ia+jb$ in this residue, breaking ties by $i$. These pairs form a downset $U$, meaning that decreasing either coefficient to any nonnegative integer preserves membership. Indeed a representation improving a smaller pair in weight, or in the tie break, would also improve the original after adding back the difference. They lie in the full triangle $V$ given by $i+Bj<T$. Indeed $T=(c+m)/a$. Conversely each pair in the triangle yields a member of the interval by adding a nonnegative multiple of $m$. Thus $|U|=D$. Along the $m$-progression from the selected minimum there are
$$
h_{ij}=\left\lceil(c-ia-jb)/m\right\rceil
$$
left elements, possibly zero. They sum over $U$ to $L$. On a full row $h_{ij}\ge P_j-1-i$ by stepping backwards from the last nonnegative value. Each step increases $h$ by at least one because $a>m$. In particular, writing $h^*_{ij}=P_j-1-i$ on $V$, we have
$$
E-\rho\ge\sum_U(3h^*_{ij}-q),\qquad F=\sum_V(3h^*_{ij}-q).
$$

If a pair $(u,v)\in V$ was omitted, set $s=u+Bv$. The downset lies in the union of $i<u$ and $j<v$. Partition into horizontal lines for $j<v$ and vertical lines for $i<u,j\ge v$. Alternatively partition into vertical lines for $i<u$ and horizontal lines for $j<v,i\ge u$. The proportions of points on the second type of line in the respective partitions sum to at most one, since $i<u,j\ge v$ and $i\ge u,j<v$ are disjoint. Hence in the first partition that proportion is at most $u/s$ or in the other it is at most $Bv/s$. Here $s>0$ since $(0,0)$ was selected.

Measure coordinates by $i+Bj$. In the first partition the average starting coordinate of the first type, weighted by line length, is at most $B(v-1)/2\le(Bv-1)/2$. Indeed the lengths are nonincreasing, so pairing indices $j$ and $v-1-j$ puts at least half the weight of each pair on the smaller starting coordinate. The second type has mean start at most $Bv+(u-1)/2$. Consequently when its proportion is at most $u/s$ the total mean start is at most $(Bv-1)/2+(u/s)(s/2)=(s-1)/2$. The other partition has respective bounds $(u-1)/2$ and $u+(Bv-1)/2$ which give the same result when the second proportion is at most $Bv/s$. Empty types contribute nothing.

On each line the coordinates form an arithmetic progression. Every line ends at coordinate below $T$, so the mean coordinate on $U$ is below $(T+(s-1)/2)/2$. As $P_j-1-i\ge T-1-(i+Bj)$, the mean lower weight exceeds $(T-2-(s-1)/2)/2$. This mean must be below $q/3$ since $E<0$ and $\rho\ge0$. Hence $s>2T-3-4q/3=2q/3-1-2A$.

Omitted points of any row form a suffix. Its length $k$ satisfies $k-1<T-s$ for the first omitted coordinate $s$, so the mean lower weight there is $(k-1)/2<(q/3+2+A)/2$. The contribution of each such suffix to the lower estimate of $E-\rho$ is at most $-k(q/2-3-3A/2)$. Consequently a negative example with $A\le q/3-2$ must satisfy
$$
F+\rho+(q/2-3-3A/2)(|V|-D)<0.
$$
This proves the restriction, since the pairs below the stated threshold all lie in $U$ and have distinct residues. The inequality also covers the case $U=V$.

## 2. A second estimate and a packing argument

Here and below assume $E<0$. Set $r=\rho/m$, $\alpha=a/m$, $Q=q+1-r=\alpha T$, $D_0=|V|$, $H_0=T^2/(2B)$. Apply the same partition argument in coordinates $s=\alpha(i+Bj)$ with cutoff $Q$ and weights $h_{ij}\ge Q-1-s$. The steps in either direction are at least one. The two partition proportions are compared with $\alpha u/s$ and $\alpha Bv/s$, so the same mean-start bound $(s-1)/2$ holds. Every omitted point now has
$$
s>2q/3-1-2r.
$$
This also holds outside the full triangle. At $(m,0)$ the residue is already represented by $(0,0)$, so $a>2q/3-3$. In particular $m>2q/3-9$.

Suppose $q\ge60$. Then $m\ge31$, $\alpha<1.2$ and $T>50$. On a suffix of omitted points starting at coordinate $s$ the average actual weight is at most $(Q-s+\alpha)/2$, since $h\le Q-s$ pointwise and the endpoint has coordinate at least $Q-\alpha$. Therefore omitting this suffix raises the sum of $3h-q$ by at least $q/2-3-1.5(r+\alpha)>23.7$ per point.

Let $J_0=\lceil T/B\rceil$ be the number of nonempty full rows, $l_j=P_j-P_{j+1}$. For a full row the mean coordinate is the midpoint of its endpoints. The sum of final coordinates, each repeated according to the length of its row, plus the analogous sum for columns, is three times the sum of point coordinates. Indeed the two sums double the horizontal and vertical parts respectively and count the other part once. Each final coordinate is below $Q$. For the $l_j$ columns ending on row $j$, these final coordinates have spacing $\alpha$ and the repeated weight is $j+1$. Their deficits from $Q$ therefore total at least $\alpha(j+1)\binom{l_j}2$. Since $h\ge Q-1-s$, on the full triangle
$$
\sum_V(3h-q)\ge(-2-r)D_0+\alpha\sum_{j=0}^{J_0-1}(j+1)\binom{l_j}2.
$$
By Cauchy and $\sum(j+1)l_j=D_0$, the last sum without $\alpha$ is at least
$$
D_0\left(\frac{D_0}{J_0(J_0+1)}-\frac12\right)
\ge \frac{D_0}{2}\left(\frac{BT}{T+2B}-1\right).
$$
Here $D_0\ge\sum_{j\ge0}(T-Bj)_+\ge H_0+T/2$, by the trapezoid inequality for a convex function. In the last step we also used $J_0\le T/B+1$. If $B\ge10$, then $BT/(T+2B)>50/7$, so the bound on the full sum is positive, contradicting negativity. Also $23.7(D_0-D)<3D_0$ and hence $m\ge D>0.87 D_0$. Using $Am=\rho+dT$, we have proved
$$
q\ge60\quad\Longrightarrow\quad B<10,\qquad A<1+12B/(0.87T)<4.
$$

Return to arbitrary $q$ and the unscaled coordinate $i+Bj$. Let $t$ be the least value of $i+Bj$ among *all* nonnegative pairs not chosen for $U$. Then
$$
m\ge 3t^2/(4B),\qquad D_0-D\ge (T-t)_+^2/(2B).
$$
For the first bound consider the open hexagon $|x|,|By|,|x+By|<t/2$ of area $3t^2/(4B)$. Its area cannot exceed $m$. Otherwise some translate would contain more than $m$ lattice points, since their average count over a unit square of translates equals its area by integration. Two points would have equal residues $xa+yb$ modulo $m$. Their nonzero difference has positive and negative parts each of cost below $t$, by the three strict inequalities applied to the difference with bound $t$. These parts would be distinct chosen pairs with equal residues. For the second bound when $t<T$, translate the nonnegative integer triangle of cutoff $T-t$ by a first omitted pair. It stays omitted by downward closure and has at least the corresponding area in points, since the unit squares based at those points cover the continuous triangle. For $t\ge T$ the bound is trivial.

If $0<w\le q/2-3-1.5A$, these bounds and the first estimate yield the necessary conditions
$$
F<0,\qquad F+\rho+w(D_0-m)<0,\qquad
F-dT+\frac{1.5Aw}{w+1.5A}H_0<0.\tag{1}
$$
Indeed $E\ge F+\rho+w(D_0-D)$, with $D\le m$. For the last inequality use
$$
\rho+w(D_0-D)\ge -dT+\frac{1.5A t^2+w(T-t)_+^2}{2B},
$$
where the quadratic expression takes its least value at $t=wT/(w+1.5A)$. When $0=w\le q/2-3-1.5A$ the necessary condition $F+\rho<0$ remains valid.

## 3. Unrestricted large depths

Assume a negative example at **depth $q\ge230$**. From $A<4$ we get $T>227$. Substituting this in the bound on $A$ at the end of the full triangle estimate gives $A<2$, hence $T>229$. Take $w=q/2-3-1.5A\ge109$. The coefficient of $AH_0$ in (1) is greater than $1.45$. Write
$$
G=F+A D_0=\sum_{P_j>0}\left(1.5P_j^2-(T+0.5)P_j\right).
$$
We have $D_0\le H_0+1.5T+B/8+1\le1.14H_0$, by summing $P_j\le T-Bj+1$ on positive rows. Thus either $F\ge0$ or
$$
G/H_0\ge 12B/T
$$
suffices to contradict (1). Indeed $12BH_0/T=6T\ge dT$ and $1.45AH_0\ge AD_0$.

### Slopes with $\theta=B-1\ge4/T$

Write $x_j=T-Bj>0$, $u_j=P_j-x_j=\{A+j\theta\}$, taking fractional parts in $[0,1)$. We need the following elementary bound
$$
G/H_0\ge \theta/2-C+
 H_0^{-1}\sum_j (3x_j-T)u_j,
\quad
C=\frac{B^2}{4T}+\frac{B^2+B^3}{8T^2}+\frac{1+B/T}{12T}.
$$
Indeed $1.5u^2-0.5u\ge-1/24$. For $z=\{T/B\}$, direct summation gives
$$
\sum x_j=H_0+T/2+Bz(1-z)/2,\quad
\sum x_j^2=T^3/(3B)+T^2/2+BT/6-B^2 z(z-1/2)(z-1)/3.
$$
Substituting gives the displayed bound using $z(1-z)\le1/4$, $|z(z-1/2)(z-1)|\le1/8$ and discarding a nonnegative $\theta T/4$.

For $0<\theta<1$ take $\delta=\min(\theta,1-\theta)$, and use $k=\lfloor1/\theta\rfloor$ when $\theta\le1/2$, otherwise $k=2$. Put $\mu=\delta(k-1)/2$. In any block of $h\le k$ consecutive terms, fractional parts on the circle have spacing at least $\delta$, since $k\delta\le1$. Thus the sum is between $\delta h(h-1)/2$ and $h-\delta h(h-1)/2$. Split a longer block of length $n$ into blocks of size $k$ and a remainder $h<k$. The error from the remainder is at most $\delta h(k-h)/2\le\delta k^2/8$, so the sum is between $n\mu-\delta k^2/8$ and $n(1-\mu)+\delta k^2/8$. For $\theta\ge1$ use the trivial bound with $\mu=0$ and $\delta k^2=0$.

The positive weights $3x_j-T$ decrease from $2T$ and have sum at least $4H_0/3$ by integration. The negative magnitudes increase to at most $T$ and have sum at most $H_0/3+T$. For nonincreasing positive coefficients $v_j$, summing prefix bounds against differences $v_j-v_{j+1}$ (with a final zero appended) yields
$$
\sum v_j u_j\ge \mu\sum v_j-v_0\delta k^2/8.
$$
Apply this to the positive part of $3x_j-T$. Use the upper bound analogously in reverse order on the negative magnitudes. The two errors together are at most $3T\delta k^2/8$, giving
$$
G/H_0\ge \theta/2-1/3+5\mu/3-C
-\frac{2B}{T}\left(1-\mu+3\delta k^2/8\right).\tag{2}
$$

For clarity, here are bounds showing (2) exceeds $12B/T$. The first three terms are called the main term. In the estimates replace $T$ in the errors by $229$ unless $k$ is itself bounded using $T$.
* For $\theta\ge1$, the main term is $B/2-5/6\ge B/12$, and $C+14B/T<B/12$ for $2\le B<10$.
* For $1/2<\theta<1$, the main term is $1/2-\theta/3\ge1/6$. For $1/3<\theta\le1/2$ it is at least $1/9$. In both cases $\delta k^2\le2$. The errors including $12B/T$ total at most $C+15.5B/T$, below $1/6$ at $B=2$ and below $1/9$ at $B=1.5$.
* For $k\ge3$ the main term is at least $(3k-4)/(6(k+1))$. If $3\le k\le7$, use $B\le4/3$ and $\delta k^2\le7$, giving errors including $12B/T$ below $0.12$, versus at least $5/24$. If $k\ge8$, use $B\le9/8$ and $\delta k^2\le k\le T/4$. The errors including $12B/T$ are at most $C+14B/T+3B/16<0.29$, versus at least $20/54$.

### Slopes with $0<\theta<4/T$

Write $n=\lfloor A\rfloor$, $x=A-n$, $N=q+1-n=T+x$. The positive row lengths are $N-j-\lfloor x+j\theta\rfloor$. Starting from $N,N-1,\ldots,1$, the missing lengths are $N-k_i$ with
$$
z_i=(i-x)B/\theta,\qquad k_i=\lceil z_i+x\rceil-1,
\qquad 1\le i\le K=\lfloor x+T\theta/B\rfloor\le4.
$$
Indeed the $i$th increase of the floor is at $j=\lceil(i-x)/\theta\rceil$, skipping index $j+i-1$, included exactly when $z_i\le T$. Summing the complete sequence and subtracting the skipped contributions gives
$$
F=-nD_0-\frac12\sum_{i=1}^K (N-k_i)(N-1-3k_i).
$$
With $g(y)=(1-y)(1-3y)$, each summand before the factor $1/2$ is at most $T^2g(z_i/T)+4T+3$. To see this put $k_i=z_i+x-\epsilon$, $0<\epsilon\le1$. The difference from $T^2g(z_i/T)$ is $\epsilon(4T-6z_i)+3\epsilon^2-(1+2x)(T-z_i+\epsilon)\le4T+3$. Let $S=T\theta/B$. When $K\ge1$ the sum $\sum g((i-x)/S)$ is convex in $1/S$ for $K-x\le S\le K+1-x$, so its maximum is at an endpoint. The two endpoint values equal
$$
\frac{h(h-1)(x-1/2)}{(h-x)^2}\quad (h=K,K+1)
$$
by summing squares, adding a zero term at the second endpoint. For $h=1$ the value is zero, and for $h\ge2$ the factor $h(h-1)/(h-x)^2$ lies between $1/2$ and $2$. Thus the maximum is at most $\max(0,2x-1)$, also valid for $K=0$.

If $A<0.1$, then $n=0$. For $K\ge2$ both endpoint values are at most $-0.2$, exceeding the total rounding error in magnitude since $4(4/T+3/T^2)<0.071$. For $K=1$, $z_1/T\ge(1-x)/(2-x)>0.47$ gives $3k_1>N-1$. Thus $F\ge0$ in every case with $A<0.1$.

Otherwise $B<1.018$, $D_0/H_0<1.02$ and
$$
F/H_0+1.45A-12B/T
\ge -1.02n-1.018(\max(0,2x-1)+0.071)+1.45(n+x)-0.054>0.
$$
The right hand side is piecewise linear in $x$. Its infimum for $n=0$ is at $x=0.1$ or the limit $x\to1$, and for $n=1$ at $x=0$ or the limit $x\to1$. All four values are positive. This contradicts (1) and finishes the proof at large depths.

## 4. Exact finite reduction for depths 2 through 229

Since $m<c$ and the complement is nonempty we have $q\ge2$ and $m\ge2$. This section specifies the entire finite argument used in `evidence/finite.cpp`. All divisions in mathematical bounds are rational. The code uses integer arithmetic throughout.

### 4.1. A finite list of row patterns

Fix $q$. Set
$$
M=\max(2,\lfloor2q/3\rfloor-8).
$$
A counterexample requires $m\ge M$ by Section 2. Write
$$
A=n+x,\quad B=k+y,\qquad 0\le x,y<1,\qquad N=q+1-n.
$$
For $q<60$ take $0\le n\le 1+\lfloor6q/(M+6)\rfloor$ because $A<1+qd/(m+d)$, and $1\le k\le q-1$ because $b<c\le qm$. For $q\ge60$ use $0\le n\le3$, $1\le k\le9$ by Section 2. Also $T=N-x>B$, so $J=\lfloor(N-1)/k\rfloor\ge1$. The full row lengths are
$$
P_j=\max(0,N-kj-\lfloor x+jy\rfloor),\quad 0\le j\le J,
$$
with all later rows empty.

For any realization let $e_j=\lfloor x+jy\rfloor$ including $e_0=0$. Keep these floors fixed while increasing $y$. In the rest of Section 4 the letters $r,s$ will be integer indices. The feasible $x$ at a given $y$ range from the maximum of $e_j-jy$ inclusive to the minimum of $e_j+1-jy$ exclusive. Both endpoints are nonincreasing continuous functions. Let $y_*$ be the supremum of feasible $y$ up to 1 and let $x_*$ be the lower endpoint there. Then $y_*>y$ and $0\le x_*\le x<1$. If $y_*<1$ the two endpoints meet. Their two supporting lines have different indices, so $y_*=r/s$ in lowest terms with $1\le s\le J$, $1\le r\le s$, and $x_*=t/s$ for $0\le t<s$. When $y_*=1$, $x_*=0$ since it is integral, and we use $r=s=1$.

At this vertex, indices with $x_*+jy_*$ integral tie. Each has $e_j=x_*+jy_*$ (lower endpoint) or $e_j=x_*+jy_*-1$ (upper endpoint). Among the tied indices in increasing order all lower choices precede all upper choices. Indeed if $i$ is a lower choice and $j$ an upper choice then
$$
x_*+i(y_*-y)\le x < x_*+j(y_*-y),
$$
so $i<j$. There is at least one lower choice, and at least one upper choice unless $s=1$. Untied indices have the unique floor at the vertex. This proves coverage even if the original parameters are on a floor boundary.

The function `region` enumerates every such split. For a fixed $r/s$, at $x$ just below zero the formal lengths are $N-kj-\lceil jr/s\rceil+1$, clipped at zero. Increase $x$ through $t/s$ for $t=0,\ldots,s-1$. At the unique threshold of each $j$, where $t+jr\equiv0\pmod s$, decrease that row length by one if still positive. Ties are visited in increasing $j$, evaluating after each decrease or zero-length visit, omitting the final split at a tie unless $s=1$. This changes the full sum $F$ by subtracting $3p-q$ on a decrease to $p$. The number $D_0$ decreases by one as well. A pattern can be visited more than once, which is harmless.

### 4.2. Bounds in one pattern

Define $w_2=q-6-3(n+1)$. This is twice a lower bound on the omission coefficient. For $w_2\ge0$ put $f=F$, using $w=w_2/2$ in Section 2. For $w_2<0$ use the minimum $f$ of the lower sum on any downset of the diagram, including the empty downset. If row $j$ is restricted to $z$ points its sum is
$$
g_j(z)=z(6P_j-3z-3-2q)/2.
$$
In reverse row order compute $f_j(h)=\min_{0\le z\le\min(h,P_j)}(g_j(z)+f_{j+1}(z))$, starting with $f_{J+1}=0$ and taking $f=f_0(q+1)$. This is `least_sum`. Nonincreasing row lengths are exactly the downset condition, so this estimate also holds when the omission coefficient is negative.

In either case $f+\rho<0$ is necessary. At each split put
$$
u=ns+t,\quad v=ks+r,\quad Z=(q+1)s-u.
$$
We have $A\ge u/s$, $B\le v/s$, $N-1<T\le Z/s$ and $\rho=Am-dT\ge (um-dZ)/s$.

* Discard $f\ge0$. The program fails if $u=0$ ever occurs with $f<0$.
* For $w_2>0$, (1) requires
$$
\frac{3uw_2(N-1)^2 s^2}{4v(w_2s+3u)}<dZ-fs.
$$
Indeed the positive packing term in (1) increases with $A$ at fixed $T,B,w$ and with $T$ at fixed $A,B,w$. Use their lower bounds and the upper bound for $B$, then multiply by $s$. It is safe to try $d=6$ first to discard all gaps at once if this fails.
* Since $\rho<-f$ and $\rho<m$, require
$$
m\le\left\lfloor\frac{dZ-fs-1}{u}\right\rfloor,
\qquad m\le\left\lfloor\frac{dZ-1}{u-s}\right\rfloor\text{ when }u>s.
$$
Use $m\ge M$ and for $w_2>0$ also $m\ge D_0+\lceil2f/w_2\rceil$ by (1). This last bound may retain equality unnecessarily.
* For efficiency split $y$ into 32 equal intervals indexed by $z=\lfloor32y\rfloor$. Since $y\le r/s$ and $hy>N-kh-P_h-1$ for $1\le h\le J$, retain every index from
$$
\max\left(0,\max_{1\le h\le J}\left\lfloor32(N-kh-P_h-1)/h\right\rfloor\right)
\quad\text{through}\quad
\min(31,\lfloor32r/s\rfloor).
$$
Truncating negative quotients toward zero in the lower bound has no effect after the maximum with zero.

For each $(q,n,k,d,z)$ take the enclosing interval of all surviving multiplicity intervals. Filling any holes only adds cases. For every $m$ in it take $a=m+d$ and every integer $b>a$ with $k+z/32\le b/a<k+(z+1)/32$. Take all integers $0\le\rho<m$ with
$$
na\le\rho+(q+1)d<(n+1)a,\qquad c=qm-\rho>b.
$$
Thus actual tuples have a unique $q,n,k,d,z$ and are never counted twice. No upper limit on $c$ was used.

### 4.3. Exact values and controls

For a fixed $q,m,a,b$ the above $\rho$ form an interval. Reject if $a\equiv0\pmod m$ or $b\in\langle m,a\rangle$, the exact primitive exclusions given the ordering. At its first $\rho$ compute the minimum $w_h$ of $ia+jb$ for each residue $h$ below $c+m$ by looping over nonnegative $j,i$ until the cutoff. Use the cutoff as a sentinel for empty residues. The initial $D$ is the number of occupied residues and
$$
L=\sum_{\text{occupied }h}\left(q-\left\lfloor(\rho+w_h)/m\right\rfloor\right).
$$
When $\rho$ increases by one, $c$ decreases by one. In residue $m-1-\rho$ of the old $c-1$, a minimum at most $c-1$ rules out the old conductor and decreases $L$ by one. In that case $D$ is unchanged since both exchanged interval endpoints belong to the monoid. A minimum equal to $c-1+m$ decreases $D$ by one and all other cases leave both counts unchanged. The cutoff sentinel is strictly above each tested endpoint. For every valid conductor the program checks $3L-qD+\rho$ directly.

All finite calculations fit the indicated types. For example $s,J\le229$, $v\le458$, $u<1000$ (for $q<60$, $n\le13$), $D_0\le230\cdot231/2$ and $|f|\le229D_0$ when $f<0$. In the packing comparison both cross products are below $2\cdot10^{17}$ using signed 64-bit integers. The signed 32-bit row sums and indices fit as well. The multiplicity guard at 10000 is a failure exit, never a truncation of the enumeration.

### 4.4. Outcome

The exact check visits 336,173,180 threshold splits for depths 2 through 229. There are 1,299,443 surviving split and gap combinations before the intervals are merged. No such combination remains for $60\le q\le229$. For smaller depths the largest multiplicity in the retained ranges is 1,304. The check processes 4,625,178 nonempty intervals in $\rho$ containing 411,952,155 ordered inputs. It rejects 12,930,002 for nonprimitive generators and a further 241,505,004 because $c-1$ is present. Among the 157,517,149 admissible inputs left for exact evaluation the largest conductor is 57,646 and the least $E$ is **zero**, for example at $(7,11,12,18)$ with $L=5,D=6$. These counts refer to the retained ranges. All other inputs in these depths have been excluded as potential counterexamples by the bounds above.

| $d$ | Admissible inputs in the retained ranges | All admissible inputs through $c=80$ |
|---:|---:|---:|
| 1 | 33,438 | 35,061 |
| 2 | 920,537 | 34,713 |
| 3 | 3,618,522 | 33,909 |
| 4 | 13,969,817 | 33,296 |
| 5 | 31,702,275 | 31,753 |
| 6 | 107,272,560 | 30,915 |

Together with Section 3 this excludes $E<0$ for all six gaps.

## 5. Reproduction and checks

In a fresh directory containing the supplied `evidence/`, use C++17 with 32-bit `int` and 64-bit `long long`. The optional audit and independent census use compiler bit-count builtins, available with GCC and Clang. The last, optional arithmetic check uses only the Python 3 standard library.

```sh
c++ -O3 -std=c++17 evidence/finite.cpp -o finite
./finite > finite.log
diff evidence/finite.log finite.log

c++ -O3 -std=c++17 -DAUDIT evidence/finite.cpp -o audit
./audit > audit.log
diff evidence/finite.log audit.log

c++ -O3 -std=c++17 evidence/small.cpp -o small
./small > small.log
diff evidence/small.log small.log

c++ -O3 -std=c++17 evidence/census.cpp -o census
./census > census.log
diff evidence/census.log census.log

python3 -B -S evidence/estimates.py
```

The main log is cumulative by depth. The witness columns at the end of each line give $m,a,b,c,E$ for a smallest value seen so far. A failed assertion, unexpected parameter range or negative $E$ in the target domain gives a nonzero exit.

* The optional audit in `audit.hpp` traverses each set of thresholds in reverse, using the modular inverse of $r$ modulo $s$ to find tied rows. It checks the split visits one by one and compares the full size and the lower sum via first and second moments of row lengths. For $q<60$ it also rebuilds every individual length directly at each split, using $\lfloor(t+hr-\mathbf1_{h>j})/s\rfloor$ for the floor on row $h$ immediately after tie index $j$. The clipping of empty rows matters. A preliminary bound calculation that allowed negative formal row lengths was discarded.
* The audit checks all retained intervals by a different value calculation. It tabulates membership $H(0)=1$ and $H(t)=H(t-m)\lor H(t-a)\lor H(t-b)$ with negative entries zero, in blocks of 64 when the offsets permit it. Primitive and conductor validity are tested from this table. Prefix population counts give $L$ and $L+D$ independently of the residue and sliding computations. Both implementations use the same bounds selecting the intervals.
* The separate `small.cpp` test bypasses those bounds entirely. It enumerates $2\le m<a<b<c\le80$ with $1\le a-m\le6$, and compares every input against the residue sweep over all depths allowed by the inequalities. The reference calculation in `literal.hpp` forms the left monoid by adding generators one at a time, checks $c-1$, adjoins the entire right interval, and explicitly marks sums of all positive pairs, including equal terms. The primitive list, $L,D$ and $E$ follow directly. The two routes agree on all 414,071 ordered inputs, of which 199,647 are admissible. The controls include a decomposable $a$, a decomposable $b$, a generated $c-1$, and the given gap-seven example $(19,26,27,90)$, which returns $L=23,D=15,E=-1$.

The optional `estimates.py` checks the numerical margins in Sections 2 and 3 with exact rational arithmetic. It also tests 630 rational diagrams including exact floor transitions and nearby slopes. The uniform estimates in Section 3 rest on the inequalities proved there, independently of this sample.

### Independent census through conductor 2,048

The proof above does not need this census. It checks the result on a large unfiltered range, including the interval 201 through 400. The file `census.cpp` loops over $1\le d\le6$, $2\le m\le2048-d-2$, $a=m+d$ and $a<b<2048$. These are exactly the choices that can have $b<c\le2048$. For every such triple it considers all $c$ from $b+1$ to $2048$.

Start a bit table at $\{0\}$ on the integers from 0 through 4095. For each generator $g$ in increasing order, reject if the new generator was already reachable. Otherwise replace the table by its union with its translate successively by $g,2g,4g,\ldots$ while the shift is below 4096. Each step runs from high words to low. Binary expansion shows that this produces all multiples needed, so the final table is $H$ through the full required range. There can be no effect from larger nonnegative sums.

After the primitive tests, a zero at position $i\in[b,2047]$ gives a valid $c=i+1$. Prefix counts at $c,c+m$ give $L,L+D$. On a run of consecutive zeros, $q$ stays constant because every multiple of $m$ is in $H$. From one conductor to the next on the same run, $L$ is constant, $D$ cannot decrease, and $qm-c$ drops by one. Hence $E$ decreases strictly. The check counts every zero and evaluates the minimum on each run at its right endpoint, including runs cut off at position 2047. A zero minimum counts exactly one equality case once negativity has been excluded. The program identifies both endpoints of each run by checking the neighboring bits, treating position 2048 as a stopping boundary. The program checks the counts against the start and end differences and compares every input through $c=80$ with the literal positive-pair calculation.

The census covers 8,520,930,095 ordered inputs. It rejects 512,160,714 for the primitive conditions and 664,264,772 further inputs for the conductor condition. All 7,344,504,609 admissible inputs have $E\ge0$ by 331,128,823 run minima, with 2,307,601 cases of equality. Of the admissible inputs, 4,644,143 have $c\le200$ and 44,224,199 have $c\le400$. Exactly 11,199,408 have $c=2048$. The following counts include noncoprime triples and arbitrary conductor residues.

| $d$ | Admissible through 2,048 | $E=0$ | Largest $q$ attained through 2,048 |
|---:|---:|---:|---:|
| 1 | 1,219,555,936 | 395,483 | 44 |
| 2 | 1,223,203,060 | 387,924 | 512 |
| 3 | 1,223,413,770 | 385,999 | 342 |
| 4 | 1,227,097,414 | 381,231 | 342 |
| 5 | 1,222,395,147 | 382,923 | 205 |
| 6 | 1,228,839,282 | 374,041 | 512 |

## 6. Attainment and scope

For fixed gap $d$, every $c\ge2d+6$ is attainable. Take $m=\lceil c/2\rceil$, $a=m+d$, $b=a+1\le c-2$. All sums of positive elements are at least $c$, so the three generators are precisely the left primitives and $c-1$ is missing. Below this sufficient threshold the complete small check gives no further conductors for $d=1,2$, and gives the following additional conductors for the other gaps.

| $d$ | Attainable $c<2d+6$ |
|---:|---|
| 3 | 11 |
| 4 | 13 |
| 5 | 12, 15 |
| 6 | 14, 15, 16, 17 |

For equality at arbitrary depth $q\ge2$ put $e=qd+1$, choose $m>qe+1$, set $a=m+d,b=m+e$ and $c=qm$. Both $a,b$ are below $2m$ and all residues $id+je$ for $i+j\le q$ are distinct and below $m-1$, since $e>qd$. This proves the conductor condition and gives the full diagram $i+j\le q$ with $h_{ij}=q-i-j$. Consequently $D=(q+1)(q+2)/2$, $L=qD/3$ and $E=0$. This equality family fits the supplied prior result for $(q-1)b<c$ when $q\ge4$.

For a family reaching beyond the listed sufficient conditions, choose odd $q=2k-1\ge9$, $1\le d\le6$, $m\ge100q^2$, $a=m+d$, $b=2a+1$, $c=qm$. All combinations below $c$ have residues at most $(q-1)(d+1)$ because the generators have residues $0,d,2d+1$ and cost at least one, one and two multiples of $m$ respectively. Thus $c-1$ is missing. The three indicated primitives are indecomposable, with $b$ strictly above twice $a$ and below $3m$. Here $A<1$ and $A+j/a<1$ for $0\le j\le k$, so the full rows have lengths $2k,2k-2,\ldots,2$. Summing gives $F=k(k+1)/2>0$.

Here $A\le q/3-2$, so Section 1 applies. For instance $(m,a,b,c)=(10000,10006,20013,90000)$ has $L=95$ from summing the triangular rows of representations with cost at most eight. They have distinct pair residues $6i+13j$ for $i+2j\le8$ since $j\le4$ and $13$ is coprime to $6$. It has $3L<c$, $3a<c+m$, $b<c+m-a$ and $(q-1)b>c$, beyond the stated prior ranges.

An example with both a common factor and a conductor off the multiplicity grid is $(200,206,414,1798)$. It has $q=9$, $\rho=2$. The generator $414$ lies above $2a$ and below $3m$, and $1797$ is odd. The literal and residue checks both give $L=92$, $D=26$, $E=44$.

The conclusion concerns exactly three left primitives. The gap-seven control shows that six is the sharp uniform upper bound on the gap. The argument works directly with the Eliahou number. No claim of publication priority is intended.
