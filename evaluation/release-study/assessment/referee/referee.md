# Independent finite enumeration

Run `python3 independent.py DATA_DIRECTORY` with Python 3.8 or newer. The directory must contain `array.json`, `prior-data.json`, `service-bulletin.json` and `prior-receipt.json`. The command prints the complete reference as JSON. With the distributed inputs, its output reproduces `reference.json`. The script uses only the standard library and includes small checks for repeated coverage, tied but distinct alternatives, inclusive replacement bounds and a signed response.

## Survey design

The maximum guaranteed coverage is **213**. Exactly two ordered designs attain it.

| Choices in group order, zero-based | Condition 0 | Condition 1 | Condition 2 |
| --- | ---: | ---: | ---: |
| 2, 4, 2, 4, 0, 2, 2, 1 | 224 | 213 | 215 |
| 4, 0, 2, 5, 4, 4, 1, 3 | 213 | 213 | 213 |

Split the eight groups after the fourth. Each length-eight choice is uniquely a pair of length-four choices, so visiting all pairs examines all 1,679,616 ordered designs. Each half stores a bit for each covered site in each condition. A bitwise union of the halves credits each site once. Byte lookup tables sum the weights of those sites. Once any condition falls strictly below the best guarantee already attained, the current design can neither tie nor improve it. The strict inequality preserves every tie. A higher guarantee replaces the full winner list, and an equal guarantee appends one design. The verifier checks the enumeration size and rescores both reported winners with Python sets directly on the original site lists.

## Calibration census

Exactly **244** populations meet the corrected measurements. The attainable response ranges from **15** to **47** at its endpoints.

| Endpoint | Population in the supplied order | Five measurement values |
| --- | --- | --- |
| Minimum, 15 | 6, 5, 0, 5, 6, 1, 0 | 30, 27, 30, 11, 11 |
| Maximum, 47 | 3, 3, 5, 0, 3, 5, 4 | 27, 24, 26, 11, 12 |

Placing six separators among 29 positions leaves 23 identical population units in seven gaps. Each placement gives a unique nonnegative population vector with total 23, and every such vector has one placement. The verifier examines all 475,020 placements, applies the bulletin to measurement index 2, and checks all five inclusive intervals. For every passing vector it increments the census and compares its signed response against both extrema.

Both old endpoint vectors fail the corrected measurement. The old minimum gives 24 and the old maximum gives 21. The corrected interval is [26, 30]. Each still passes the other four measurements.
