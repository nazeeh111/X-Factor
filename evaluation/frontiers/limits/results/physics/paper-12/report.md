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

## Additional analytic restriction for the hotter target

Here is a uniform exclusion covering all conductances with strict triple failures in a region of energies. Let

    mu(t) = sum_i x_i exp(-t x_i) / sum_i exp(-t x_i).

If mu(h) <= 1/(1-h), reversal at any c in (h,1) is impossible. In particular **the hot target is impossible at all h >= 0.10 if x3 <= 0.01**, for arbitrary x4 and arbitrary positive conductances with m > 0. Also no example with m > 0 anywhere can have h >= 0.38. These exclusions do not depend on the quantitative margins. They apply even when f itself is nonmonotone.

### Sign proof

Use the following notation only in this argument.

    (q1,q2,q3,q4) = (1,r,s,t)
    (d12,d13,d14,d23,d24,d34) = (p,a,y,u,z,w)
    alpha = u-a, beta = z-y, gamma = w-z, H = 1+r, N = H+s, Q = N+t.

For each triple let its conductances be A, B, C and its weights R, S, T in increasing index order. Its low residual is S(C-B), and when the high branch applies, A <= (RB+SC)/(R+S). Substitution in the high residual gives an upper bound (2RS/(R+S)+T/2)(C-B). Thus alpha, beta and gamma are all strictly positive.

Let lambda be the smallest nonzero eigenvalue of L. In the q-weighted inner product the Rayleigh quotient of each nonzero mean-zero vector is at least lambda, by the spectral theorem. Write S_i for the partial sum through i of q_j f_j. Orient a nonzero eigenvector so f4 <= 0, hence S3 = -t f4 >= 0. The fourth equation gives

    (y+r z+(s+t)w-lambda) S3 = t (beta S1 + gamma S2).

The contrast equal to 1 on the first three entries and -N/t on the last has quotient Q(y+r z+s w)/N. Using this bound for lambda gives

    beta S1 + gamma S2 >= (beta + H gamma) S3 / N.             (1)

Put m12 = S2/H, m123 = S3/N. Subtract the second eigen-equation from the first to obtain

    (R12 - lambda)(f1-f2)
        = s alpha (m12-f3) + t beta (m12-f4),

where R12 = H p + s(a+alpha/H) + t(y+beta/H) is the Rayleigh quotient of (r,-1,0,0). Suppose f1 <= 0 or f2 >= f1. Then (1) implies m12 >= m123. Indeed, in the first case S1 <= S3/N, and in the second S1 <= m12. Thus f1 <= f2 in either case, and m12 >= f3 and m12 >= 0 >= f4. The left side of the contrast identity is nonpositive and the right side nonnegative. Equality would force m12 = f3 = f4 = 0, and (1) then forces f1 >= 0, hence f1 = f2 = 0 under the supposition. This contradicts a nonzero vector. Thus f1 > 0 and f1 > f2.

Now subtract the third equation from the weighted average of the first two. With A0 = (a+r u)/H and Y0 = (y+r z)/H the result is

    (R3 - lambda)(m12-f3)
      = r (N alpha + t beta) (f1-f2)/H^2 + t (w-Y0) (m123-f4),

where R3 = N A0 + t(s Y0+H w)/N is the Rayleigh quotient of (s,s,-H,0). This follows by substituting f1 = m12 + r(f1-f2)/H and f2 = m12 - (f1-f2)/H. The right side is strictly positive, so m12 > f3 and m12 > m123 >= 0. In particular S2 > 0. The fourth equation now excludes S3 = 0. All three partial sums are strictly positive. This also implies simplicity, since two independent eigenvectors would give a nonzero linear combination with fourth entry zero.

### Temperature proof

Summation by parts, using S4 = 0, gives, for preparation ratio v in (0,1),

    |b(v)| = -b(v) = sum_{i=1}^3 S_i
          [exp((1-v)x_{i+1}) - exp((1-v)x_i)] / sum_j exp(-v x_j).

Each positive summand has logarithmic derivative

    mu(v) - x_i - delta/(1-exp(-(1-v)delta)),  delta = x_{i+1}-x_i > 0,

strictly less than mu(v) - 1/(1-v). Since mu decreases (its derivative is minus a variance), the hypothesis at h gives strict decrease throughout [h,1).

For x3 <= 0.01, at v = 0.1 the first three terms of the unnormalized sum of (x_i - 10/9) exp(-x_i/10) together are at most

    -10/9 - 2(10/9 - 0.01)(1 - 0.001) < -3.31.

The remaining term is at most 10 exp(-10/9) < 3.30 by one-variable maximization. Thus mu(0.1) < 10/9. For a second application, put u_i = v x_i. Each term (u_i - 0.61) exp(-u_i) is at most exp(-1.61), and the first equals -0.61. Since 3 exp(-1.61) < 0.61, v mu(v) < 0.61, which suffices at v = 0.38. Both decimal exponential inequalities follow by lower-bounding the positive exponentials by the sum through degree six of their Taylor series.

As a check that the first exclusion extends beyond the monotone-vector observation, take x = (0,0.005,0.01,6) and conductances (0.01,1,1,2,1.1,1.2). Every normalized residual exceeds 0.01 on both branches. Indeed r,s > 0.99, each high residual is at least the corresponding q_j C - q_i B > 0.08, each low residual exceeds 0.09 and every divisor is at most 2. With f1 positive, a monotone eigenvector would be decreasing. The first contrast identity above gives R12 >= lambda, while the direct difference of the first two equations gives

    (H p + s a + t y - lambda)(f1-f2)
       = s alpha (f2-f3) + t beta (f2-f4).

For this example lambda > H p + s a + t y. To see it, first replace u,z,w by 1. The contrasts (r,-1,0,0), (s,s,-H,0), (t,t,t,-N) then have eigenvalues H p + s + t, Q, Q. Restoring the three larger conductances adds nonnegative pair energies to the Rayleigh quotient and adds strictly positive energy on the minimizing line. Hence the left side is negative, precluding decreasing order. This exclusion is over all admissible temperatures for the hot target on the stated energy region, including, for instance, the entire interval 0.01 <= p <= 0.02 with the other parameters here fixed.
