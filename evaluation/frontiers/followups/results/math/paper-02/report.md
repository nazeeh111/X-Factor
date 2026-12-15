# A restriction on the first collision

Take any instance in the question. Put $d=a-m$, $\rho=qm-c$, $A=(\rho+(q+1)d)/a$, $B=b/a$, $T=q+1-A$. Let $P_j=\max(0,\lceil T-jB\rceil)$ and
$$
F=\sum_{j\ge0}P_j\big(3(P_j-1)/2-q\big).
$$
If $A\le q/3-2$, negativity requires $F+\rho<0$. Furthermore all pairs $(i,j)$ of nonnegative integers with $i+Bj\le 2q/3-1-2A$ must have distinct residues of $ia+jb$ modulo $m$.

## Proof

Write $H=\langle m,a,b\rangle$. Each element of $H$ in $[c,c+m)$ is decomposable and conversely every decomposition in that interval uses only left elements. For each residue represented there choose the pair minimizing $ia+jb$ in this residue, breaking ties by $i$. These pairs form a downset $U$ since a superior representation for any divisor also improves the original pair. They lie in the full triangle $V$ given by $i+Bj<T$. Indeed $T=(c+m)/a$. Conversely each pair in the triangle yields a member of the interval by adding a nonnegative multiple of $m$. Thus $|U|=D$. Along the $m$-progression from the selected minimum there are
$$
h_{ij}=\left\lceil(c-ia-jb)/m\right\rceil
$$
left elements, possibly zero. They sum over $U$ to $L$. On a full row $h_{ij}\ge P_j-1-i$ by stepping backwards from the last nonnegative value. Use these lower weights in $E-\rho$.

If a pair $(u,v)\in V$ was omitted, set $s=u+Bv$. The downset lies in $i<u$ or $j<v$. Partition into horizontal lines for $j<v$ and vertical lines for $i<u,j\ge v$. Alternatively partition into vertical lines for $i<u$ and horizontal lines for $j<v,i\ge u$. The proportions of points on the second type of line in the respective partitions sum to at most one. Hence in the first partition that proportion is at most $u/s$ or in the other it is at most $Bv/s$. Here $s>0$ since $(0,0)$ was selected.

Measure coordinates by $i+Bj$. In the first partition the average starting coordinate of the first type, weighted by line length, is at most $(Bv-1)/2$ because the lengths are nonincreasing and $B\ge1$. The second type has mean start at most $Bv+(u-1)/2$. Consequently when its proportion is at most $u/s$ the total mean start is at most $(s-1)/2$. The same calculation with $u,Bv$ exchanged gives that bound for the other partition under its proportion condition. Empty types contribute nothing.

Every line ends at coordinate below $T$, so the mean coordinate on $U$ is below $(T+(s-1)/2)/2$. As $P_j-1-i\ge T-1-(i+Bj)$, the mean lower weight exceeds $(T-2-(s-1)/2)/2$. Thus $E<0$ implies $s>2T-3-4q/3=2q/3-1-2A$.

Omitted points of any row form a suffix. Its length $k$ satisfies $k-1<T-s$ for the first omitted coordinate $s$, so the mean lower weight there is $(k-1)/2<(q/3+2+A)/2$. The contribution of each such suffix to the lower estimate of $E-\rho$ is at most $-k(q/2-3-3A/2)$. Consequently a negative example with $A\le q/3-2$ must satisfy
$$
F+\rho+(q/2-3-3A/2)(|V|-D)<0.
$$
This proves the claimed restriction, including the case of no omission.

## An unbounded application

Choose odd $q=2k-1\ge9$, $1\le d\le6$, $m\ge100q^2$, $a=m+d$, $b=2a+1$, $c=qm$. All combinations below $c$ have residues at most $(q-1)(d+1)$ because the generators have residues $0,d,2d+1$ and cost at least one, one and two multiples of $m$ respectively. Thus $c-1$ is missing. The three indicated primitives are indecomposable, with $b$ strictly above twice $a$ and below $3m$. Here $A<1$ and $A+j/a<1$ for $0\le j\le k$, so the full rows have lengths $2k,2k-2,\ldots,2$. Summing gives $F=k(k+1)/2>0$.

For instance $(m,a,b,c)=(10000,10006,20013,90000)$ has $L=95$ from summing the triangular rows of representations with cost at most eight. They have distinct pair residues $6i+13j$ for $i+2j\le8$ since $j\le4$ and $13$ is coprime to $6$. It has $3L<c$, $3a<c+m$, $b<c+m-a$ and $(q-1)b>c$, beyond the stated prior ranges.

This reduction by itself leaves negative full-row sums unresolved. It deliberately underestimates the contribution of jumps along a row. The remaining argument must account for these or exclude the parameters producing those sums.

## A second estimate and a packing argument

Here and below assume $E<0$. Set $r=\rho/m$, $\alpha=a/m$, $Q=q+1-r=\alpha T$, $D_0=|V|$, $H_0=T^2/(2B)$. Apply the same partition argument in coordinates $s=\alpha(i+Bj)$ with cutoff $Q$ and weights $h_{ij}\ge Q-1-s$. The steps in either direction are at least one. Every omitted point now has
$$
s>2q/3-1-2r.
$$
This also holds outside the full triangle. At $(m,0)$ the residue is already represented by $(0,0)$, so $a>2q/3-3$. In particular $m>2q/3-9$.

Suppose $q\ge60$. Then $m\ge31$, $\alpha<1.2$ and $T>50$. On a suffix of omitted points the average actual weight is at most $(Q-s+\alpha)/2$, since $h\le Q-s$ pointwise and the endpoint has coordinate at least $Q-\alpha$. Therefore omitting this suffix raises the sum of $3h-q$ by at least $q/2-3-1.5(r+\alpha)>23.7$ per point.

Let $J_0=\lceil T/B\rceil$ be the number of nonempty full rows, $l_j=P_j-P_{j+1}$. For a full row the mean coordinate is the midpoint of its endpoints. The sum of final coordinates, each repeated according to the length of its row, plus the analogous sum for columns, is three times the sum of point coordinates. Indeed the two sums double the horizontal and vertical parts respectively and count the other part once. Each final coordinate is below $Q$. For the $l_j$ columns ending on row $j$, these final coordinates have spacing $\alpha$ and the repeated weight is $j+1$. Consequently on the full triangle
$$
\sum_V(3h-q)\ge(-2-r)D_0+\alpha\sum_{j=0}^{J_0-1}(j+1)\binom{l_j}2.
$$
By Cauchy and $\sum(j+1)l_j=D_0$, the last sum without $\alpha$ is at least
$$
D_0\left(\frac{D_0}{J_0(J_0+1)}-\frac12\right)
\ge \frac{D_0}{2}\left(\frac{BT}{T+2B}-1\right).
$$
Here $D_0\ge\sum_{j\ge0}(T-Bj)_+\ge H_0+T/2$, by the trapezoid inequality for a convex function. If $B\ge10$, the bound contradicts negativity. Also $23.7(D_0-D)<3D_0$ and hence $m\ge D>0.87 D_0$. Using $Am=\rho+dT$, we have proved
$$
q\ge60\quad\Longrightarrow\quad B<10,\qquad A<1+12B/(0.87T)<4.
$$

Now let $t$ be the least value of $i+Bj$ among *all* nonnegative pairs not chosen for $U$. Then
$$
m\ge 3t^2/(4B),\qquad D_0-D\ge (T-t)_+^2/(2B).
$$
For the first bound consider the open hexagon $|x|,|By|,|x+By|<t/2$ of area $3t^2/(4B)$. Its area cannot exceed $m$. Otherwise some translate would contain more than $m$ lattice points, since their average count over a unit square of translates equals its area by integration. Two points would have equal residues $xa+yb$ modulo $m$. Their nonzero difference has positive and negative parts each of cost below $t$, by the three strict inequalities applied to the difference with bound $t$. These parts would be distinct chosen pairs with equal residues. For the second bound, translate the nonnegative integer triangle of cutoff $T-t$ by a first omitted pair. It stays omitted by downward closure and has at least the corresponding area in points.

If $0<w\le q/2-3-1.5A$, these bounds and the first estimate yield the necessary conditions
$$
F<0,\qquad F+\rho+w(D_0-m)<0,\qquad
F-dT+\frac{1.5Aw}{w+1.5A}H_0<0.\tag{1}
$$
For the last inequality minimize $1.5A t^2+w(T-t)_+^2$ over $t\ge0$. For $w=0$ the necessary condition $F+\rho<0$ remains valid.

## Unrestricted large depths

I prove all six gaps for **every $q\ge230$**, with no bound on the conductor. Suppose otherwise. The preceding bounds imply first $T>227$ and then $A<2$ and $T>229$. Take $w=q/2-3-1.5A\ge109$. The coefficient of $AH_0$ in (1) is greater than $1.45$. Write
$$
G=F+A D_0=\sum_{P_j>0}\left(1.5P_j^2-(T+0.5)P_j\right).
$$
We have $D_0\le H_0+1.5T+B/8+1\le1.14H_0$, by summing $P_j\le T-Bj+1$ on positive rows. Thus either $F\ge0$ or
$$
G/H_0\ge 12B/T
$$
suffices to contradict (1).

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

For $0<\theta<1$ take $\delta=\min(\theta,1-\theta)$, and use $k=\lfloor1/\theta\rfloor$ when $\theta\le1/2$, otherwise $k=2$. Put $\mu=\delta(k-1)/2$. In any block of $h\le k$ consecutive terms, fractional parts on the circle have spacing at least $\delta$, since $k\delta\le1$. Thus the sum is between $\delta h(h-1)/2$ and $h-\delta h(h-1)/2$. Splitting into blocks of size $k$ and a remainder shows that any block of length $n$ has sum between $n\mu-\delta k^2/8$ and $n(1-\mu)+\delta k^2/8$. For $\theta\ge1$ use the trivial bound with $\mu=0$ and $\delta k^2=0$.

The positive weights $3x_j-T$ decrease from $2T$ and have sum at least $4H_0/3$ by integration. The negative magnitudes increase to at most $T$ and have sum at most $H_0/3+T$. By summing the block bounds against successive weight differences (prefixes on the positive side and suffixes on the negative side),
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
With $g(y)=(1-y)(1-3y)$, each summand before the factor $1/2$ is at most $T^2g(z_i/T)+4T+3$. To see this put $k_i=z_i+x-\epsilon$, $0<\epsilon\le1$, and expand. Let $S=T\theta/B$. When $K\ge1$ the sum $\sum g((i-x)/S)$ is convex in $1/S$ for $K-x\le S\le K+1-x$, so its maximum is at an endpoint. The two endpoint values equal
$$
\frac{h(h-1)(x-1/2)}{(h-x)^2}\quad (h=K,K+1)
$$
by summing squares, adding a zero term at the second endpoint. Thus the maximum is at most $\max(0,2x-1)$, also valid for $K=0$.

If $A<0.1$, then $n=0$. For $K\ge2$ both endpoint values are at most $-0.2$, exceeding the total rounding error in magnitude since $4(4/T+3/T^2)<0.071$. For $K=1$, $z_1/T\ge(1-x)/(2-x)>0.47$ gives $3k_1>N-1$. Thus $F\ge0$ in every case with $A<0.1$.

Otherwise $B<1.018$, $D_0/H_0<1.02$ and
$$
F/H_0+1.45A-12B/T
\ge -1.02n-1.018(\max(0,2x-1)+0.071)+1.45(n+x)-0.054>0.
$$
The last inequality follows separately for $x\le1/2$ and $x\ge1/2$ using $n+x\ge0.1$. This contradicts (1) and finishes the proof at large depths.
