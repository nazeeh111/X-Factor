# Independent check of the local inverse bound

A fresh reviewer saw the [mathematical proposal](code/envelopes.md), allocation routine, copy construction and original dense tests before the tie repair. The review covered a single update with fixed inputs. It did not assess priority, convergence of the alternating algorithm or runtime. The reviewer used the same model family as the investigator.

## Why the upper bound is attainable

The normalized Hessian for copy b has the form I + C* D_b C, where C is a contraction and D_b is the proposed diagonal perturbation after scaling each row by its bound. Stack C above the positive square root of I − C* C to get an isometry V. For the block diagonal matrix A with blocks I + D_b and I, the inverse of V* A V is bounded above by V* A⁻¹ V. To see this, maximize 2 Re〈Vx,y〉 − 〈y,Ay〉. Restricting y to the range of V can only decrease this maximum.

Averaging and subtracting the identity gives an upper bound of the form C* diag(c_i) C with the column gaps from the proposal. Its norm is at most the largest gap. A matrix with just the corresponding row nonzero at its allowed norm attains that bound. This argument concerns a fixed allocation over the uncertainty set. For observed coefficients the envelope must dominate their Gram matrix. It does not assert that this rule is optimal on each individual image.

## A tie that changed the calculation

With σ = 1, ε = 1/8 and one filter, use three real rows proportional to (1, 1, 0.4) with multiplier 0.7754032467488263. The strict floating-point comparison selected three contrasts near 0.877519 in the original order. Rotating the rows and undoing the rotation selected (0.816278, 0.816278, 1). The relative inverse gap moved from 0.024278 to 0.018906. Both met the budget. The repaired rule prefers the spectral bound within a roundoff tolerance. This guards the observed tie without promising bitwise permutation invariance at every branch boundary.

## Replay

Use the [experiment environment](../README.md) and run from the repository root.

```sh
python3 -B evaluation/into-the-unknown/proposal/code/independent.py
```

The [independent calculation](code/independent.py) finds the threshold by bisection and enumerates all 55 ways to split nine units across three copies. It tests 108 complex systems, including 83 with unequal contrasts. It compares augmented least squares to weighted normal equations, checks that the sum of local losses equals the full loss, and normalizes by Cholesky factors. The largest observed gap was below 0.123922. The release check also requires the actual returned contrasts to agree within 10⁻¹² on the cyclic tie.
