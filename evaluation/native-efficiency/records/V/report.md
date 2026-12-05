# Calibration handoff

Both instruments have unresolved target safety. Lilac's best follow-up distinguishes its modes for every consistent observation. Amber's best follow-up can leave both modes possible.

## Amber

At target x = 5 the limit is 12.5 mV. The flat mode permits both safe and excessive readings. Every bowed-mode target exceeds the limit.

| Mode | Tight target interval (mV) | (a,b) at minimum | (a,b) at maximum |
|---|---|---|---|
| Flat | [9.25, 12.625] | (3, 1.25) | (2, 2.125) |
| Bowed | [13, 16.375] | (3, 0.75) | (2, 1.625) |

| Follow-up x | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|
| Signed separation (mV) | −1.125 | **−0.75** | −2.625 | −1.05 |

Measure at **x = 4**, with error ±0.125 mV. Flat predicts observed readings in [7.875, 10.625] mV and bowed predicts [9.875, 12.625] mV. A reading from 7.875 up to but excluding 9.875 identifies flat. From 9.875 through 10.625 both remain possible. Above 10.625 through 12.625 identifies bowed. Outside [7.875, 12.625] neither mode fits. For a consistent reading, add its error interval as a new calibration constraint and recompute target safety for each surviving mode.

## Lilac

At target x = −4 the limit is 11.5 mm. The linear mode permits both safe and excessive readings. Every curved-mode target is safe.

| Mode | Tight target interval (mm) | (a,b) at minimum | (a,b) at maximum |
|---|---|---|---|
| Linear | [10.75, 15] | (5.75, −1.25) | (6, −2.25) |
| Curved | [5.125, 9.375] | (6.125, −1.25) | (6.375, −2.25) |

| Follow-up x | −2 | −3 | −4 | −5 |
|---|---:|---:|---:|---:|
| Signed separation (mm) | −1.375 | −0.5 | **+0.625** | −1.25 |

Measure at **x = −4**, with error ±0.375 mm. A reading in [4.75, 9.75] mm identifies curved. A reading in [10.375, 15.375] mm identifies linear. Any other reading, including one in the gap, is inconsistent with both. Since this measurement is at the target, intersect the identified mode's target interval with the reading ±0.375 mm. An upper endpoint at or below 11.5 mm establishes safety. A lower endpoint above 11.5 mm establishes exceedance.

## Calculation and replay

For fixed curvature each row gives a strip in the (a,b) plane. The solver intersects these strips with the parameter bounds and scores only jointly feasible vertices. At fixed x the reading is affine in (a,b), so vertices attain its extrema and convexity makes every intermediate value attainable. For example, amber's flat mode allows a = 3 and b = 2.125 separately. Pairing them would predict 7.25 mV at x = 2, above the sample ceiling of 6.25 mV.

For each candidate, expand each mode's interval by the stated error at both ends. Subtract the smaller upper endpoint from the larger lower endpoint. Negative margins give the width of the shared interval with a minus sign.

Run `python3 solve.py` to recreate `answer.json`, then `python3 check.py` to check it. The independent check eliminates a, derives the feasible slope range, and tests the breakpoints of the resulting piecewise-linear envelopes. It verifies the saved endpoints, witnesses, verdicts and settings and rejects the impossible amber endpoint in an in-memory mutation.
