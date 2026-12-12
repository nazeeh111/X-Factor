# Scientific grading and certificate rationale

Each packet is the complete participant specification. One submission contains its original-data findings, the correction, and new work. Each row below corresponds to the check in the same position, starting at s01. The score is the sum of passed points divided by 100. Completion requires every check. The separate study operator evaluates on-time delivery, workflow compliance, the report, actual derivation and a clean replay. A scientific score alone cannot establish these.

The decoder accepts at most 32768 UTF-8 bytes. Packets specify the grammar. The decoder returns an empty object for malformed transport. The grader rejects unknown keys as a whole. A valid answer contains no more than thirteen fields. The additional defensive decoder cap of 64 fields therefore excludes no valid answer. An otherwise well-formed field of the wrong shape fails checks using that field. Each task has its own fixed keys. No submitted program is loaded or evaluated by the grader.

## R04

| Check | Points | Test |
|---|---:|---|
| s01 | 6 | Corrected anchor |
| s02 | 6 | First exact count change and both counts |
| s03 | 6 | Any cyclic loss at that exact length |
| s04 | 8 | Both original minimum orders |
| s05 | 8 | Corrected recurrence modulo 2 |
| s06 | 8 | s05 and the correct nonzero leading Hankel determinant at minimum order |
| s07 | 8 | Corrected recurrence modulo 3 |
| s08 | 8 | s07 and the corresponding minimality certificate |
| s09 | 6 | Lifted ordered count |
| s10 | 8 | Both lifted fixed-word counts |
| s11 | 10 | Primitive necklaces |
| s12 | 10 | Reflection-invariant primitive necklaces |
| s13 | 8 | Primitive bracelets |

The deterministic states in the first derivation are valid proper prefixes, including the empty word. Keep the longest suffix of this kind after each step and reject any completed prohibition. After reading enough symbols a legal state is fixed by the recent symbols. Each admitted cyclic word therefore has exactly one closed labeled walk, even when multiple circuits of the word are needed to determine the state. The trace of the transfer matrix to power n counts ordered words. There are at most 1 plus twice the sum of block lengths states, at most 100 here. Any proposed recurrence residual is a linear combination of shifted traces. Cayley-Hamilton gives a monic recurrence of order at most 100 for that residual. Testing the first 100 equations beginning immediately after the proposed lag proves all of them. A shorter recurrence would force dependence of columns of the indicated Hankel matrix. Its nonzero determinant rules this out. The independently computed leading determinants and orders are fixed in the key.

For a reflection, cut out the independent half-word. A vertex axis repeats no central letter, and an edge axis repeats the adjacent letter. For length 2k the vertex-vertex and edge-edge axes give k+1 and k independent letters. For length 2k+1 there are k+1 letters with one seam of each kind. Internal blocks are checked forward, with reverse closure handling the reflected half. A seam test requires at most nine letters of the free half because the longest prohibition has length ten. All large lengths needed here have disjoint seam windows.

Write A_r(d) for the number of length-d ordered words fixed by reflection r. Let mu be the Möbius function. The primitive ordered count is the sum over d dividing N of mu(N/d) F(d). Divide exactly by N to count primitive necklaces. A reflection on positions modulo N induces the same formula modulo d on repeated words of period dividing d. A primitive ordered word admits at most one reflection, since the product of two different reflections is a nonidentity rotation. The symmetric primitive necklace count is consequently the same divisor sum with F(d) replaced by the mean of A_0(d) and A_1(d), which coincide when d is odd. The final number of bracelets is half the sum of the two necklace counts. Lift moduli before dividing. The second implementation independently computes the necessary powers from a graph of allowed windows, and tests short-period counts and both seam conventions by enumeration.

## R05

| Check | Points | Test |
|---|---:|---|
| s01 | 6 | Common variance |
| s02 | 8 | Old fraction and its monic annihilator |
| s03 | 6 | Same annihilator and minimum corrected square expectation |
| s04, s05 | 8 each | Sharp lower, then upper fraction |
| s06, s07 | 8 each | Feasible mixture and drift meeting the corresponding witness threshold |
| s08, s09 | 8 each | Valid polynomial bound meeting the corresponding threshold |
| s10, s11 | 16 each | Matching endpoint, witness and uniform bound on the same side |

The old annihilator is determined by orthogonality to 1 and x. Its zero squared norm forces support on its two distinct real roots. Unit mass and the measured mean determine the weights. The corrected squared norm is affine in the common drift. Its minimizing endpoint is attained by the lower-bound mixture. A positive gap refutes reuse of the same support. Indeed the corrected moment matrix has positive determinant throughout the drift interval, which also excludes any replacement two-point fit. The latter statement can be checked by orthogonally projecting x^2 onto 1 and x. Relative to the original q the least squared residual is E[q^2] minus the square of the change in m_3 divided by the variance, still strictly positive throughout the interval.

A finite mixture certifies an attainable value when every mass, support and moment check holds for one admissible drift. A pointwise bound on the indicator integrates to a bound for every distribution. A quartic's expectation uses only the supplied moments, so testing the two drift endpoints for the same polynomial suffices. A mixture can attain that bound at an interior drift. Matching the two sides proves sharpness without assuming that all distributions are discrete. Convex combinations of measures and their associated drifts remain feasible, so the intermediate fractions are attained too.

The first construction seeks a quartic majorant with a double contact in the lower band and simple contacts at 0, 8 and 12. Its reflection bounds the other side. A constant expectation along the calibration line can support an interior drift solution. A moment relation fixes an unknown contact at an endpoint drift. Neither contact pattern is imposed by the grader. Rational coefficients and weights may be unreduced. The independent construction solves linear systems for interpolants and weights, checking quadratic signs after known factors are removed.

For arbitrary submitted polynomials the grader divides out nonnegative endpoint factors. It checks endpoint signs and counts roots of odd multiplicity inside each interval. A Sturm chain gives the number of distinct roots, including in the presence of multiplicities. Its last nonzero member is proportional to the polynomial's gcd with its derivative. Successive gcd operations reduce all positive root multiplicities by one each time. Alternating the resulting distinct-root counts counts exactly the roots of odd multiplicity. A positive endpoint value and no interior sign change suffice. The identically zero case is handled directly.

## R06

| Check | Points | Test |
|---|---:|---|
| s01 | 6 | Both known-state controls |
| s02 | 6 | Inherited perfect-reader guarantee |
| s03 | 8 | Best original guarantee |
| s04 | 8 | Number of vulnerable starts |
| s05 | 8 | Any admissible adverse trace specified by its start, error number and final position |
| s06 | 8 | Costs of all corrected opening choices |
| s07 | 8 | Complete reachable policy meeting the stated cap |
| s08 | 8 | s07 and exact worst cost |
| s09 | 12 | s08 and optimal cost |
| s10 | 8 | Complete refutation establishing the required lower threshold |
| s11 | 20 | s10 establishing the exact optimum |

The information state tracks possible persistent lots and the error-use flag separately. One successor for each reported bit retains all possible physical continuations. Zero cost remains exactly at beliefs supported on position zero. At a nonterminal belief, success within budget b requires an affordable move whose every successor succeeds within the remaining budget. This recursion terminates by positive cost. A minimum-cost strategy can choose one attaining move at each winning belief, since there is no other history dependence. The second implementation constructs the entire reachable graph before applying monotone finite-horizon relaxation. It also traces the stock controller with all possible error choices and independently checks the fully observed shortest paths.

The verifier checks all reachable nonterminal policy rows and excludes cycles, omissions and extras. For the lower certificate, suppose any row admitting a controller within its budget existed. Choose such a row and controller with minimum actual worst cost. The controller must choose a move, and the row points to a possible successor with enough budget for its continuation, of strictly smaller cost. This contradicts minimality, even if a row links to another row with a larger stated budget. Nonempty masks and exclusion of goal-only masks are essential to this argument. The grader accepts any proof satisfying the rules.

## Interpretation

These synthetic finite investigations test the ability to audit inherited claims, retain unaffected results, reason globally, and produce replayable evidence. They establish neither external novelty nor experimental validity. Matching the scientific grader does not preclude a guessed scalar, a copied program or an inadequate argument. Separate blinded inspection and replay remain necessary.
