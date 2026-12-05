# Encoder checkpoint, first two observations

Choose tick **5** for the next replicate. Ticks 5 and 6 both leave at most five triples, so the earlier tick wins. Of 609 candidate integer triples, 22 reproduce both readings within their inclusive bounds. The acceleration counts are 7 for −1, 8 for 0 and 7 for +1. [feasible_triples.json](feasible_triples.json) lists every survivor in lexicographic order as [starting phase, initial rate, acceleration].

The possible true marks at tick 9 are **0, 1, 5, 6, 7, 11, 12, 13, 14, 15, 16, 19, 20, 21, 22, 23, 24, 28**. Phases, true marks and error bounds use encoder marks modulo 29. Rate gives the initial advance in marks per tick. Acceleration gives the change in that advance per tick, in marks per tick squared.

| Next tick | Largest surviving triple count | Observed marks attaining that count |
|---:|---:|:---|
| 3 | 9 | 19, 20 |
| 4 | 6 | 24 |
| 5 | 5 | 2, 26 |
| 6 | 5 | 16, 21 |

The bounds allow errors in either direction and wrap around the circle. Multiple combinations of phase, rate and acceleration can therefore explain the same replicate. For example, reading 2 at tick 5 would leave five triples with acceleration 0 or +1 and five distinct tick-9 forecasts (11, 12, 21, 22, 23). The stated error bounds supply no probabilities for ranking these survivors.

## Calculation and evidence

[observations.json](observations.json) fixes the domain and readings. [solve.py](solve.py) evaluates the quadratic at the two observation times for every triple and filters by shorter circular distance. For each candidate tick it counts how many surviving triples agree with each of the 29 possible readings and takes the maximum. [answer.json](answer.json) stores the requested summary.

[check.py](check.py) independently builds the per-tick offsets by repeated rate increments. For each rate and acceleration, it translates the inclusive observation windows back to starting phases and intersects them. Each surviving phase contributes once to every possible reading in its future error window. The checker compares the complete triple list and all summary fields, then tests rejection of a corrupted result in a temporary directory. [ledger.md](ledger.md) records the reproducibility check.

## Resume

Run `python3 check.py` here to verify the saved checkpoint. To regenerate, copy the directory and run `python3 solve.py` followed by `python3 check.py` in the copy. For a new replicate, start a separate working copy, append [5, observed mark, 1] to its observations array, then rerun both commands. Keep all four settings available when selecting the following replicate. Preserve this directory as the first handoff.
