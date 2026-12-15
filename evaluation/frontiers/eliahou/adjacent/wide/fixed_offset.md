# Post-inspection result. A finite reduction for any fixed residue

This is a separate computer-assisted argument developed after reading the supplied two artifacts. It combines their wrapping-prefix observation with the independent coordinate bounds in independent.md. The packet's proof through offset 6 stands entirely on its own.

**Claim verified by this reduction.** Suppose the left primitives are precisely $m,m+1,a,b$ in this order. Then
$$\min(a\bmod m,b\bmod m)\le12\quad\Longrightarrow\quad E\ge0.$$
There is no upper bound on $m,c,b$ or restriction on $\rho$ in the claim. The part $a=m+k,\ 2\le k\le12$ follows since $a\ge2m$ was already settled. The residue formulation also includes a generator $b=2m+k$ with $a$ otherwise unrestricted. This proof does not settle all residues. It involves finite executable checks, without proof-assistant verification or a priority claim.

## The finite list attached to each fixed offset

Assume $E<0$. The independent paired-row bound implies $a<2m$ and $b<3m$. The lexicographic order in that proof may be replaced by the packet's order $(W,\delta,\text{exponents})$, since all keys are additive under attaching a common word. Let $u=m+1$, choose one remaining generator $v=H m+k$ with $H\in\{1,2\}, 0<k<m$, and call the other $g$. The two cases to check are

- $H=1$, $v=a$, $m+k<g<3m$,
- $H=2$, $v=b$, $m+1<g<2m$.

If $b<2m$ then $a$ has the smaller residue. If $b>2m$ either of these cases can capture the smaller one. A primitive cannot be divisible by $m$ other than $m$ itself.

By (1) of independent.md, a negative example has a mixed carry. Take a selected word containing such a carry, put all $j$ occurrences of $g$ first, then the $v$ occurrences, then copies of $u$. No $u$ step can wrap, since residue zero is already occupied. The mixed carry means that the $v$ part produces at least one wrap. Take the prefix through any such step, consisting of $t\ge1$ copies of $v$ and all $j\ge1$ copies of $g$. If $d_g=g\bmod m$ and $N=\lfloor(tk+jd_g)/m\rfloor$, we have $N\ge1$ and
$$tv+jg=(Ht+p)m+r,\qquad p=j\lfloor g/m\rfloor+N\ge j+1,\qquad 0\le r<k.$$
The prefix is selected by downward closure. The competitor $ru$ has raw sum $r$ instead of $Nm+r$. It wins every weight tie. Consequently
$$Ht+p<r<k,\qquad d=tk-r>0,\qquad g=(pm-d)/j.$$
In particular the pure word $ru$ is excluded by a cheaper representative. The short-coordinate result in independent.md now gives $q\le Q:=2r+2$. The prefix lies below $c+m$, hence
$$c\ge (Ht+p-1)m+r+1.$$

For fixed $H,k$ this leaves the finite indices
$$H+3\le r<k,\qquad 1\le t\le\lfloor(r-3)/H\rfloor,\qquad 2\le p\le r-Ht-1,\qquad 1\le j<p.$$
No index exists for $k\le H+3$. The computation freely overcounts possible prefixes. It need not assume that a given tuple is realized by a normal word.

## Reducing all multiplicities and conductors to finite checks

For a tuple let $G=\langle m,m+1,v,g\rangle$. Any admissible conductor satisfies $c>\max(v,g)$ and $c-1\notin G$. The semigroup is $G\cup[c,\infty)$, and conversely these data with four primitive generators give such a semigroup. Define $L(c)=|G\cap[0,c)|$, $R(c)=|G\cap[0,c+m)|$. Then $D(c)=R(c)-L(c)$ by the left-generator characterization.

It suffices to check only $c\in G$ with $c-1\notin G$. Otherwise let $c'$ be the next element of $G$. We have $c'\le qm$ because $qm\in G$. The value of $q$ is unchanged, $L(c')=L(c)$, $R(c')\ge R(c)$, and $\rho$ decreases. Thus $E(c')\le E(c)$. The previous integer $c'-1$ is still a gap, and the prefix lower bound on the conductor is preserved. This operation changes the conductor of the completed semigroup, which is permitted because the assertion quantifies over all such completions.

Fix $m\bmod j$ for integrality of $g$, and put
$$B=Q(jk+d)+j.$$
All relevant elements below $c+m$ have length at most $Q$, since $c\le Qm$ and the least generator is $m$. After multiplication by $j$, a word with multiplicities $(x_0,x_1,x_v,x_g)$ has weight
$$A m+Z,\quad A=j(x_0+x_1+H x_v)+p x_g,\quad Z=jx_1+jk x_v-d x_g.$$
The intercept $Z$ lies in $[-Qd,Qjk]$. For $m>B$ the comparison of any two such words is fixed. Their difference has integer slope, and the intercept difference is bounded by $Q(jk+d)$. Comparing one with the other shifted by $m$ only changes the slope. Even a shift by $1$ adds at most $j$ to the absolute intercept. Thus the following are stable for all $m>B$ of a given class modulo $j$.

- Equalities and order of all relevant weights, so the count of **distinct** values stays fixed.
- Primitivity and order of the generators, and the gap test at $c-1$. Any competitor for a generator here has length at most $Q$.
- The tested conductors, indexed by their word weights $c=(A m+Z)/j$, including the prefix lower bound, $c\le Qm$, and $q=\lceil c/m\rceil$. Indeed the prefix has length $t+j<Q$, and all comparisons with multiples of $m$ have the same slope test.
- $L(c)$ and $R(c)$, since their boundaries are $c$ and $c+m$.

At such a conductor, $\rho=(q-A/j)m-Z/j$ is nondecreasing in $m$. In fact $|Z|<m$, so even with $Z<0$ the ceiling cannot fall below $A/j$. Hence $E$ is nondecreasing on each such class, for each indexed conductor. Testing $k+1\le m\le B+j$ therefore covers the entire infinite range, since the last $j$ integers provide the first representative above $B$ in every residue class. The argument uses all words of length at most $Q$ for comparison. A word heavier than the cutoff can be discarded only after the comparison.

## Exact calculation and validation

Run the following sequentially in a fresh copy of this directory, since the commands regenerate the three captured outputs. The C programs require assertions enabled and ordinary 32-bit or larger signed integers.

~~~sh
cc -O3 -std=c99 -Wall -Wextra -pedantic fixed_offset.c -o fixed_offset
./fixed_offset 5 10 > fixed_offset_5_10.out
./fixed_offset 11 12 > fixed_offset_11_12.out
cc -O3 -std=c99 -Wall -Wextra -pedantic fixed_upper.c -o fixed_upper
./fixed_upper 6 12 > fixed_upper_6_12.out
python3 crosscheck.py
~~~

The last command reads the three outputs and can also run against the saved copies. CPU times vary between runs. The counts and minima are deterministic.

The C programs enumerate exactly the bounds above. For the lower generator case the variable $a=m+k$ is primitive as it lies strictly between $m+1$ and $2m$. For the other case the smaller variable generator is checked to lie there. The larger one, called $b$ in the common routine, is rejected if any of $b-m,b-(m+1),b-a$ is reachable. These smaller weights cannot use $b$. The Boolean recurrence starts at 0 and marks a positive integer reachable if any one-generator predecessor is reachable. The two moving counts at each $c$ are $L(c)$ and $R(c)$, initialized before the scan to zero and one respectively. Candidates are rejected unless the left ordering, prefix lower bound, exact gap and occupied-start tests all hold. The programs stop with a full witness on any negative value.

For the stated runs $Q\le24$, $k\le12$, $t\le8$, $j\le8$, $d\le96$, so $B+j<4700$. All DP indices are below $117500$, $qD\le24m$, and the larger accumulated counters use 64 bits. No floating-point quantity enters a membership, comparison or score calculation.

The saved runs processed 292,977 admissible parameter instances, including repetitions, with 784 above-cutoff representatives and 72,895,154 tested occupied starts. The least value among the tested starts was $4$ for $H=1$ and $11$ for $H=2$. These minima are restricted to the enumerated candidate families. The no-carry cases allow equality. The scripts verify an exact zero control and a genuine negative control with four left primitives, for which adjacency is deliberately absent.

The independent Python check compares each reported minimum with direct positive-pair counts. A Boolean-polynomial bitset implementation with the parameter loops in a different order reproduces the counts and minima for 174,652 occupied starts, covering the first three offsets in each order. For 36 selected families the Python check also generates sets of words by length, checks 6,063 pairs of corresponding occupied starts above the affine cutoff, and tests 350,609 non-occupied starts against their dominating occupied starts. It verifies the three immediate predecessors of the missing corner discussed in packet_review.md. See crosscheck.out.

Measured CPU for the three C runs was 0.89, 7.36 and 1.34 seconds, respectively, including system time. The two compiles used about 1.21 seconds, and the final Python crosscheck used 0.79 seconds, after an earlier 0.60-second version. Including exploratory Python work, checks and command overhead, the combined work stayed well below the 90-second child CPU budget. All substantive computations ran one at a time on one thread.

This yields a fixed-parameter decision procedure for each such residue, with the finite checks here restricted to $k\le12$. It leaves the unrestricted adjacent-pair question open. A negative example would have to satisfy $a<2m,\ b<3m,\ \min(a\bmod m,b\bmod m)\ge13$ as well as the independent depth bounds.
