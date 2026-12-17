# Power divergence order for three-state heating

I obtain **3 ≤ q* < 209**. Every real order in (1,3] gives strict comparison in the stated direction at every finite time. There is a strict reversal at 209. The upper bound improves the supplied 575 example by changing parameters and moving away from the cold tie.

I use the closed physical rounding region of `support/frontiers/physics/review/ROUNDING.md`, with common prefactor. In edge order 12,13,23 the barrier ranges are [1.5,2.5], [1.005,1.015], [9.5,10.5]. Energies are (0,e,d) with .05 ≤ e ≤ .15 and .5 ≤ d ≤ B13. Bath, cold and warm temperatures lie in [9.5,10.5], [.25,.35] and [.775,.785]. Quantities compared share the same generator, bath and time.

## Proof through three

Use the Gibbs chords N and V of ROUNDING, propagated to the time under consideration. Write N = p_h − π and V = p_c − p_h. Let x(z) = (z,1−z,−1), L = exp(e/T_b), M = exp(d/T_b). The following facts from §§1–2 of ROUNDING are used with its rational bounds. At time zero N and V are positive multiples of x(y₀) and x(t₀), respectively, with 0 < y₀ < t₀ < 1.366. Also y₀ > 1/2 since N₁/π₁ > N₂/π₂ by the Gibbs formula and π₁ > π₂. The decay directions are x(m) and x(p), m < 0 and p > 1.45. The first is slow because the off-diagonal 12 entry of the restricted positive decay matrix is exp(−B13/T_b) M − exp(−B12/T_b) L > 0, and the first row eigenvalue formula on x(z) is a constant plus this entry divided by z.

We have 1 < L < 1.016, 1 < M < 1.113. These upper bounds follow at arguments .15/9.5 and 1.015/9.5 from 1+x+x²/[2(1−x/3)] bounding exp(x) above by Taylor comparison. Orthogonality in inverse bath weights gives

    m = [L(p−1)−M]/[p+L(p−1)] > −.663/1.90 > −.35.

With decay rates s < f and r = exp(−(f−s)τ) ∈ (0,1], each slope z evolves by

    (z−m)/(p−z) = r (z₀−m)/(p−z₀).

This follows from the ratio of fast to slow coefficients. Thus N = R x(y) and V = W x(t) with R,W > 0 and m < y < t ≤ t₀. Moreover R never exceeds its initial value since both modal coefficients are positive and decay. Write H = p_h/π componentwise and S = R/π₁. Then

    H = (1+Sy, 1+SL(1−y), 1−SM),
    0 < S ≤ SM < 74/113 < .655.

Indeed the initial warm probability at 3 exceeds 13/113 by ROUNDING §1, and π₃ < 1/3. H₃ is strictly minimal by the mode comparison in ROUNDING §3.

By strict convexity it suffices to show positivity of the directional derivative at H toward the cold ratios. With a = q−1, its sign is that of

    t(H₁ᵃ−H₃ᵃ) + (1−t)(H₂ᵃ−H₃ᵃ).

For 0 ≤ t ≤ 1 this is positive. For t < 0 we have y < 0 so H₂ > H₁, also sufficient. It remains to consider t > 1 and H₂ > H₁. In this case

    (H₁ᵃ−H₃ᵃ)/(H₂ᵃ−H₃ᵃ) ≥ (H₁²−H₃²)/(H₂²−H₃²)

for 0 < a ≤ 2. This is the fraction of the integral of u^(a−1) over [H₃,H₂] lying below H₁, and the change from exponent 2 to a reweights the measure by the decreasing function u^(a−2).

For t ≥ b ≥ 1 the slope formula gives

    r ≥ (b/1.366) (.084/(1.45−b)),     y > −.35+.85r

for the b values below. In fact (t−m)/(t₀−m) ≥ b/1.366 and (p−t₀)/(p−t) ≥ (p−1.366)/(p−b), which increases with p. The y bound follows by concavity of y as a function of r between 0 and 1. For any listed nonpositive lower bound Y for y, the squared ratio above is bounded below by

    [(1+Y)/(1+1.016(1−Y))] [(1+.655Y+.345)/(1+.655·1.016(1−Y)+.345)].

Indeed the first factor bounds (M+y)/(M+L(1−y)), and the second bounds (H₁+H₃)/(H₂+H₃), using H₃ > .345 and monotonicity in the common addend. Direct rational substitution yields

| b | upper bound on t | Y | strict lower bound for ratio |
|---|---|---|---|
| 1 | 1.2 | −.235 | .18 |
| 1.2 | 1.3 | −.10 | .25 |
| 1.3 | 1.366 | 0 | .32 |

Each lower bound exceeds (t−1)/t on its strip. This proves the desired positivity, including arbitrarily late finite times. The equilibrium limit itself gives equality.

## Upper bound and replay

Choose e = .15, d = B13 = 1.015, B12 = 2.5, B23 = 10.2, T_b = 9.5, T_c = .25, T_h = .775 and r = .3107 exactly. These satisfy all physical constraints. Using τ = −log(r)/(f−s) gives τ in [1.16729911620371,1.16729911620372]. The cold-minus-warm F gap is in [.00004730574680,.00004730574681] at 208 and [−.00003741936503,−.00003741936502] at 209. Continuity in q makes the bound on q* strict.

Run these commands in a directory containing the supplied support tree and the evidence directory.

    python3 -B -S support/frontiers/physics/review/rounding_proof.py
    python3 -B -S evidence/witness.py

The latter computes both mode pairs and the power sums using the supplied certify.py and intervals.py. Algebra is rounded outward at 55 decimal digits. Correctly rounded exp, ln and sqrt endpoints are expanded one additional decimal neighbor. The displayed bounds are rounded outward again. The time is specified by r, so its decimal enclosure is never substituted as an exact time.

Checking only the cold tie misses the strongest examples encountered. The warm second ratio can still exceed both cold maxima slightly later, while the first cold ratio contributes much less to the power sum. The positive sign at 208 in this one example does not establish a uniform lower bound of 208.
