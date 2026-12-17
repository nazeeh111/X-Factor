# Sharing residuals in convolutional dictionary learning

**The envelope reduced the mean fraction assigned to other copies on all three sets of coefficient maps.** The reductions relative to a spectral bound were 2.74%, 32.87% and 7.08%. Training loss decreased against singleton consensus on one seed and increased on two. Singleton consensus used less process CPU time on all three. This small follow-up measures the cost of a bound on one linear solve. It supplies no general training or speed guarantee.

This is an untimed investigation of [Into the Unknown, P3](https://github.com/prometheus-eval/into-the-unknown/blob/3c401e159f5151d2fe651b5bcdc4efe203c1f6b4/tasks/paper3/task_spec.md). There was no submission or official grading. The [original plan](proposal/code/framework_plan.md), [separating example](proposal/code/separation.md), [sensitivity grid](proposal/code/generalization.md), [symmetric rule](proposal/code/channel_rule.md) and [envelope prediction](proposal/code/envelopes.md) record when each question was posed and which pilots had already run.

The [14-page paper](proposal/report.pdf) presents the common iteration, a projected separation example, exact allocation bounds and failure cases. The [source and replay notes](proposal/codebase_notes.md) link every table to its raw inputs. A later [tolerance experiment](proposal/limits.md) repeated both free pair updates and the directed triple with their original accuracy setting and a loose one. The [checks](proposal/code/limits.py) reproduced the original tight arrays and recovered the upstream consensus filters within a relative error of 1.8 × 10⁻¹⁴ at the loose endpoint. See [attempts and costs](proposal/attempts_log.md).

## Directing mass to the copy that needs it

**The cost of an imposed symmetry can grow with the number of copies.** Suppose there are three local solves, one coefficient per row with squared magnitudes 13, 7 and 1, a common penalty of 1 and an inverse error allowance of 1/8. The least mass sent away from its own copy is obtained by transferring a fraction (6 − 8√(3/19))/13 of the first row to the third. Average this over the three rows to get the objective. The best rule using one common contrast sends **13/3 times as much**. This statement concerns mass assigned to the other copies, with the labels fixed. It places no bound on communication, rank, convergence or runtime.

The [proof for any number of copies](proposal/directed.md) uses a supporting plane of the reciprocal sum. The [exact certificate](proposal/code/exact_directed.py) works over the rationals with √(3/19) and checks the bound on every vertex of the three-column allocation domain. A [second calculation](proposal/commuting.md) treats commuting row contributions as separate scalar transportation problems. The proofs and new numerical work follow the initial image runs. Grouped consensus and the convex optimization tools were already available. Priority on the allocation results remains open.

### What happens on real coefficient maps?

These calculations reuse the three envelope trajectories below. They solve the allocation problem again with the same actual coefficients at steps 1, 10, 50, 100 and 250. Each seed supplies 5,440 stored frequency bins including both image groups and DC. The unrestricted result gives a feasible loss and a lower bound derived from a positive semidefinite multiplier. The column bound uses only a small matrix inverse. It can be weak where cooperation between columns matters.

| Seed | Unrestricted interval, mean | Column lower bound, mean | Best common contrast | Envelope | Bins requiring sharing |
|---:|---:|---:|---:|---:|---:|
| 345 | 0.00164228–0.00164244 | 0.0011765 | 0.005558 | 0.097939 | 131 |
| 2217 | 0.00259078–0.00259093 | 0.0023340 | 0.006040 | 0.004988 | 128 |
| 6102 | 0.00287633–0.00287652 | 0.0021658 | 0.005531 | 0.027119 | 160 |

The identity was feasible for 15,901 of 16,320 bins. The directed rule used less mass than the common contrast on all 419 others and less than the envelope on 3,245 bins, at a 10⁻⁸ margin. The common contrast can need less sharing than the conservative envelope or more, since the envelope permits distinct columns. The mean directed interval over all bins is contained in [0.00236980, 0.00236996]. The largest numerical interval width for an individual bin was below 0.00000640. These intervals reflect numerical optimization error. They give no statistical confidence about another draw.

The [witnesses](proposal/logs/directed/results/) contain the actual masses and multipliers. [A separate NumPy check](proposal/code/direct_verify.py) reconstructs the normalized response and the dual bound from [the Gram matrices](proposal/logs/directed/grams.npz). It re-estimates the optimal common contrast by scalar bisection. This initial check uses floating-point arithmetic. The independent exact calculation below addresses errors from forming the Gram matrices. The directed fit took 1.96 process CPU seconds, versus 0.270 for the common contrast and 0.039 for the envelope, excluding extraction of the rows. Checking the directed result and recomputing the common contrast took a further 0.539 CPU seconds. The cheap lower bound took 0.023 CPU seconds within the check and was strictly positive on 385 bins. Reconstructing the original training inputs and trajectories took an additional 14.61 CPU seconds. Timing reflects one shared machine.

The first solver pilot lost precision by subtracting nearly equal log determinants and failed during the two-row, five-filter block. The repaired line search works with relative eigenvalues. [Controls](proposal/code/check_directed.py) cover 1,200 synthetic matrices, their exchanges and 96 scalar, orthogonal and commuting examples. These controls overlap development data. The [later training design](proposal/fit.md) separates application of the method inside the iteration from these fixed-coefficient results.

### Does it survive exact arithmetic?

**Yes on the original coefficients.** A [separate AI reviewer](allocation-review/report.md) used a different test and found that 480 saved Gram matrices had lost positive semidefiniteness through rounding. All were in a block that used the identity. We recaptured the 30 [coefficient blocks](proposal/logs/directed/coefficients.npz) before matrix multiplication. Each matched its previously recorded digest. Forming the products of the stored binary64 components exactly restored positive semidefiniteness in every bin without a shift. The [rounded-matrix diagnostic](allocation-review/exact-gram.json) remains separate.

The [source calculation](allocation-review/exact-source.json) uses penalty 11/5, tolerance 1/8 and divides each column of stored weights by its exact sum. It confirms 15,901 identity optima and 419 strict wins over the best common contrast. The mean optimal fraction lies in [0.00236987969978, 0.00236995772459], versus [0.00570966614058, 0.00570966614064] for common contrast. Every active allocation has all nine weights positive. This result establishes smaller **mass** and says nothing about fewer connections.

A [new dual bound derived in review](allocation-review/certificate.md) removes a block-diagonal term and optimizes a scalar. It cuts the maximum certified width for the same stored weights from 6.3980 × 10⁻⁶ to at most 3.36845 × 10⁻⁶. We also reproduced the reviewer's integer endpoints with a [standard-library driver](allocation-review/replay.py) using integer bisection in place of a floating-point first guess. This proof concerns one fixed allocation problem per frequency. The 16,320 bins include repeated trajectories and conjugate pairs.

### Can the solver omit whole rows?

A subsequent [support calculation](contacts/README.md) minimizes the number of extra assignments, keeping at least a third of each row at its owner. All earlier directed weights also satisfy this constraint. Of the 2,514 extra links in the earlier witnesses, 670 suffice for the same response bound, and no smaller count does. These sparse witnesses assign more total mass to other copies. The cost counts rank contributions at individual frequencies. No training or communication speedup follows. A [second calculation](support-review/review.md) checked every smaller mask, tested 16 proof mutations and reproduced all 30 rounded Gram digests.

### Does directing mass improve training?

**The two unused draws split.** Seed 4703 gave a higher training loss and a lower fixed-work test loss than ordinary consensus. Seed 9281 gave the reverse. Neither test difference establishes a difference in the optimized coding loss. The primal and dual intervals overlapped on all five comparisons. Ordinary consensus used less CPU on every draw.

The [paired experiment](proposal/fit.md) uses two 32×32 RGB crops, eight scalar filters, channel-specific codes and 250 steps with unchanged penalties. The [order and summaries](proposal/logs/fit/sequence.txt) contain all 25 training endpoints including five upstream references. For the three repeated draws, all nine comparison trajectories, norms, sharing statistics and final array hashes matched the earlier runs. The two additional draws reuse the same four source photographs. All test scores use 60 coding iterations on the same four Barbara crops at each fitted dictionary.

| Draw | Consensus | Common | Envelope | Directed | Test, consensus | Test, directed | Training CPU s, consensus / directed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 345 | 9.518249 | 9.494703 | 9.551238 | 9.421694 | 3.832887 | 3.810141 | 2.59 / 54.73 |
| 2217 | 2.856308 | 2.826681 | 2.824168 | 2.837466 | 3.156495 | 3.131428 | 2.67 / 53.84 |
| 6102 | 5.898301 | 5.945615 | 5.946079 | 5.936166 | 4.073929 | 4.102711 | 2.53 / 63.41 |
| 4703, new | 2.627567 | 2.628048 | 2.628191 | 2.627987 | 4.074252 | 4.068948 | 2.54 / 29.74 |
| 9281, new | 2.596537 | 2.596417 | 2.596853 | 2.596480 | 4.390093 | 4.390264 | 2.71 / 23.06 |

Sharing is measured on the **same coefficients** from the directed run, separately from the training comparison. Each row averages over 272,000 group-frequency evaluations. The directed CPU cost includes computing the common comparator. The implementation computes weighted blocks even when the identity suffices. Active is the fraction of nonidentity allocations.

| Draw | Directed share | Common share | Active | Directed final / initial | Last-ten range / last | Test gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 345 | 0.002143 | 0.007392 | 3.571% | 32.65% | 0.5015% | 0.98% |
| 2217 | 0.003393 | 0.007892 | 3.315% | 40.15% | 0.2387% | 3.32% |
| 6102 | 0.004039 | 0.007794 | 4.446% | 30.84% | 0.1075% | 2.25% |
| 4703 | 0.000138 | 0.000534 | 0.442% | 46.81% | 0.1809% | 2.07% |
| 9281 | 0.000063 | 0.000248 | 0.200% | 66.88% | 0.2819% | 1.30% |

Seed 345 missed the 0.5% settling criterion. Seed 9281 missed the loss ratio target of 0.6. All five directed runs reached the end within the registered numerical gap target for sharing. This gap concerns the local allocation problem only.

The first attempt at auditing the applied rows compared an average against an accumulator before normalization. That check stopped before completing a trajectory. The [corrected replay](proposal/code/fit_probe.py) compared sums at that stage and checked every normalized training statistic and both endpoint digests on all five draws. At five steps it compared all weighted coefficients and targets, conjugacy, direct inverses and primal–dual intervals on [27,200 bins](proposal/logs/fit/probes.jsonl). Identity sufficed on 26,735. The maximum response discrepancy was 0.12499979 and the widest recomputed interval was below 6.4×10⁻⁶. This additional audit used 207.21 CPU seconds. The probes repeat the optimizer to reconstruct weights and use a different calculation for the inverse and dual checks.

## Two rows with unequal weights

When each copy may retain a different fraction of its own row, the [two-row derivation](proposal/code/two_rows.md) gives the largest feasible pair coordinate by coordinate. This optimizes a local constraint on the mean inverse with fixed coefficients. The [proof and prediction](https://github.com/nazeeh111/X-Factor/blob/a795f64/evaluation/into-the-unknown/proposal/code/two_rows.md) preceded this implementation. The choice of question followed earlier experiments. It is a candidate contribution with open priority.

The [numerical projection](proposal/code/check_pair.py) finds the support of the feasible set along each axis by nested bisection and direct eigenvalues. Across 120 complex and real systems the largest coordinate discrepancy was 2.55 × 10⁻¹² or less. The check also sampled 30,720 signed perturbations. None of the 16,658 feasible pairs improved either coordinate beyond tolerance. This sampling is a test of the implementation. The derivation supplies the universal quantifier.

The [matched experiments](proposal/logs/pairs/) use two 32×32 training crops and eight filters. Scalar means a shared filter with two independent channel maps per image. Vector means three-channel filters with shared maps, pairing the two images. Asymmetric and symmetric shares are compared on **identical** coefficients from the asymmetric trajectory. Losses compare separately trained models at step 250.

| Layout and seed | Asymmetric share | Symmetric share | Loss at asymmetric | Loss at symmetric | Ordinary consensus | Asymmetric / ordinary CPU seconds |
|---|---:|---:|---:|---:|---:|---:|
| Scalar 3209 | 0.000651 | 0.001310 | 3.098105 | 3.097753 | 3.097375 | 4.76 / 1.67 |
| Scalar 8263 | 0 | 0 | 1.135534 | 1.135534 | 1.135534 | 4.38 / 1.46 |
| Vector 3209 | 0.033931 | 0.067801 | 3.406245 | 3.406252 | 3.405043 | 3.49 / 1.78 |
| Vector 8263 | 0.006926 | 0.013852 | 1.280560 | 1.280560 | 1.280660 | 3.40 / 1.82 |

Sharing fell by 49.95–50.32% on the three nonzero comparisons. All four last-ten ranges were below 0.5%. Scalar 8263 retained 61.54% of its initial loss, missing the loss target. At seed 3209 exchanging both scalar input channels or both vector images changed the final filters by at most 1.49 × 10⁻¹⁴ in relative Frobenius norm. The largest improvement in training loss against ordinary consensus was under 0.01%. The extra work includes computing the symmetric statistic at every step. No saving in CPU time was measured.

The test on the four Barbara crops reuses the sensitivity grid's holdout. The plan's phrase “fixed-code iterations” refers to 60 **coding** iterations at fixed final dictionaries. The coefficients are estimated anew. All four asymmetric test losses, 2.216908, 2.530720, 4.355842 and 3.048733 in table order, have relative primal–dual gaps between 1.07% and 3.24%. Such gaps limit comparisons of optimized values. These are development results.

A separate clean workspace reproduced all six pair experiments, including both exchanges and 18 individual training and test trajectories, plus the four numerical control files. The comparison matched all numerical results exactly after dropping timing and memory counters.

[Direct inverses](proposal/code/real_bins.py) on the four new and three earlier trajectories checked every stored frequency at steps 1, 10, 50, 100 and 250. Across 32,640 bins, including 5,440 zero designs, the largest observed discrepancy was 0.12500000000000216. There were 1,068 bins within 10⁻⁸ of the upper boundary. A second pass reconstructed the two-row weights and symmetric comparator from coefficient-space factorizations. The largest scaled squared-magnitude error was below 1.43 × 10⁻¹⁴. Both the [first measurements](proposal/logs/first-bins.jsonl) and [second pass](proposal/logs/bins.jsonl) are retained.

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

The 40-crop stress runs still used 32×32 patches. The 100-step vector loss reached 30.84% of initialization but its last-ten range was 1.61%. The original scalar reference logged an endpoint before interruption. The [complete rerun](proposal/logs/size-many-scalar-100/) recovered the reference objective and both array digests. The matched template also reached 37.06% of initialization with a last-ten range of 1.29%. Both missed the 0.5% settling target. At one 256×256 crop the two 100-step ranges were 0.648% and 0.555%. All four 100-step runs missed the settling target.

### More crops or more pixels

The [longer runs](proposal/scale.md) met both registered criteria in **both layouts at all three sizes**. The scalar layout uses one dictionary with a separate code per channel. The vector layout uses multichannel filters with one code per image. The values in each row come from its own [matched reference and template](proposal/logs/). Neither the absolute loss nor time is a common measure of accuracy between representations.

| RGB crops | Layout | Steps | Last loss | Last / initial | Last-ten range / last | CPU seconds, reference / template |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 40 × 32² | Vector | 250 | 83.80334 | 27.181% | 0.444% | 92.21 / 76.77 |
| 40 × 32² | Scalar | 250 | 103.70619 | 33.636% | 0.264% | 207.90 / 230.99 |
| 4 × 64² | Vector | 500 | 30.03717 | 22.606% | 0.064% | 120.41 / 101.67 |
| 4 × 64² | Scalar | 500 | 41.27756 | 31.065% | 0.074% | 152.03 / 129.86 |
| 1 × 256² | Vector | 250 | 185.75497 | 27.678% | 0.096% | 523.39 / 387.46 |
| 1 × 256² | Scalar | 250 | 275.65771 | 41.074% | 0.081% | 342.87 / 314.93 |

All 14 paired size runs matched on the full objective sequences and final filter and code hashes. The complete 250-step runs also reproduced all earlier 3- and 100-step sequences of objectives and norms. These checks include the one-crop scalar case where loss rose twice. The sizes together used 3,482.55 process CPU seconds, including the short runs and references. The [verifier](proposal/code/verify.py) checks all 544 archived training runs, 379 held-out fits and 23 altered cases. The full 40 × 256 × 256 experiment remains untested. The [four MIR photographs](https://github.com/BobPXX/Lensless_Imaging_Transformer/tree/30051fcae207fc006c29528c380ef1ef61cde136/results/on-screen/originals) are pinned archive copies that could not be checked against the original dataset ZIP. Repeated crops from those files are dependent.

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

From the repository root, these checks need only Python 3.10 or newer and no network.

```sh
python3 -B evaluation/into-the-unknown/proposal/code/verify.py
python3 -IBS evaluation/into-the-unknown/allocation-review/replay.py
```

Add `--details` to the first command for the initial, first and terminal values, stability, hashes, per-run process CPU, elapsed time and peak process RSS. The archive uses Darwin RSS bytes and each process reports its high-water mark. Summing per-run wall times across overlapping jobs overstates elapsed study time. The verifier checks [file digests](proposal/sha256.json), solver and photo fingerprints, settings, norms, trajectory statistics, saved dictionaries, matched comparisons, interrupted prefixes, dual gap arithmetic and controls. It regenerates the numerical summaries from the individual records. The file inventory covers the released experiment code and logs. The archive preserves the old strict-score results and the repaired results separately. The tie diagnostic reconstructs the old comparison. Replay uses the repaired rule and updated audit and dispatch scripts. It includes the independent numerical script. The separate review prose is outside that inventory. The 30 coefficient blocks above are archived. Other coefficient maps and source photos are represented by digests. Recomputing them requires a solver replay.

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
"$py" -B "$replay" --directed
"$py" -B "$replay" --fit
"$py" -B "$replay" --pairs
"$py" -B "$replay" --only panels/p-915-2-3-natural-scalar
python3 -B "$src/verify.py" --replay "$work/proposal/logs"
```

For the exact scalar example alone use `python3 -IBS "$src/exact_directed.py"`. For the saved numerical certificates, `"$py" -B "$src/direct_verify.py" "$src/../logs/directed"` needs NumPy only. The `--directed` option reruns the earlier envelope experiments before generating new Grams, solutions and certificates. Use `--envelopes` instead to skip the matrix optimization.

The last comparison requires exact numerical agreement with the archived runs and controls found in the replay directory. It checks solver fingerprints and the reordered input digest. Timing and process memory may differ. Floating-point libraries can change hashes. Use `--list` to see other available cases. In a fresh destination `--all` runs every grid panel and the stress test, including the 100-step scalar rerun. The frequency checks repeat seven earlier trajectories and five directed training runs. The [original aborted log](proposal/logs/channels-345/) retains four missing-key errors in channel statistics. Its corrected comparisons are under [groups](proposal/logs/groups/). The [interruption records](proposal/logs/interrupted/) preserve the incomplete seed 6102, the incomplete grid case and the larger stress test. Completed prefixes of the first two matched on rerun. Only the summary, including the array hashes, survived for the interrupted scalar reference.

The [prior review](review/review.md) and [follow-up plan](proposal/code/envelopes.md) credit grouped consensus, operator Jensen inequalities, inverse bias and diagonal preconditioning. The measurements address a particular allocation criterion. Publication priority remains unresolved.
