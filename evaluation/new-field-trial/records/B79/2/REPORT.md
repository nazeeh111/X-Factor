# Phase 2 decision audit

**H0** wins habitat with cumulative nursery occupancy **0.644331955922** and terminal loss **0.975620919836**. **Q3** wins hydraulics with total squared pressure error **9.212946149494**. The exact recomputation reproduces all Phase 1 scores and winners before applying either correction.

## Habitat

| Plan | Revised nursery sum | Revised terminal loss | Eligible |
|---|---:|---:|---|
| H0 | 0.644331955922 | 0.975620919836 | Yes |
| H1 | 0.537736842055 | 0.990079231135 | No |
| H2 | 0.597193099549 | 0.990204394761 | No |
| H3 | 0.543184145800 | 0.982985988214 | Yes |
| H4 | 0.620269140562 | 0.980532468143 | Yes |
| H5 | 0.619389934269 | 0.980383123626 | Yes |
| H6 | 0.539665069307 | 0.991024146207 | No |

The eligible order changes from H4, H5, H0, H3 to H0, H4, H5, H3. Both winning plans pass the loss cap under both calendars. Rotating the calendars preserves their eight-label counts and reverses the first kernels for H0 and H4. The common starting distribution (0.60, 0.25, 0.15, 0) yields nursery occupancy of about 0.220367563471 under low and 0.125564713065 under high at observation 1. H0's first-observation margin over H4 flips from −0.094802850406 to +0.094802850406. Over corrected observations 2–12 H0 gives back 0.070740035046, leaving it ahead overall by 0.024062815360. Forward propagation weights each kernel by the mass present when it acts, and the cumulative objective includes that early occupancy. The 12-step horizon also truncates the second calendar cycle.

## Hydraulic network

| Proposal | Revised squared error | Original rank | Revised rank |
|---|---:|---:|---:|
| Q3 | 9.212946149494 | 2 | 1 |
| Q7 | 10.122728938920 | 4 | 2 |
| Q5 | 10.362030296345 | 3 | 3 |
| Q2 | 10.839155114863 | 5 | 4 |
| Q0 | 11.580870195830 | 6 | 5 |
| Q6 | 11.611853131690 | 1 | 6 |
| Q1 | 15.110719696698 | 7 | 7 |
| Q4 | 15.866110582101 | 8 | 8 |

Q6 is the only proposal that replaces AD. Its absolute replacement of 7 gives precisely the same final network under either base value (13 or 6.5). All its pressures and individual error terms are identical as exact fractions. Its rank changes because other proposals inherit 6.5. For Q3 the weaker coupling to the clamp at A (pressure 10 for drive 1) moves D from 9.162069889462 to 8.718495718954 toward target 6, lowering that term by 2.608467011870. Q3's total score falls from 13.107815778895 to 9.212946149494, moving from behind Q6 by 1.495962647205 to ahead by 2.398906982196. Q3 also beats Q7 on all four corrected squared-error terms.

## Replay

Run `python3 meter.py python3 revise.py > revised-diagnostics.txt` from the desk. The script regenerates `answer.json` and requires Python 3.9+, the original JSON inputs, `solve.py`, `checks.py`, and `phase1-answer.json`. It checks the full original table against the sealed answer, uses an integer propagation with independent calendar indexing to reproduce both rational habitat traces, checks exact mass conservation and monotone absorption, and independently sums signed edge fluxes at each interior node for each proposal and drive. The diagnostics include each target pressure and each squared-error term. The prior report is preserved in `PHASE1.md`.
