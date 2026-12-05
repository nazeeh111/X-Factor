# Acoustic survey

The maximum guaranteed weight is **213**, attained by **2 ordered designs**. In group order, one zero-based choice is **(2, 4, 2, 4, 0, 2, 2, 1)**. Its three union weights are **224, 213, 215**. The other maximizing choice is **(4, 0, 2, 5, 4, 4, 1, 3)**, with union weights **213, 213, 213**.

The exhaustive calculation uses one bit per site. For each of the 1,296 ordered choices in the first four groups, and separately for each of the 1,296 choices in the last four groups, it unions the coverage masks within each condition. Joining a left and right choice with bitwise OR gives the eight-group coverage. A lookup table for each 16-site block sums precisely the weights of sites whose bits are set. Summing three disjoint block scores gives each condition's total. The program visits all 1,679,616 pairs once, keeping the maximum of the three-condition minima and counting all pairs tied there. Splitting an ordered design at its fourth group is a bijection, even if some partial designs yield identical masks.

# Corrected calibration

There are **244 compatible populations**. The endpoints below attain the tight bounds. Reading values are given in file order.

| Endpoint | Population in a through g order | Five readings | Response |
| --- | --- | --- | ---: |
| Corrected minimum | (6, 5, 0, 5, 6, 1, 0) | (30, 27, 30, 11, 11) | 15 |
| Corrected maximum | (3, 3, 5, 0, 3, 5, 4) | (27, 24, 26, 11, 12) | 47 |

The service bulletin replaces reading index 2 by the inclusive interval [26, 30]. The prior minimum witness gives 24 on that reading, and the prior maximum witness gives 21. Both fall below 26, so both old witnesses are infeasible.

The solver places six separators among 29 positions, with the remaining positions occupied by 23 stars. Counting stars before, between and after the separators gives seven nonnegative populations of total 23. Every such vector determines its separator positions uniquely. The solver visits all 475,020 placements and checks every inclusive interval on the resulting vector. Among those retained, it evaluates the signed response and records both extrema.

# Independent checks and reproduction

Run `python3 -B solve.py` beside the four supplied JSON data files to reproduce the answer. The independent checker in `verify.py` checks the design's three scores by explicit set union. It explores the design tree using an upper bound from the union of all sites still available in every remaining group. All weights are nonnegative, so discarding a branch whose weakest upper bound is below 213 cannot discard a tie or improvement. The checker counts the surviving leaves and rejects any improving score.

For the census, the checker instead fixes the first five populations and calls the remaining total R. Each reading is then affine in f, with g = R − f. It intersects the exact integer interval from each reading with 0 ≤ f ≤ R. Each surviving integer contributes one population, and the linear response reaches its extrema at the two endpoints. The checker also tests the proposed witnesses and both previous witnesses directly.

To rerun the checker controls in the assigned engine, run `python3 -B engine/integrations/check_controls.py --config checker.json --goal-file BRIEF.md --controls controls.json`. The controls accept both maximizing designs and reject changes to the previous-witness assessment and maximizing-design count.
