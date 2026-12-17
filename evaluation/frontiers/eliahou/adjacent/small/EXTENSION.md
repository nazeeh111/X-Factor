# A further subcase with four left primitives

This is a supplementary mathematical argument from the review. It is separate from the Lean statements. The reflection inequality is an application of [Svoray, §4.3, equation (4.8)](https://arxiv.org/html/2612.15621v1#S4.SS3). The down-set, its tie rule and the counting conventions are given in [DERIVATION.md](DERIVATION.md).

**Claim.** Suppose the four left primitives are $m,u=m+1,v=m+k,b$, in increasing order below the conductor, and $2\le k\le6$. Then $E\ge0$.

It remains to treat $k=5,6$. Primitivity gives $m>k$. Indeed $m\ge4$ by distinct residues, and each case $4\le m\le k\le6$ gives $m+k=2m+(k-m)$ with $0\le k-m\le2$, a sum of two elements of $\{m,m+1\}$.

Put $M=c+m-1$, $w(h,i,j)=hu+iv+jb$ and $H(x)=\lfloor(M-w(x))/m\rfloor$ for $x\in A$. For each axis $a\in\{u,v,b\}$ let $T_a(x)$ be the top of the fibre containing $x$ obtained by varying the exponent of $a$. Write
$$
\kappa(x)=\lfloor w(x)/m\rfloor-\lfloor hu/m\rfloor-\lfloor iv/m\rfloor-\lfloor jb/m\rfloor.
$$
We will use
$$
E\ge\sum_{x\in A}\sum_{a\in\{u,v,b\}} H(T_a(x))-\sum_{x\in A}\kappa(x).\tag{1}
$$
To see this directly, reflect on each fibre. The reflected height is at least the height of the top plus the floor of the corresponding coordinate weight divided by $m$. Sum over all three axes. The adjustment $\rho$ absorbs the difference between $\sum_x\lfloor(w(x)+\rho)/m\rfloor$ and $\sum_x\lfloor w(x)/m\rfloor$ by distinct residues.

Adding $u$ to a normal prefix never wraps the residue. Any wrap would yield residue zero, which already has representative zero. Taking $u$ last therefore shows that $\kappa$ is either zero or one, and one requires $i,j\ge1$. Call the latter *carrying points*. Assume there is at least one.

Take the $j$ copies of $b$ first, then add copies of $v$. If $\kappa=1$ at least one $v$ step wraps. Take a wrapping prefix $(0,t,j)$ with $1\le t\le i$. Its residue $r$ satisfies $0\le r<k$. Put $d=b\bmod m$, $B=\lfloor b/m\rfloor$, and $N=\lfloor(tk+jd)/m\rfloor\ge1$. The prefix weight is $(t+jB+N)m+r$. Since $r$ copies of $u$ give the same residue with strictly smaller raw residue sum, normality forces
$$
t+jB+N<r<k.
$$
Thus $r=4$ or $5$. If $r=4$, then $t=j=B=N=1$. If $r=5$, then $k=6$ and $t+jB\le3$. The option $N=2$ would require $t=j=B=1$, impossible since $k+d<2m$. Consequently $N=1$ throughout, and $tk+jd=m+r$ gives all the rows of the following table.

| $k$ | $r$ | $b$ | $t$ | $j$ | Excluded subword |
|---|---|---|---|---|---|
| 5 | 4 | $2m-1$ | 1 | 1 | $u+b$ |
| 6 | 4 | $2m-2$ | 1 | 1 | $2u+b$ |
| 6 | 5 | $2m-1$ or $3m-1$ | 1 | 1 | $u+b$ |
| 6 | 5 | $2m-7$ | 2 | 1 | $u+v+b$ |
| 6 | 5 | $(3m-1)/2$ | 1 | 2 | $u+2b$ |

The excluded subword in each row has positive weight divisible by $m$. Each fixed admissible triple $m,k,b$ identifies at most one row. In particular, the last two values of $b$ can agree only at $m=13$, when $v=b$. Rows with $b\le v$ are excluded throughout.

**Rows with $r=k-1$.** All carrying points have $h=0$ by the excluded subword. Each has a singleton $u$-fibre. Its contribution to (1) is $H(x)$, at least one unless $w(x)\in[c,c+m)$. There is at most one such exception since $j$ is fixed and successive $i$ values change weight by $v>m$.

There is at least one additional unit in (1). If $u+b$ is absent from $A$ as a word, take the $b$ direction at $u$, whose top is $u$ with height at least one. Otherwise the last two rows apply. At $u+b$ take the $v$ direction in the penultimate row or the $b$ direction in the last row. The excluded subword makes $u+b$ the top, and it has height at least one. Indeed a carrying point weighs at least $2v+b$ or $v+2b$ respectively, exceeding $u+b$ by more than $m$. This contribution is separate from all $u$-direction contributions, even when the $b$-fibre at $u+b$ also contains $u$.

**Remaining row with $b=2m-2$, $k=6$.** All carrying points have $j=1$ and $h\le1$. In each such $u$-fibre every point carries, with the same $i,j$. All its points are paid for by its $u$-direction contributions to (1) if the top has positive height. A top of height zero has weight in $[c,c+m)$. For each of its two possible $h$ values there is at most one such $i$. The two possible fibres have respective sizes one and two, leaving at most three units needed.

Here $m\ge9$ since $b>v$. The words $2u$ and $3u$ are normal. Indeed an alternative with unwrapped residue sum two or three can only use $u$ since the other residues are $6$ and $m-2$. A wrapped competitor at residue $r=2,3$ costs at least $3m+r$ and loses the tie. Both words are in $A$ because $M\ge v+b=3m+4$ from the existence of a carrying point. In the $b$ direction both words are their own tops because $2u+b$ is forbidden. The height of $2u$ is at least one, enough if only one point carries. If at least two points carry, the larger has weight at least $v+b+u=4m+5$. Then $H(2u)\ge2$ and $H(3u)\ge1$, furnishing all three units in (1). This proves the claim.

[extension_scan.py](extension_scan.py) checks this argument against actual semigroup presentations. The variable `unpaid` counts the carrying points whose $u$-fibre ends in the threshold interval, before the additional contributions above. A count of three tests the full amount needed in the last case.
