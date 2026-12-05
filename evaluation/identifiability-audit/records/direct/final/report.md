# Keyed plate reconstruction

## Commissioning and correction

Reading index 2 from the right requires occupation of site 20. Exactly four installations pass that test and the nine original pair counts, in the order sealed in initial.json.

| Installation | Occupied sites | P(12) |
|---|---|---:|
| 1 | 0, 1, 7, 9, 15, 16, 18, 20, 22 | 0 |
| 2 | 0, 5, 6, 7, 11, 13, 15, 20, 22 | 0 |
| 3 | 0, 5, 7, 9, 14, 15, 16, 20, 22 | 0 |
| 4 | 0, 7, 9, 10, 15, 16, 18, 20, 22 | 1 |

The service record replaces the end convention. All four old installations lack site 2, so all four are excluded. The nine counts and the corrected stencil alone would admit four left-indexed candidates. Each is a reflection of an old installation because reflection preserves every pair distance. The newly restored P(12) = 0 removes the reflection of installation 4, namely (0, 2, 4, 6, 7, 12, 13, 15, 22), for which sites 0 and 12 violate the measurement. The remaining installations, in final.json order, are

| Label | Occupied sites | Site 17 |
|---|---|---|
| A | 0, 2, 4, 6, 7, 13, 15, 21, 22 | vacant |
| B | 0, 2, 6, 7, 8, 13, 15, 17, 22 | occupied |
| C | 0, 2, 7, 9, 11, 15, 16, 17, 22 | occupied |

The commissioning inference that site 17 was vacant no longer follows. A is a witness for vacancy, and B and C witness occupancy.

## Completeness and the limit of pair measurements

Both endpoints are fixed, leaving seven sites to choose among the 21 interior coordinates. The solver visits all 116,280 choices exactly once, keeping the left-to-right coordinates. For a mask m with bit x set for each occupied site x, the set bits of m AND (m shifted right by d) are exactly the lower endpoints of pairs at distance d. Their count gives P(d) once per unordered pair. The nine specified count tests admit ten installations before either stencil condition. Omitted lags impose no tests. The old stencil keeps four. The corrected stencil keeps four of the ten and the restored channel keeps three of those four.

For lags 1 through 22 in order, the complete signatures are

| Installation | Pair counts |
|---|---|
| A | 2, 4, 1, 2, 1, 3, 3, 2, 3, 0, 2, 0, 2, 1, 3, 1, 1, 1, 1, 1, 1, 1 |
| B and C | 2, 4, 0, 2, 3, 3, 4, 2, 3, 1, 2, 0, 2, 1, 3, 1, 1, 0, 0, 1, 0, 1 |

Each row totals 36 unordered pairs. B and C are distinct keyed installations with identical signatures, so every possible collection of pair counts gives the same response for both. A differs already at lag 3. Thus {B,C} is the only nonsingleton equivalence class. Even full pair data would always decide occupancy at site 17 on this corrected candidate set, since both members of the ambiguous class occupy it.

## Follow-up choice

For the site windows, the response is the number of listed coordinates present in the installation. For each program the worst case is the largest multiplicity among its three response values.

| Program | A | B | C | Worst case remaining | Cost |
|---|---:|---:|---:|---:|---:|
| L3 | 1 | 0 | 0 | 2 | 1 |
| W | 1 | 2 | 2 | 2 | 1 |
| T | 2 | 1 | 0 | 1 | 4 |
| U | 2 | 1 | 0 | 1 | 6 |
| V | 1 | 1 | 1 | 3 | 2 |

T and U identify the installation on every possible response. One remaining installation is the best possible worst case. T costs four units to U's six, giving T the sole win under the cost tiebreak. L3 and W each decide site 17 for one unit when occupancy alone is at issue.

## Reproduction

Run `python3 solve.py` from a directory containing solve.py, BRIEF.md and SERVICE.md. The two tables of measurements and the two end conventions are transcribed in the script. It writes initial.json and final.json using only Python's standard library. With SERVICE.md absent it writes only the commissioning set.
