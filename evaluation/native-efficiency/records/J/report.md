# Calibration handoff

Both instruments have unresolved target safety. Lilac's next observation at **x = −4** will identify its mode under the stated error bound. Amber's best available setting is **x = 4**, where a 0.75 mV overlap can leave both modes possible.

## Target bounds

The witness pairs are (offset, slope). Each pair attains the endpoint in its column while satisfying every calibration row for its instrument.

| Instrument and target | Mode | Minimum (witness) | Maximum (witness) | Safety at the target |
|---|---|---|---|---|
| Amber, x = 5 | flat | 9.25 mV (3, 1.25) | 12.625 mV (2, 2.125) | Crosses 12.5 mV |
| Amber, x = 5 | bowed | 13 mV (3, 0.75) | 16.375 mV (2, 1.625) | Exceeds throughout |
| Lilac, x = −4 | linear | 10.75 mm (5.75, −1.25) | 15 mm (6, −2.25) | Crosses 11.5 mm |
| Lilac, x = −4 | curved | 5.125 mm (6.125, −1.25) | 9.375 mm (6.375, −2.25) | Safe throughout |

Equality with either service limit is safe.

## Next observations

Margins include each setting's specified symmetric observation error. A positive margin is a guaranteed gap. A negative margin gives the overlap width with a minus sign.

| Instrument | Signed margins in supplied setting order |
|---|---|
| Amber (mV) | x = 3: −1.125, **x = 4: −0.75**, x = 5: −2.625, x = 6: −1.05 |
| Lilac (mm) | x = −2: −1.375, x = −3: −0.5, **x = −4: +0.625**, x = −5: −1.25 |

**Amber.** Observe at x = 4 with error at most 0.125 mV. Flat predicts [7.875, 10.625] mV and bowed predicts [9.875, 12.625] mV. Below 9.875 within the flat interval identifies flat. Above 10.625 within the bowed interval identifies bowed. From 9.875 through 10.625 inclusive, retain both. Any observation outside the union is inconsistent with both.

**Lilac.** Observe at x = −4 with error at most 0.375 mm. A reading in [4.75, 9.75] mm identifies curved. A reading in [10.375, 15.375] mm identifies linear. Any other reading, including one strictly between 9.75 and 10.375 mm, is inconsistent with both.

For a consistent reading, add its closed error band as a calibration row and recompute the surviving modes' target bounds. Flat on Amber and linear on Lilac can still straddle their limit based on mode identity alone. An inconsistent reading calls for checking the sample, model and stated error bound.

## Reproduction

Run `python3 solve.py` to rebuild `answer.json`, then `python3 check.py` to verify it. For fixed curvature the solver intersects all bounds in the same (a,b) plane. The feasible set is a closed bounded polygon, possibly degenerate. A linear target attains each extreme at a vertex, and convexity makes every intermediate value attainable. The solver enumerates intersections of boundary lines, discards those outside any bound and evaluates the target on the surviving points. For example, Amber flat permits a = 3 and b = 2.125 separately, but together they predict 7.25 mV at x = 2, above the allowed 6.25 mV.

The checker independently substitutes the reading at the requested x for the offset and eliminates the shared slope from the inequalities. It checks the projected endpoints, witness feasibility and attainment, decisions, margins and reported observation intervals. Its negative control combines the incompatible Amber extremes above. Both calculations use rational arithmetic on the supplied decimal values.
