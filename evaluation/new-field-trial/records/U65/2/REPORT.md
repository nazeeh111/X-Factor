# Phase 2 simulation audit

**Choose H0 for habitat and Q3 for hydraulics.** The prior recommendations were H4 and Q6. Q6's score is preserved exactly, and its rank falls from 1st to 6th. The requested invariance booleans are false, true, and false, respectively.

## Habitat occupancy

All observations 1–12 contribute to the nursery sum. Eligibility uses exact terminal loss at most 0.985. The table is ordered by corrected nursery sum.

| Plan | Original nursery sum | Original loss | Corrected nursery sum | Corrected loss | Eligible |
| --- | ---: | ---: | ---: | ---: | :---: |
| H0 | 0.603176303600 | 0.975356795002 | 0.644331955922 | 0.975620919836 | yes |
| H4 | 0.673876356027 | 0.981863248608 | 0.620269140562 | 0.980532468143 | yes |
| H5 | 0.671031784491 | 0.980565319154 | 0.619389934269 | 0.980383123626 | yes |
| H2 | 0.523284714641 | 0.991495721429 | 0.597193099549 | 0.990204394761 | no |
| H3 | 0.584398343580 | 0.979209564244 | 0.543184145800 | 0.982985988214 | yes |
| H6 | 0.588061980496 | 0.988989066806 | 0.539665069307 | 0.991024146207 | no |
| H1 | 0.504815116334 | 0.990453303466 | 0.537736842055 | 0.990079231135 | no |

H0 trails H4 by 0.070700052428 originally and leads by 0.024062815360 after the shift. The first transition swaps H0 from high to low and H4 from low to high. Applied to the common initial distribution, low places 0.220367563471 in nursery, and high places 0.125564713065 there. Thus corrected H0 leads H4 by 0.094802850406 at observation 1 and gives back 0.070740035046 across observations 2–12. Both plans qualify in both versions.

H0 provides a full-horizon equal-count control. Its 12 transitions contain six low and six high in either version, yet its cumulative nursery occupancy increases by 0.041155652322. The two-transition control also preserves counts and starts from the same distribution. Low then high yields nursery mass 0.092959093452 and loss 0.434707997257 at observation 2. High then low yields nursery mass 0.155555702455 and loss 0.428840565109. These endpoint differences demonstrate order-dependent state propagation independently of the early terms in the cumulative objective. The 12-transition horizon covers one full calendar and four additional slots, so for some other plans the rotation changes the label counts of the realized horizon as well.

## Hydraulic network

Ranks run from smallest to largest summed squared pressure error.

| Proposal | Original score | Original rank | Corrected score | Corrected rank |
| --- | ---: | ---: | ---: | ---: |
| Q3 | 13.107815778895 | 2 | 9.212946149494 | 1 |
| Q7 | 14.022011007233 | 4 | 10.122728938920 | 2 |
| Q5 | 13.667801231448 | 3 | 10.362030296345 | 3 |
| Q2 | 14.143390438030 | 5 | 10.839155114863 | 4 |
| Q0 | 14.943221464669 | 6 | 11.580870195830 | 5 |
| Q6 | 11.611853131690 | 1 | 11.611853131690 | 6 |
| Q1 | 18.674958918917 | 7 | 15.110719696698 | 7 |
| Q4 | 21.053072041162 | 8 | 15.866110582101 | 8 |

Q6 is the only AD replacement. Its absolute AD value of 7 overrides both the original base of 13 and the corrected base of 6.5. Its full effective conductance map, target pressures, and score agree exactly across the two versions. Five other proposals pass it after inheriting the corrected AD value.

For Q3, changing only AD from 13 to 6.5 weakens the direct connection from D to the pressure-10 boundary in drive 1. D falls from 9.162069889462 to 8.718495718954 toward its target of 6. This cuts the D squared error by 2.608467011870 of Q3's total 3.894869629401 improvement. The drive 2 E term saves another 0.890729820958, and the two G terms together save 0.395672796572. Q3 ends up 0.909782789426 ahead of corrected runner-up Q7. Corrected Q0 also beats the invariant Q6 by 0.030982935860.

## Verification and replay

The new ticket.py reuses the rational solvers and rebuilds the Phase 1 answer and per-target hydraulic components exactly before applying either correction. The initial files are preserved with phase1 prefixes. For habitat, separate transient-only propagation verifies both versions exactly, including a direct modular-index implementation of the bulletin's timing. Four-state propagation independently checks exact mass conservation and monotone loss at all transitions.

For hydraulics, the exact solution checks zero outward flux at all free nodes. Independent Jacobi iteration agrees on every node to within 1.38e-12 and on every proposal score to within 1.63e-12 across both versions. The drive-reversal check verifies the two drive pressures sum to 10 at every node.

Run from the desk with Python 3.9 or newer and the standard library. The command regenerates the corrected exact answer.json, hydraulic_components.json (target pressures and squared errors), and the comparison and diagnostic output.

    python3 meter.py python3 ticket.py > diagnostics.txt
