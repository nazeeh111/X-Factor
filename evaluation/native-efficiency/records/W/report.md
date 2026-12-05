# Calibration handoff

Both target safety decisions are **unresolved**. The next reading can identify lilac’s mode. Amber’s best listed setting can leave both modes feasible.

| Instrument and target | Mode | Tight noiseless interval | (a, b) at lower end | (a, b) at upper end |
|---|---|---:|---:|---:|
| Amber, x = 5 | flat | [9.25, 12.625] mV | (3, 1.25) | (2, 2.125) |
| Amber, x = 5 | bowed | [13, 16.375] mV | (3, 0.75) | (2, 1.625) |
| Lilac, x = −4 | linear | [10.75, 15] mm | (5.75, −1.25) | (6, −2.25) |
| Lilac, x = −4 | curved | [5.125, 9.375] mm | (6.125, −1.25) | (6.375, −2.25) |

Amber’s flat mode straddles its 12.5 mV limit, and its bowed mode always exceeds it. Lilac’s linear mode straddles its 11.5 mm limit, and its curved mode is always safe. Equality is safe for both instruments.

| Instrument | Settings x in supplied order | Signed observable margins in the same order |
|---|---|---|
| Amber | 3, **4**, 5, 6 | −1.125, **−0.75**, −2.625, −1.05 mV |
| Lilac | −2, −3, **−4**, −5 | −1.375, −0.5, **+0.625**, −1.25 mm |

**Amber.** Take one reading at x = 4 (error ±0.125 mV). A reading in [7.875, 9.875) mV identifies flat. A reading in [9.875, 10.625] mV admits both modes, including both endpoints. A reading in (10.625, 12.625] mV identifies bowed. Anything else is inconsistent with both. None of the four settings guarantees identification.

**Lilac.** Take one reading at x = −4 (error ±0.375 mm). A reading in [4.75, 9.75] mm identifies curved. A reading in [10.375, 15.375] mm identifies linear. Anything else, including the open gap between those intervals, is inconsistent with both. With either instrument, use the actual reading as a new closed calibration strip to update target safety.

**How the bounds were checked.** For each fixed curvature, one pair (a, b) must satisfy every calibration strip and both parameter bounds simultaneously. These constraints define a bounded convex polygon. The target and each setting are affine functions of (a, b), so their extrema occur at feasible vertices, and every intermediate reading is attainable along a segment. The solver enumerates boundary intersections with exact rational arithmetic and discards any pair violating any bound. It expands each setting interval by the stated error before computing the signed margin. The checker independently eliminates the slope from the inequalities, checks every endpoint witness against the input rows and rejects a control that mixes incompatible parameter extremes.

From this folder run `python3 solve.py` to regenerate `answer.json` and `python3 check.py` to validate the saved result. Both use the Python 3.8+ standard library.
