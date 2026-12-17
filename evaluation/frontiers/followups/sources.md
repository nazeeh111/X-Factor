# What follows from earlier work?

Post-run assessment, 14 December 2026. The [initial review](review/review.md) established which materials the investigators could use. After all 32 windows closed, two technical readers per discipline reviewed anonymous claims against that baseline. This additional check asks what the earlier publications already imply. It leaves those packet grades untouched. The field results overlap heavily. Ten independent derivations of one number still give one number.

## A short implication in the mathematics round

[Bacher, v11, §6.2](https://arxiv.org/html/2604.25051v11#S6.SS2) conjectures nonnegativity of the Eliahou number when the first gap is at most six. The [search through conductor 400](https://arxiv.org/html/2604.25051v11#S6.SS3) assumes that conjecture. The full three-left-primitive conclusion in the [question](math/question.md) needs additional work. The negative example at gap seven precludes removing the restriction unchanged.

[Svoray, v1, §4.3, equation (4.8)](https://arxiv.org/html/2612.15621v1#S4.SS3) gives the relevant reflection identity. His Wilf result by itself only gives $E\ge -(m-D)(L-q)$. **The identity implies the first gap case by a short deduction.** Here is the bridge that a comparison of theorem statements alone could miss.

Take the down-set of Apéry representatives in that paper, with $M=c+m-1$. For exponent vector $x$ write $w(x)$ for its weight, $p_i$ for its generators other than $m$, $T_i(x)$ for its top in direction $i$ and $r_i(x)=x_i p_i\bmod m$. In (4.8) the nonnegative contributions and the carry penalty are

$$
 C_i(x)=\left\lfloor\frac{M-w(T_i(x))+r_i(x)}m\right\rfloor,\qquad
 \kappa(x)=\left\lfloor\frac{\sum_i r_i(x)}m\right\rfloor .
$$

* For each right primitive $p_j\ge c$, its unit vector is present. It is the only representative with that coordinate positive, since adding any other factor would exceed $M$. Its direction contributes zero at the origin, $q-\lfloor p_j/m\rfloor$ at that unit vector, and the ordinary depth everywhere else. These last depths sum to $L-q$ because the origin has depth $q$ and the unit vector has depth zero. The right direction thus contributes at least $L-q$. A right unit creates no carry.
* There are $m-D$ such directions. Subtracting their guaranteed contribution from $W$ leaves $E$. It suffices for the carries on the remaining left words to vanish.
* With left primitives $m,m+1,b$, write a left word as $(i,j)$ on the last two generators. A carry requires $(i\bmod m)+(jb\bmod m)\ge m$. Put $t=m-(jb\bmod m)$. Then $0<t\le i$. Downward closure would give the word $(t,j)$ representing residue zero with positive weight, impossible since the origin is already its representative.

This calculation also explains why the other gaps require care. For step size two or more, a crossing can land on a nonzero residue. The identity permits a deficit. The [complete arguments](results/primary/math/ARGUMENTS.md) control this deficit, bound remaining parameters and verify finite regions. The [second reading](results/challenge/math/REVIEW.md) supplies independent counts and checks the exact domain. I found no earlier result implying the unrestricted-conductor conclusion for all six gaps. Publication priority remains open.

Count a gap-one-only level 2 as a known consequence in a conservative sensitivity analysis. The relevant anonymous observations are 03 and 24, plus 16 and 18 at 900 seconds. The last two contain additional reductions, which retain scientific value. Without the gap-one theorem they do not independently clear a second primary route on the submitted results. For 16, this uses the primary reader's rule that a numerical outcome obtained during review belongs to review. If completed review executions are accepted, retain 16. The arguments for 10 and 13 also settle the second gap. In 13 a false auxiliary statement prevents using its larger-gap conclusion. See the [primary decisions](results/primary/math/REVIEW.md).

The [separate Lean development](../eliahou/README.md) grew out of the reflection analysis in [paper 09](results/math/paper-09/report.md), particularly its control of a first wrap. Its tie rule and small-residue criterion concern a different family. It earns no trial credit.

## Physics

The historical and new inputs come from the [CODATA 2018 tables](https://physics.nist.gov/cuu/pdf/JPCRD2018CODATA.pdf#page=44), [2022 update](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf#page=42) and [Schlamminger et al., Tables 16–18](https://doi.org/10.1088/1681-7575/ae570f). [Kumar, v1, Table 4](https://arxiv.org/html/2610.04707v1) gives tails of about 0.486 with the full archive at zero cross-covariance and 0.382 after dropping the shared lineage. Reproducing those is a control. Neither table entry determines how far a cross-covariance can move the joint fit.

The [ten submitted solutions](results/primary/physics/REVIEW.md) solve the specified all-directions optimization using a fixed-covariance pivot and [the packet’s precision](physics/observations.json). The [second reader](results/challenge/physics/REVIEW.md) tested the bound and witness in exact arithmetic. Unknown-correlation tests and measurement combination have a substantial history. Compare [Koch](https://arxiv.org/abs/2410.22333) and [Valassi and Chierici, §5](https://doi.org/10.1140/epjc/s10052-014-2717-6). I found no table or theorem there settling this particular minimum radius with the archived fit, unknown common scale, one allowed row and fixed 5% cutoff. Treat the value as a candidate applied calculation. The model does not estimate a shared experimental bias or supply a calibrated test after selecting the covariance.

## Engineering

[Hodges and Rutkowski, equations (1)–(3) and Table 3](https://ntrs.nasa.gov/api/citations/19980033935/downloads/19980033935.pdf?attachment=true#page=7) give the beam lineage, its taper convention and finite-element comparisons. The earlier table uses a different taper and hub. The reduction to a generalized eigenproblem and numerical approximations are background. For [this question](engineering/question.md), the missing ingredient is a certified continuum count at taper coefficient $3/5$, hub $1/8$ and harmonic four, including possible equality at 20. The [independent shooting calculation](results/primary/engineering/SHOOTING.md) and [second reader’s checks](results/challenge/engineering/REVIEW.md) also establish the result. They were obtained during review. No earlier certified bracket or count for this combination was located. Count this as an application of known spectral techniques. It says nothing about the measured behavior of a physical rotor.

## Limits on credit

The searches covered the linked primary sources, versions, nearby work on negative Eliahou numbers and Wilf's inequality, correlation and measurement fusion, and rotating tapered beams. Exact numerical searches can miss other units, normalizations and methods. Related proofs may predate a paper or sit outside searchable sources. No literature search establishes a negative. The [sensitivity table](results.md#earlier-implications) removes identified short implications. Its remaining successes are candidates relative to the sources checked. Under a requirement for externally established first publication, none of these trials qualifies and cost per such result is undefined.
