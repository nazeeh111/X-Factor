# Eight-receiver array signoff

The certified worst-outage optimum is **6**. All four maximizing designs use pads 29, 30, 31, 32, 34 and 36. Their other two pads are respectively (1, 7), (2, 8), (8, 14) and (14, 20). The first design attains apertures 7, 7, 6 and 6 in outages A, B, C and D. In survey order the incidence counts are:

    pads    0 1 2 3 7 8 9 13 14 15 17 20 21 22 24 25 27 29 30 31 32 33 34 36
    counts  0 1 1 0 1 2 0  0  2  0  0  1  0  0  0  0  0  4  4  4  4  0  4  4

## Exhaustion and independent check

Run `python3 -B -S solve.py` from the assigned desk. For each of the 735,471 combinations of 8 distinct pads out of 24, the program sets one bit per occupied coordinate and clears every bit belonging to the failed feeder. For the surviving bit mask M, M & (M >> d) has a bit at x precisely when both x and x+d survive. Starting at d=1, the first zero intersection therefore gives the aperture d−1. The score of a combination is the minimum of its four apertures. The program resets the count and the incidence vector when a larger score appears, then counts each design tying the running maximum. Combinations visit each physical set exactly once without identifying reflected sets.

Run `python3 -B -S check.py` from the same desk with answer.json present. This independent calculation enumerates surviving pairs directly and tests membership in their set of absolute differences. It discards a candidate on the first outage with aperture below six. Every remaining candidate has worst aperture exactly six, and the program prints all four. It checks the witness, incidence counts and multiplicity against the sealed JSON. The incidence total is 32.

## Historical result and diagnostic

The same exhaustive sweep verifies Kappa's all-powered optimum of 23, attained by two sets. Its exact signed-off witness (1, 2, 14, 17, 20, 22, 24, 31) retains that all-powered aperture. Its outage apertures are A=0, B=23, C=0 and D=2, giving a revised score of zero.

Ibis supplies the pad set (1, 2, 3, 7, 8, 15) and lag 6. Its only lag-six pairs are (1, 7) and (2, 8). They have four distinct receivers, yet 1 and 8 both use feeder A. Removing A leaves (2, 3, 7, 15), with no lag-six pair. This falsifies Ibis's proposed survival claim. Reed tested removal of one receiver at a time. Its conclusion for that bench model cannot certify simultaneous feeder isolation.

## Timing

The exhaustive solver took 1.083 s and the independent exhaustive check took 1.022 s, each on one foreground worker. The clock showed 44.61 s elapsed after checking, including reading, coding and orchestration. The adjacent submission receipt records the full elapsed time through handoff.
