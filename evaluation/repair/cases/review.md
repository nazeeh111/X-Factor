# Author review

These are original finite examples selected to exercise corrections, ties and exact feasibility boundaries. They support conclusions inside the stated models only. There are no empirical or novelty claims.

## Version and dependency audit

I computed each version in order from its own observation map, then compared it with a separate calculation from the observations. All 240 integers agreed. I also started with each version and transferred to each of the other three. On each transfer I replaced the affected groups, rechecked every question reading such a group directly and propagated every changed numerical result. The resulting maps matched full recomputation on all 36 transfers. I traced access to each declared parent during isolated evaluations, with reversed map order, and checked that arguments were unmodified.

Here a dependent question is one reachable from either revised group. The two rightmost columns compare values at 00 and 11. Depth counts edges from a group.

| Field | Maximum depth | Independent of both | Dependent | Changed | Dependent and equal |
|---|---:|---:|---:|---:|---:|
| Mathematics | 7 | 3 | 17 | 9 | 8 |
| Numerical science | 5 | 3 | 17 | 15 | 2 |
| Engineering | 5 | 7 | 13 | 9 | 4 |

A constant answer does not show that a premise was checked. For example the encoder count survives the disk correction. The downstream turns question itself reads that corrected group, so merely waiting for a changed pulse count would miss the repair.

## Common cyclic packing

Two translates intersect exactly when their displacement is a difference of offsets. Reversing the order negates the difference. Taking the shorter distance and setting one bit per distinct value therefore gives the exact exclusion mask, including the antipode once. Masks combine by bitwise union. Each disjoint translate occupies as many sites as its stencil has offsets. The site count divided by this size gives an upper bound, and the minimum of two separate maxima bounds their joint maximum.

For each tested size, `compute.py` fixes one centre at zero and extends a sorted prefix only by sites compatible with every earlier one. Too few remaining sites rule out a completion. Every nonempty solution has a translate in this enumeration, so descending through sizes certifies the first success. The amber optimum changes from 4 to 8. The exact search with blue also present gives 4 in every version. The maximum survives even though the allowed sets change.

Let A count anchored sets of size k and L count labelled sets. Counting a set with one distinguished centre gives kL = 36A. This works with stabilisers. To identify classes, take the least sorted image among translations containing zero, also allowing a sign change for dihedral classes. Reflection on rotation classes is an involution. Each two-cycle merges into one dihedral class and each fixed point stays alone. Thus twice the dihedral count minus the rotation count gives the fixed count.

My separate check built all translated footprints as sets, intersected them directly and solved the resulting conflict graphs by vertex deletion. For a vertex v, either omit v or include v and remove its closed neighbourhood. Taking the larger cardinality exhausts the possibilities. I then inspected all labelled subsets of optimal size, classifying by circular gap words and their reversals.

| Version | Labelled | Rotation | Dihedral | Best pair score | Least largest gap | Winning gap words up to dihedral action |
|---|---:|---:|---:|---:|---:|---|
| 00 | 144 | 4 | 4 | 2 | 13 | (4,13,6,13) and (6,11,6,13) |
| 10 | 135 | 5 | 4 | 2 | 9 | (9,9,9,9) |
| 01 | 108 | 3 | 3 | 3 | 17 | (5,9,5,17) |
| 11 | 171 | 6 | 5 | 4 | 13 | (5,5,13,13) and (5,13,5,13) |

For a compact 11 check, the possible positive distances are 5, 6, 7, 9, 10, 13, 14 and 18. After anchoring there are 15 other candidate sites. No four of those are mutually compatible, and exactly 19 compatible triples remain. The gap words certify attainment. The alternating winner has a nonidentity rotation. Dividing 171 by 36 as if every orbit were full fails, as does assuming a revised best score forces a different final class count. Both single changes alter that count and the two together restore it.

## Pulsed tile

For each calibration I evaluated every candidate on its stated integer grid. The largest absolute residual defines the first level set. Minimising total absolute residual within it and then taking the smallest parameter implements the full tie rule.

The original heat-capacity minimax tie is between 50 and 51 J/K at 3,500 mJ, with sums 7,000 and 6,500 mJ. The amended tie is between 54 and 55 at 1,500 mJ, with sums 3,000 and 3,500 mJ. For conductance the tied maximum remains 1,500 mW for 5 and 6 W/K. The sums move from 2,500 and 3,100 to 2,500 and 2,100 mW. A smallest-parameter rule applied before the sum would fail. My second fit searched feasible error thresholds and then compared sums.

Electrical draw is 21,160 mW, useful heat H is 19,044 mW and one on slot costs 42,320 mJ. Write D = C + 2G. The slot balance gives θ′ = (Cθ + 2P)/D. Full drive converges to H/G and gives (H/G)(1 − (C/D)ᵗ) after t slots. Checking all nine pairs avoids any assumption about which heat capacity is worst after a switch. The sample threshold takes two slots in every version even though the continuous-drive sample value changes.

For binary programmes the solver propagates exact integer numerators over D raised to the current slot number. An already violated slot bound removes the full subtree, as does an unreachable prescribed on-slot count. This leaves every feasible word and the maximum terminal ceiling across all nine models for each. The ceiling commutes with a finite maximum and a finite minimum.

Independently, I enumerated all 16,384 binary words before testing. At slot t, each on time i at or before t contributes `(2H) C^(t−i) / D^(t−i+1)`. Summing these impulse responses over a common denominator reproduces the results without prefix search. I additionally replayed the winning words with rational arithmetic.

| Version | Fitted passes | Uniform passes | Minimum on slots | Energy minimisers | Best bound in µK | On slots attaining it |
|---|---:|---:|---:|---:|---:|---|
| 00 | 598 | 10 | 8 | 2 | 1349767 | 1, 2, 4, 6, 7, 9, 11, 13 |
| 10 | 677 | 15 | 8 | 2 | 1365185 | 1, 2, 4, 6, 7, 9, 11, 13 |
| 01 | 427 | 17 | 9 | 1 | 1173017 | 1, 2, 5, 6, 7, 8, 10, 11, 13 |
| 11 | 460 | 20 | 10 | 15 | 1211528 | 1, 2, 3, 4, 5, 6, 8, 10, 11, 13 |

In 11 at C = 55 and G = 7, two on slots reach 552 then exactly 992 mK. A strict sample lower test would reject even the warmest possible prefix for that pair, eliminating every uniform pass. Removing the terminal bound in 10 increases the pass count from 15 to 17. At 11 the winning word's largest final excess occurs at C = 55 and G = 5. Undoing either correction changes both the minimum energy and the optimal terminal bound.

The balance is an exact stipulated discrete approximation. A real tile could have several thermal masses, temperature-dependent losses or sensor error. The uncertainty grid is a stipulated robustness test, and the µK scale expresses an integer objective without asserting instrumental precision.

## Scrolling exhibit

The counter advances 4 × 1024 + 504 − 700 = 3,900 marks. Changing the disk turns 75 revolutions into 78 during five seconds. The strip requires 12,000 mm/min. The effective circumference changes from 100 to 96 mm per turn. Consequently the motor speeds are 900 and 936 rpm, and the required roller speeds are 120 and 125 rpm.

The plate offsets give a 27–36–45 mm triangle. External tangency with the module specified requires a tooth sum of 90. A gear's complement is unique, so two distinct reducing pairs cannot share a gear. There are 22 meshes giving 22 × 21 = 462 ordered assemblies. After n roller turns the intermediate and motor turn magnitudes are nd/c and nbd/(ac). Their simultaneous integrality first occurs at the least common multiple of the reduced denominators of d/c and bd/(ac). Exactly 304 orders meet the period limit. Reversing stages can change the intermediate denominator even when overall reduction stays fixed.

Write A = ac, B = bd, f for nominal motor rpm and R for target roller rpm. The worst relative error over drift Δ is (|fA − RB| + ΔA)/(RB). The speed relation is linear and one interval endpoint adds the drift in the direction of the nominal error. Multiplying by one million and rounding upward gives the required allowance. I independently paired gears by tangency, searched integer roller turns 1 through 115 directly, and compared rational errors at both speed endpoints.

| Version | Nominal passes with phase | Drift passes with phase | Best drift allowance with phase in ppm | First repeat in roller turns | One attaining order |
|---|---:|---:|---:|---:|---|
| 00 | 8 | 4 | 19662 | 115 | (23,67,25,65) |
| 10 | 6 | 0 | 27174 | 3 | (21,69,27,63) |
| 01 | 6 | 4 | 16828 | 4 | (32,58,18,72) |
| 11 | 8 | 2 | 20850 | 115 | (23,67,25,65) |

At 11 the displayed order gives 299 intermediate and 871 motor turns at the first repeat. Excluding turn 115 would raise the minimum allowance to 25,865 ppm. At 01 ignoring phase gives 14,146 ppm. At 10 the quoted tolerance admits no robust order, but the required allowance still exists. Both corrections are essential to the 11 result even though the winning repeat period matches 00.

The exhibit is a kinematic model. Pitch geometry alone does not determine load capacity, backlash, bearing clearance or manufacturing feasibility. The marked-shaft repeat and inventory restrictions are part of this model.

## Attempts and cost

I screened two batches of cyclic stencils and preference lists for symmetry and interacting ties. A draft sorter comparing tied dictionaries failed during candidate ranking. I changed it to compare numeric ranks and reran the batch. I varied trial tile windows after some gave empty feasible sets and checked the selected bounds including the exact sample equality. I compared repeat horizons on a trial gear rack before selecting one with a consequential endpoint. These choices deliberately exercise the checks and do not represent a random sample of applications.

On the author host with Python 3.14, evaluating all four versions of each field including argument checks took less than 0.1 CPU second per field in the timed pass. The separate graph, convolution and integer-turn checks took approximately 0.21, 0.33 and 0.10 CPU seconds respectively for all four versions. These are local timings. The independent checks and candidate search were author work outside the sealed files. The reader needs only the public brief and observations.
