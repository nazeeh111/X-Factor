# A uniform obstruction at h ≥ 0.10 and an example below energy span six

**Main result.** For every set of ordered energies and positive conductances in the question, strict failure of the four triplet tests (m > 0) implies

    G < 0.00983   whenever   0.10 ≤ h < c < 1.

Thus the target with h ≥ 0.10, m ≥ 0.001 and G ≥ 0.01 is impossible over the entire allowed parameter range. The bound allows weaker reversals. Separately I certify an example for x4 < 6 with m > 0.00100013936 and G > 0.00961031878. It leaves the full small-span target open. The uniform result is a proof. No numerical optimization enters it.

## 1. A restriction on the slow left eigenvector

Use the positive decay operator L = −Mᵀ on real functions, so

    (Lf)i = Σ_{j ≠ i} q_j d_ij (f_i − f_j).

It is self-adjoint in the q-weighted inner product with quadratic form Σ_{i<j} q_i q_j d_ij (f_i − f_j)². Thus its kernel consists of constants and the slow mode f belongs to the q-mean-zero space. Let λ denote its smallest positive eigenvalue.

First, m > 0 implies for every triple i < j < k that

    Δ = d_jk − d_ik > 0,
    H_ijk = (q_i − q_j)(d_ij − d_ik) + (q_j + q_k/2)Δ > 0.

Here H is the upper-branch residual. On K ≤ 1 we have q_j Δ > 0 from the lower branch and (q_i + q_j)(d_ij − d_ik) ≥ q_j Δ, giving H > 0 too. On K ≥ 1 the latter inequality reverses and H > 0 would be impossible for Δ ≤ 0. This also handles the equality convention.

Write u = q2, v = q3, w = q4, S = 1 + u, T = S + v and Q = T + w. Denote the conductances in lexicographic order by (a,b,l,d,e,k). Define

    δ = d − b > 0,   ε = e − l > 0,   B = (b + d)/2,   C = (l + e)/2.

In particular k > e > C. I will prove we can orient f so that

    τ = (f1 − f2)/2 > 0,   g = (f1 + f2)/2 − f3 > 0,   p₄ = −f4 > 0.   (1)

For τ and p₄, take a q-orthogonal basis of the mean-zero space. Its r-th member, r = 1,2,3, has value 1 on the first r states, value −(q1 + … + q_r)/q_{r+1} on the next and zero later. Normalize by positive factors. The symmetric matrix of L here has strictly negative off-diagonal entries. Indeed for r < s, applying L to member s on the first r+1 states gives a positive linear combination of columns d_ij with j ≥ s+1, up to the common normalization. Each such column strictly increases in i on those first r+1 states by Δ > 0. Its inner product with member r is negative. By Perron–Frobenius applied to a sufficiently large scalar identity minus the matrix, the lowest eigenvalue on this space is simple and its eigenvector can be given strictly positive basis coefficients. The first coefficient gives τ > 0 and the last gives p₄ > 0.

For g, also put j = (f1 + f2)/2 − f4. The three coordinates (τ,g,j) determine f modulo constants. Direct subtraction of the entries of Lf gives the representing matrix

    [ Sa + vB + wC      −vδ/2                 −wε/2           ]
    [ −H_123 − wε/2      vB + b + ud + wk      w(C − k)      ]
    [ −H_124 − vδ/2      v(B − k)              wC + l + ue + vk ].

If B ≤ k, all off-diagonal entries are nonpositive and both directions linking the first coordinate to the other two are strictly negative. The same Perron–Frobenius argument, now for an irreducible nonnegative shifted matrix, gives g > 0 because τ > 0. Its eigenvalues come from the restriction to the q-mean-zero space, which is isomorphic to the quotient by constants.

If B > k, increase the last conductance continuously to B with the others fixed. This preserves all the column inequalities Δ > 0 and H_123, H_124. The simple normalized eigendirection with τ > 0 varies continuously. To show g stays positive it suffices to exclude a zero while k ≤ B.

Suppose g = 0. Rows two and three give, with D = l + ue + vk,

    (−j) w(k − C) = (H_123 + wε/2) τ > 0,
    (λ − wC − D)(−j) = (H_124 + vδ/2) τ.

The Rayleigh quotient of (1,1,1,−T/w) gives λ ≤ QD/T, so

    λ − wC − D ≤ w(D/T − C)
               = w[v(k − C) − (1 − u)ε/2]/T < wv(k − C)/T.

It would follow that T(H_124 + vδ/2) < v(H_123 + wε/2). This is impossible because the left side minus the right side is exactly

    S H_124 + v[(1 − u)(B − l) + uε] > 0,

using B ≥ k > l. This proves (1).

## 2. Reduction to one temperature curve

By (1) and q-weighted centering, T f is a positive combination of three explicit vectors,

    T f = τ F1 + g F2 + p₄ F3,
    F1 = (2u + v, −(2 + v), −(1 − u), 0),
    F2 = (v, v, −S, 0),
    F3 = (w, w, w, −T).

Use x = x2, y = x3, z = x4. For t in (0,1), set

    P = exp(−tx), R = exp(−ty), W = exp(−tz), Z = 1 + P + R + W,
    N_i = −F_i · (1,P,R,W).

All three numerators are positive. Explicitly,

    N1 = (2 + v)(P − u) + (1 − u)(R − v),
    N2 = S(R − v) − v(P − u),
    N3 = T(W − w) − w(P − u) − w(R − v).

For the last two use (P − u)/u < (R − v)/v < (W − w)/w. Hence b(t) < 0 in this orientation.

Let A_i = −N_i'/N_i, and write

    L_t(r) = r / (1 − exp(−(1 − t)r)).

This is the negative logarithmic derivative of exp(−tr) − exp(−r), increasing in r > 0 because exp(a) > 1 + a for a > 0. Thus A1 is a weighted average of L_t(x) and L_t(y). A2 ≥ L_t(y) and A3 ≥ L_t(z), since each subtracts terms with smaller logarithmic decay rates from a larger positive term. The negative logarithmic derivative of the combined numerator is a positive weighted average of the A_i, at least A1. Consequently

    d log |b(t)| / dt ≤ (xP + yR + zW)/Z − A1 = D(t).                 (2)

## 3. A uniform bound on the possible gain

Use dimensionless variables

    α = t/(1 − t),   a₀ = tx,   b₀ = ty,   c₀ = tz,   J = t A1,
    F = J(1 + P + R) − a₀ P − b₀ R.

Define Lα(s) = s/(1 − exp(−s/α)). We have J ≥ Lα(a₀) ≥ max(α,a₀). A useful cancellation gives

    F = T [a₀ P(2 + R) + b₀ R(1 − P)] / N1,
    N1 = (2 + R)(P − u) + (1 − P)(R − v).

Indeed multiply out the definition of F using J N1 = (2 + v)a₀ P + (1 − u)b₀ R. Therefore F/T is also a weighted average of Lα(a₀), Lα(b₀). In particular

    F ≥ (1 + u)Lα(a₀) ≥ 2α − 3α²/4,     F ≥ max(α,a₀).                (3)

For the second inequality in the first chain, use u = exp(−a₀ − a₀/α) and s = a₀/α. Then

    (1 + u)Lα(a₀) = a₀ coth(s/2) − a₀(1 − exp(−a₀))/(exp(s) − 1)
                  ≥ 2α − α² s²/(exp(s) − 1).

Here tanh(s/2) ≤ s/2. The last ratio is ≤ 3/4. In fact (exp(s) − 1)/s² ≥ 1/s + 1/2 + s/6 + s²/24. For 0 < s ≤ 1 this exceeds 4/3, and for s ≥ 1 use 1/s + s/6 ≥ 2/√6 and s²/24 ≥ 1/24.

Set d₀ = tD(t). By (2) and the definition of F,

    d₀ Z = (c₀ − J) exp(−c₀) − F ≤ exp(−1 − J) − F.

It suffices to consider d₀ > 0. For α ≥ 1/3 this is impossible by F ≥ α. For 1/6 ≤ α ≤ 1/3, the increasing bound 2α − 3α²/4 starts at 5/16, exceeding exp(−7/6), so d₀ > 0 is again impossible. For t ≥ 0.10 we are left with 1/9 ≤ α < 1/6. Write

    U = exp(−1 − α),    H(t) = U − 2α + 3α²/4.

By d₀ > 0, (3) gives a₀ < exp(−1 − a₀), so a₀ < 0.28 and P > 3/4. Also R ≥ W. These facts give

    0 < d₀ < H(t)/(7/4) ≤ H(0.10)/(7/4) < 0.07,
    (7/4)d₀ + F < (c₀ − α − 2d₀) exp(−c₀) ≤ U exp(−2d₀).

The last maximum uses max_s (s − r) exp(−s) = exp(−1 − r). Since U > 0.31 and exp(−2d₀) ≤ 1 − 2d₀ + 2d₀² ≤ 1 − 1.86d₀, we get

    2.32 d₀ ≤ H(t).

On this interval H(t) is decreasing and concave. Indeed

    H'(t) = (−U − 2 + 1.5α)/(1 − t)²,
    (1 − t)^4 H''(t) = U + 1.5 + 2(1 − t)(−U − 2 + 1.5α) < 0.

Using 0.329 < exp(−10/9) < 0.3299 gives H(0.10) < 0.117 and H'(0.10) < −2.66. Hence, including the cases d₀ ≤ 0, a bound on (2) for all t ≥ 0.10 below one is

    d log |b(t)| / dt ≤ max(0, 0.383 − 2.66 t)/(2.32 t).

Integrate from h to c, enlarging the interval to [0.10,1] on the right. Since 1 − exp(−r) ≤ r for all real r,

    G ≤ log(|b(c)|/|b(h)|)
      ≤ [0.383 log(383/266) − 0.117]/2.32
      < 0.00983.

For clarity, the numerical comparisons used here are all elementary rational checks. For each positive r among 4/3, 7/6, 10/9, 1.28, 0.28 and 0.365, summing exp(r) through degree 12 gives a lower bound and adding r^13/(13! (1 − r/14)) gives an upper bound. In particular exp(−4/3) < 1/3, 0.31 < exp(−7/6) < 5/16, exp(−1.28) < 0.28, exp(−0.28) > 3/4 and log(383/266) < 0.365.

---

# Reversal at energy span below six

I obtain a new small-span example with **m > 0.00100013936085** and **G > 0.00961031878834**. These improve on the two quoted small-span search values. This point falls short of G = 0.01 and uses a very hot preparation.

Use exact decimal inputs. Set energies to minus the natural logarithms of

    q = (1, 0.9999999, 0.7988, 0.002479).

In lexicographic order (12, 13, 14, 23, 24, 34) take the symmetric conductances

    d = (0.000001, 0.9901, 1, 2.2, 1.001, 1.003756).

Set h = 0.00001 and c = 0.054. The two rate units are fixed by q1 = 1 and d14 = 1. The span is in (5.99990002592908, 5.99990002592909). All rates are strictly positive and all energies distinct. Reversibility follows from q_j M_ij = q_i q_j d_ij.

## Independent check

Run `python3 -B -S evidence/certify.py` from the directory containing evidence. Only Python standard libraries are needed. The proof uses fractions and closed intervals with rational endpoints. The displayed decimal intervals in its output round outward.

For each triplet the code computes K and both signed residuals from the original off-diagonal rates, in exact arithmetic. At these inputs both signs are positive in each case. Triplets 123, 124 and 134 use K > 1, with margins near 0.76960637, 0.00100013936 and 0.00101306836. For 234, K < 1 and the margin is about 0.00100067865. The limiting triple is 124. No equality at the switch occurs.

Let L = -M^T, so that (Lf)_i is the sum of q_j d_ij (f_i - f_j) over j other than i. Acting modulo constants on coordinates g_i = f_i - f4 for i = 1,2,3, L has matrix A_ij = L_ij - L_4j. Its three roots are the three nonzero decay rates. Indeed L kills constants and this coordinate change is invertible upon retaining f4. The code proves the roots simple and positive by isolating three disjoint intervals of strict determinant sign change for the cubic det(A - s I). They are near 1.03798, 2.80528, 4.70534. At the smallest root take the cross product of the first two rows, append zero, subtract its q-weighted mean and divide by its first coordinate. Nonvanishing of the denominator over the full enclosing interval certifies a nonzero cross product. The quotient eigen-equation lifts to the full one since q^T L = 0 and the centering kills any constant residual. This gives the left eigenvector for M, normalized to f1 = 1, with remaining entries near -0.75294, -0.30928 and -0.00095110. The checker also tests residual enclosures against zero.

For the energy bounds reduce 1/q by powers of two to y in [1,2], then bound log y by the odd-power series in t = (y-1)/(y+1), through t^59. The positive tail is bounded above by 2t^61/(61(1-t^2)). For both preparations 0 <= t_preparation x_i <= 1, so the alternating exponential sums of orders 25 and 24 bracket the weights. Rational interval arithmetic then gives

    -0.01579410574267 <= b(h) <= -0.01579410574266
    -0.01594736500419 <= b(c) <= -0.01594736500418
     0.00961031878834 <= G    <=  0.00961031878835.

The denominator for G is |b(c)| throughout. This only compares slow amplitudes. There is no assertion about every time or distance.

## Control and search

The same computation on the supplied Petkov case uses the supplied rational weights directly. It gives b(h) near -0.1759821410132, b(c) near -0.1781358065168, m near 0.00102316810763 and G near 0.01209002022505. Its span exceeds 15 and h is near 0.0200. Those checks reproduce prior evidence.

For discovery I normalized d14 = 1, varied energy ratios and positive conductances, and derived lower bounds on each of d23, d24 and d34 in that order by solving the two linear residual inequalities separately in the last rate for fixed earlier rates in each triple. I then tried differential evolution on the remaining parameters and slack above these bounds with a floating point eigensolver. A search at h = 0.1 did not give a reversal. The numerical search provides no exclusion or optimality guarantee. The rational certificate above stands independently of discovery.
