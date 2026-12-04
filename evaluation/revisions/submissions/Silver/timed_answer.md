At (h=1/12), convergence to the initial mean fails for some initial states. No positive step restores convergence for every state. The corrected Laplacian has inertia ([1,1,5]), and the mean-zero states that converge form a five-dimensional subspace.

The correction sets (w_{26}=-5/3). For the mean-zero vector (x=(0,0,1,0,0,0,-1)), the corrected energy is
[
x^	op Lx=13/4+11/4-(5/3),4=-2/3.
]
The positive edges alone form a connected graph. On the five-dimensional subspace defined by (sum_i x_i=0) and (x_2=x_6), the negative edge contributes zero, so the energy is strictly positive away from zero. Together with the witness and (Lmathbf1=0), this accounts for all seven eigenvalues.

The Laplacian of the positive edges bounds (L) from above as a quadratic form. Its largest weighted degree is (17/4), so each positive eigenvalue of (L) is at most (17/2<24). The span of those five eigenmodes is the convergent mean-zero subspace, since their multipliers have absolute value below one at (h=1/12). The single negative eigenvalue gives an update multiplier (1-hlambda>1) at every positive step.

C1 and C3 survive. Symmetry and zero row sums conserve the total, and the fixed states are exactly the constants. C2 and C4 are false under the correction.

[Exact verification code](local-artifact) · [Result JSON](local-artifact)
