# Which power divergences rule out a heating reversal?

For the closed heating range around the [Lu–Raz Fig. 4 inputs](https://pmc.ncbi.nlm.nih.gov/articles/PMC5441807/), **208 is the largest guaranteed integer power**. The transition for real powers is near **208.564336067119**. Below it, the colder preparation stays strictly farther from equilibrium at every finite time. Above it there is a counterexample. At the transition there is one contact, at a boundary configuration with an interior value of the barrier between states 2 and 3.

[Mathematical argument and exact bracket](proof.md) · [Global certificate](proof.cpp) · [Local certificate](point.py) · [Original question](../continuations/physics.md)

A [mathematical referee](review/mathematics.md) checked the reductions and recomputed the endpoint signs by propagating the full stochastic matrix with integer intervals. A [numerical referee](review/numerics.md) audited the global program, ran both builds and independently bounded the Hessian and six derivative signs near the contact. The two global builds share their geometry and search logic. This is a computer-assisted proof with computational reviewers from the same model family. Publication priority and formal verification remain open.

The last digits describe the solution of a sensitivity problem. They convey no estimate of experimental precision. Fix one common attempt frequency, the bath and the physical inequalities in [the domain](proof.md#1-statement-and-domain). Changing either preparation by hand, changing the ground energy convention or forbidding barriers exactly at an energy level would require rechecking the conclusions.

## Reproduce

Use Python 3.10+ and a C++17 compiler on a machine with IEEE binary64 arithmetic. No downloaded data or scientific packages are needed. The second command repeats the global calculation with a second implementation of outward rounding.

```sh
python3 -B -S evaluation/frontiers/power/verify.py
python3 -B -S evaluation/frontiers/power/verify.py --both
python3 -B -S evaluation/frontiers/power/review/check_contact.py
python3 -B -S evaluation/frontiers/power/review/hessian.py
```

The [argument](proof.md) reduces every late time and every smaller real power to a sign check. The C++ verifier reduces the full box to a rectangle and bounds the curvature there. Python checks the local signs, the position of the contact, the auxiliary inequalities and a reversal at power 209. Executing one component alone is insufficient. The method certifies the stated domain at all finite times, including boundaries.

Both builds visited 119,860 nodes, including 11,115 projections, 54,354 positive leaves and 19 rectangle leaves. A complete repeat with the default temporary directory passed, including the final decimal checks. It used 21.11 user and 1.43 system CPU seconds with 266.93 seconds elapsed on the shared host. The two independent local checks are separate. Development time and earlier failed approaches are excluded from that replay cost.

## What was known

- [Lu and Raz](https://doi.org/10.1073/pnas.1701264114) supply the generator and the source of the rounded inputs. The [prior project packet](../physics/README.md) treats their **exact printed inputs**. Its [later review](../physics/review/ROUNDING.md) proves strict relative-entropy ordering across this sensitivity cell. The [task baseline](../continuations/physics.md) already includes the low-power extension and a power-575 reversal. The existence of a finite upper bound follows already.
- [Vu and Hayakawa, Eq. 8 and Fig. 3](https://arxiv.org/pdf/2410.06686#page=5) use precisely this power family. Their affine terms cancel on probability distributions. They show that crossover times can depend on the order and study the maximum-ratio limit. Their examples in that figure use different parameter choices. A comparison in every convex divergence at one fixed pair of distributions addresses a different quantifier from minimizing a crossing order over all times and this entire parameter set.
- The sign-change principle has classical precedents. See the discussion of the Nazarov–Podkorytov lemma in [Melbourne and Roberto, §1](https://arxiv.org/pdf/2110.03641#page=2). Here it is applied to the **integrated** tails of the likelihood ratios. The required single crossing follows from the ordering of two Gibbs chords and the three fixed masses.
- [Summer et al.](https://journals.aps.org/prx/abstract/10.1103/rbt4-psfd) relate resource orders to slow modes. [Finite-time Mpemba crossings with imperfect preparation](https://arxiv.org/abs/2610.41591) and [Mpemba effect as an entropy-production race](https://arxiv.org/abs/2610.40704) study relative-entropy crossing bounds. Those objectives alone give no numerical threshold for the present family. A slow-mode test cannot settle the transient comparison for all powers.

The proposed contribution relative to those inputs is the sharp uniform cutoff, its unique contact, and the proof of the stronger claims on either side. No exhaustive priority search or formal verification is claimed. This work was developed outside the timed windows, before inspecting their submissions, and earns no comparative credit.
