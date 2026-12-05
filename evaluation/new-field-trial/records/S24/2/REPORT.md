# Updated audit

The corrected habitat winner is **H0**, replacing H4. The corrected hydraulic winner is **Q3**, replacing Q6. Q6 is the only explicit AD replacement. Its exact score is unchanged and its rank drops from first to sixth. The complete corrected table is in `answer.json`. The independently re-computable original table is in `baseline-replayed.json`.

## Habitat

With the original calendar, H4 exceeds H0 by about 0.0707000524 in cumulative nursery occupancy (0.6738763560 vs. 0.6031763036). With the last label moved to the front, H0 exceeds H4 by 0.0240628154 (0.6443319559 vs. 0.6202691406). H4 and H0 both meet the terminal loss cap in both runs. The ineligible set is H1, H2 and H6 in both runs.

The first transition flips from high to low for H0 and from low to high for H4. Starting from the same mass distribution, low gives nursery probability 0.2203675635 at observation 1 and high gives 0.1255647131. Even when restricted to observations 1–8, where each plan has exactly the same label counts before and after the shift, the H0/H4 occupancy ordering reverses. Their original sums are 0.5666367454 and 0.6385334950, and their corrected sums are 0.6067645714 and 0.5870066917. Early rewards are accumulated immediately and the resulting full distribution enters the next transition, so label counts alone cannot predict the outcome.

## Hydraulic

The AD correction changes 13 to 6.5 in the base. Q6 sets it to 7 in either case, yielding identical conductances and identical target pressures under both drives. Its squared error remains 11.6118531317 exactly across the two runs. Five proposals now score below Q6 compared with zero originally. The new winner Q3 improves from 13.1078157789 to 9.2129461495. For example, its first-drive pressure at D moves from 9.1620698895 to 8.7184957190 toward the target 6, and its second-drive pressure at E moves from 1.4975699081 to 1.8309977074 toward the target 3.

## Replay

Run `python3 meter.py python3 revised.py` from the desk. It reuses the carried exact rational transition propagation and fixed-boundary pressure solver, checks backward against forward habitat accumulation, and checks zero free-node flux. Diagnostics are reproducible on standard output.

Run `python3 meter.py python3 revised_check.py` after the replay for an independent check. It chooses calendar indices by signed modular offset, propagates integer masses on common row denominators, and computes pressures by weighted forests with the two boundary nodes as separate roots. It also checks each free-node flux and agrees with every original value in the carried native submission. The linked amended X Factor run is verified, including controls rejecting unshifted habitat values, a false unchanged-rank claim, and an incorrectly rescaled Q6 score.
