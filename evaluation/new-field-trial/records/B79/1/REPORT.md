# Phase 1 decision audit

**H4** wins habitat occupancy with 0.673876356027 cumulative nursery probability and 0.981863248608 terminal loss. **Q6** wins hydraulics with 11.611853131690 total squared pressure error. All seven habitat plans and all eight hydraulic proposals were evaluated on the supplied Phase 1 inputs. The fractions in `answer.json` are exact.

## Habitat

H4 > H5 > H0 > H3 by nursery sum among feasible plans. H6, H2 and H1 fail the 0.985 terminal-loss cap. The cap does not bind at the winner, which has 0.003136751392 slack. H4 beats H5 by 0.002844571536 cumulative nursery occupancy and has 0.001297929454 greater terminal loss.

H4 and H5 use the same calendar counts and match through observation 3. At transition 4, H4 uses low and H5 uses high. The nursery gain at observation 4 is 0.023239026806. Ordinary-state inflow accounts for 0.020833087712 of that difference because 0.145831613981 of the total mass is ordinary before that step and its nursery transition probability is 12/42 under low versus 5/35 under high. Nursery-state inflow adds 0.004866062668 and upstream inflow offsets 0.002460123574. Observations 5–12 collectively erase 0.020394455270 of the initial gain. In a control that preserves H4's calendar counts and exchanges positions 4 and 6, the cumulative score drops to 0.667865017699, below H5, while loss remains feasible at 0.980653884789. This distinguishes timing from calendar counts and loss-cap eligibility.

An integer common-denominator propagation reproduced each state of every rational trace, including exact total-mass conservation and monotone absorbing loss.

## Hydraulics

The score order from lowest to highest is Q6, Q3, Q5, Q7, Q2, Q0, Q1, Q4. Q6 beats Q3 by 1.495962647205. Most of that margin comes from drive 1 at D. Its squared error drops by 1.835557132 as D falls from 9.162069889 to 8.857118978 against a target of 6. Q6 gives up 0.355780657 at drive 2's E target and improves both G terms slightly.

Q6 lowers the conductance from the 10-pressure clamp A to D from 13 to 7. With this edge change alone, starting from Q0, drive 1's D pressure drops from 9.253022704 to 8.930756689 and total error declines from 14.943221464669 to 11.929531333825. Omitting only that change from Q6 leaves its BD and CD changes and yields 14.821770758735, worse than Q3. Thus the reduction in A's coupling to D drives the ranking, while the other edits refine the outcome. The single-edit and leave-one-out checks rebuild each variant from Q0.

For every proposal and both drives the calculated values satisfy the exact independent edge-flux balance at every interior node and the prescribed boundary pressures. They remain within the boundary-pressure range. The boundary drives are complementary, so pressures sum to 10 at each node across them, giving equal squared error for the complementary G targets.

## Replay

Run `python3 meter.py python3 solve.py` to regenerate the four-field answer. Run `python3 meter.py python3 checks.py` to check the state traces and fluxes and reproduce target pressures, individual error terms and the counterfactuals. `diagnostics.txt` records that output. Both scripts require only Python 3.9+ and the two JSON inputs. The native investigation history is in `run/`.
