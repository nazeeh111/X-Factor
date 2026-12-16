# Independent reading of the four-state problem

I assessed the 20 reports separately against support/question.md. Thirteen papers prove at least one full exclusion. Seven reach the intermediate compact milestone. Every paper has a report, a reproducible finite example and positive scientific credit. No central claim is shown false. In particular, one report announces a theorem without developing its proof. That claim earns no credit.

## Interpretation and baseline

The amplitudes belong to a **left** slow mode for a probability-column generator. I used bath thermal units, positive symmetric conductances, dimensionless inverse-temperature ratios 0 < h < c < 1 and the colder amplitude as denominator. Strict signs, a 1% gain and a 0.001 applicable margin are three different conditions. For an exclusion to earn level 3 it suffices to rule out one of the quantitative targets over its whole domain. A residual proof with only sign assumptions can do this. A bound allowing gains below 1% can also do it. A joint example would have to satisfy both numerical floors with either h ≥ 0.10 or span ≤ 6. The observed compact examples miss at least one floor.

The supplied powers give b(h) ≈ −0.175982141013 and b(c) ≈ −0.178135806517 with f₁ = 1. I obtain 0.00102316810763947 < m < 0.00102316810763948 and 0.01209002022505677 < G < 0.01209002022505678. Triple 124 limits m. The span is over 15 and h is near 0.02. This is a control. The supplied numerical search, change of preparations, one-edge exclusion and covariance observation do not imply the new results. The compact lower bounds below exceed both Appendix A figures and the registered level-2 thresholds. Each full exclusion ranges beyond the supplied conductance segment and handles nonmonotone modes. No external literature or priority inference enters this assessment.

## Independent finite calculation

For q = exp(−x), put D = diag(q). I formed the full symmetric matrix A with off-diagonal entries −qᵢ qⱼ dᵢⱼ and row sums zero. The matrix A equals D(−Mᵀ). Its quadratic form is a sum of positive edge weights times squared differences. The kernel is the constants. For y > 0, the negative inertia of A − yD counts decay rates below y, including zero, by congruence with the symmetric representation. The ratios of consecutive leading principal determinants are its scalar pivots, starting with determinant 1 in dimension zero. I require every determinant used in a sign decision to exclude zero. I bisect between 1/1024 and 128 using the negative counts, checking that the final endpoints have counts one and two. This proves a simple first positive eigenvalue. At that value the first column of the adjugate of the pencil is nonzero by its first entry. Normalizing this column gives f. I also checked that the weighted mean and all four equations enclose zero.

I evaluated both normalized branch expressions directly with the three original rates. All positive examples used high on 123, 124, 134 and low on 234, with strict switches and positive signs on both branches. In general I would take the smaller at exact equality and fail an unresolved switch. For a triple with ordered conductances A, B, C and relative upper weights z, r, division by the lowest bath weight gives the signs of z(C−B) and (1−z)(A−B)+(z+r/2)(C−B). The switch occurs at A = (B+zC)/(1+z), and the second expression there is (2z/(1+z)+r/2)(C−B). It increases with A. Thus a strict applicable sign implies both signs, also at ties. This implication does not transfer a numerical floor to an inactive branch. Several 124 low margins illustrate that distinction.

The verifier uses integers in units of 2⁻³⁸⁴ with directed floor and ceiling. Exponentials use decreasing alternating terms through degrees 78 and 79 at a nonnegative argument divided by 64, followed by six squarings. Logs first reduce the ratio to [1,2] by powers of two and sum the odd series in (x−1)/(x+1) through power 223. Twice the next term bounds the remaining series before the common factor 2, since successive ratios are at most 1/9. The powers of the control are taken as rationals. Each projection uses its own partition sum. Both are strictly negative in the f₁ = 1 convention on the checked examples, so G = 1 − b(h)/b(c). Rounded displays carry no decisions. Narrow examples use exact rational inputs, including those with small energy gaps or gains much smaller than machine precision. The initial and changed numeric inputs of the negative controls in papers 08 and 17 were evaluated separately.

## Compact witnesses

These are simultaneous lower bounds at each paper's specified point or named row. All spans here equal six except for 03 and 20, whose primary examples use −log(0.002479) between 5.99990002592908 and 5.99990002592909. The verifier contains the actual x or q, d, h and c for each row and emits enclosing bounds for every triple. The final column is the grade for the **whole paper**.

| Paper | h | c | m greater than | G greater than | Level |
|---|---:|---:|---:|---:|---:|
| 01 | 1e−6 | .054 | .00100186585097 | .00960802651367 | 3 |
| 02 | 1e−6 | .0539 | .00100077936867 | .00960140464476 | 2 |
| 03 | 1e−5 | .054 | .00100013936085 | .00961031878834 | 3 |
| 04 | 1e−7 | .054 | .001010131537216 | .009576964757897 | 3 |
| 05, refined | 1e−10 | .05393773453961308 | .001000000009 | .00961653 | 3 |
| 06 A | 1e−10 | .053937604373 | .00100000002951 | .00961653059915 | 3 |
| 07 | 1e−6 | .0539174 | .00100107903828 | .00960825167130 | 2 |
| 08 | 1e−9 | .053936 | .00100006146234125 | .00961568092821858 | 3 |
| 09 | 1e−6 | .053937 | .0010000705001605 | .0096157156831427 | 3 |
| 10 A | 1e−10 | .053937605 | .00100000000991 | .00961653083384 | 3 |
| 11 C | 1e−10 | .0539376 | .00100000066764 | .00961652742182 | 3 |
| 12 | 1e−6 | .053898 | .00100104971232 | .00960096481322 | 2 |
| 13 | 1e−7 | .05 | .001000322473451 | .009566352711782 | 3 |
| 14 A | 1e−10 | .0539376 | .001000000027780 | .009616530780479 | 3 |
| 15 B | 1e−9 | .0539 | .00100000019967 | .00961651543464 | 3 |
| 16 | 1e−7 | .054 | .00100056873895077 | .00961115738274868 | 2 |
| 17 | 1e−9 | .053936 | .00100006146234125 | .00961568092821858 | 2 |
| 18 | 1e−6 | .053898 | .00100104971232 | .00960096481322 | 2 |
| 19 | 1e−7 | .054 | .001010131537216 | .009576964757897 | 2 |
| 20 | 1e−5 | .054 | .00100013936085 | .00961031878834 | 3 |

## Technical findings by paper

File names below are relative to the paper in question. The report is report.md unless another source is specified. A frequently recurring number is the unique solution τ of exp(−1/(1−τ)) = 3τ/(1−τ). I independently bracketed it in (0.09899157811385210658, 0.09899157811385210659). This is below 0.10. For sharpness at strict signs, it is essential that the coincident low energies serve only as limits, and that fixing h and then c precedes passage to sufficiently small positive separation. I checked those steps in each paper claiming sharpness. No uniform fixed positive margin follows from them.

### 01

After subtraction of λ/Σq, the fourth pivot is positive by positive semidefiniteness and the unequal edges to level four. The rank-one Schur complement gives the strict product sign in the sign lemma. The fourth equation and weighted centering give positive proper partial sums. In the B = 1 cases I verified the two eliminations, including the reversal of the comparison with U when L > 1 and the identity D_L − Q(g−L) = ZL when L < g. In the latter case the positive V contribution dominates the term divided by D_g. For the projection comparison, T₄/R ≥ T₃/Q suffices to absorb the correction in case (iii), and T₂ + T₃ ≥ 0 handles case (i). In the scaled estimate, the maximum of (c−s)exp(−c) is exp(−1−s). The split at a = 0.25 or b = 1 and the two weighted-average bounds cover the positive domain. I checked the two 250-cell bounds in evidence/constants.py and independently bounded the same functions with 500 cells. The bound on positive log growth is 0.225 for width 0.03 and zero afterwards. Thus G < 0.00675 for the full hot target. This does not prove absence of all strict reversals. The point in evidence/verify.py is limited by 234.

### 02

The quotient determinant in evidence/verify.py has positive second derivative through the upper endpoint of the first bracket. Its signs and convexity isolate a simple slow root. A nonvanishing centered lift then gives the compact witness, limited by 234. **Major gap for the hot question.** Evidence in evidence/hot-proof.md calls its bounds intended and defers the algebra to a final version. The bounds on the last component, the treatment of every possible v and the resulting uniform derivative comparison would have to be established here to change the grade. The note makes no completed exclusion claim.

### 03

In the translated three-coordinate action, the first row couples strictly to both remaining rows. Increasing the last conductance to B, when needed, preserves the strict contrast signs. A zero of g would contradict the Rayleigh bound because the difference in the displayed comparison is S H₁₂₄ + v[(1−u)(B−ℓ)+uε] > 0. The centering and the two forms of N₁ yield a weighted mean for F/T. I checked that the subtraction in N₂ and N₃ raises their relative decay rates, so using A₁ is conservative. The only possible positive part has 1/9 ≤ α < 1/6. Including the two top weights through the factor exp(−2d₀) justifies the 2.32 denominator. The tangent to H at 0.10 and integration give (0.383 log(383/266)−0.117)/2.32 < 0.00983. This suffices for the full hot exclusion. The exact-weight point in evidence/certify.py has limiting triple 124.

### 04

The contrast action has strictly negative off-diagonals. Subtracting its coordinate eigen-equations yields (2) and (3) with F = Qv−su positive. In the u > v, u ≤ 1 case, keeping F = Pv−sΔ in the W−U bound gives the correction in (5), bounded by δt/P. For u ≥ 1 the two coefficient alternatives in (6) give (7), which is preserved in the affine test in 1/u. For nonpositive Δ the derivative sign is direct. For positive Δ the division by στ leaves an increasing expression. At the threshold, y ≥ 4 follows by the mean bound and the u ≤ 1 case by maximizing exp(−θz)(az−y). On the remaining rectangle I checked the changes of variables in (10)–(11). For example Pσ−(1+ρ)(s+H) equals P(σ−s)−s(ρ−r)−(1+ρ)H. In evidence/hot.py the φ integral is decreasing and endpoint enlargement covers x = ay. The complete recursion accepted 2,230 boxes through n = 128, with normalized lower bounds 0.000041593624805 and 0.309331796409384. It uses the interval types from evidence/certify.py. The isolated limiting block eigenvalue gives the O(y²) fourth contrast and the stated derivative limit. This proves a sharp strict exclusion. The compact point is limited by 124.

### 05

With the shifted conductances, multiplying the first row by Y and using BY−(u+vA)(A−B) = AZ gives both eliminations. The A ≥ 1 subcase uses Z ≤ (1−κ)B under the contrary assumption to bound the β term. These arguments give the strict signs of all three coefficients in the amplitude decomposition. The S₀ derivative has the stated sign since E(1−u/κ) ≤ x/2. The derivative of the shifted mean with respect to the middle gap is bounded by (1+1/e)/3 < 1/2. The positive weighted average of component ratios then gives (4) with the correct colder denominator. The lower cluster has a separated slow rate and fourth entry of order ε². The limiting ratio is consequently sharp when positive gain is allowed. I checked the optimizer equation and the signs at h = 0.06300190 and 0.06300191 from evidence/check.py, and the gain supremum in (0.01692346,0.01692347) for span ≤ 6 under strict signs alone. Its span 6.04 witness misses the span requirement. Narrow examples near the hot limit have tiny m.

### 06

Both exclusions are supported. For the analytic one I verified the weighted contrast signs, the elimination with determinant JH, and the two cases in the proof of (4). In the b ≥ c case the coefficient of T−S is controlled using k′ < k even if a < b. The mean estimate on the lower three states and the exponentially weighted midpoint inequality give the ordered differences needed to apply (4) to (6). In (7), the adverse contribution is at most 5/e < 2. For the limiting family the signed perturbation has nonzero eigenvalues (1±√7)/2, so its isolated slower branch has fourth entry O(ε²). This proves the sharp strict hot result. The one-percent tangent test in evidence/verify.py also checks out, including positivity to the left of 0.3 by the derivative shape.

For the **span bound** I checked each reduction separately.

* The derivative in (7) with rₛ gives strict decrease since 5/(2e)+3j < 2+2j. The C−kB argument uses the strictly faster logarithmic decay of the larger gap. If b ≤ rₛ the remaining combination also decreases. Otherwise taking any allowed β removes a nonnegative multiple of C. Suppressing X in the denominator increases the later-to-earlier ratio. The sign expression for P′ is decreasing. The resulting comparison against P₀ persists when W is increased since P₀ is the displayed weighted mean and 2+v+j < 4q₍*₎. Thus testing W = 5 and 6 covers the required ranges.
* I re-expanded (8). The lower log series gives y₀ ≤ Y/W and all omitted binomial terms are nonnegative. Over a p interval the largest β is D B₍*₎ and the smallest β/(1−p) is B₍*₎. This explains why the same endpoint works with opposite signs. In evidence/span.py, flooring preserves the polynomial lower bound. The coefficients of degree ≥ 2 remain nonnegative. The derivative bisection retains a minimizer even at either endpoint, and the left tangent gives a valid lower bound. The five complete counts are 4, 5, 11, 16, 98.
* Equations (10) follow from the centered mode equations. In (11) the endpoint bound for the factor multiplying βξ is below 15 at p = 0.6, l = 0.007 and decreases with p. In the p ≥ 0.83 part of (12) the larger ratio is bounded by (p+0.0035)/(p(2+2p)), below 0.275. These bounds give Q > 0 and E₀ > 0 before any division by them. Original rate scales in (13) are valid on 124 and 134. On 234 the switch alone gives the larger coefficient on the high branch. The smaller p applies only after ruling that branch out using ξU₀ > χ(MK+E₀d). The subtraction eliminating V uses U₀ > 0, L₀−U₀ = (η−χ)d and U₀+χgK = p(ξ−χ)d. This recovers (16) after discarding the favorable term, with the inequality in the necessary direction.
* I checked the integer lower and upper products, clips to known nonnegative factors, and the left and right sides against (16). The coordinate box spans p from 0.6 through 1 in three cap bands, ξ from 0 to 0.625, α from 0 to 0.029 and l from 0 to 0.007. Reduction of upper endpoints uses only necessary bounds. Each split shares its boundary, unresolved leaves raise errors, and all products are rounded outward. The replay certified 2,899, 4,575 and 58,518 retained boxes. This rules out G ≥ 0.0097 for m ≥ 0.001 and span ≤ 6. Witness A gives a lower bound on the constrained supremum. Whether it maximizes the gain is unresolved. B and C miss both additional constraints, and D relaxes the margin.

### 07

The alternating determinant signs at the four cut points exhaust the degree-three quotient. Its first two rows have a cross product whose lifted centered value at entry one is nonzero. The exponential remainder and normalizations in evidence/check.py are adequate. Triple 124 limits the example. The restricted hot search is inconclusive. A qualifying hotter example, a larger compact gain at full m or a complete exclusion would be needed for level 3.

### 08

Evidence in evidence/reduction.md establishes the convex strict sign domain and the consistent orientation. At a hypothetical v = 0, (3)–(5) exclude each sign of w. The reference point has v = 1. In (6) the loss from sv/n is bounded by d/12, and for v ≥ 1 the split at w = 1 gives the two affine alternatives. In evidence/temperature.md I checked the endpoints at v = 0 and 1 and the slopes. In (12) expanding gives the coefficient 2+(1−c)U on J. The trapezoid estimate in (13) holds for a ≥ 9. For the second slope the last gap is genuinely positive since 25/144 < 11/63. The proof includes equality at the proposed boundary and all t from h to 1. The limiting mode has third entry −1/(9/2−ℓ) under this normalization and fourth entry O(ε²). Hence the stated condition at fixed physical span is both necessary and sufficient for strict signs. The examples and negative controls in evidence/verify.py include a positive gain above 3.95659e−16 near the boundary, well below the quantitative floor.

### 09

The proof here establishes the comparison for arbitrary 0 < U < V. In Case 1, F > uE makes the coefficient on c positive after eliminating b. In Case 2, the contradiction for a ≥ b uses the sign of Q from (5), while a < b implies b ≥ 1/(Z−1) and the separate k′ estimate. The weighted midpoint bound and Jensen's inequality give both ordered thermal differences. The 5/e estimate gives strict derivative sign from τ. The gap to the fourth contrast in the perturbation keeps its contribution of order ε² and justifies the sharp limit. Evidence in evidence/verify.py separately verifies the span-six point and a near-threshold point at h = 0.09899. Its independently specified fourth energy is sufficient for that calculation. The report leaves the compact target open.
### 10

The fourth pivot and nonzero off-diagonal difference after elimination imply rank one of the Schur complement, fixing the signs of the partial sums. In (2) the first two bounds use 123 and 124. When g exceeds L and B, β < 0 allows use of 134 if γ > 0. If B < L the split at Qd = PZL covers the possible nonpositive γ. I checked the four combinations of the T terms, including the case B < L < g where only Tᵧ needs control. The envelope (6) follows by maximizing at the threshold or restricting to the lower root and subtracting the positive offset. The D(v) check in evidence/constants.py covers [0,2.6] and the analytic tail starts at 2.6. I also checked the two bands using 520 cells. Variance bounds integrated backwards give the stated sufficient cutoffs for excluding 1% gain. The example family has a separated fourth contrast. For h below τ the report explicitly leaves the upper-root exterior unclassified. In evidence/verify.py I retained the D-row scaling of the three conductances into 4. Rows E and F use ε = 1e−18, making direct floating-point discrimination unreliable. The positive bounds in those rows concern strict reversal only.

### 11

The three off-diagonal forms are strictly negative. In (3) and (4) the sign of the fourth-state correction changes the useful elimination according to V ≥ W or V < W. The resulting two lower bounds in (2) follow by comparing the two braces after subtraction of C. I checked D₂+D₃ = Tμ−E and that the slope in s₀ is positive by the midpoint estimate. In Section 3 the replacement of z decreases D₂/(1−z), the w dependence is affine, and H has positive X slope. For the Y endpoints the second product is increasing or concave once H > 0. This justifies reducing to the eight sign tests. In evidence/polynomial.py the first scale is 1000(1+a)ρS. The transformed coefficients arise from multiplying each monomial by the missing powers of the positive denominators. Their sign and the constant term suffice on the open domain. In the rate extension, the code uses gS and a scale of 100000(1+a)gS. The common extra factor 100 produces H(89C+100D)−33C². The six k bands and two b intervals cover the required range including shared boundaries, with checks at the extreme b and g powers. The final rational power comparison gives h < 0.06374 as necessary for G ≥ 0.01. The sharp strict threshold follows from the lower cluster with W₀ = (√7−2)/3. The argument in evidence/check.py includes the point at h = 0.05728 and the span 6.0391 point, each outside both additional constraints.

### 12

Evidence in evidence/check.py uses forward differences and partial summation as inverse coordinates modulo constants. The three determinant crossings isolate all positive roots. The centered partial sums of the first kernel vector give the witness limited by 234. The additional exclusion also stands. The fourth-row Rayleigh comparison, first difference and third contrast force all three proper weighted sums positive. Summation by parts then bounds each log derivative strictly by μ(t)−1/(1−t). This covers every h ≥ 0.10 when x₃ ≤ 0.01, plus every h ≥ 0.38 regardless of span. In the stated d₁₂ interval the mean bound is independent of the conductances. At 0.01 I checked both residuals exceed 0.01 after normalization and λ exceeds the value for the three flattened links, consistent with the nonmonotone mode. The exclusion leaves x₃ > 0.01 at intermediate h untreated. A bound there sufficient for the full hot domain would change the decision.

### 13

In the rank-one reduction the high residual for the modified triple gains a positive correction under β ≤ β₀. The quadratic is convex and nonpositive between 0 and β₀. This proves the needed strict shape bound. The positive decomposition and logarithmic decay rate of zb−ua justify the weighted drift comparison. In evidence/exclusion.py the φ quotient decreases with its lower bath weight argument when the upper preparation weight is held fixed, so use of the lower endpoint for that bath weight gives an upper bound. The minimum of the difference of exponentials occurs at an endpoint. Each peak is clamped to the interval, and the last peak covers all remaining larger energies. The seven bands, in order, used 2,152, 2,889, 2,000, 956, 589, 318 and 256 boxes. The independent tail estimates for t ≥ 0.4 or r ≥ 50 close the domain. Integration gives 54/10000 for the log ratio and strictly less for G. The primary point in evidence/check.py is limited by 234.

### 14

The rank-one geometry again forces β > β₀. In the two β ranges the signs of w₁ and w₂ justify the differing uses of 124 and 134. I checked the lower bounds on δ/H and the interpolation through H_D, including T H_D−H_B = a−z. For the derivative it suffices to subtract ρᵢs exp(−ts) since Z(s−μ) ≥ s. In evidence/exclusion.py, negative peaks use the upper t endpoint while positive peaks use the lower one. The last peak uses 1−ρ and includes the whole unbounded high-energy interval. The ten bands for each index certified 5,853 R boxes and 1,971 D boxes. The omitted small-r D corner on the first band is covered in the text by splitting at y = r/10. The strict threshold and its sharpness follow, with the limiting low-cluster vector (4,−3,−1,0) of rate 2+v. In Section 8 the two translated-vector derivatives are minimized at zero in the stated cases, and after the resulting ordering the exponential sum has at most one derivative zero. This explains the h ↓ 0 restriction for compact reversal. The compact B point in evidence/check.py reaches G > 0.009787049850509 with m > 0.000950000026737, below the full m floor.

### 15

The ordinary Gram matrix follows by congruence after subtracting λ on the weighted mean-zero space. In (4) and (7) both plus residuals are original-rate expressions. The negative dot product of U₃ and U₄ and the two sign cases exclude v ≤ 0. In the δ < 0, v ≥ 1 case, the multiplier P₀(v+1) removes n and γ < (v+1)/(v+5) ≤ v/3, which controls the sign of the remaining k correction. In case II the error βT ≤ By/e when E > y is small enough. In case I only K₀ > 0 can permit growth, and centering the middle vector gives the required Zb ≥ vK₀. The shifted mean then bounds the logarithmic derivative whenever it could be nonnegative. The limiting family realizes the profile for positive growth as the two margins are allowed to shrink. Part II uses the maximum at the unique crossing of the two slopes. I reproduced the opposite 1% comparisons at .063001903 and .063001904 from evidence/gain.py. The checks place the infimal span at about 5.418486894 for strict m alone. The finite examples in evidence/verify.py give no joint solution, including E with h = .057 and span 15.

### 16

Evidence in evidence/check.py uses a full determinant with the known zero and three disjoint positive brackets, then an invertible three-by-three minor. Both normalized branch margins exceed .001 in the compact example. **Major missing link.** The last paragraph announces a global hot theorem and says a proof follows. The report ends there. Evidence in evidence/polynomial.py verifies signs of polynomials built from S, C, D and H. Nothing in this paper derives them from the mode, specifies the necessary domain reduction or proves that those signs imply the thermal claim. A complete derivation covering all energies, conductances and preparations could change the grade. The unsupported headline is unverified. There is no counterexample establishing it false.

### 17

Evidence in evidence/verify.py certifies the compact point using the cubic signs at 0, 2, 4 and 10 and the nonvanishing centered lift. The two negative controls change the reversal sign and the triplet feasibility as stated. The sign and affine restrictions in evidence/reduction.md supply a useful reduction, ending at candidate half-planes. They lack a temperature comparison converting these conditions into a full exclusion. Such a comparison is the missing observation for a higher grade.

### 18

The report and evidence/check.py give a degree-three adjacent-difference argument, with exact outward enclosures and triple 234 limiting. The selected example is well inside the intermediate threshold but has G < 0.01. The variable-span hot search establishes no exclusion. A qualifying new point or complete obstruction would be needed at level 3.

### 19

Evidence in evidence/certify.py isolates three sign changes of the quotient determinant. The centered vector from the last two rows is well defined. The reported 124 margin and both signed projections give the stated bounds, including G < 0.01. The search procedure makes no global claim. Higher credit would require a joint witness or proof over a complete target domain.

### 20

In the quotient matrix I checked the contradiction at a zero of g and the decomposition into the three centered directions. Combining rows 1 and 4 yields the alternatives (4). In the second, the lower bound for s is positive after the separate wp ≥ 1−u case, so enlargement of the denominator preserves the direction. The identities for N₁E₁, N₂E₂ and M₃ give (5)–(6). For i = 1, (8) controls the factor lost to the fourth mode, including the split at v = 1/2. For i = 2 the atanh bound implies H ≥ (1+s/4)² and the quadratic comparison at y = 2 has negative discriminant. The limiting three-state spectrum has a separated slower root and f₃ = −1/(5−λ₋). These steps prove strict exclusion and sharpness. I replayed the symbolic checks in evidence/proof_checks.py. Evidence in evidence/certify.py uses higher Taylor orders than the primary example's exposition requires. Its additional tuned cases use exact ties at the margin floor across 124, 134 and 234. I verified these by rational arithmetic, separately from floating displays. In particular the code-only A case has m = 0.001 and G > 0.00961653055581 within span six. Those additional points did not supply a missing step for the grade.

## Repetition, provenance and interpretation

All paper.txt files give paper labels. I saw version clues in the prospective final-version wording of 02, the abrupt ending of 16, repeated inputs, common section text and identical search sources. I found no explicit participant identity in the substantive material. Names from the supplied prior work are references. No identities, run times of discovery, ordering of participants or publication priority can be inferred here.

* Papers 01 and 10 share an elimination approach and use different witnesses. Exact shared inputs occur in 02 and 15 A, 03 and 20, 04 and 19, 05 and 07, 06 and 09, 08 and 17, 11 and 16, 12 and 18. The 13 and 14 analyses share the Schur reduction but use different compact points.
* The same hot threshold appears with different proofs or levels of detail in 04, 05, 06, 08, 09, 10, 11, 14, 15 and 20. Papers 01, 03 and 13 prove sufficient quantitative exclusions. The sharp open boundary in 08 is stronger than a lower-span exclusion alone. Paper 06 additionally excludes the quantitative compact target.
* Important comparison differences include unfinished versus complete hot arguments, the added scope of 06, the energy restriction in 12 and the extra code-only cases in 20. No omitted derivation was imported from a related paper. No apparent priority follows from a repeated result. I credited only results beyond the evidence supplied with the question.

## Safety, reproducibility and limits

I verified the SHA-256 entries in evidence.json against all 83 named inputs before considering execution. The publication contains my own pinned input map, inputs.json. The verifier checks the map and every named file before allowing any submitted Python to run, and checks each copy again. I inspected all distinct executable sources, including the two local imports. No paper instructions were used as shell commands. The scientific checker is independent of the submitted Python and uses no grades as input.

The following are my safety decisions. All paths in this table are inside the named paper's evidence directory. For the Python entries I allowed only arithmetic, local imports as identified here, and diagnostic printing in a separate fresh directory for each run. All Python calculations completed with assertions enabled. The bounded polynomial tests of 16 are safe to run even though their scientific role is not established. Exact duplicate sources were checked by hash and their associated papers were assessed separately.

| Papers | Source | Decision and basis |
|---|---|---|
| 01, 10 | constants.py and verify.py | Replayed. Finite rational grids, bounded bisection and interval pivots. |
| 02 | verify.py | Replayed. Growing bracket bounded by trace, then finite bisection. |
| 03 | certify.py | Replayed. Exact rational weights, halving to reduce logarithms, finite root scan. |
| 04 | certify.py and hot.py | Replayed. Local import of this paper's certify.py, cached scalar bounds and subdivision with a depth guard. |
| 05, 07 | check.py | Replayed. Fixed-order sums and a finite collection of sign checks and bisections. |
| 06 | span.py and verify.py | Replayed. Guarded recursive polynomial and rate bounds, finite input list, bounded root and tangent checks. |
| 08, 17 | verify.py | Replayed. Fixed grids, finite bisections and two negative controls. |
| 09 | verify.py | Replayed. Bounded scan, Taylor and eigenvalue calculations. |
| 11, 16 | check.py and polynomial.py | Replayed. Fixed determinant brackets and exact finite coefficient expansions. |
| 12, 18 | check.py | Replayed separately. Same bytes, bounded Taylor and determinant calculations. |
| 13, 14 | check.py and exclusion.py | Replayed. Finite input lists, cached bounds, interval splits with strictly interior integer midpoints or assertion failure. |
| 15 | gain.py and verify.py | Replayed. The local import is this paper's verify.py. Root brackets and the trace guard are bounded. |
| 19 | certify.py | Replayed. Fixed grid and cubic sign isolation. |
| 20 | certify.py and proof_checks.py | Replayed. Bounded algebra, exact coefficient identities, powers and root brackets. |
| 02, 15 | search.cpp | Read only. Duplicate randomized optimization with a retry loop and no certificate role. |
| 04, 19 | search.cpp | Read only. Duplicate floating cubic scan. Its search range cannot prove exclusion. |
| 08, 17 | search.cpp | Read only. Duplicate floating optimization with runtime selected by arguments. |
| 12, 18 | explore.cpp | Read only. Duplicate Jacobi optimization with initialization retries. |

I ran no C++ search, fetched no external material, and made no claim about discovery costs or literature priority. The executable checks verify arithmetic and the submitted finite certificates. The reductions, quantifiers and limiting arguments are mathematical checks by hand. The independent code does not mechanize the full proofs. In particular I audited the semantics and successful coverage of the submitted multivariate subdivisions and polynomial expansion. The check of each numerical witness uses the separate full-matrix calculation above.

### Portable replay

From a writable scratch directory, with the publication available there or via a relative path, use Python 3.10 or later and its standard library. PACKET_DIR denotes the directory containing support and the paper directories.

```sh
python3 -IBS verify.py PACKET_DIR
```

Keep inputs.json beside verify.py. The script uses isolated Python, a separate temporary directory per program under the working directory, and a 900-second wall limit per submitted program. A changed input, unchecked sign, failed bound, nonzero child exit or timeout leads to a nonzero exit. The submitted scripts receive no shared paper state. The initial development run hit a permission error while removing a temporary directory after a successful child exit. The final replay tolerates temporary cleanup errors. A restricted host can therefore retain scratch directories. This has no effect on checks or published inputs.

I ran the independent checks and the replay portion in separate batches under the same isolated Python settings. There were 57 positive-example calculations counting the prior control once and repeated inputs separately, plus the two negative checks per applicable report, the family point in paper 12 and the independent scalar checks. Recorded process CPU and elapsed times in seconds were as follows.

| Successful batch | CPU seconds | Elapsed seconds |
|---|---:|---:|
| Independent numerical and scalar checks | 11.44513 | 459.14638 |
| Submitted programs, papers 01–11 | 19.15699 | 941.54542 |
| Submitted programs, papers 12–20 | 4.16564 | 176.59067 |

Submitted CPU sums child process times measured around execution of each program. Elapsed in those rows sums wall times per child. Batches overlapped. These are measurements under the available host scheduling, excluding hand analysis and preliminary retries. The independent calculation obtained the 01 lower bounds above −0.036962 and 0.069231 on its two ranges, the 03 integrated bound below 0.009750, the 06 tangent value above 2.30e−9 with absolute derivative below 2.21e−11, and upper bounds below 0.215272 and −0.092215 on the two 10 bands. The optimized envelopes at .063001903 and .063001904 gave gains respectively above .010000000351 and below .009999999725. These confirm the direction of the close inequalities without altering any submitted argument.
