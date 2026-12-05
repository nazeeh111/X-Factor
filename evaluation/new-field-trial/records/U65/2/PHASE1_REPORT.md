# Phase 1 simulation audit

**Choose H4 for habitat and Q6 for hydraulics.** The exact values for all seven habitat plans and eight hydraulic proposals are in `answer.json`. Run `solve.py` to reproduce them and `audit.py` to verify them and replay the diagnostic interventions.

## Habitat occupancy

| Plan | Nursery sum | Terminal loss | Qualifies |
| --- | ---: | ---: | :---: |
| H4 | 0.673876356027 | 0.981863248608 | yes |
| H5 | 0.671031784491 | 0.980565319154 | yes |
| H0 | 0.603176303600 | 0.975356795002 | yes |
| H6 | 0.588061980496 | 0.988989066806 | no |
| H3 | 0.584398343580 | 0.979209564244 | yes |
| H2 | 0.523284714640 | 0.991495721429 | no |
| H1 | 0.504815116334 | 0.990453303466 | no |

H4 clears the loss ceiling by 0.003136751392 and leads H5 by 0.002844571536 in cumulative nursery occupancy. The plans share their first three transitions and differ at transition 4, where H4 uses low and H5 high. Ordinary-state mass is then 0.145831614. Its nursery transition probability is 12/42 under low and 5/35 under high, accounting for +0.020833088 of the +0.023239027 nursery difference at observation 4. Later transitions erode most of that lead.

Swapping slots 4 and 6 of H4 moves high into slot 4 while preserving the label counts of each full calendar and of the entire 12-transition horizon. The swapped plan still clears the loss cap at 0.980653885, but its nursery sum falls to 0.667865018, below H5. Equal calendar counts alone therefore cannot account for the ranking. The swap tests the timing of the two labels jointly. It does not attribute the full score effect separately to either slot.

## Hydraulic network

| Proposal | Squared error |
| --- | ---: |
| Q6 | 11.611853131690 |
| Q3 | 13.107815778895 |
| Q5 | 13.667801231448 |
| Q7 | 14.022011007233 |
| Q2 | 14.143390438030 |
| Q0 | 14.943221464669 |
| Q1 | 18.674958918917 |
| Q4 | 21.053072041162 |

Q6 beats Q3 by 1.495962647205. Drive 1 pressure at D is 8.857118978 for Q6 and 9.162069889 for Q3 against target 6. This reduces the D squared error by 1.835557132. The two G terms together add 0.016186172 of improvement, while the drive 2 E error increases by 0.355780656. See `hydraulic_components.json` for the exact target pressures and component errors for every proposal. Within each drive, each entry is [pressure, squared error].

To isolate the conductance change, apply only the drop in AD from 13 to 7 to the base network. This weakens the direct connection from D to the pressure-10 boundary in drive 1. Pressure at D falls from 9.253022704 to 8.930756689, and total error falls from 14.943221465 to 11.929531334, already below Q3. Applying the other two Q6 changes while keeping AD at base gives 14.821770759, above Q3. Thus the AD change alone suffices to beat the runner-up here, and the CD and BD changes together improve the score further in the presence of the AD change.

## Checks and replay

The habitat solver propagates four rational state masses, verifies exact conservation and monotone loss at each step, and scores observations 1–12. The audit independently propagates only the three transient state masses and reconstructs loss as their complement. Every answer matches exactly.

The hydraulic solver uses rational Gaussian elimination and checks zero outward flux at every free node for every proposal and drive. An independent Jacobi iteration agrees across all node pressures to 1.33e-12 and across all scores to 8.48e-13. As a reversal check, the two drive pressures sum to exactly 10 at every node for every proposal.

From this desk run the commands below in order. `ranking.txt` and `diagnostics.txt` preserve the observed outputs. The scripts require Python 3.9 or newer and use the standard library only.

```sh
python3 meter.py python3 solve.py
python3 meter.py python3 audit.py
```
