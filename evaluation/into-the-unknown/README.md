# Sharing residuals in convolutional dictionary learning

**The envelope reduced the mean fraction assigned to other copies on all three sets of coefficient maps.** The reductions relative to a spectral bound were 2.74%, 32.87% and 7.08%. Training loss decreased against singleton consensus on one seed and increased on two. Singleton consensus used less process CPU time on all three. This small follow-up measures the cost of a bound on one linear solve. It supplies no general training or speed guarantee.

This is an untimed investigation of [Into the Unknown, P3](https://github.com/prometheus-eval/into-the-unknown/blob/3c401e159f5151d2fe651b5bcdc4efe203c1f6b4/tasks/paper3/task_spec.md). There was no submission or official grading. The [original plan](proposal/code/framework_plan.md), [separating example](proposal/code/separation.md), [sensitivity grid](proposal/code/generalization.md), [symmetric rule](proposal/code/channel_rule.md) and [envelope prediction](proposal/code/envelopes.md) record when each question was posed and which pilots had already run.

## Three paired runs

The shared dictionary has eight 8×8 filters. Each seed selects two 32×32 RGB crops and an initial dictionary. All three samples include different crops from `im344.jpg`, so the seeds do not represent independent photo collections. The coefficient maps are channel specific. At each of 250 iterations we take one sparse coding step and one dictionary step. Coding uses λ = 0.1 and ρ = 3. Dictionary copies use σ = 2.2. The relative inverse discrepancy budget is 1/8. The objective is half the squared residual plus λ times the sum of absolute coefficient values. Each reported endpoint uses feasible filters and the auxiliary coefficients at the last step.

For each envelope step we also computed the spectral chord on **the same codes**. The fractions below average off-diagonal mass divided by three over stored real FFT bins, both images and every update. Active is the proportion of column contrasts below one. A smaller fraction does not reduce the number of solves in this implementation.

| Seed | Envelope | Chord on identical codes | Difference (percentage points) | Relative reduction | Active |
|---:|---:|---:|---:|---:|---:|
| 345 | 0.147137 | 0.151288 | 0.4151 | 2.74% | 51.24% |
| 2217 | 0.006341 | 0.009446 | 0.3105 | 32.87% | 2.35% |
| 6102 | 0.048724 | 0.052435 | 0.3711 | 7.08% | 33.58% |

The verifier checks the strict mean reductions as a regression on these samples only. The mathematical comparison on identical codes permits equality.

For training, each method follows its own trajectory from the same initial state. The singleton uses ordinary consensus (`cns`). The chord applies one conservative contrast to every channel. The symmetric rule computes the largest common contrast allowed by the realized matrix. The envelope selects between two sufficient diagonal bounds and can use different contrasts for different channels. The first two numeric columns below refer to the zero-code initial loss and first complete envelope update.

| Seed | Initial | First | Singleton | Chord | Symmetric | Envelope | Envelope last-ten range / last |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 345 | 28.86027 | 28.22287 | 9.51825 | 9.54326 | 9.49470 | 9.55124 | 1.140% |
| 2217 | 7.06688 | 7.06688 | 2.85631 | 2.82604 | 2.82668 | 2.82417 | 0.323% |
| 6102 | 19.24926 | 19.21767 | 5.89830 | 5.94538 | 5.94562 | 5.94608 | 0.066% |

Seed 345 missed the descriptive 0.5% settling target. All three endpoints are retained. Process CPU seconds below include coding, dictionary updates and logging calculations inside the training loop. Timing comes from one run per cell on a shared Darwin arm64 host. The first two seeds reuse matched controls from earlier sessions. Load varied greatly. For example, the original envelope on seed 2217 took 177.27 seconds elapsed and 5.87 seconds of process CPU.

| Seed | Singleton | Chord | Symmetric | Envelope before tie fix | Envelope after tie fix |
|---:|---:|---:|---:|---:|---:|
| 345 | 2.72 | 6.94 | 11.65 | 5.62 | 4.71 |
| 2217 | 3.10 | 7.43 | 12.22 | 5.87 | 4.87 |
| 6102 | 2.67 | 6.10 | 9.66 | 4.57 | 4.45 |

## Controls and corrections

- [Dense checks](proposal/code/check_envelope.py) cover 256 direct inverse comparisons and 64 collinear primal and dual certificates. The largest single-row attainment error was 1.60×10⁻¹⁴. The largest selected discrepancy was 0.12500000000000083. Using only the Gram diagonal on the four-row counterexample gave 1/6, above the budget. Identical rows also show the conservatism of an envelope when the matrix is known.
- A numerical tie identified in the [independent review](proposal/review.md) could change contrast by 0.12248 under cyclic reordering of a three-row test case. The [implementation](proposal/code/envelope.py) now prefers the chord when mean contrast gains fall within 32 times the channel count times machine epsilon times the larger score. The three permutations then agree within 1.12×10⁻¹⁶. This finite test does not establish floating-point symmetry on every input.
- The [original runs](proposal/logs/envelopes/) and [repaired runs](proposal/logs/repair/) agree exactly on all three training trajectories, group statistics, filter norms and final dictionary and coefficient hashes. The same check applies to cyclic seed 6102. For the repaired envelope, rolling the channels to (1,2,0) changed the objective path by at most 5.85×10⁻¹⁶ relatively and the final dictionary by 9.56×10⁻¹⁵ in relative Frobenius norm. The paired rule on three channels gives a useful negative control. Its dictionary changed by 4.42% on 345 and 7.70% on 2217.
- The [symmetric checks](proposal/code/check_channel.py) include 180 dense bisection comparisons. The [pair checks](proposal/code/controls.py) include five frequencies, a masked gradient and transporting the duals under relabeling. Subtracting almost equal Gram products caused spurious sharing for collinear rows in the original pair calculation. The [stress test](proposal/logs/conditioning.json) retains both versions. The guarded implementation factors the area of the two rows near collinearity.

## Reference runs and scale limits

The shared iteration reproduces matched ISM, CG, consensus and projected gradient paths on compact grayscale anchors to within the registered 0.001 tolerance. Across the matched runs, the largest discrepancy was 7.88×10⁻⁵ or less, for the final CG dictionary at seed 345 after 500 iterations. Its maximum relative objective difference was 3.40×10⁻⁵ or less. The independent loss evaluation and each trajectory appear in [the logs](proposal/logs/). Vector filters use the reference's joint normalization over channels. A separate per-channel constraint changes the problem and has its own [run](proposal/logs/separate-250/).

The color anchors used four 32×32 crops and 64 filters with projected gradient. The zero-code and first-step losses coincided. Template and upstream endpoints matched. At 100 steps both SPORCO example layouts missed the 60% loss-ratio and 0.5% settling targets. At 500 steps the scalar example still missed the loss target.

| Source and layout | Initial | Last at 500 | Last / initial | Last-ten range / last |
|---|---:|---:|---:|---:|
| Examples, vector | 4.24690 | 2.41610 | 56.89% | 0.248% |
| Examples, scalar | 4.24690 | 2.75231 | 64.81% | 0.033% |
| MIR, vector | 33.90991 | 5.89001 | 17.37% | 0.173% |
| MIR, scalar | 33.90991 | 8.86699 | 26.15% | 0.043% |

The earlier two-crop example with vector filters stayed at its initial objective. The [initial byte comparison](proposal/logs/plateau.json) failed to identify zeros because signed zero changes hashes. The [follow-up](proposal/code/conditioning.py) reproduced all nine endpoints with zero nonzero coefficients. A literal spatial adjoint gave maximum absolute correlation 0.08799 below λ. Scaling the input made a one-coordinate change profitable.

The 40-crop stress runs still used 32×32 patches. The 100-step vector loss reached 30.84% of initialization but its last-ten range was 1.61%. The scalar upstream endpoint was logged before interruption. The paired template run has no saved endpoint. The full 40 × 256 × 256 experiment remains untested. The [four MIR photographs](https://github.com/BobPXX/Lensless_Imaging_Transformer/tree/30051fcae207fc006c29528c380ef1ef61cde136/results/on-screen/originals) are pinned archive copies that could not be checked against the original dataset ZIP. Repeated crops from those files are dependent.

## Sensitivity grid

The earlier [48-panel grid](proposal/logs/panels/) evaluates the **guarded two-row split**, a different rule from the three-channel envelope. The 24 inputs cross seeds 915 and 1739, two or three channels, three or six 16×16 training crops and three channel treatments. Each input is evaluated with both dictionary layouts. Training runs 100 updates. Holdout coding uses the resulting fixed dictionary for 60 updates on four crops of the same previously unused photograph, `barbara.png`. The first 39 panels were complete at interruption. The remaining nine were run in a separate directory, including a restart of the partially logged 40th case.

Each cell counts wins / ties / losses of the guarded split against that row’s comparator. A tie means the absolute relative change is at most 0.1%. Negative median changes favor the guarded split. Every method had 48 complete results. No training trajectory was constant throughout.

| Comparator | Training | Median change | Holdout | Median change |
|---|---:|---:|---:|---:|
| Singleton consensus | 3 / 33 / 12 | +0.0185% | 3 / 39 / 6 | 0.0000% |
| Projected gradient | 23 / 1 / 24 | +2.7445% | 18 / 2 / 28 | +0.4661% |
| Constant | 6 / 41 / 1 | −0.0088% | 5 / 41 / 2 | −0.0019% |
| Spectral | 6 / 39 / 3 | −0.0147% | 5 / 42 / 1 | −0.0008% |
| Permuted spectral | 7 / 40 / 1 | −0.0140% | 6 / 41 / 1 | −0.0022% |
| Half | 7 / 38 / 3 | −0.0152% | 6 / 41 / 1 | −0.0009% |

Guarded sharing was active on average in 4.31% of paired bins. Shifting image indices by channel left mean cross-channel correlations between −0.0183 and 0.0306. Median process CPU seconds for training and holdout were 0.887 and 0.144 for the guarded split, versus 0.586 and 0.140 for singleton consensus. The guarded holdout relative primal–dual gap was 0.648% at the median and 2.294% at worst. These gaps can exceed the differences between methods. The counts describe fixed-work endpoints on one test photograph. They cannot establish an ordering of optimized losses or a population advantage.

## Verification and replay

From the repository root, the following command needs only Python 3.10 or newer and no network.

```sh
python3 -B evaluation/into-the-unknown/proposal/code/verify.py
```

Add `--details` for the initial, first and terminal values, stability, hashes, per-run process CPU, elapsed time and peak process RSS. The archive uses Darwin RSS bytes and each process reports its high-water mark. Summing per-run wall times across overlapping jobs overstates elapsed study time. The verifier checks [file digests](proposal/sha256.json), solver and photo fingerprints, settings, norms, trajectory statistics, saved dictionaries, matched comparisons, interrupted prefixes, dual gap arithmetic and controls. It regenerates the numerical summaries from the individual records. The file inventory covers the released experiment code and logs. The archive preserves the old strict-score results and the repaired results separately. The tie diagnostic reconstructs the old comparison. Replay uses the repaired rule and updated audit and dispatch scripts. The separate independent review is outside that inventory. Coefficient maps and source photos are represented by digests. Recomputing them requires a solver replay.

For an isolated replay, start in the repository root with Git and CPython 3.13. The tested interpreter was 3.13.2. The preparation script checks out [pinned sources](proposal/code/provision.py) and verifies all [image hashes](proposal/code/photos.json). It rejects an existing destination. With a previously prepared input workspace, add `--local PATH` to reuse those inputs offline and use an environment with the dependencies already installed.

```sh
src=evaluation/into-the-unknown/proposal/code
work=.validation/p3-replay
python3 "$src/provision.py" "$work"
python3.13 -m venv "$work/.venv"
py="$work/.venv/bin/python"
"$py" -m pip install -r "$src/requirements.txt"
replay="$work/proposal/code/repeat.py"
"$py" -B "$replay" --controls
"$py" -B "$src/independent.py"
"$py" -B "$replay" --envelopes
"$py" -B "$replay" --only panels/p-915-2-3-natural-scalar
python3 -B "$src/verify.py" --replay "$work/proposal/logs"
```

The last comparison requires exact numerical agreement with the archived runs and controls found in the replay directory. It checks solver fingerprints and the reordered input digest. Timing and process memory may differ. The 100-step scalar stress run has no archived match and is excluded. Floating-point libraries can change hashes. Use `--list` to see other available cases. In a fresh destination `--all` runs every grid panel and the stress test, including the interrupted 100-step scalar configuration. The [original aborted log](proposal/logs/channels-345/) retains four missing-key errors in channel statistics. Its corrected comparisons are under [groups](proposal/logs/groups/). The [interruption records](proposal/logs/interrupted/) preserve the incomplete seed 6102, the incomplete grid case and the larger stress test. Completed prefixes of the first two matched on rerun.

The [prior review](review/review.md) and [follow-up plan](proposal/code/envelopes.md) credit grouped consensus, operator Jensen inequalities, inverse bias and diagonal preconditioning. The measurements address a particular allocation criterion. Publication priority remains unresolved.
