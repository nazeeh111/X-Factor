# Encoder handoff after the tick-5 replicate

Run the next replicate at tick **3**. The observed mark 1 at tick 5, with inclusive circular error 1, leaves three of the 22 earlier triples. Their predicted marks at tick 5 are 1 or 2. Negative acceleration drops out. Constant rate and positive acceleration both remain possible, and the true tick-9 mark can be 11, 21 or 22.

| Starting phase | Initial rate | Acceleration | True mark at 3 | True mark at 5 | True mark at 9 |
|---:|---:|---:|---:|---:|---:|
| 5 | 5 | 0 | 20 | 1 | 21 |
| 6 | 3 | +1 | 18 | 2 | 11 |
| 6 | 5 | 0 | 21 | 2 | 22 |

Phase and readings are in marks modulo 29, rate is in marks per tick, and acceleration is the change in rate per tick. Acceleration counts for −1, 0 and +1 change from 7, 8 and 7 to 0, 2 and 1. Every retained triple and each of its forecasts belonged to the first feasible set. The error bounds supply no relative likelihoods.

| Candidate tick | Earlier worst count | Updated worst count | Updated readings attaining it |
|---:|---:|---:|:---|
| 3 | 9 | 2 | 19, 20, 21 |
| 4 | 6 | 3 | 25 |
| 5 | 5 | 3 | 1, 2 |
| 6 | 5 | 2 | 6, 7 |

The first recommendation, tick 5, tied with tick 6 and guaranteed at most five survivors. The new reading left three. On a fresh replicate all four settings are available again. Ticks 3 and 6 each guarantee at most two survivors and the tie rule selects tick 3. At tick 3, reading 17 or 18 would identify the accelerating triple, and reading 22 would identify the constant-rate triple starting at phase 6. Reading 19 would leave both acceleration modes possible.

## Evidence and replay

The original phase1/answer.json has SHA-256 `42da938cf4c01547e3cfa9b8f90abed54a2acb0562f57c7c074675372e65be5c`. A clean replay reproduced its answer and triple list byte-for-byte and verified its summary independently. The project [research record](../research-record.md) links the two handoffs and their evidence.

In this directory, [observations.json](observations.json) and [update.json](update.json) preserve the two source files. [solve.py](solve.py) combines their readings, enumerates all 609 integer triples, and filters by shortest circular distance. It counts feasible triples for each of 29 possible readings at each setting. [check.py](check.py) reconstructs trajectories from rate increments, intersects observation-compatible phase sets and accumulates the counts over future error windows. It checks all five fields in [answer.json](answer.json) and every row in [feasible_triples.json](feasible_triples.json).

Run `python3 check.py` to verify the saved handoff. To regenerate, copy this directory and run `python3 solve.py` followed by `python3 check.py` in the copy. For a fourth reading, preserve this handoff, copy it, append the actual new observation to the observations array in the copy, retain update.json, and rerun both commands.
