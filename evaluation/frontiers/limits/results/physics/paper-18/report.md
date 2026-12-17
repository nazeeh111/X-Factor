# Thermal reversal in a span of six

## Certified result

In the specified four-state model there is a short-span example with

* x = (0, 0.000006, 0.225093, 6),
* h = 0.000001 and c = 0.053898,
* d = (0.00000004, 1, 1.0100884, 2.22549, 1.0111056, 1.0138958), in order 12, 13, 14, 23, 24, 34.

All input decimals are exact. This gives **m > 0.00100104971232 and G > 0.00960096481322**. The thresholds 0.00095 and 0.0095 are cleared. This example falls short of G = 0.01. The hotter preparation has a very small but strictly positive inverse temperature ratio.

The applicable branches are high, high, high, low for 123, 124, 134, 234 respectively. Below are lower bounds rounded down, with both normalized residuals checked even when inactive.

| triple | range of K | high | low |
|---|---:|---:|---:|
|123| (40318579,40318580) |0.77049470|0.55066075|
|124| (25264924,25264925) |0.00100128|0.00100602|
|134| (1.011,1.012) |0.00100120|0.00300962|
|234| (0.454,0.455) |0.11098428|0.00100104|

The positive decay rates are within 0.000001 of (1.04824732, 2.83323223, 4.75761186). With f1 = 1, the other entries are within 0.000001 of (-0.75270301, -0.30972712, -0.00095643). This eigenvector is nonmonotone. The high-energy fourth state's entry is close to zero and the middle two entries are negative. Cooling first removes much of the fourth state's share, increasing the magnitude of the negative average. Specifically,

    -0.01584664790070 < b(h) < -0.01584664790069
    -0.01600026589052 < b(c) < -0.01600026589051.

This compares the magnitudes of the slow-mode coefficients only. The denominator for G is |b(c)|.

## Reproducible certificate

Run `python3 -B -S evidence/check.py` from a fresh directory containing the evidence folder. No scientific libraries or floating point arithmetic are required. Printed intervals are rounded out. In addition to this example the script checks the supplied Petkov control, obtaining m in [0.00102316810763, 0.00102316810764] and G in [0.01209002022505, 0.01209002022506] with b(h) near -0.1759821410132 and b(c) near -0.1781358065168. This reproduces the prior result and is outside both requested ranges.

Here is the proof underlying the checker.

1. Use L = -M transposed, so L acting on a vector f has entries given by the sum over j of q_j d_ij (f_i - f_j), with the diagonal omitted. L kills constants and has q-weighted mean zero on every output by pairwise cancellation. Positivity of every d_ij gives a one-dimensional kernel by considering the maximum of f. The symmetric form in the q-weighted inner product is the sum over pairs i < j of q_i q_j d_ij (f_i - f_j)^2.
2. Write D for adjacent forward differences and P for partial sums beginning at 0, so DP is identity and PD removes a constant. The three-by-three matrix T = D L P represents L on the quotient by constants. The checker builds T from the model, and checks signs +, -, +, - for det(T - s I) at s = 0, 2, 4, 9 (0, 3, 12, 70 for the control). By continuity and degree, each intervening interval has exactly one root and it is simple. These exhaust the nonzero eigenvalues. Bracket each by 140 sign-certified bisections.
3. At the smallest root take g as the cross product of the last two rows of T - s I. Its dot product with the first row also vanishes by the determinant. Form f by subtracting the q-weighted average of Pg from Pg and scaling to first entry one. A denominator excluding zero certifies in particular that g is nonzero. The difference of Lf and s f is constant and has q-weighted mean zero, proving the desired eigenvector equation. Weighted averages then give b at both preparations. Compute the two residuals on each triple directly from the original rates, dividing by the largest of the three specified rates and selecting by the certified sign of K - 1.
4. Exact rational arithmetic encloses exp(-u) between its degree 201 and 200 Taylor polynomials at zero for u >= 0 by the sign of the remainder. For the prior control use exact rational powers for the weights and bound log(1+u) by alternating sums of lengths 80 and 81 to display its parameters. All further arithmetic uses integer endpoints in units of 10^-55. Sums and negatives are exact, products use extrema of the four endpoint products, and division multiplies by a reciprocal interval with reversed endpoints after checking separation from zero. Rounding uses floor and ceiling. Thus every test concerns the exact model inputs.

## Search and limitations

The floating point exploration in `evidence/explore.cpp` is separate from verification. Reproduce exploratory runs with

    c++ -O3 -std=c++17 evidence/explore.cpp -o explore
    ./explore 0 0.001001 0.000001 6 800
    ./explore 1 0.001001 0.10 6 800

For each triple set A = d_ij, B = d_ik, C = d_jk, r = q_i, s = q_j, t = q_k. Fix a desired margin e. In the low branch the condition is s(C-B) >= e max(rA,rB,sC). In the high branch it is (r-s)A - (r+t/2)B + (s+t/2)C >= e max(rA,rB,sC). Each yields explicit lower bounds on C. Try the low bound if it is strictly in the low branch, otherwise impose the high bound and just exceed the switch. Set d13 = 1 by time scaling. Choose d12 and d14, then d23 and d24 above their bounds, and d34 above both its bounds. Search positive slack variables and energy and preparation parameters via differential evolution. Evaluate the slow mode via symmetric reduction in the square-root bath weights and Jacobi rotations. The first run fixed x4 at 6, the second allowed it to vary with h at 0.10. The second run found no reversal. This search proves no upper bound or impossibility result. Rounded inputs in the certificate were evaluated anew.
