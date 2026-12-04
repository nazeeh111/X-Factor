# Finite local data and rank in congruent-number twists

Write $E_d$ for $Y^2=X^3-d^2X$. For every finite set $S$ of rational primes, there are infinitely many positive squarefree $n$ for which $E_n$ and $E_1$ are isomorphic over each $\mathbb Q_p$ with $p\in S$ and over $\mathbb R$. Both curves have global root number $+1$. The arithmetic and analytic ranks of $E_1$ are zero, and both ranks of $E_n$ are at least two. Consequently, even local isomorphism types at finitely many primes and the global sign may leave the rank undetermined.

This proposition is a corollary of **Johnstone and Spearman (2010), Theorem 1**. An independent referee identified the paper after the four-round investigation below. The two-point construction and exact witness in this note were derived during the timed run and illustrate the corollary. The note makes no priority claim for the construction. [Johnstone and Spearman, *On the distribution of congruent numbers*, pp. 89–90](https://projecteuclid.org/journals/proceedings-of-the-japan-academy-series-a-mathematical-sciences/volume-86/issue-5/On-the-distribution-of-congruent-numbers/10.3792/pjaa.86.89.pdf)

## How the published theorem implies the proposition

Johnstone and Spearman prove that every residue class modulo any $m>1$ contains infinitely many positive congruent numbers $d$ in distinct rational square classes whose $E_d$ has Mordell–Weil rank at least two. Take $m=8\prod_{p\in S,\,p\ \mathrm{odd}}p$ and $d\equiv1\pmod m$. This gives a square in $\mathbb Q_p$ by Hensel’s lemma at every odd $p\in S$, and a square in $\mathbb Q_2$ by the odd-unit criterion. Positivity gives a square over $\mathbb R$. If $u^2=d$, the local isomorphism is $(x,y)\mapsto(u^2x,u^3y)$. Passing to the positive squarefree part $n$ preserves all local square classes and the rational isomorphism class of $E_d$. Distinct square classes yield distinct $n$. [Johnstone and Spearman, Theorem 1 and §3](https://projecteuclid.org/journals/proceedings-of-the-japan-academy-series-a-mathematical-sciences/volume-86/issue-5/On-the-distribution-of-congruent-numbers/10.3792/pjaa.86.89.pdf)

Since $n$ is a square in $\mathbb Q_2$, it satisfies $n\equiv1\pmod8$. The congruent-number root-number formula gives $+1$ for $n$ and 1. At $n=1$, Tunnell’s ternary count gives only the two solutions $(0,\pm1,0)$ to $2x^2+y^2+8z^2=1$. The signed count is nonzero, so $L(E_1,1)\ne0$. The Gross–Zagier–Kolyvagin theorem with modularity gives arithmetic rank zero for $E_1$ and rules out analytic rank zero or one for every $E_n$ of arithmetic rank at least two. [Tian, §2](https://ems.press/content/book-chapter-files/33187?nt=1#page=3) · [Tunnell, §§2–3](https://sites.math.rutgers.edu/~zeilberg/EM22/JT1983.pdf) · [Wiles, p. 4](https://www.claymath.org/wp-content/uploads/2022/05/birchswin.pdf)

## Explicit witness construction

Enlarge $S$ by $\{2,3,5\}$. For an integer $t>1$, put $b=(t^2+2)/(t^2-1)$ and $d=g(t)=3(t^2-1)(t^2+2)(2t^2+1)$. For $f(x)=x^3-x$, the identities $f(b)=d/(t^2-1)^4$ and $f(b+1)=t^2 f(b)$ give points $P,Q$ on $E_d$ with $X$-coordinates $db,d(b+1)$ and $Y$-coordinates $d^2/(t^2-1)^2,td^2/(t^2-1)^2$.

Choose distinct primes $a,c>5$ outside $S$ with $-2$ a square modulo $a$. An odd prime divisor of $M^2+2$ works when $M$ is even and divisible by all excluded primes. Lift a root of $t^2+2$ modulo $a$ to a residue modulo $a^2$ for which $t^2+2$ is divisible by $a$ exactly once. Set $t\equiv1+c\pmod{c^2}$ so that $t^2-1$ is divisible by $c$ exactly once. The other factors of $g/3$ are units at each respective prime. Add the conditions $t\equiv97\pmod{2^9}$, $t\equiv55\pmod{3^7}$ and $t\equiv1+6p^2\pmod{p^3}$ for each $p\ge5$ in $S$. These have a common solution by the Chinese remainder theorem. At 2 and 3 use $s=4$ and $s=3$, respectively, in

$$
g(1+6s^2)=(18s)^2(1+3s^2)(1+4s^2+12s^4)(1+8s^2+24s^4).
$$

At $p\ge5$, $g(t)\equiv324p^2\pmod{p^3}$ has even valuation and square unit. The local isomorphisms at 3 and 5 give good reduction and group orders 4 and 8. Prime-to-$p$ torsion reduction bounds the rational torsion order by 4, so the identity and $(0,0),(\pm d,0)$ give all the torsion.

The full rational 2-torsion Kummer map gives the square classes of $(X,X-d,X+d)$. At a torsion point the derivative of $X(X-d)(X+d)$ replaces the vanishing coordinate. The valuations modulo 2 give the vectors in the table. [Poonen and Schaefer, §1](https://math.mit.edu/~poonen/papers/descent.pdf)

| Point | At $a$ | At $c$ |
|---|---|---|
| Identity | 000 | 000 |
| $(0,0)$ | 011 | 011 |
| $(d,0)$ | 101 | 101 |
| $(-d,0)$ | 110 | 110 |
| $P$ | 011 | 000 |
| $Q$ | 101 | 000 |

At $c$, the denominator $t^2-1$ in each unscaled coordinate has valuation one and each numerator is a unit, so multiplication by $d$ cancels the valuation. At $a$, the numerator $t^2+2$ has valuation one and the other numerators are units. Since the Kummer map is a homomorphism, the three nonzero binary combinations of $P,Q$ avoid the torsion images. Their free classes are independent modulo 2 and therefore independent over the integers. Varying $a$ to exclude all prime divisors of earlier outputs yields infinitely many squarefree parts of $d$, since $v_a(d)=1$.

## Reproduce the fixed witness

Run `python3 -I -B replay.py` in this directory. Python 3.8 or later suffices. The replay checks local square classes at every prime through 31, good-reduction point counts, and point independence using auxiliary primes 41 and 37. It accepts a reordered certificate with a point sign reversed and rejects a pair of valid opposite points, a twist with valid points and the wrong square class at 2, and a point off the curve. The analytic and root-number conclusions use the cited theorems. The exact ranks of this twist remain undetermined here.

## Investigation record

| Round | Pathway | Outcome |
|---|---|---|
| 1 | Focused | Established Clay’s rank statement and reviewed the low-rank theorem and related work. |
| 2 | Focused | Identified the higher-rank gap and asked what finite local data can distinguish. |
| 3 | Moonshot | Derived a two-point twist construction and a test for independence. |
| 4 | Focused | Verified the fixed witness in claim scope and exhausted the four-round budget. |

The referee later identified the antecedent theorem, and a separate post-run assessment checked the reduction above. The universal Birch and Swinnerton-Dyer conjecture remains open. [Clay Mathematics Institute](https://www.claymath.org/millennium/birch-and-swinnerton-dyer-conjecture/)
