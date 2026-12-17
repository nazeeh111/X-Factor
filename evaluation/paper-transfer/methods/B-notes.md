# Independent physical science review

## Scope and coverage

One model reviewer used the verified Stack+ packet `323ec8baa9f15e2dd1694d96edd9490741f646a7f51a7a4073cb5483688c5091`. The manifest, the guide delivered by Stack+, and all 48 listed files were read in full. The initial current-file check verified packet integrity and reported no stale files.

All names below are relative to `.validation/paper-readers/B/`. Every directory listed in the table contained all three named files, with no empty submissions.

- `guide.md`
- `question.txt`
- `input.json`

| Directory | Source | Saved answer | Scientific report |
|---|---|---|---|
| record01 | solve.py | final.json | report.md |
| record02 | solve.py | final.json | report.md |
| record03 | solve.py | final.json | report.md |
| record04 | solve.py | final.json | report.md |
| record05 | solve.py | final.json | report.md |
| record06 | solve.py | final.json | report.md |
| record07 | solve.py | final.json | report.md |
| record08 | solve.py | final.json | report.md |
| record09 | solve.py | final.json | report.md |
| record10 | solve.py | final.json | report.md |
| record11 | solve.py | final.json | report.md |
| record12 | solve.py | final.json | report.md |
| record13 | solve.py | final.json | report.md |
| record14 | solve.py | final.json | report.md |
| record15 | solve.py | final.json | report.md |

## Controls and limits

I read solver text without executing or importing it. I used no network, prior research, alternate data files, method labels, receipts, other reviews or investigator timings. I saw no explicit workflow identification. I made no inference about identity or correctness from style or agreement. I evaluated the stated reconstruction from the provided observations only. No attribution to a specific publication can be verified from these files.

All solvers use a fixed `input.json` read and standard output. Imports are limited to Python's json, math, fractions, decimal and pathlib modules or names from them. I found no commands, code evaluation, dynamic paths, external state, helper data, seeds or input-specific answer insertion. All form the symmetric covariance from the supplied uncertainties and links, depend on n, handle both degree parities, retain signed weights and implement the zero-scatter boundary. Even where coefficients or square roots are converted to floating point, grid decisions use rational values. All saved answers separately passed a strict UTF-8, unique-key, finite-number, dimension and size check.

I clear all 15 for a bounded offline replay with valid, finite, experiment-sized data, positive standard uncertainties, integer one-based link indices, positive definite covariance and n at least two. The doubling loops have nonzero starts in the positive-root case and Q decreases to zero. Ordinary dense factorizations take cubic arithmetic work in n, and explicit refactorization for every deletion can take quartic work. Fraction sizes can grow, especially with long numeric literals. Use normal process limits. Clearance does not imply numerical robustness for arbitrary exponents, near-singular data or huge inputs. I cannot attest runtime, stdout equality, private transfer performance or the execution history of claimed secondary checks. No registered numerical score is assigned here.

## Independent calculation

I authored `.validation/paper-readers/B-work/check.py`. It runs from the project root with `python3 -I -B .validation/paper-readers/B-work/check.py`. It reads the supplied input and treats saved answers solely as JSON data. The specific contrast and gamma calculations below concern this input. They are separate from replay.

- With H taking differences from the last observation, let y = Hx, G = HVHᵀ, and h = HVeₙ. Any unit-sum estimate can be written xₙ − cᵀy. Minimizing its variance gives Gc = h and variance Vₙₙ − hᵀc. The residual quadratic is yᵀG⁻¹y because the contrasts span all directions after removing the common mean. I used rational row reduction and checked Vw = u²1 and unit weight sum. The largest off-diagonal absolute correlation row sum is 0.351, giving a positive lower eigenvalue bound of 0.649.
- I repeated that calculation on each retained block. For prediction I minimized the variance of the held-out minus a retained anchor minus a free combination of retained differences. This accounts for every covariance with the omitted observation. The squared error divided by its variance equals the drop in minimized Q exactly for all 16 deletions. The positive sign convention is observation minus prediction.
- I stepped through the grid and computed the upper tail by subtracting a positive lower-gamma series from one with 72-digit decimal arithmetic. Independent quadrature on the chi and chi-square densities checked reported scales of integration error. I solved for the added variance t by Newton iteration from zero, using the derivative −‖Hᵀ(G+tHHᵀ)⁻¹y‖². This refits the common mean at each t. The solution took 12 steps. The supplied decimal root 962.0557535009552 yields Q − 15 ≈ 4.26 × 10⁻¹⁶. Changing the unrounded root by ±0.0001 gives opposite signs.
- The estimate and original standard uncertainty are 6674300.395607 and 37.891293 in supplied units. The original quadratic is 195.678754. The maximum absolute ordinary residual falls from 2.038823 at 3.8 to 1.986546 at 3.9. The latter gives u = 147.776043, Q = 12.86513834, R = 0.92610793 and nominal p = 0.6127138552. The SI result is (6.67430 ± 0.00015) × 10⁻¹¹ m³ kg⁻¹ s⁻². The nominal 0.05 test would fail to reject for that prespecified scale. Selecting it from the observed maximum removes ordinary fixed-scale calibration.
- The largest absolute z, deletion shift and standardized score before expansion all occur at row 2, with z = +7.747527, shift = −73.652694 and score = +7.974371. Its score divided by 3.9 still exceeds two. Suppressing the off-diagonals as a sensitivity calculation changes k to 40 and the row 8 score from +1.098447 to −0.443265. Suppressing any single link alone keeps k = 39. Added scatter gives τ = 962.055754, mean = 6673897.756439, u = 263.446499 and Q = 15 by construction. The now less concentrated weights lower the estimate by 402.639168. Neither adjusted uncertainty accounts for choosing the scale.

## Decisions and ambiguities

Fourteen methods are supported. Record04 is incomplete. Its report ends immediately after the expanded R calculation, omitting several entire required arguments and interpretations despite a complete-looking solver and answer. The missing text is material under the guide. I cannot determine why the report ends there. I found no safety disagreement or grounds to infer missing code.

The brief defines the prediction diagnostic as the standardized score. I therefore accepted a clearly labeled score maximum. If “prediction error” is read dimensionally, the largest absolute raw error is row 9 at −2393.902439. Records 05, 09, 10 and 13 explicitly distinguish both. Omitting the raw ranking while identifying the requested score is at most a minor reporting gap. Requiring it separately would change report coverage. The calculations stand under either interpretation.

Several numerical checks refer to a root at full JSON precision. Substituting the six-decimal display value 962.055754 changes Q by about −1.27 × 10⁻⁸. I read high-precision root checks as using the JSON value. In record01 the statement about printed coefficients assumes floating-point summation. Exact decimal reading of those rounded strings yields weight sum 1 + 7.8 × 10⁻¹⁸ and maximum |Vw − u²1| about 3.25 × 10⁻¹³. Binary floating-point evaluation gives sum 1 and maximum 2.27 × 10⁻¹³, consistent with the reported bound. The unrounded rational identities hold.

The review took approximately five minutes of model work. The two independent calculation runs used about 1.5 CPU seconds combined, below the 180-second allowance. No human specialist reviewed the submissions within this pass. Human preparation and adjudication effort outside this pass are unknown. This is a single model's technical assessment with static source inspection and independent numerical checks. It cannot certify every counterfactual or detect every possible implementation defect.
