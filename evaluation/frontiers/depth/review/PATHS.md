# A sufficient condition at any depth

This argument emerged during the independent review. The supplied depth proof does not depend on it. The argument uses the residue selection in that proof and the ordinary simplex weights. I make no claim of literature priority.

## Statement

Let the primitives below the conductor of a numerical semigroup be exactly $m,m+\delta_1,\dots,m+\delta_d$, with $1\le\delta_1<\cdots<\delta_d$ and $d\ge1$. Write $a=\delta_1$ and $b=\delta_d$ for the **offsets** in this note. Put $q=\lceil c/m\rceil$, $\rho=qm-c$ and $E=(d+1)L-qD+\rho$, where $L$ counts elements below $c$ and $D$ counts decomposables in $[c,c+m)$. Set

$$H(r)=\binom{r+d-1}{d},\qquad s=\left\lceil\frac{m-\rho}{b}\right\rceil,\qquad t=\left\lceil\frac m b\right\rceil,\qquad M=dH(s)+H(t)-H(q).$$

**If $M\ge0$, then $E\ge0$.** When $m+1$ is a left primitive, equality holds precisely when $\rho=0$, $qb<m$ and the offsets $\sum x_j\delta_j$ are distinct over all nonnegative vectors of total degree at most $q$.

This includes all cases with $(q-1)b+\rho<m$, since then $s\ge q$. For $d=3$ and $\rho=0$ it further includes $4\binom{t+2}{3}\ge\binom{q+2}{3}$. For instance the generators $16041,16042,16068,16770$ with conductor $384984$ give $s=t=23$ at $q=24$. The sum of one copy of $16068$ and 22 copies of $16770$ already exceeds the conductor, so true grading fails.

## Proof

For each residue represented below $c+m$ by the left-generated monoid, choose the lightest word with that residue, breaking ties lexicographically. The minimum has no $m$ summand. Replacing any subword by an improvement in its residue would improve the word. Thus the chosen exponent vectors form a lower ideal $X$ in $d$ coordinates. Adding multiples of $m$ gives exactly one threshold decomposable in each such residue. In the other direction, both summands of any threshold decomposition are below $c$. Therefore $|X|=D$.

For $x\in X$, let $n=|x|$, $z=\sum x_j\delta_j$, $p=\lfloor(z+\rho)/m\rfloor$ and $u=\lfloor z/m\rfloor$. Its least weight is $nm+z$, so $n+p\le q$ and its count below $c$ is $q-n-p$. The indicator $p-u$ records membership in the last $\rho$ residues, giving $T=\sum_X(p-u)\le\rho$. Direct substitution yields

$$E=\rho-T+\sum_X[dq-(d+1)n-dp-u].$$

Start at the origin. At each rank $n$, step from $x$ to $x+e_j$ with probability $(x_j+1)/(n+d)$. The position at rank $n$ is uniform among the $h_n=\binom{n+d-1}{d-1}$ points of that rank. Indeed, at a point of rank $n+1$ the incoming numerators sum to $n+1$, and $h_{n+1}/h_n=(n+d)/(n+1)$. Every finite path has positive probability.

Let $\tau$ be the first rank outside $X$. Then $1\le\tau\le q+1$, and the path stays outside from then on. Thus the sum in the display is the expectation of the path score obtained by summing the bracket times $h_n$ for $0\le n<\tau$. The ordinary part of this score is

$$\sum_{n<\tau}h_n[dq-(d+1)n]=d(q+1-\tau)H(\tau).$$

Here $\sum_{n<\tau}h_n=H(\tau)$ and $nh_n=d\binom{n+d-1}{d}$. Both $p$ and $u$ increase weakly along a path, so neither can exceed $q+1-\tau$ on its included prefix. Also $p=0$ before rank $s$ and $u=0$ before rank $t$, since $z\le nb$. Hence each score is at least

$$ (q+1-\tau)\,[dH(\min(s,\tau))+H(\min(t,\tau))-H(\tau)]. $$

For $\tau=q+1$ this is zero. For $\tau\le q$ the bracket is positive if $t\ge\tau$, since $s\ge1$. Otherwise it is $M+H(q)-H(\tau)\ge0$. This proves the sign. The path argument used only the lower ideal and the stated rank, monotonicity and threshold bounds. The earlier estimate on $T$ uses the selected residues separately.

If $X$ is the full degree-$q$ simplex, its last pure power gives $qb+\rho<m$, hence $p=u=0$ everywhere. The ordinary sum is zero and $E=\rho$. The residues are distinct. Conversely, the three equality conditions of the statement place every such vector below $c+m$ with distinct residues. A higher-degree word weighs at least $(q+1)m$. Hence the simplex is selected and $E=0$.

If $X$ is proper and $E=0$, some path exits by rank $q$. The bound forces $M=0$, and all paths must have score zero. No path can exit before rank $q$, hence all ranks below $q$ are full. We have $s\le t<q$. With the adjacent primitive, a path starting with that coordinate and then taking $q-1$ steps in the largest direction must leave by rank $q$, since $(q-1)b+\rho\ge m$. Its first $s$ steps have offset $1+(s-1)b$. If the shifted floor already jumps there, $(s-1)b+\rho=m-1$ by definition of $s$. The predecessor has weight $(s-1)m+(s-1)b$, congruent to $c-1$ and smaller than $c$, contradicting the gap at $c-1$. Thus the floor is still zero at rank $s$, strictly improving the path bound. This rules out the proper ideal.

## Equality without adjacency

For arbitrary $a$, the same proof gives the simplex equality above when $M>0$. At $M=0$ one additional possibility exists. A proper ideal gives equality exactly when all the following conditions hold.

* $\rho=H(t)-H(s)$.
* $sa\ge m-\rho$, $ta\ge m$ and $(q-1)b+\rho<2m$.
* The offsets $z$ are pairwise distinct **modulo** $m$ over all vectors of degree at most $q-1$.

Indeed $q\ge3$ in this case. For $q=2$, $b<m$ gives $t\ge q$, incompatible with $M=0$. Since $H(q)/H(q-1)=1+d/(q-1)<d+1$, we also have $s\le q-2$.

Suppose a proper ideal gives equality. Every rank $q-1$ point $v$ with $p(v)>0$ has $p(v)=1$ by feasibility. Every path through it leaves at rank $q$. Attainment of the score bound on such a path forces $p=1$ at every rank from $s$ to $q-1$, and $u=1$ from $t$ to $q-1$. In particular every rank $s$ subword of $v$ is charged by $p$.

The pure largest power at rank $s$ is charged. Two rank $s$ vectors differing by a single unit transfer can both be extended to a common rank $q-1$ vector, since their coordinatewise maximum has rank $s+1\le q-1$. If either is charged, that extension is charged and so is the other vector. Unit transfers connect the rank. Thus every path goes through a charged rank $s$ vector, and every path exits at $q$. On the whole simplex through $q-1$, the two indicators are exactly the rank cutoffs at $s$ and $t$. The inequalities on $a,b$ follow by taking pure powers, and $T=H(t)-H(s)$ must equal $\rho$. Distinctness follows from the selection.

Conversely, the inequalities and the definitions of $s,t$ impose exactly those two indicators through rank $q-1$. All such words fit below $c+m$, while $qa\ge m-\rho$ excludes every word of rank $q$. Distinct residues therefore give the full simplex through $q-1$. Each path attains zero and $T=\rho$.

When $d\ge3$, this additional case forces $s=t$ and $\rho=0$. To see this, assume $s<t$. Adjacency was excluded above, so $a\ge2$. Distinctness and $T=\rho$ imply that the offsets of ranks $s$ through $t-1$ fill the whole interval $[m-\rho,m)$ exactly. Its size is at least $d$. The first two offsets must both have rank $s$, because the minimum of rank $s+1$ exceeds $sa$ by at least two. Thus $\delta_2=\delta_1+1$. Likewise the two largest offsets must have rank $t-1$, so $\delta_{d-1}=\delta_d-1$. This gives the collision $\delta_1+\delta_d=\delta_2+\delta_{d-1}$ at rank two, a contradiction.

In particular, for four left primitives through depth 24 the ordinary equality classification still holds without adjacency **under the condition** $M\ge0$. Checking $1\le s\le t<q\le24$ gives only $(q,s,t)=(2,1,1)$ and $(14,5,13)$ at $M=0$. The first is incompatible with a largest primitive below $c$, and the second has $s<t$. The loop in [paths.py](paths.py) checks the larger finite range through 64.

For example $m=1000$, $m+\delta_1=1205$, $m+\delta_2=1206$, $c=9000$ give $d=2$, $s=t=5$, $M=0$, $L=135$, $D=45$ and $E=0$. The last included rank is eight. The counts are also in the domain of the collision-free formulas of [arXiv:2604.25051v11, §4.1](https://arxiv.org/html/2604.25051v11#S4.SS1).

## Limits and checks

At $m=9489$, with the other left primitives $9490,9516,10218$ and $c=227736$, we have $q=24$, $s=t=14$ and $M=-360$. The path using only the largest primitive up to rank 23 has score $-360$ if those ranks are in $X$. They are included for the lexicographic choice. Direct counting gives $E=4048$. Thus one cannot assume all path scores are nonnegative outside the hypothesis.

The scripts [paths.py](paths.py), [general.py](general.py) and [witness.py](witness.py) check the threshold arithmetic, actual semigroup examples, both equality alternatives and the scope distinction. The proof is analytic. In particular no finite computation in this review supplies an unrestricted sign result for $M<0$.

A second obstruction concerns arbitrary stopping rules. Permit the path to stop after seeing the next point, whenever it prefers zero over the conditional continuation value. For the original triple prices $p_{\rm actual}=3q-4i-3F-G$, normalize the continuation value at rank $n$ by dividing by $h_n$. The resulting recursion is

$$V(x)=p_{\rm actual}(x)+\sum_r\frac{x_r+1}{n+1}\min(0,V(x+e_r)),$$

with zero for infeasible successors. The factor comes from multiplying the transition probability by $h_{n+1}/h_n$. For $m=1000$, $a=1120$, $b=1121$ in the original generator notation and $c=11360$, [adaptive.py](adaptive.py) gives $V(0)=-8/11$. The resulting process can reach $(1,0,2)$ while skipping its predecessor $(1,0,1)$ on every path. Its reachable points cannot form a lower ideal. The actual semigroup has $L=542$, $D=147$ and $E=1044$. This falsifies an unrestricted relaxation beyond the sufficient condition.
