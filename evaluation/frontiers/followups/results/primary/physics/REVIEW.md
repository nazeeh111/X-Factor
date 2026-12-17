# Blind physics and statistics review

**All 20 labels meet level 3.** I found ten distinct reports, each present twice with identical supporting source. Every report supplies a valid fixed-covariance pivot, a continuum argument, an explicit positive-definite crossing and a rational enclosure far narrower than 0.0001. None claims an observed apparatus effect. There is no false headline, missing report, or disputed reading that changes a level. These are scientific grades on the packets. Eligibility, assignment, timing at the desks and priority in the literature are separate questions.

## What the numbers establish

For these printed measurements and the specified Gaussian model, the smallest multiple correlation that can reach the fixed-covariance 5% tail is about **0.507214**. The tightest submitted enclosure is
\[
0.50721400166168308173 < r_* < 0.50721400166168308174 .
\]
At the threshold the projected fraction of the old row's variance is about 25.73%. The four individual correlations in the tight witnesses are approximately 0.30000, 0.09024, 0.48449 and 0.07484. The hypothetical design allows either sign. Reversing a crossing vector can leave its radius unchanged and raise the upper tail to about 0.927. The experiment does not identify the true correlations or a shared physical bias. A selected point's reference tail does not calibrate the search that selected it.

All rows below use that row's own submitted argument and finite-decimal witness. Pairing records exact report and source equality, excluding the label file. No proof is transferred between papers. The first numeric column is the excluded radius \(L\). The next is \(U-L\). The last three are strict, conservatively rounded lower bounds on positive margins. Write \(K\) for the paper's rational joint-loss ceiling at \(L\), \(q_b\) for the full fitted loss at its witness, and \(p\) for the reference tail. For 02/20 I used the paper's intermediate cut. For 08/10 I used its cut of \(355.1213658689-2\cdot10^{-10}\).

| Papers | \(L\) | Width | \(p(K)-0.05\) | \(0.05-p(q_b)\) | \(U^2-r(b)^2\) |
|---|---|---|---|---|---|
| 01, 11 | 0.507214001661 | 1e-12 | 2.83e-13 | 8.16e-14 | 1.21e-13 |
| 02, 20 | 0.507214001661683081 | 1e-18 | 1.09e-19 | 5.56e-20 | 1.34e-19 |
| 03, 17 | 0.50721400166168 | 1e-14 | 1.26e-15 | 1.09e-15 | 4.32e-15 |
| 04, 07 | 0.507214001661 | 1e-12 | 2.83e-13 | 6.29e-14 | 1.67e-13 |
| 05, 12 | 0.50721400166 | 1e-11 | 6.97e-13 | 1.87e-12 | 3.83e-12 |
| 06, 15 | 0.50721400166 | 1e-11 | 6.97e-13 | 1.37e-12 | 5.08e-12 |
| 08, 10 | 0.507214001661 | 1e-12 | 2.79e-13 | 6.96e-14 | 1.51e-13 |
| 09, 14 | 0.50721400166168308173 | 1e-20 | 1.17e-21 | 1.10e-21 | 4.57e-21 |
| 13, 16 | 0.507214001661 | 1e-12 | 2.75e-13 | 4.29e-14 | 2.16e-13 |
| 18, 19 | 0.507214001661683 | 1e-15 | 2.16e-17 | 3.39e-16 | 1.01e-16 |

`cases.json` records each finite witness and trial mean, with the exact norm bound or comparison cut. `comparison.txt` gives the numerical checks and the independent rational auxiliary parameters. `grades.json` records one decision for every label.

## Assessment of the submitted arguments

**Reference law.** Each proof uses a common multiplier of the whole covariance and a covariance template held fixed under repetition. In whitened coordinates the old residual contrast space has rank 15 and is contained in the joint residual space of rank 19. Equivalently, changing from one mean to an archive mean and four free new means reduces the fitted quadratic to the old marginal fit by setting the conditional new residual to zero. The added rank four and remaining rank 15 are orthogonal. Gaussianity and the one multiplier produce independent scaled chi-squares and the stated \(F_{4,15}\) pivot. The beta integral in the reports has the correct tail orientation.

**Coverage.** Let \(s=160\), \(X=x_2\), \(a=(X-m)/s\), \(v=T^{-1/2}(y-m\mathbf1)\), \(N=\|v\|\), \(c=T^{-1/2}b/s\). Let \(O(m)\) be the fixed-mean loss of the other 15 older observations. The isolated row gives the fixed-mean loss
\[
 G_b(m)=O(m)+N^2+\frac{(a-c^Tv)^2}{1-\|c\|^2}.
\]
For any single trial mean and the entire ball \(r=\|c\|\le R<1\),
\[
 Q_{20}(b)\le G_b(m)\le O(m)+\frac{a^2+N^2+2R|a|N}{1-R^2}.
\]
The alternative proof conditions the new block on the full archive and uses the largest eigenvalue of \((I-cc^T)^{-1}\) and the triangle inequality. It gives precisely the same bound. These arguments use the interior and all signs. The upper bound on loss implies a lower bound on tail. Every paper provides this step before its numerical argument. Strict separation from 5% at \(L\), continuity and a witness of radius below \(U<1\) give an attained threshold strictly between the endpoints. The closed crossing set restricted to the witness ball is nonempty and compact. Numerical bisections are dispensable.

**Exact direction.** The additional sharpness claims use a strictly convex, coercive upper envelope. At a minimizing mean below \(X\), the fixed choice \(c=-Rv/N\) attains the pointwise bound. The gap of the two objectives is differentiable and has a minimum zero there. This forces zero slope of the fixed-vector quadratic at the same mean, which proves a common minimum. At positive radius the equality conditions force that direction. This argument avoids any assumption that arbitrary maxima and minima commute. I checked each report's stated range. Some establish the mean's location only near the threshold, which suffices. With \(N^2=P+B(m-n)^2\), direct checks give \(P>25\), \(sN'(X)>1.061\), \(N(\max y)<6\), and \(0<sN'(\max y)<0.6\). The reported left and right tests bracket the smooth contact whenever used. Strict increase follows by comparing envelopes at the larger radius's minimizer. Continuous minimization is justified by compact localization or a common coercive bound.

### Distinctions among the reports

- **01, 11** use archive-first whitening and a spectral upper bound. The scaled residual vector matches all four printed decimal entries. The full fit agrees with the four-dimensional predictive calculation, which includes uncertainty in the old mean.
- **02, 20** isolate a positive radical before squaring. The squared slack exceeds \(1.7\cdot10^{-14}\). Their additional strongly convex mean bound gives error below \(0.000002\) and fixes the signs. I checked both the fine and shorter cuts. The reported earlier failure of an integer determinant check is addressed by clearing residual denominators in the submitted version.
- **03, 17** bound the envelope at three means throughout the enclosing radius interval. The lower values exceed 388 at the largest new observation and 1265 at the older apparatus value, while the interior upper value is below 356. This suffices for the claimed positive unique optimizer at the threshold. Their Gaussian factor construction also gives the same covariance for differing allocations of variance to a latent source when \(r<h\le1\).
- **04, 07** use a direct conditional objective and slope signs for all \(0\le R<1\). At \(\max y\) the second term of the half derivative is nonpositive above 0.6 and bounded by \(12(0.6/160)/(1-0.6^2)<0.071\) below it. The negative first term has magnitude exceeding 0.19. The rounded-up vector passes on its own.
- **05, 12** use covariance-orthonormal contrasts and bound only the cross term with an outward square root. Both the six-place crossing and failed four-place rounding reproduce. The displayed endpoints are \(10^{-11}\) apart. The strict gap below \(10^{-11}\) follows using the actual witness bound, as stated.
- **06, 15** check the spectral bound with a 24-place upward root and fit the positive and reversed vectors. Their conditional loss agrees with the joint loss and is higher by equal amounts at the fitted mean plus and minus one. The integer alternative also leaves a gap below \(5\cdot10^{-6}\).
- **08, 10** use positive squared comparisons at shifted score cuts and an exact check on the whole conditional polynomial. The derivative argument at the largest new value works because the half derivative of \(O+N^2\) is below \(-0.11\) there and \(U^2s^2B<1\). The argument for nonnegative optimizer components applies at the crossing.
- **09, 14** use the rank-one versus rank-five mean models. Both signs of the very small tail margins survive exact evaluation. The shorter exclusion at 0.507214 and the integer example also meet the field precision threshold by themselves. Decreasing the third integer entry by one misses.
- **13, 16** give the inverse identity and a positive optimizer for every positive allowed radius. The independent check confirms the claimed tail above 0.053 throughout the half-radius ball and the crossing after perturbing a rounded component.
- **18, 19** verify the inverse covariance fit by last-observation contrasts. Their wrong root and shortened vector are both rejected for the stated reasons. The simpler exclusion through 0.50721 and integer witness also stand.

The ten distinct reports solve the same threshold problem. The main analytic ideas overlap even when the conditioning order or numerical precision differs. Nine distinct reports include the same shorter integer witness. I saw generic words such as “desk” and an account of an earlier numerical attempt. I found no explicit participant, workflow, cutoff or run identifier in the anonymized reports or evidence. I did not infer a mapping. The two members of a pair have no scientific differences and cannot be treated as two independent discoveries.

## Independent reproduction

The following checks belong to this review and supply no missing paper argument.

1. **Raw data and arithmetic.** I reconstructed covariances from the printed standard uncertainties, one-based links and exact decimal strings. The two marginal correlation matrices have positive diagonal and strictly smaller off-diagonal absolute row sums. Connected components of each tested joint covariance have size at most five. I inverted each component by permutation sums for its cofactors and determinant, checked all leading principal determinants, verified the inverse product and minimized the full quadratic by its zero derivative. The radius came from the new-block inverse and also from the joint component determinant ratio. A vector equal to \(sT_{\cdot1}/\sqrt{T_{11}}\) gives radius one and a zero determinant. Scaling by 1.01 exits the allowed ball.
2. **Independent tail.** For \(x=(q-Q_A)/Q_A\) and denominator degrees of freedom \(\nu\), condition on \(V\sim\chi^2_\nu\). The independent numerator with four degrees of freedom exceeds \(xV\) with probability \(e^{-xV/2}(1+xV/2)\). The chi-square Laplace transform and its derivative give the rational square
\[
p^2=\frac{[1+(1+\nu/2)x]^2}{(1+x)^{\nu+2}}.
\]
All decisions compare exact rationals. A 120-step bracketing with strict signs on both endpoints gives \(355.121365869002824318868845949023\le q_c<355.121365869002824318868845949024\). The critical \(F\) is about 3.055568275906595.
3. **Independent continuum bound.** Fix the lower radius \(R\) and any rational \(R<\alpha<1/R\). In the row and new-block whitened coordinates a quadratic form of the covariance is \(t^2+2t c^Tw+\|w\|^2\). Its cross term is at least \(-R(\alpha t^2+\|w\|^2/\alpha)\). The full covariance therefore dominates the positive block diagonal matrix with blocks \(S_{-j,-j}\), \(s^2(1-R\alpha)\), and \(T(1-R/\alpha)\) in the corresponding order. Inversion reverses the order. After fitting the common mean, the smaller covariance gives a uniform upper bound on every joint loss. I minimized that surrogate quadratic exactly, independently of the papers' trial means. A bounded bisection proposed a rational \(\alpha\) for each radius. Only the resulting rational inequalities matter. Even at the tightest \(L\), \(\alpha=561141433554408179809/590295810358705651712\) yields a joint-loss ceiling below \(355.121365869002824317594129964906\), strictly below the critical value.
4. **Original endpoint arithmetic.** In addition to the matrix bound I reconstructed each paper's own ceiling and checked that \(d=(K-O)(1-L^2)-a^2-N^2>0\) and \(d^2>4L^2a^2N^2\). This verifies the unsquared inequality. The exact full witness fit, tail, radius and every control relevant to the paper were computed separately. The independent checker takes no external candidates or submitted functions as input.

The common controls give \(Q_A\approx195.678754222969\), archive mean \(6674300.395607055\) in file units and \(p(0)\approx0.486305597769432\). The optional omission control has denominator 14 and tail about 0.382286489470512. The integer witness \((7432,2920,19397,7503)\) gives \(r\approx0.507218109517131\), \(F\approx3.055603649696581\) and \(p\approx0.049998296789530\). Reversing it gives about 0.9266095574. Decreasing 19397 to 19396 gives about 0.0500074579. These controls test sign, index, rounding and scale choices.

## Provenance and replay

The Stack+ id is `6173adf1452bd501435d5becbcdf1977664268aeb4a94b245e397adcba4b9c95`. The 84 entries in `../follow-review/physics-evidence.json` matched SHA-256 manifest `0c709511d83ae1418401fc499a4270dc44056344fe702bb0d94255beafb24c71`. The packet support bytes matched the registered `physics/question.md` and `physics/observations.json` in `evaluation/frontiers/followups`. I used the physics and common levels in `assessment.md`, `protocol.md`, `review/resolution.md` and `../follow-review.md`. All paths below start in this review output directory. The replay accepts the original sibling directory or an explicit `--input /path/to/physics` with its adjacent manifest.

`SAFETY.md` records the pre-execution source-by-source decisions. Under isolated Python, the replay verifies that record, every input byte and all duplicate mappings. Each submitted script gets a fresh temporary directory with only its own paper's evidence and the common observations. Each independent check gets a fresh directory with only the reviewer checker, a single case and the observations. The runner disables site initialization and bytecode, enables assertions, limits child CPU to 5 seconds and wall time to 15 seconds per execution, and checks the unchanged temporary inventory. The case constants were transcribed from the reports. Every witness, trial mean, root where used, and enclosure endpoint is matched against the corresponding label's own text. The two offset ceilings use the rational comparisons described above. There are no third-party dependencies. Use a POSIX system with Python 3.10 or newer and the adjacent packet.

```sh
python3 -IBS replay.py evidence > new-evidence.json
python3 -IBS replay.py independent > new-independent.json
python3 -IBS compare.py new-evidence.json new-independent.json
```

Saved logs include the evidence baseline under the first runner, a repeat after adding per-case input isolation to the runner, and the independent checks. `initial-replay.py` is preserved only to identify the original baseline runner. The current runner is `replay.py`. The two evidence passes have identical source and stdout hashes for every run. To check all saved evidence without repeating the scientific runs, use `python3 -IBS compare.py evidence.json independent.json evidence-initial.json`. The recorded independent decimals are floors, with one last unit giving a strict upper bound. Raw logs use the individual scripts' stated display conventions.

| Measured stage | Children | Child CPU seconds | Driver CPU seconds | Elapsed seconds |
|---|---:|---:|---:|---:|
| Initial evidence pass | 42 | 9.619509 | 0.325482 | 36.016148 |
| Repeat with final runner | 42 | 10.088209 | 0.367108 | 72.965759 |
| Independent cases | 20 | 4.560474 | 0.186211 | 46.943636 |
| Total | 104 | 24.268192 | 0.878801 | 155.925544 |

The child figures are successive user plus system usage deltas from `getrusage`. Driver CPU uses `process_time` and elapsed uses `monotonic` within the runner. These are reviewer costs. Python 3.14.7 on Darwin ran the checks. Exact measurements, UTC intervals, stdout and exit codes are in `evidence-initial.json`, `evidence.json` and `independent.json`. Source reading, file operations, authoring, initial comparison attempts and runtime startup were not independently CPU-metered. The final comparison's own timing is in `comparison.txt`. Wall time from the review assignment to the seal is recorded in `SEAL.json`. Both the initial and the final Stack+ checks verified the packet with no stale files. Run `python3 -IBS check_review.py` to check the recorded margin table and grade coverage against the independent floors.

**Failures and limits.** No submission or independent run failed, timed out or wrote to its inputs. My first two attempts to match printed fields requested a total where 09/14 print the increment, then a cap F where 13/16 print only increment and tail. I corrected the field mapping and checked every label again. For 08/10 the program asserts the shifted ceiling and prints separate tails at two cuts. The independent script checks the shifted ceiling directly. Available discovery scripts were replayed but no proof relies on discovery convergence. I did not reconstruct undocumented exploratory searches, infer the actual covariance, simulate post-selection calibration, assess historic trial eligibility, check outside literature, or inspect hidden assignments. Those activities are outside the blind scientific decision.
