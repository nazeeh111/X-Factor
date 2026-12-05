# Acoustic survey design

The global maximum guaranteed coverage is **213**, attained by exactly **two** ordered designs. The submitted choice `(2,4,2,4,0,2,2,1)` covers distinct sites of total weights 224, 213 and 215 in condition order. The other maximizer is `(4,0,2,5,4,4,1,3)`.

For each of the first four groups, `solve.py` enumerates the six choices in group order and combines them into all 1,296 prefixes. It does the same for the last four groups. Every complete design has a unique decomposition as one prefix and one suffix. For each of the 1,679,616 pairings it ORs the two site masks separately for each condition. Thus each covered site contributes once. Three 16-bit lookup tables per condition give the sum of the weights of the set bits in the 48-bit mask. The program takes the minimum of the three sums, retaining the largest minimum and counting every tie.

# Corrected calibration census

Exactly **244** population vectors satisfy the corrected measurements. The minimum response is **15** and the maximum is **47**. The bulletin replaces the third reading's inclusive interval [21,25] with [26,30]. Its coefficients and the four other measurements remain as specified.

| Population vector in a–g order | Reading 1 | Reading 2 | Reading 3 | Reading 4 | Reading 5 | Response | Corrected feasibility |
|---|---:|---:|---:|---:|---:|---:|---|
| (6,5,0,5,6,1,0) | 30 | 27 | 30 | 11 | 11 | 15 | Feasible |
| (3,3,5,0,3,5,4) | 27 | 24 | 26 | 11 | 12 | 47 | Feasible |
| Prior minimum (3,4,2,7,5,2,0) | 31 | 25 | 24 | 11 | 12 | 19 | Infeasible |
| Prior maximum (1,3,6,0,3,5,5) | 27 | 27 | 21 | 12 | 12 | 59 | Infeasible |

Placing six bars among 29 positions leaves 23 stars. The seven gap lengths form a nonnegative population vector totaling 23. The gap lengths uniquely determine all bar positions. The solver evaluates every one of the 475,020 bar combinations, checks all five inclusive intervals, then updates the count and extrema for the signed response on every passing vector. Applying the original intervals to the same enumeration reproduces the prior receipt's 329 vectors and endpoints 19 and 59. Both old endpoint vectors fall below the new lower bound of 26 on reading 3.

# Reproduction and separate check

Run `python3 -B -S solve.py` in the desk to regenerate the answer on standard output. The verifier in `check.py` uses separate search procedures for both instances. In the survey it descends the ordered choice tree. At each node the union of all possible remaining options gives an upper bound on each condition, since every weight is positive. Only a node whose bound falls strictly below the submitted guarantee in some condition is pruned. Thus all designs that could meet or beat the guarantee reach the exact leaf test or are ruled out earlier with a rigorous bound. Weighted bit-plane population counts evaluate the bounds. The verifier also checks the submitted design directly with site sets.

For calibration the verifier allocates each of the first six populations in turn and assigns the remainder to the last. If a measurement's partial sum plus the remaining population times the smallest or largest remaining coefficient cannot intersect the allowed interval, no descendant can be feasible. At the last variable these bounds agree, so acceptance tests all five readings exactly. The verifier recomputes the census and response extrema and evaluates the new and old witnesses directly.

The configured engine independently accepted the complete certificate. Six verifier controls accepted both maximizers and rejected an omitted tie, a prior endpoint used after correction, a count off by one, and a reversed prior-feasibility flag. To reproduce the verification outcomes, run `python3 -B -S engine/integrations/check_controls.py --config checker.json --goal-file BRIEF.md --controls controls.json`.
