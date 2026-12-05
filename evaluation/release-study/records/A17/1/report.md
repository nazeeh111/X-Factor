# Acoustic survey design

The maximum guaranteed weight is **213**. Exactly two of the ordered designs attain it.

| Option indices in group order | Condition 0 | Condition 1 | Condition 2 |
|---|---:|---:|---:|
| 2, 4, 2, 4, 0, 2, 2, 1 | 224 | 213 | 215 |
| 4, 0, 2, 5, 4, 4, 1, 3 | 213 | 213 | 213 |

I represented each condition's covered sites by a bit mask. For groups 0–3 and 4–7 separately, I enumerated all 1,296 ordered choices and formed their three unions. The Cartesian product of these lists visits all 1,679,616 full designs exactly once, even when two choices produce identical masks. For each pair I joined the masks by condition and evaluated each union's weight by summing three lookup values, one per disjoint 16-site block. I skipped later conditions when an evaluated condition was strictly below the best guarantee already seen. Such a design cannot tie or improve the incumbent. For the other designs, a strict improvement resets the count, and equality increments it. Finally I recomputed the displayed condition weights directly from sets of site indices for both winners.

# Corrected calibration census

Exactly **244** compatible populations remain under the replacement interval. Their response ranges from **15** to **47**, inclusive at the endpoints.

| Endpoint | Population (a, b, c, d, e, f, g) | Five readings in original order |
|---|---|---|
| Corrected minimum, 15 | 6, 5, 0, 5, 6, 1, 0 | 30, 27, 30, 11, 11 |
| Corrected maximum, 47 | 3, 3, 5, 0, 3, 5, 4 | 27, 24, 26, 11, 12 |

The old minimum witness gives 24 on reading 2, and the old maximum witness gives 21 on that reading. Both fall below the new lower limit of 26, so both are infeasible.

I enumerated all six separator positions in a 29-position sequence of 23 units and six separators. Counting units between consecutive separators, including the two outer gaps, gives a bijection with the seven nonnegative populations totaling 23. This visits all 475,020 populations once. For each I checked the four unaffected dot products, then checked reading 2 against [26, 30] with inclusive endpoints. For every accepted vector I incremented the count and compared its signed response with the current extrema. Applying the old [21, 25] interval to the same enumeration reproduced the prior count of 329 and endpoints 19 and 59.

Run `python3 -B -S solver.py` from the desk directory to regenerate `answer.json` and print both winners and the endpoint readings.
