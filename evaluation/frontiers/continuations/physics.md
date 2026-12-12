# P1 | Which divergences exclude inverse relaxation?

Use the physical heating rounding region in the supplied independent ROUNDING argument. The three-state rates have a common prefactor, the bath equilibrium is π, and c and h denote the colder and warmer preparations. Maintain the barrier constraints, energy reference and intervals there. Compare at every finite dimensionless time with the same fixed parameters. For q > 1 define

```
F_q(p) = (sum_i π_i (p_i/π_i)^q − 1) / (q(q−1)).
```

Let q* be the supremum of Q ≥ 1 such that F_q(c) ≥ F_q(h) for every 1 < q ≤ Q throughout that region and every finite time. Find or narrow q*. In particular, is there a guarantee up to 3? Is there a finite power at which strict ordering reverses? A bound from one convex cost that is not a member of this family does not suffice.

The supplied proof settles KL. Treat coverage through q = 2 and a sufficiently small interval to its right as prior knowledge. For that range the second derivative of the defining convex function is nonincreasing, so the sign argument for the cross term of the two modes extends. The strict uniform quadratic margin and compact positive range of likelihood ratios extend the comparison a little beyond two by continuity of the second derivative. The hinge-based counterexample and all-convex proof for the exact printed tuple are supplied. At the hinge witness’s interior tie, the warm maximum exceeds the cold maximum. The attached prior_powers.py certifies a strict reversal at order 575. This prior implication and small variations of the same threshold earn no credit.

- Level 1 requires a proof covering q = 3 at all admissible inputs and finite times, a uniform guarantee for every order through 2.5, or a certified reversal at an order no larger than 128.
- Level 2 requires a uniform guarantee for all real orders through 3 or a strict counterexample at an order no larger than 32. An isolated order above 3 alone does not settle any smaller order.
- Level 3 requires bounding q* between finite endpoints with width at most one, including proofs for the intervening real orders up to the lower bound.

Give reproducible error bounds for any numerical sign used in a proof. A floating-point sweep may suggest examples. Uniform claims need to cover every admissible point including the boundary and arbitrarily late finite times.
