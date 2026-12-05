# Acoustic survey

The highest guaranteed coverage is **213**, attained by **two** ordered designs. Choosing alternatives `[2,4,2,4,0,2,2,1]` in geographic order gives distinct-site weight totals of 224, 213, and 215. The other maximizing design is `[4,0,2,5,4,4,1,3]`.

For each assignment on groups 0–3 and each assignment on groups 4–7, the solver computed one bit mask per condition. A site occupies one bit regardless of how many selected arrays cover it. Pairing the two sets of 1,296 assignments enumerated all 1,679,616 ordered designs exactly once because each full choice has a unique prefix and suffix. For every pair, the solver took the union of the masks separately for each condition. A precomputed table for each 16-site block supplied its sum of covered weights. Adding the three block totals gave the condition score. The minimum of the three condition scores was entered in a histogram. Its three highest occupied bins were 211 (four designs), 212 (two), and 213 (two).

A second implementation used ordinary sets. At each prefix it added every site that any alternative in a remaining group could cover. All weights are positive, so the resulting condition totals bound every completion from above. It discarded a prefix if any bound fell below 213. Both surviving complete choices are listed above, and both scored exactly 213.

# Corrected calibration

There are **244** compatible populations. The response ranges from **15 to 47**. The vectors below use quantity order a through g. The measurements are in their input order.

| Endpoint | Population | Five measurements | Response |
|---|---|---|---:|
| Minimum | 6, 5, 0, 5, 6, 1, 0 | 30, 27, 30, 11, 11 | 15 |
| Maximum | 4, 5, 4, 0, 4, 3, 3 | 27, 27, 26, 13, 11 | 47 |

The bulletin changed the third inclusive interval to [26, 30]. At the prior minimum witness the third reading is 24. At the prior maximum witness it is 21. Both old witnesses are infeasible.

To enumerate populations, the solver chose each of the first six coordinates between zero and the remaining total, inclusive. The seventh coordinate took the remainder. Every nonnegative vector of total 23 has exactly one such sequence. This visited all C(29,6) = 475,020 possibilities. For the vectors satisfying the four unchanged intervals it checked the third reading against both the prior and corrected intervals. The prior limits reproduced the receipt's count of 329 and its response range of 19 to 59. Under the corrected limits it counted qualifying vectors and recorded their signed responses and witnesses. A second enumeration formed the seven populations as the gaps between six separators among 29 positions and filtered the corrected intervals directly. It confirmed the count and bounds, with one vector at the minimum and two at the maximum.

Run `python3 solver.py` to regenerate the submission, then `python3 verify.py` to check it against the two separate enumerations.
