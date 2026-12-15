# A small gap between the first two generators

Is it possible for the Eliahou number E to be negative if the first two positive generators differ by at most six? Address the **three left primitive** case for arbitrary conductor. A proof or counterexample is the target. If it is elusive, establish a sharp restriction, an infinite new class or a substantial exhaustive range beyond the supplied prior work. Give exact reusable arguments and checks.

A numerical semigroup S is an additive submonoid of the nonnegative integers with finite nonempty complement. The least positive element is m. Let c be one more than its largest missing integer. A positive member of S is primitive if it is not a sum of two positive members of S. Assume the primitives strictly less than c are exactly m, a and b with m < a < b. Equivalently, generate all nonnegative combinations of these three, adjoin every integer from c on and require the specified conductor and primitives. No coprimality constraint on m, a and b. Do not assume c is a multiple of m.

Let L count the elements of S less than c, including 0. Let q be the ceiling of c/m and let D count distinct decomposable members of S in the integer interval [c,c+m), allowing equal summands. Define

$$
E=3L-qD+(qm-c).
$$

Constrain $1\le a-m\le 6$. Exhibit precisely which values, depths and conductor ranges your result covers. In finite searches explain why no eligible instance is missed and check credible invalid cases. A uniform inequality earns credit for the actual range it settles. A reformulation or retest of prior results earns no advance by itself.

## Starting evidence

This is the three-left-primitive restriction of [Bacher, Conjecture 6.7, version 11](https://arxiv.org/html/2604.25051v11). Section 6.3 reports complete enumeration through c = 200. The run through 320 assumes Conjecture 6.5 and the one through 400 assumes 6.5 through 6.8, including 6.7, with at most seven left primitives. That last run does not verify this question. Use 400 as a scoring floor only. A known negative example at gap seven is (m,a,b,c) = (19,26,27,90). Treat previously enumerated cases, including genus through 100, as background. [Eliahou and Fromentin](https://arxiv.org/abs/1710.03623) give negative E families without the gap restriction.

Count the following as prior results. You may use them if you check their hypotheses.

* $D\le m$ gives $E\ge 3L-c$. The cases $q\le3$ and $L\le12$ are known by [Eliahou and Marín-Aragón, Theorems 2.9 and 4.1](https://arxiv.org/pdf/2006.01480#page=13) in the notation $W_0=E$.
* Bacher's Theorems 2.1 and 2.3 and Lemma 6.3 cover $3a\ge c+m$, at most two left primitives, and the extension by $b\ge c+m-a$. In that last argument remove b first.
* When $q\ge4$ and $(q-1)b<c$, [Eliahou, Theorem 7.1 and proof of Corollary 7.2](https://ems.press/content/serial-article-files/32312#page=21) already imply $E\ge qm-c$. To see the hypothesis, rewrite $b<m+(m-(qm-c))/(q-1)$.

Do not replace E with the Wilf number W. If R is the number of right primitives, then $W=E+R(L-q)$. [Svoray, December 2026](https://arxiv.org/abs/2612.15621) reports W ≥ 0 whenever at most four generators are smaller than the conductor. That statement alone gives no lower bound of zero for E. No claim of publication priority follows from these supplied sources. Work offline from the stated question and background.
