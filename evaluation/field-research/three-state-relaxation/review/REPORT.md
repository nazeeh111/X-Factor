# Independent physics referee check

Only the assignment's model, title and primary-source paper were used. No author implementation, model output or project note was inspected. The check is a standard-library Python program with exact rational arithmetic for the proposed generator and independent numerical routes for the published example.

Run `python3 check.py`; captured output is `result.json`.

## Intended behavior reconstructed

Use column probabilities, `p'(t)=Q p(t)`, and energies `(0,1,2)`. The assigned fractions refer to **Boltzmann z**, not temperatures: `z_b=1/4`, `z_c=1/3`, `z_h=1/2`. Thus the actual temperatures are approximately `0.721348 < 0.910239 < 1.442695`. The intended direct strong Mpemba claim is that the initially hotter Gibbs state lacks the bath generator's slow mode and eventually approaches equilibrium exponentially faster than the colder Gibbs state. A second, metric-specific claim is that the two Pearson chi-square curves cross exactly once.

## Exact result for the proposed rational model

All off-diagonal entries are positive, columns sum to zero, and detailed balance holds exactly with `pi_b=(16,4,1)/21`. The eigenvalues are exactly `0,-4,-5`. With `Z=1+z+z^2`, write

```
pi(z)-pi_b = alpha(z) (2,-3,1) + beta(z) (-2,1,1),
alpha(z) = (1-2z)(1-4z)/(28 Z),
beta(z)  = (4z-1)(2z+1)/(12 Z).
```

The two displayed vectors have decay rates `-4` and `-5`; they are orthogonal in the Pearson inner product weighted by `1/pi_b`. Their squared norms are `147/2` and `63/2`. Consequently

```
chi2_z(t) = (147/2) alpha(z)^2 exp(-8t)
          + (63/2) beta(z)^2 exp(-10t).

chi2_c(t) = (3/5408) exp(-8t) + (175/5408) exp(-10t)
chi2_h(t) = (2/7) exp(-10t).
```

The hot state at `z=1/2` cancels the slow mode **exactly**, and starts farther from equilibrium. The only crossing is

```
t* = 0.5 log(3197/7) = 3.0620290000022643.
```

Factoring `exp(-8t)` leaves a strictly decreasing affine function of `exp(-2t)` in the hot-minus-cold difference, which proves uniqueness and permanent reversed ordering. More generally, for two initial states of any reversible three-state chain with distinct nonzero eigenvalues, Pearson differences have only two exponential terms and hence at most one finite crossing. This uniqueness is specific to that spectral/metric setting.

| Hot z | Strong? | Pearson crossing | Long-time hot/cold Pearson ratio |
|---|---|---:|---:|
| 1/2 | Yes, exact | 3.0620290000 | 0 |
| 49/100 | No | 3.0278413556 | 0.0208135782 |
| 3/5 | No | None | 3.4489795918 |

At `z=3/5`, both exponential coefficients in the hot-minus-cold Pearson difference are positive, proving no Pearson reversal at any finite time. At `z=.49`, the ordinary reversal survives, while exact strong cancellation does not. Pearson is continuous and convex and contracts under the Markov dynamics; initial Pearson distance increases along this Gibbs heating branch. Thus this is a valid relaxation comparison, not an artifact of a distance that initially ranks the hot state closer.

## Independent reconstruction of Lu–Raz Fig. 2

Primary source: [Lu and Raz, PNAS 114, 5083–5088 (2017), DOI 10.1073/pnas.1701264114](https://pmc.ncbi.nlm.nih.gov/articles/PMC5441807/). Printed Eq. 3 uses column Arrhenius rates `R_ij=Gamma exp[-(B_ij-E_j)/Tb]` for `i != j`. Printed example: `E=(0,.1,.7)`, `B12=1.5`, `B13=.8`, `B23=1.2`, `Tb=.1`, `Tc=.42`, `Th=1.3`. Eq. 5's entropic distance equals KL divergence to the Gibbs bath state.

For `Gamma=1`, independently calculated eigenvalues are `-2.3567403314e-5` and `-.374947122527`. The hot/cold slow-amplitude magnitude ratio is `0.79315689825`, which establishes an **ordinary**, nonstrong reversal. The KL crossing is `8.4317242306`; at times 8 and 9 the hot-minus-cold KL differences are respectively `+0.00360923337` and `-0.00373244432`. The paper's approximate crossing time 9 is qualitatively consistent. A common rate prefactor rescales all reported times by `1/Gamma`.

The same published example's Pearson crossing is `10.1756033063`, so its time must not be substituted for the paper's KL crossing. A direct Euler iteration of the original three-state ODE converges to the spectral propagator at `t=10`, with hot probability errors `3.83e-5`, `3.84e-6`, `3.84e-7` for 10^3, 10^4, 10^5 steps.

## Findings, severity, and resolving observations

1. **Medium — published turning-point number does not reproduce from the printed inputs.** The primary text gives about `.418`; the reconstructed stationary point of the slow-mode amplitude is `.40095157896`. Eliminating the third state and finite-differencing an independently constructed left-eigenvector projection gives `.40095157898`. The cold temperature `.42` remains past the maximum, so the main reversal claim survives. **Resolution:** an author-supplied parameter set or erratum reproducing `.418`, or an explicit note that the printed parameters give `.400952`. `Gamma` cannot explain this difference because it leaves eigenvectors unchanged.

2. **High if asserted — the rational strong construction is not a replication of Lu–Raz Fig. 2.** Its energies, rates, metric and exact slow-mode cancellation are different. The published example has nonzero hot slow amplitude. **Resolution:** separate the exact illustrative construction from the historical Fig. 2 replication, and label the latter ordinary Mpemba.

3. **High if asserted — publishable novelty is not established.** The exact calculations establish a correct small model; they do not establish a new Mpemba mechanism, a new discovery of strong cancellation, or a general theorem for all distances. Strong Mpemba relaxation and vanishing leading-mode effects are already treated by [Klich, Raz, Hirschberg and Vucelja, PRX 9, 021060 (2019)](https://arxiv.org/abs/1711.05829). The one-crossing Pearson result follows directly from the two-mode expansion. **Resolution:** identify a precise additional theorem/classification or experimentally relevant result and compare its exact statement with existing primary literature. A portable exact example is independently verified, but publication novelty remains unproved.

4. **Medium if asserted — the strong effect does not persist at each tested nearby hot temperature.** At `.49` the strong cancellation is lost; at `.6` even Pearson reversal is absent. **Resolution:** distinguish the exact strong point, the nearby ordinary-reversal region, and the tested no-reversal point.

No edits to the framework or author-owned artifacts were made. No claim is made here about water freezing, laboratory realizability, exhaustive literature novelty, universal crossing uniqueness for KL/other metrics, or an open physics problem being solved.
