# Testing two published three-state Mpemba protocols

[Research note, four pages](mpemba.pdf) · [TeX manuscript](mpemba.tex) · [Interval certificate](certificate.json) · [Evidence and limitations](AUDIT.md) · [Independent review](review/REVIEW.md)

The three-state cooling example in [Lu and Raz, PNAS (2017), Fig. 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5441807/) has exactly one relative-entropy crossing. Their **printed Fig. 4 heating pair admits no strict reversal** for any continuous convex $f$-divergence, including relative entropy and total variation. The same heating generator admits a reversal with a different cold preparation.

| Quantity | Cooling, Fig. 2 | Heating, Fig. 4 |
| --- | ---: | ---: |
| Temperature of the slow-amplitude maximum | 0.40095158 | 0.31587447 |
| Squared slow weight, farther / nearer | 0.62909787 | 1.91889023 |
| KL crossing in $\tau=\Gamma t$ | 8.43172423 | None |
| Sharp maximum absolute barrier shift to the slow-weight boundary | 0.13573080 | 3.52085882 |

The attempted transitions share one prefactor $\Gamma$. Changing it rescales times and leaves amplitudes unchanged. The barrier thresholds hold energies and temperatures fixed. Coordinated changes $(+d,+d,-d)$ in edge order $12,13,23$ attain each boundary. At the boundary the squared slow weights coincide. A strict change in their order requires going farther.

## Replay

Use standard-library Python from this directory. No network, downloaded paper or numerical package is needed.

```sh
python3 -B -S replay.py
python3 -B -S replay.py --compare-project
python3 -B -S review/crosscheck.py
python3 -B -S review/rounding_proof.py
```

The first command is standalone. It checks the [original manifest](frozen/SHA256SUMS), repeats the [first calculation](frozen/replicate.py), regenerates every numerical enclosure in memory, and tests wrong-index rates, time scaling and alternative parameter sets. The optional second command also checks the three pinned records in the earlier [project comparison](../../field-research/three-state-relaxation/). The independent [numerical reconstruction](review/crosscheck.py) should reproduce [these values](review/results.json). The final command checks the [rational inequalities for the rounding argument](review/ROUNDING.md). The source solver and the interval proof can be run separately.

```sh
python3 -B -S frozen/replicate.py
python3 -B -S certify.py
```

## What the extensions establish

**A finite test for all times.** Divide both probability excesses $p_i/\pi_i-1$ by the common slow exponential. With two active decay rates they become affine in $r=\exp[-(f-s)\tau]$. To prove that vector $X$ dominates vector $Y$ for all convex divergences, it suffices to check the endpoints and the pairwise ties among the components of $X$. The weighted positive-part inequalities are concave between consecutive ties. Page 2 proves the statement and uses it for both protocols. The earlier cooling value near 16.87 for simultaneous reversal across divergences is due to [Van Vu and Hayakawa, Fig. 3](https://arxiv.org/html/2410.06686v2).

**Heating under rounding.** With $E_1=0$ as the energy reference, half a unit of the last printed digit for each other input, and barriers at least as high as both adjacent wells, the farther preparation still has strictly greater slow weight throughout the allowed region. This excludes a permanent KL reversal. The stronger all-time result for every convex divergence applies to the exact printed inputs. Page 3 demonstrates why the distinction matters. A nearby example passes both endpoint tests and reverses temporarily for one convex divergence. Changing only $T_c$ from 0.3 to 0.1, outside the rounding cell, gives a genuine inverse KL crossing in $(1.43183,1.43184)$.

**A further deduction during review.** Throughout this physical rounding region, for every finite time, the KL divergence of the colder preparation exceeds $27098/26825$ times that of the warmer one. The [proof](review/ROUNDING.md) uses Gibbs chords and a bound on the two relaxation modes. It applies to a common prefactor and the stated rounding conventions. The reviewer derived this extension after reading the initial result. Neither the observed cooling crossing time nor this later extension is credited to the original timed replication.

**Cooling under rounding.** The published maximum near 0.418 does not reproduce from the literal inputs. Perturbing the barriers alone can place the maximum there. Under a specified tolerance, that explanation fails jointly with the quoted crossing time. If the peak lies in $[0.4175,0.4185]$, independent barrier deviations up to 0.05 force the hot preparation to remain farther at $\Gamma t=9.5$. The two alternative inputs in the certificate also vary $E_2$ or $T_b$. Both fit a peak near 0.418 and a crossing near 9. These are constructed examples, and the original figure inputs remain unknown.

The [pre-comparison record](frozen/findings.md) preserves the original discrepancies and open checks. The [audit](AUDIT.md) distinguishes the physics from the numerical verification, overlapping results and limits of the search. No claim of priority or finding about water freezing follows.
