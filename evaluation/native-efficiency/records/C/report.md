# Calibration handoff

Both instruments have unresolved safety at the target. Equality with the service limit is safe. Each witness below is one attainable (offset, slope) pair for the indicated endpoint.

| Instrument and target | Mode | Tight noiseless range | Lower witness | Upper witness |
|---|---|---:|---:|---:|
| Amber, x = 5 | flat | [9.25, 12.625] mV | (3, 1.25) | (2, 2.125) |
| Amber, x = 5 | bowed | [13, 16.375] mV | (3, 0.75) | (2, 1.625) |
| Lilac, x = −4 | linear | [10.75, 15] mm | (5.75, −1.25) | (6, −2.25) |
| Lilac, x = −4 | curved | [5.125, 9.375] mm | (6.125, −1.25) | (6.375, −2.25) |

Amber’s bowed mode always exceeds 12.5 mV. Its flat mode can fall on either side. Lilac’s curved mode is always safe at 11.5 mm. Its linear mode can fall on either side.

## Next measurements

The signed margins below incorporate the stated error on each observation. A negative margin gives the width of the overlap, with a minus sign. Each row lists settings in the supplied order.

| Instrument | Settings x | Signed margins in order |
|---|---|---|
| Amber | 3, 4, 5, 6 | −1.125, **−0.75**, −2.625, −1.05 mV |
| Lilac | −2, −3, −4, −5 | −1.375, −0.5, **+0.625**, −1.25 mm |

**Amber.** Take one reading at x = 4 (±0.125 mV). A reading in [7.875, 9.875) mV identifies flat. From 9.875 through 10.625 mV inclusive, both modes remain possible. A reading in (10.625, 12.625] mV identifies bowed. Any other reading is inconsistent with both.

**Lilac.** Take one reading at x = −4 (±0.375 mm). A reading in [4.75, 9.75] mm identifies curved, and one in [10.375, 15.375] mm identifies linear. Any other reading, including one strictly between these intervals, is inconsistent with both.

After a consistent measurement, intersect each surviving mode’s feasible set with the new reading’s error bounds and recompute its target range. This also uses the information in a reading that leaves the mode ambiguous.

## Why the bounds are tight

For fixed curvature, every sample gives a closed strip in the same offset–slope plane. The solver intersects all strips with the parameter bounds and evaluates each linear reading at every feasible vertex of the resulting bounded polygon. Convexity gives every value between its extrema. For example, pairing Amber flat’s largest feasible offset (3) with its largest feasible slope (2.125) would predict 7.25 mV at x = 2, above that sample’s 6.25 mV ceiling. This excludes their apparent 13.625 mV target value.

Run `python3 solve.py` beside the inputs to regenerate `answer.json`. Run `python3 check.py` to check that saved file. The checker substitutes the target reading for offset and eliminates slope by pairing its lower and upper bounds. It also checks every witness against the original rows and challenges itself with the incompatible-extrema example.
