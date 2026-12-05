# Acoustic survey and corrected calibration census

## Acoustic survey

The maximum guaranteed coverage is **213**, achieved by exactly **two** ordered designs. One choice in group order, using zero-based alternatives, is **(2, 4, 2, 4, 0, 2, 2, 1)**. Direct set union gives 41, 37 and 42 distinct sites and weighted scores of 224, 213 and 215 in the three conditions.

For each condition, solver.py represents a site's inclusion by one bit. OR of the eight selected masks is the exact site union. To evaluate a mask it sums three table lookups, one for each consecutive block of 16 sites. Each table starts at the singleton list [0]. When processing weight w, appending the old table with w added to each entry gives precisely the sums for masks containing the new bit. Thus the tables count each covered site once.

The solver enumerates all 1,296 ordered choices of groups 0–3 and crosses them with all 1,296 ordered choices of groups 4–7. Concatenation is a bijection onto the 1,679,616 designs. At each design it takes the smallest condition score. A score strictly below the current maximum in any condition excludes both improvement and equality. A strict improvement resets the tie count to one and equality increments it. This establishes both global optimality and multiplicity.

## Corrected calibration

Exactly **244** vectors satisfy the correction. The tight minimum is **15**, attained at **(6, 5, 0, 5, 6, 1, 0)**. Its five readings are (30, 27, 30, 11, 11). The tight maximum is **47**, attained at **(3, 3, 5, 0, 3, 5, 4)**. Its five readings are (27, 24, 26, 11, 12).

The service bulletin replaces the third reading's old interval [21, 25] with [26, 30], inclusive. The old minimum witness gives 24 on that reading and the old maximum witness gives 21. Both are infeasible after correction.

The solver enumerates each of the first six coordinates from zero through the remaining total, then assigns the remainder to the seventh. Each nonnegative vector summing to 23 occurs once by its unique six-coordinate prefix. There are C(29, 6) = 475,020 vectors before filtering. The four unchanged intervals and the corrected interval are applied inclusively. For every surviving vector the solver counts it and updates the extrema of the signed response. As a control, reapplying the former third interval reproduces the prior count of 329 and extrema of 19 and 59.

Run `python3 solver.py` alongside the four JSON inputs to regenerate answer.json.

## Independent computational check

Run `python3 verify.py answer.json` to recheck the result. This verifier traverses groups in reverse order. It bounds each subtree by allowing every remaining alternative simultaneously. Nonnegative weights make this an upper bound in every condition. Only subtrees whose bound falls strictly below the witness threshold in some condition are discarded. At the leaves it counts all ties and checks that none scores higher. It scores bit unions using the binary digits of each site's weight and population counts of bit intersections.

The calibration verifier independently enumerates all sets of six separator positions among 29 slots. The seven gaps encode the 23 population units bijectively. It checks both witnesses directly, counts all feasible gaps and checks the endpoint inequality for every one. The engine accepted the complete certificate. Two negative controls separately replaced an endpoint with its former witness and added one to the design multiplicity. The checker rejected both.
