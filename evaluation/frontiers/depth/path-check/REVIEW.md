# Independent review of the Eliahou criterion

**Verdict.** The sign and both directions of the equality classification hold for every stated dimension and depth **under $M\ge0$**. I found no mathematical blocker. Keep that hypothesis in the equality sentence. The proof below also shortens the exceptional case and strengthens its conclusion to $d\ge2$. These deductions are from this review. Literature overlap is discussed separately.

## Scope and notation

State that $m$ is the multiplicity, $c$ the least conductor, $L=|S\cap[0,c)|$ includes zero and decompositions use two positive summands. The hypotheses give $m<c$, $q\ge2$ and $0\le\rho<m$. A left primitive may exceed $2m$, so $s=t=1$ is allowed. For $q=2$, however, $m+b<c\le2m$ forces $t\ge2$.

Write every numerical example as $S=\langle m,m+\delta_1,\ldots,m+\delta_d\rangle\cup[c,\infty)$, intersecting the interval with the integers. The displayed generators specify the left part. For instance the four displayed generators at $m=16041$ give just $2919$ threshold elements before adjoining the interval, far fewer than $m$. The conductor of their ordinary generated monoid lies higher. I verified the gap at $c-1$ after interpreting the examples as above.

Choose the lexicographically least **exponent vector** among minimum weights. Translation preserves the order, and an improved subword would still leave the total below $c+m$. No minimum uses $m$, since removing it preserves the residue. Translating each minimum by multiples of $m$ reaches one threshold element. It is decomposable even for the zero vector, since $c>m$ and each left generator is below $c$. Conversely every threshold decomposition has both summands below $c$. This justifies $|X|=D$ without any assumption of unique factorization. For a selected vector, $nm+z<c+m$ is equivalent to $n+p\le q$, and exactly $q-n-p$ translates lie below $c$. The difference $p-u$ is one precisely on residues $m-\rho,\ldots,m-1$. Thus $T\le\rho$, even if either floor exceeds one.

## Independent sign and saturation check

I used normalized counts on successive ranks, with no stopping rule. Let $X_n$ be the selected part of rank $n$, $A_n=|X_n|/h_n$ and $A_{q+1}=0$. Give the edge from $x$ to $x+e_j$ weight $(1+x_j)/((n+d)h_n)$. Outgoing mass at each vertex is $1/h_n$ and incoming mass at each child is $1/h_{n+1}$, since $h_{n+1}/h_n=(n+d)/(n+1)$. Hence the lower shadow of any subset of the next rank has at least its normalized size. In particular $A_n\ge A_{n+1}$. This also validates the uniform marginals of the original path including $d=1$. They are unconditional marginals. The lower ideal makes membership equivalent to survival, and positivity of each finite path justifies testing individual paths for equality.

For $f=p$ or $u$, let $r_f=s$ or $t$, respectively. Take $n<j\le q$. Every degree-$n$ predecessor of $X_j$ satisfies $f\le q-j$ by monotonicity. The normalized count in $X_n$ with $f\ge q+1-j$ is therefore at most $A_n-A_j$. Summing over $j$ counts all levels of $f$, since $f\le q-n$. Before $r_f$ the count is zero. For $n\ge r_f$ this yields

$$
\sum_{x\in X_n} f(x)\le h_n\sum_{j=n+1}^{q}(A_n-A_j)
=h_n\sum_{k=n+1}^q(q+1-k)(A_{k-1}-A_k).
$$

Put $B_k=A_{k-1}-A_k$. The ordinary rank sum through $k-1$ is $d(q+1-k)H(k)$ by the binomial summation identity. Substitution and reversal of the two finite sums give

$$
E\ge \rho-T+\sum_{k=1}^{q} B_k(q+1-k)
\left[dH(\min(k,s))+H(\min(k,t))-H(k)\right].
$$

The missing $k=q+1$ term has zero coefficient. For $k\le t$ the bracket is positive. For $k>t$ it is $M+H(q)-H(k)$. Hence $M\ge0$ proves the sign, and equality forces $T=\rho$ and all ranks below $q$ full. If rank $q$ is full, its largest point gives $qb+\rho<m$, both floors vanish, and $E=\rho$. Conversely the stated simplex conditions include every vector through $q$ with distinct residues, while a larger degree cannot fit. This proves that branch in both directions.

For a proper ideal giving equality, $B_q>0$ forces $M=0$ and $s\le t<q$. Consider the rank $q-1$ set $U$ with $p=1$. It is nonempty by the largest pure power. Its upper shadow misses $X_q$. Equality in the count for $n=q-1,j=q$ gives $|U|/h_{q-1}=1-A_q$. Thus all incoming mass of the complement of $X_q$ must come from $U$. Every edge has positive weight, so a child of a member of $U$ has all parents in $U$. Unit transfers connect rank $q-1$ via common children, even in the singleton case. Thus $U$ is the whole rank and $X_q$ is empty. This argument bypasses the minor boundary $s\le q-2$ used in the original proof, which also follows from $H(q)/H(q-1)=1+d/(q-1)<d+1$ for $q\ge3$.

Now $p,u\le1$ on $X$ by extension to rank $q-1$. Equality in every charged rank count forces the exact indicators $1_{n\ge s},1_{n\ge t}$. The least and greatest offsets at fixed rank give precisely the stated inequalities on $a,b$, and $T=H(t)-H(s)=\rho$. Conversely those inequalities together with the definitions of $s,t$ give these floors through rank $q-1$. No rank $q$ fits since $qa\ge m-\rho$. Injectivity modulo $m$ therefore selects the entire smaller simplex. Its score is $M=0$, and $T=\rho$ finishes the converse.

## Sharper exclusion in the proper case

Suppose $d\ge2$ and $s<t$. The ranks $s,\ldots,t-1$ have offsets in $[m-\rho,m)$ and fill it by injectivity and $T=\rho$. This interval contains at least two integers. Its maximum forces $(t-1)b=m-1$. Its second largest member $m-2$ must also have rank $t-1$, since $b\ge2$. Thus $\delta_{d-1}=b-1$. But

$$
tb\equiv b-1=\delta_{d-1}\pmod m.
$$

Both rank $t$ and rank one are included. This contradicts injectivity. Hence **$s=t$ and $\rho=0$ for every $d\ge2$**. With $a=1$ this would require $t\ge m$ by $ta\ge m$, whereas $b\ge2$ gives $t<m$. For $d=1$, adjacency means $b=1$ and $t=m$, already giving a collision with rank zero. This independently excludes the proper adjacent case. The original gap argument also works. A jump at the indicated step gives $(s-1)b+\rho=m-1$, so adding $(q-s)m$ to $(s-1)(m+b)$ gives $c-1$.

For $d=1$ without adjacency, $H(r)=r$ and $M=0$ gives $q=s+t$. If $s<t$, successive ranks contribute offsets spaced by $b\ge2$ to the filled interval. Thus $t=s+1$, $\rho=1$, $m=sb+1$. For example $(m,c,\delta_1)=(3,8,2)$ attains it. The diagonal branch also occurs, e.g. $(7,28,4)$. Higher-dimensional exceptional equality is real. With $m=100000$, $c=500000$ and offsets $(35001,35005,35025,35125,35625)$ one gets $d=5$, $s=t=3$, $q=5$, $M=0$, $L=105$, $D=126$, $E=0$.

## Earlier work and limits

* [Wilf’s conjecture and Macaulay’s theorem, Theorem 7.1 and Corollary 7.2](https://arxiv.org/pdf/1703.01761#page=24) already covers the true grading range, in particular $(q-1)b+\rho<m$ for $q\ge4$. Sections 3 and 6 address small depths. The criterion extends beyond that range.
* [An asymptotic result concerning a question of Wilf, proof of Theorem 1](https://arxiv.org/pdf/1111.2779#page=5) uses the lexicographic Apéry lower ideal. [A proof of Wilf’s conjecture and its equality case for (almost) every numerical semigroup, §§2.3 and 4.3](https://arxiv.org/html/2612.15621v1#S2.SS3) uses the same insertion probabilities and proves a Wilf result for at most four left primitives. The statistic there is different. With $m-D$ right generators one has $W=E+(m-D)(L-q)$. For example $\langle14,22,23\rangle\cup[56,\infty)$ has $W=35$ and $E=-1$. A sign or equality theorem for $W$ alone cannot supply this conclusion for $E$.
* [Families of Eliahou semigroups linked to Farey intervals, §§2–4](https://arxiv.org/html/2604.25051v11#S2) gives unconditional positivity for at most two left generators, covering the $d=1$ sign. Both equality families here lie in its collision-free regular setting. In the full simplex take $h=q$, in the proper case $h=q-1$. The last rank is in $[c,c+m)$ and all represented residues through it are distinct. Its Theorem 4.1 therefore computes the values on **both** families. The necessity argument above starts before any regularity or injectivity assumption.
* A distinguishing example with collisions uses $m=16041$, $c=384984$ and offsets $(1,3,4,729)$. It gives $M=57200$ and $E=18234$. There is a collision $3(m+1)=2m+(m+3)$ and true grading fails since $22(m+729)+(m+3)=c$. No regular rank exists since $23(m+1)<c$ and $24(m+729)\ge c+m$. This also falls outside the small left-generator cases. I found no earlier result implying the full sign and necessity claims in the primary sources checked. This limited overlap check cannot establish priority.

## Reproduction

Run `python3 check.py` with assertions enabled. The final run used 3.005 CPU seconds. The enumeration adjoins admissible primitives in increasing order while preserving the gap at $c-1$. Each left primitive set is reached once because no later generator changes membership at a smaller value. Threshold counts in this enumeration come directly from pair sums of positive left elements.

* All 406,957 semigroups with $d\ge1$ and $c\le34$ were checked, reaching $d=15$, $q=11$. Of these 197,912 met $M\ge0$, including 98,606 adjacent cases and 319 with $M=0$. All 246 equalities in scope matched the classification. There were no assertion failures.
* The full $d=3$ scan for $1\le s\le t<q\le64$ gave $(q,s,t)=(2,1,1),(14,5,13),(30,18,20),(52,31,36)$ at $M=0$. Separate checks tested $t\in\{s,s+1\}$ with $s\le q-2$ for $1\le d\le5$ and $3\le q\le2000$. An increasing search on $4H(s)=H(q)$ for $d=3$ found no solution for $3\le q\le10^6$. That last bound is finite.
* The supplied examples reproduced as follows. At $m=16041$ the four left primitives give $(M,L,D,E)=(6600,17548,2919,136)$. At $m=1000,c=9000$ the counts are $(0,135,45,0)$. At $m=9489$ they are $(-360,16780,2628,4048)$ and the specified pure path is selected and scores $-360$. For $c=11360$ I interpreted the offsets as $(1,120,121)$ and obtained $(-169,542,147,1044)$. Define the last paragraph’s symbols explicitly as $i=n,F=p,G=u$. With only $n+p\le q$ as feasibility, exact unnormalized recursion gives $-8/11$. The path via $(0,0,1),(0,0,2),(1,0,2)$ continues while $(1,0,1)$ is rejected. This relaxation loses the lower ideal property. Neither negative path value gives a negative Eliahou number for its actual semigroup.
* Outside the hypothesis, $\langle3,8\rangle$ at $c=14$ gives $M=-3$ and $E=0$ with neither proposed equality pattern, and the $m=14$ example above has $M=E=-1$. The criterion does not settle that range.

An exploratory calculation was interrupted at the session level and its completed output was retrieved on resumption. The standalone check covers the reported arithmetic without relying on that earlier run. The calculations test examples and finite boundaries. The argument above supplies the unrestricted depth quantifier within the hypothesis.
