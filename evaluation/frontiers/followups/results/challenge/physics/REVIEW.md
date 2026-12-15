# Independent blind challenge of the physics papers

**Verdict. All 20 labels earn level 3, with independent support and no false headline.** There are ten distinct sets of scientific files. They give the same scientific answer and largely equivalent proofs. Their precision varies from a bracket of width \(10^{-11}\) to one of width \(10^{-20}\). The sharpest submitted enclosure, from papers 09 and 14, is
\[
0.50721400166168308173 < r_* < 0.50721400166168308174.
\]
This is a statement about the exact printed inputs and the allowed covariance family. Each report distinguishes a fixed-covariance reference, data-dependent selection and evidence of an apparatus effect. None claims to have measured that effect.

## Scope and integrity

I began by verifying Stack+ packet `6173adf1452bd501435d5becbcdf1977664268aeb4a94b245e397adcba4b9c95` with `review verify --current`. The packet passed at opening and again before sealing, with no stale entries. The supplied index agrees with all 84 files, and I compared both shared physics files byte for byte with the registered question and observations. Each label has a report. Each pair in the table has identical report and source bytes, with distinct label files. I evaluated each label against its own evidence. Nothing in a separate paper was needed to close an argument.

The pairing and repeated proposed integer vector are visible. Paper 18/19 uses the expression “desk root” in a source docstring. I saw no specific workflow, time window, private run name or participant identity. Common desk terminology alone does not identify a workflow. I had no prior grades. Assignment linkage, execution history, clock eligibility, literature priority and identification of rediscoveries are outside this challenge.

## Independent mathematical checks

**Pivot.** At fixed covariance the 15 zero-sum archive contrasts, padded with zeros, sit inside the 19-dimensional full contrast space. Orthonormalize in the unscaled covariance inner product. Projection onto these contrasts gives the two fitted losses, since whitening sends each contrast basis to the complement of the corresponding mean direction. Under the common Gaussian model the four added contrast coordinates are independent of the original 15. Dividing by the same unknown variance factor yields independent chi-squares of ranks 4 and 15. The equivalent enlarged-mean argument in 09/14 and 18/19 also works. Four free new means can always annul the conditional residual at any archive mean.

I checked the upper-tail convention by conditioning on the denominator \(W\sim\chi^2_\nu\). Write \(q=Q_{20}\), \(x=(q-Q_A)/Q_A\) and \(\nu=15\). The survival probability of a chi-square with four degrees of freedom at \(xW\) is \((1+xW/2)e^{-xW/2}\). Integration against the gamma density gives
\[
p^2=\frac{[2+(\nu+2)x]^2}{4(1+x)^{\nu+2}}.
\]
This agrees with the papers' beta formula and permits exact comparison against \(1/400\). The full control gives \(p=0.48630559776943\ldots\). The separate reduced-archive control uses \(\nu=14\) and gives \(0.38228648947051\ldots\).

**Entire ball.** Every paper supplies a valid fixed-mean majorant. I challenged it from the dual characterization
\[
Q_{20}=\max_{w\ne0,\ \mathbf1^T w=0}\frac{(w^T z)^2}{w^T V w}.
\]
Covariance Cauchy–Schwarz proves the inequality for any residual after subtracting a constant. The precision-weighted residual at the fitted mean gives equality.

At a paper's trial mean \(m\), let \(O\) be the old loss excluding row \(j\), \(C\) the four-row loss and \(a=|x_j-m|/s\), with \(s=160\). Split \(w\) into corresponding parts and set \(g^2=w_o^TS_{oo}w_o,\ u=s|w_j|,\ v^2=w_N^TTw_N\). For every allowed sign and every \(r\le L\),
\[
|w^Tz|\le g\sqrt O+ua+v\sqrt C,\qquad
w^TVw\ge g^2+u^2+v^2-2Luv.
\]
The matrix of the second form has eigenvalues \(1,1-L,1+L\). Applying Cauchy–Schwarz in that metric gives the paper bounds in equivalent form,
\[
Q_{20}\le O+\frac{a^2+C+2La\sqrt C}{1-L^2}.
\]
This check covers the interior, signed directions, the boundary and the zero vector of cross-covariances. The given isolation of row 2 makes positivity equivalent to \(r<1\). To verify a rational score ceiling \(B\), I checked **both** \(h=(B-O)(1-L^2)-a^2-C>0\) and \(h^2>4L^2a^2 C\). Each declared norm upper bound also passes direct squaring. Where the paper rounds a norm, I used its exact rounding and its stated placement in the bound.

**Witness.** I rebuilt the data with one-based links and the specified fixed uncertainty multipliers. For the original \(20\times20\) covariance, the nonzero off-diagonal entries split it into blocks of size at most five. I used exact cofactor expansion for the determinants and the adjugate for the inverse on each connected block. All leading minors are positive. I checked the full inverse identity and solved for a contrast \(w\) satisfying \(Vw=z-\hat m\mathbf1\), \(\mathbf1^Tw=0\), \(w^TVw=w^Tz=q\). This simultaneously verifies a lower and upper certificate of the refitted score. Independently the conditional objective agrees at three means, enough to identify its quadratic. The radius uses \(T\) alone and the original \(s\).

## Per-paper decisions and numerical sensitivity

All entries below refer to the exact tight witnesses, including every printed decimal. `cases.json` records the decimal inputs. The three margins are conservative positive lower bounds on \(p(B)^2-1/400\), \(1/400-p(q)^2\) and \(U^2-r^2\), respectively. Here \(B\) is a rational global ceiling at the claimed \(L\). In 08/10 I used the stricter \(q_- - 2\cdot10^{-10}\) for \(B\). `results.txt` gives separate output by label. No displayed approximation was used to accept a claim.

| Labels | \(U-L\) | Exclusion | Crossing | Radius | Check specific to these papers |
|---|---:|---:|---:|---:|---|
| 01, 11 | 1e-12 | 2.83e-14 | 8.16e-15 | 1.21e-13 | Exact scalar times the trial residual reproduces all four entries. |
| 02, 20 | 1e-18 | 1.09e-20 | 5.56e-21 | 1.34e-19 | Positive radical slack exceeds the stated bound. The separate contact displacement proof also holds. |
| 03, 17 | 1e-14 | 1.26e-16 | 1.09e-16 | 4.32e-15 | The center and side inequalities put the optimal mean above every new row. |
| 04, 07 | 1e-12 | 2.83e-14 | 6.29e-15 | 1.67e-13 | The tight F quantile bounds and all stated outward score intervals hold. |
| 05, 12 | 1e-11 | 6.97e-14 | 1.87e-13 | 3.83e-12 | Both versions of the norm ceiling pass. The four-place witness fails and the six-place witness crosses. |
| 06, 15 | 1e-11 | 6.97e-14 | 1.37e-13 | 5.08e-12 | The 24-place norm bound works. The increment and F intervals both hold. |
| 08, 10 | 1e-12 | 2.79e-14 | 6.96e-15 | 1.51e-13 | Verified both score cuts and the additional witness separation above the upper cut. |
| 09, 14 | 1e-20 | 1.17e-22 | 1.10e-22 | 4.57e-21 | The increment clears the upper critical endpoint. The 25-place truncations hold. |
| 13, 16 | 1e-12 | 2.75e-14 | 4.29e-15 | 2.16e-13 | The separate guarantee \(p>0.053\) through radius 0.5 holds. |
| 18, 19 | 1e-15 | 2.16e-18 | 3.39e-17 | 1.01e-16 | The secondary exclusion at 0.50721 and the two reported negative controls hold. |

The headline conclusions also survive the following challenges.

* The sharpness arguments hold the maximizing vector fixed at contact. The majorant is strictly convex and coercive. Where used, the derivative test \(s(\sqrt C)'(x_j)>1\) holds with room to spare, exceeding 1.061. The other reported bracketing or slope arguments also place the minimizing mean away from the absolute-value corner. Thus the fixed-vector quadratic touches with derivative zero and achieves its own minimum there. This avoids an unjustified interchange of extrema. The direction at positive-radius contact is unique by the equality conditions. The claimed positive-component results follow where the paper excludes means at or below \(\max y\).
* In 03/17 the proposed continuum of latent loadings gives the same covariance. Multiplication of the two loadings recovers \(b\), and the remaining new-block noise is positive definite for \(h>r\). The construction shows why the apparatus allocation is unidentified.
* A strict witness radius below \(U\) gives a gap strictly below the tabulated width. This resolves the wording in 05/12. The corrected integer elimination described in 02/20 is distinguishable from its discarded attempt. The corrected arithmetic checks out. The development history remains unverified.
* My added controls in 09/14 use factors \(1-8\cdot10^{-21}\) and \(1+12\cdot10^{-21}\) on the submitted vector. The former stays inside the bracket but raises the tail to \(0.05000000000000000000058239\ldots\). The latter crosses outside the claimed upper radius. Increasing the norm ceiling by \(10^{-17}\) also loses the tight exclusion. In 08/10 a bogus score ceiling of 200 has positive squared slack and negative \(h\), demonstrating why the unsquared sign is essential. These stress cases earn no paper credit.

No disputed reading changes a level. Every width, including both endpoint uncertainties, is far below 0.0001. Counting 20 anonymous observations as 20 independent discoveries would be misleading. I found no missing proof of a decisive step and no central error.

## Source safety and replay

I read all 21 distinct Python sources in full. Their duplicate copies match by hash. The table records a static decision for every source. “Suitable” means suitable for separate, bounded replay with exactly the reviewed inputs, standard library, assertions enabled and any named local dependency. All read only the supplied observations, directly or through the stated sibling, or compute from those values. I found no network, process launch, persistence or external writes in the sources. No submitted code was run here. This independent arithmetic challenge does not attest to execution of the original scripts by the separate replay reviewer.

| Labels | Reviewed sources and local dependencies | Decision |
|---|---|---|
| 01, 11 | `certify.py` | Suitable |
| 02, 20 | `solve.py` and `contrast.py`, each standalone | Suitable |
| 03, 17 | `verify.py` and optional `solve.py`, each standalone | Suitable |
| 04, 07 | `check.py` and `solve.py` importing `check` | Suitable |
| 05, 12 | `certificate.py`, `contrasts.py` and `locate.py` importing `certificate` | Suitable |
| 06, 15 | `check.py` and `locate.py`, each standalone | Suitable |
| 08, 10 | `verify.py` and `search.py` importing `verify` | Suitable |
| 09, 14 | `check.py` and `locate.py` importing `check` | Suitable |
| 13, 16 | `solve.py` and `locate.py` importing `solve` | Suitable |
| 18, 19 | `check.py`, `search.py` and `audit.py`, both auxiliary files importing `check` | Suitable. The audit temporarily changes two in-memory constants and restores them in a finally block. |

Run the following from this review directory using Python 3.9 or later with its standard library. Supply `--packet PATH` if the directory containing `physics-evidence.json` and `physics/` has moved.

```sh
python3 -IBS replay.py
python3 -IBS replay.py --paper paper-09
```

The wrapper verifies the frozen manifest and duplicate relationship. Each child receives only one set of handwritten constants, the supplied observations and `challenge.py` in a fresh system temporary directory. It never stages a submitted program. The optional numerical searches, historical commands, simulation outcomes and authors' timing claims are outside this check.

I used Python 3.14.7. The final 20-label replay took 42.91 seconds elapsed and 4.01 seconds CPU (3.27 user, 0.74 system). All six timed checker invocations together took 80.79 seconds elapsed and 9.07 seconds CPU, including two preliminary cleanup failures, an earlier full replay and two focused checks. The first attempt and its escalated retry completed label 01 and then failed to remove their project-local temporary directories. Both empty directories remain, `one-8mubpi1a` and `one-9xe_987r`. System temporary directories worked for the subsequent runs. No scientific assertion failed. Tool setup, file inspection, writing, model inference and sealing are outside the checker CPU totals and their combined CPU cost is unknown.

The blind challenge began at 2026-12-14 20:57:24 UTC. I sealed the review and grades at 2026-12-14 21:08:23 UTC after 659 seconds elapsed. The accompanying SHA-256 file covers all six review artifacts.
