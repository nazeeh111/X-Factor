# Optical encoder after the tick-5 reading

Three of the original 22 triples satisfy all three observations, including the new reading of 1 mark at tick 5 with inclusive error of one mark. The original count and tick-5 recommendation reproduced from the phase-1 inputs. SHA-256 of the original phase1/answer.json is `42da938cf4c01547e3cfa9b8f90abed54a2acb0562f57c7c074675372e65be5c`.

| Starting phase | Initial rate | Acceleration | True mark at tick 5 | True mark at tick 9 |
|---:|---:|---:|---:|---:|
|5|5|0|1|21|
|6|3|1|2|11|
|6|5|0|2|22|

The mode counts for accelerations −1, 0 and +1 changed from 7, 8 and 7 to 0, 2 and 1. The 18 earlier tick-9 possibilities narrow to 11, 21 and 22 marks. Bounded error still permits both constant speed and positive acceleration. The evidence gives no relative probabilities.

| Next tick on a restarted replicate | Earlier maximum survivors | Updated maximum survivors |
|---:|---:|---:|
|3|9|2|
|4|6|3|
|5|5|3|
|6|5|2|

Measure at **tick 3** on a restarted replicate. The earlier minimax choice was tick 5. Ticks 3 and 6 now both guarantee at most two survivors, so the earliest-tick rule selects 3. At tick 3 the three true marks in table order are 20, 18 and 21. A report of 19 admits the first two triples, and no report within one mark of 18 can also be within one mark of 21. Depending on the reading, one replicate may leave two indistinguishable candidates.

From this directory, run `python3 solve.py` then `python3 check.py`. The solver enumerates all 609 fixed phase/rate/acceleration triples, combines the two observations in observations.json with the single observation in update.json, and tests inclusive circular distance modulo 29. For each available tick it scores every possible report by counting the compatible triples. The checker independently iterates velocity and displacement, intersects inferred starting-phase sets and accumulates compatible reports. It checks every answer field and the full list in triples.json and exercises a one-count corruption. Phase, observations and error are in encoder marks, rate in marks per tick and acceleration in marks per tick squared. Retain both input files when replaying.
