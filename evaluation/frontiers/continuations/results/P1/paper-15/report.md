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
## Why one power test is sufficient here

Use H for the warm ratios and P for the cold ratios at any finite time. Both have strict minimum at 3, with P₃ < H₃. If P₂ ≥ H₂, the tangent argument above works for **every** q > 1, since this means t ≤ 1. In the remaining case P₂ < H₂ we have P₁ > H₁ by conservation of mass.

For real k form the difference of upper hinges

    U(k) = Σ πᵢ [(Pᵢ−k)₊ − (Hᵢ−k)₊].

It equals the corresponding lower-hinge difference by conservation. For k ≤ H₁ the lower-hinge expression is nonnegative term by term. For H₁ < k < P₁ the upper-hinge derivative off knots is at most −π₁+π₂ < 0, since both third components are below H₁. For k ≥ P₁ the upper-hinge difference is nonpositive. Thus if H₂ ≤ P₁, U is nonnegative everywhere (and positive just above P₃). Otherwise it has one sign change from positive to negative. In the latter case write k₀ > 0 for a separating threshold. By twice integrating the second derivative,

    F_q(c) − F_q(h) = ∫₀^∞ U(k) k^(q−2) dk.

Consequently for 1 < q ≤ 208 the gap is bounded below by k₀^(q−208) times the order-208 gap. This implication uses the single sign change, without assuming general monotonicity in q. It suffices to check order 208 for the case P₂ < H₂ and P₁ < H₂.

## Reducing the verification to bounded variables

The following notation is local to the computation. Let A₀ = exp((B13−B12)/T_b), C₀ = exp((B13−B23)/T_b) denote the other edge conductances in units of the 13 conductance, with L,M as before. Put

    K = 1+M−A₀(L−1)−C₀(L+M)
    gap = sqrt(K²−4(A₀−C₀M)(M−A₀L))
    U = 2(A₀−C₀M)/(K+gap)
    D = [M(1−U)−LU]/[1+M(1−U)]
    k = (1 + [A₀(1+L)+1+M+C₀(L+M)]/gap)/2.

Here U denotes the fast slope parameter, unrelated to the hinge function. Substitution of p = 1/(1−U) in the eigenvector quadratic of ROUNDING after dividing by the 13 conductance gives

    (A₀L−M)U² + K U + C₀M−A₀ = 0.

The smaller root corresponds to p > 1.45, the other to m < 0. Direct expansion of the two-coordinate decay matrix shows that gap is the rate difference in these conductance units, and k is the fast rate divided by that difference. Equivalently the normalized matrix has rows (A₀+1+M, M−A₀L) and (C₀M−A₀, (A₀+C₀)L+C₀M). Orthogonality gives D = −m/(1−m). Thus the raw two-coordinate slow and fast directions are (−D,1) and (1,−U) with 0 < D,U < 1.

For initial raw excess probabilities divided by π₁, write N = (x,y) and V = (u,−v), keeping just the first two coordinates. These are obtained directly from Gibbs weights. Define

    n = y+Ux,    z = y−v+U(x+u),
    X = x+u−Ly,  W = Dz+Ln.

Then n, z and z−n = Uu−v are strictly positive by positivity of the slow coefficients, and X > 0 by the initial warm ratio order and u > 0. For any initial pair (i,j) the evolved pair in these units equals

    r^k [(i,j) + t(j+Ui)(−D,1)],    t = (1/r−1)/(1−UD).

This follows by projecting onto the slow direction and taking the fast exponential out of both modes. The third coordinate follows by conservation. In particular H₂−P₁ = r^k(tW−X). Set Y = tW/X. The case of interest requires Y > 1 and

    v W − Y X (Uu−v) > 0

since H₂−P₂ = r^k L[v−t(Uu−v)]. The expression on the left decreases in Y. The verifier first proves it nonpositive at Y = 2 for every physical parameter choice, including the simpler case v ≤ 0. Thus only Y in [1,2] remains.

Put t = YX/W and define

    λ = 1/[(1+t(1−UD))^k + L(y+tn)]
    A = (Y−1) X
    B = L(v−t(Uu−v))
    C = t(L+D)n−(x−Ly)
    E = Ly+M(x+y)+t[L+M(1−D)]n
    F = Ly+M(x+u+y−v)+t[Ln+M(1−D)z].

Here λ = r^k/H₂. The ratios divided by H₂ are (1−λA, 1−λB, 1−λF) for cold and (1−λC, 1, 1−λE) for warm. With Q(a) = a^208 the sign to establish is therefore

    G = L[Q(1−λA)−Q(1−λC)] + Q(1−λB)−1
        + (L/M)[Q(1−λF)−Q(1−λE)] > 0.

No small positive term has been discarded. In particular this formula also applies on the faces where B ≤ 0 and strict comparison already follows analytically.
## Interval verification for 208

In the following commands use binary64 round-to-nearest arithmetic with gradual underflow and no fast-math options. The two pieces are independent. Check for **OK** on each, an inconclusive or interrupted run does not suffice.

    c++ -O3 -std=c++17 -ffp-contract=off evidence/upper.cpp -o upper
    ./upper
    c++ -O3 -std=c++17 -ffp-contract=off evidence/lower.cpp -o lower
    ./lower

The upper part takes d in [1.005,1.015] and uses B13 = d + σ(1.015−d), σ in [0,1]. The lower part takes d in [.5,1.005] with B13 independent. Endpoints are represented exactly in integer thousandths for e,d,T_c,T_h and the independent B13. Other initial endpoints are dyadic. The split weights are heuristics only.

Each part first checks the tail exclusion at Y = 2. It then covers the full nine-variable box, including Y in [1,2]. It accepts leaves by v ≤ 0, the nonpositivity of the necessary condition, B ≤ 0, or a strictly positive lower bound on G. In the first three cases the earlier analytic argument proves strict positivity of G. When all partials in some coordinate are certified nonnegative or all nonpositive, it suffices to recurse at the minimizing endpoint in that coordinate. Simultaneous such replacements are valid because each derivative enclosure holds over the entire original box. Otherwise recursion bisects a coordinate, covering both closed halves. Domain exceptions trigger subdivision, never acceptance. A limit or unresolved leaf makes the result incomplete.

A jet J contains interval enclosures v on the box, c at its computed center, and d of each partial throughout the box. The code uses the ordinary chain, product and quotient rules. In addition to direct interval operations, it intersects v with c expanded by the sum of derivative magnitudes times coordinate radii. This is valid by integration along the segment from the center. The radii are outward bounds even for zero-width coordinates. Error allowances are as follows.

* For each single basic endpoint operation in interval arithmetic the result is expanded by 2^-49 times one plus the larger endpoint magnitude. This covers the endpoint error and rounding of the expansion itself since unit roundoff is 2^-53. The sum of nine nonnegative products for the derivative bound uses 2^-46 times one plus the sum, more than sufficient for 18 operations. In detail a sequence of n relative errors is bounded by n·2^-53/(1−n·2^-53), with any subnormal absolute errors below 2^-1074 per operation absorbed by the additive padding.
* Square root endpoints are checked by outward squaring before use. Integer powers use interval products. For exp, divide the input by 64, use the degree-16 Taylor polynomial at absolute argument below 1/2 (tail at most 2·(1/2)^17/17! < 10^-16), then square six times. For log, scale by exact powers of two into [1,2] and use twice the atanh series in (x−1)/(x+1) through degree 31, including for log 2. The tail is bounded by 2·(1/3)^33/(1−1/9) < 10^-14.
* The upper program evaluates both short polynomials in interval arithmetic. For speed the lower program evaluates these polynomials at single binary endpoints and pads before further interval operations. For exp each monomial in the nested computation acquires at most 48 elementary relative errors, whose bound times the absolute term sum (below 2) is under 2·10^-14, well within 10^-13. For log the transformed argument acquires at most three elementary relative errors, repeated at most 31 times per monomial. With the 15 repeated squarings' factors (the same rounded square is reused), Horner operations, coefficient divisions and final products this is below 160 elementary errors per term. The unsigned sum is below 2, so the error including the tail is below 10^-12. At x = 1 the polynomial is exactly zero. Subnormal additive errors are harmless under these absolute margins. The interval operations after this padding include the rescaling for log and repeated squaring for exp.

## Coverage of the numerical proof

The high-d piece, including the corner closest to reversal, completed. The first implementation finished its Y = 2 test there after 275 nodes and advanced to the low-d piece before cumulative count 104392, then stopped at a preset 150000-node cap while covering the low-d piece. The upper program above isolates the completed first piece with the same arithmetic and branching. The lower program uses the faster elementary functions described above with a separate search cap. The analytic through-three proof and the order-209 counterexample are independent of either search. Only if both pieces succeed does the argument give the much sharper **208 ≤ q* < 209**.

The accelerated low-d run certified the Y = 2 tail in 1277 nodes. Its finite-box traversal stopped at an execution cap of 195000 nodes. I verified the through-208 comparison on d ≥ 1.005 and the through-three comparison globally. The stronger global 208 lower bound remains pending a successful replay of the low-d traversal. The supplied program defaults to a higher cap for this purpose.
