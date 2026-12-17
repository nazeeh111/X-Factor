# Reading and running the dictionary experiments

Start with the [paper](report.pdf), [source](report.tex), [dated plan](code/framework_plan.md) and [attempts](attempts_log.md). The apparatus consists of a shared dictionary iteration, an upstream reference driver and separate checkers. The [source audit](../review/sources.md) gives locations in the original papers, per-file digests and limitations of the literature search. The original [P3 task](https://github.com/prometheus-eval/into-the-unknown/blob/3c401e159f5151d2fe651b5bcdc4efe203c1f6b4/tasks/paper3/task_spec.md) motivated this untimed investigation. Neither the manuscript nor the scores were submitted to the benchmark.

## What runs where

[SPORCO 52c20b5](https://github.com/bwohlberg/sporco/tree/52c20b554c01844023a651fd7c140d931cee80fc) is the frozen reference. [Preparation](code/provision.py) creates a new workspace and verifies input files. No modifications to SPORCO are required.

* [Reference](code/experiment.py) dispatches to `sporco.dictlrn.cbpdndl.ConvBPDNDictLearn` with the actual upstream coding and dictionary solvers. Inspection covered `admm/ccmod.py`, `pgm/ccmod.py`, `cnvrep.py`, the outer driver and the code-update interfaces. The callback obtains feasible filters and auxiliary mappings. We recompute the spatial objective and compare it with the upstream statistic. [The order of the outer updates](https://github.com/bwohlberg/sporco/blob/52c20b554c01844023a651fd7c140d931cee80fc/sporco/dictlrn/cbpdndl.py) matters when each inner solver gets one step.
* [Shared iteration](code/operators.py) owns the extrapolate, scaled duals, warm starts, group assignment, local factors, mean and projection. It uses upstream `ConvBPDN` or `ConvBPDNJoint` for coding, the FFT interface, normalization, support projection and the low-rank or CG linear algebra routines. It does not call a reference dictionary solver. The gray and vector paths use one residual row per image. Shared scalar filters use one per channel and image, with image index fastest.
* [Filter normalization](https://github.com/bwohlberg/sporco/blob/52c20b554c01844023a651fd7c140d931cee80fc/sporco/cnvrep.py#L953-L980) combines channels for vector atoms. The separate channel constraints in the [printed formulation](https://arxiv.org/pdf/1709.02893) are tested separately. A zero atom is treated as a failure. We log norms of each filter at every step.
* [Two rows](code/two_rows.py), [common contrast](code/channel.py), [envelope](code/envelope.py) and [directed allocation](code/directed.py) supply factors to that same loop. Each factor acts on the coefficients and targets. The later `inverse_tolerance` option passes a finite tolerance to the two free allocators and their diagnostic comparators. Leaving it unset preserves the original 1/8. The [endpoint test](code/limits.py) uses the same kernels for tight and loose runs.
* The [training samples](code/samples.py) come from individually pinned files. The four archived MIR copies can be checked against the [published mirror](https://github.com/BobPXX/Lensless_Imaging_Transformer/tree/30051fcae207fc006c29528c380ef1ef61cde136/results/on-screen/originals), without evidence of byte identity to the inaccessible original ZIP. Other examples come from the pinned SPORCO tree. The cross-channel perturbations in [panels.py](code/panels.py) isolate representation and training effects on dependent crops.

## Trace a number to its inputs

Each experiment folder supplies `records.json.gz` and `dictionaries.npz`. The record contains image and code hashes, filter initialization, solver configuration, the functional and fidelity sequence, norms and both final digests. The array file contains the initial and trained filters. To inspect all rows use `python3 -IBS code/verify.py --details` here. [The full replay instructions](../README.md#verification-and-replay) cover the photo inputs, dependencies, main campaigns, control suite and independent grading.

| Paper result | Source relative to this directory | Test |
| --- | --- | --- |
| Channel layouts and equivalent splits | `code/controls.py`, `code/extra_axis.py`, `logs/extra-axis.txt`, `logs/controls-initial.json`, `logs/collapse-mir-250` | Shift adjoint, complementary weights, extra-axis actions, masked gradient and paired endpoints |
| Two-row optimum and response separation | `code/check_pair.py`, `logs/check_pair.json`, `logs/pairs`, `code/separation.md` | Direct eigenvalues, coordinate maxima, swapped rows, five-frequency example |
| Common and envelope guarantees | `logs/check_{channel,envelope}.json`, `logs/groups`, `logs/envelopes`, `logs/repair` | Dense comparison, cyclic permutations and the tied three-row system |
| Directed mass | `logs/directed`, `code/exact_directed.py`, [independent arithmetic](../allocation-review/report.md) | Exact scalar witness, PSD signs and dual intervals from pre-product coefficients |
| Extra links | [Proofs and witnesses](../contacts/README.md) | Certified active supports, masks and smaller subset tests |
| Support audit | [Separate implementation](../support-review/review.md) | Rank-one updates, smaller masks, boundary pairs, old-policy loss and floating-point provenance |
| Table 2 and Fig. 1 | `logs/gray-*-500`, `logs/color-*-mir-500`, `logs/joint-250`, `logs/mix-*-mir-250`, `logs/collapse-mir-250`, `logs/pairs`, `logs/fit` | [Table and figure generator](code/illustrate.py), independent objective and dictionary comparison |
| Scale table | `logs/size-*` | All matching prefixes and paired controls in [verify.py](code/verify.py) |
| Fig. 2 | `logs/limits` | Two pair layouts, one triple, and all three upstream references |
| Fig. 3 and Table 4 | [Support histogram](../contacts/result.json), `logs/fit`, `logs/fit/probes.jsonl` | Weights, same-code comparison, trajectory, held-out losses and costs |
| Wider sensitivity and failures | `logs/panels`, `logs/interrupted`, `logs/conditioning.json`, `logs/channels-345` | All 48 panels, partials and repairs retained |

## Additional end-to-end controls

Run the following commands from this directory. For solver computation use the pinned environment and a prepared workspace as in the main instructions. The archived plots use Matplotlib 3.11.2 with bundled typefaces. The code and logs are inventoried in [sha256.json](sha256.json). The manuscript and figure files have [separate digests](manuscript.sha256).

```sh
python3 -IBS code/verify.py
python3 -IBS code/limits.py
python3 -IBS code/extra_axis.py
python3 -IBS ../allocation-review/replay.py
python3 -IBS ../contacts/check.py --check
python3 -IBS ../contacts/trace.py
shasum -a 256 -c manuscript.sha256
```

With the pinned dependencies installed, let `W` name an absolute workspace prepared using `code/provision.py` with `--style` for the [official style](https://github.com/prometheus-eval/into-the-unknown/blob/3c401e159f5151d2fe651b5bcdc4efe203c1f6b4/src/solver/neurips.sty). From this directory use

```sh
export PYTHONPATH="$W/code/sporco:$W/code/filetype:$W/code/compat"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export MPLCONFIGDIR="$W/.cache/mpl" MPLBACKEND=Agg
python3 -B "$W/proposal/code/limits.py" --generate "$W/replayed-limits"
python3 -IBS code/limits.py --verify "$W/replayed-limits"
python3 -IB code/illustrate.py "$W/proposal/figures"
cp report.tex "$W/proposal/"
(cd "$W/proposal" && tectonic report.tex)
```

The extra-axis control compares elimination on the literal circular convolution system with both Fourier conventions in 96 complex examples. The unscaled penalty with normalized data serves as a negative control.

The paper uses Latin Modern with XeTeX and needs the style's dependencies, including `environ` and `trimspaces`. The supplied style uses a different internal package name. The rendered pages were checked. PDF bytes can vary with TeX and font versions. Use `python3 -IBS code/illustrate.py OUTPUT --tables` to rebuild the numerical tables without Matplotlib and compare them with [the archived fragments](figures/).
