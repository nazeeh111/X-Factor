# Independent review of two three-state protocols

Packet `53a528b3208381135e2ad2817fb1071199ff80454780f116c95a9232de77aa0f`. **The main numerical and mathematical claims survive review on the stated domains.** The external heating claim fails. There is one source-location correction and a distinction between equality and reversal.

## Reconstruction

I read the brief and checked the 16 hashes. Before reading the packet’s interpretation or code I used [Lu and Raz, PNAS 114 (2017), Eqs. 2–5 and Figs. 2 and 4](https://www.pnas.org/doi/pdf/10.1073/pnas.1701264114) and [the full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC5441807/) to evaluate the departure-energy rates, Gibbs preparations, a two-mode solution, tangent and distance gaps. With $\tau=\Gamma t$, the paper calls for strict reversal at every sufficiently late time. The initial calculation gave cooling at about 8.432 and a heating slow-amplitude ratio about 1.385, contradicting Fig. 4.

The subsequent [standalone check](crosscheck.py) reads no files. It rotates the symmetrized generator on the plane normal to $\sqrt{\pi}$, independently propagates the full row matrix by Taylor expansion and squaring, and intersects Lorenz inequalities in both paths’ permutation regions. It evaluates the manuscript’s controls separately. Run `python3 -B -S crosscheck.py`. [Results](results.json) use 68-digit decimal arithmetic and display 21 significant digits. These are numerical counterchecks.

| Quantity | Cooling | Heating |
|---|---:|---:|
| Tangent temperature | 0.4009515789584141 | 0.3158744695326841 |
| Farther / nearer squared slow weight | 0.62909786523812 | 1.91889022928136 |
| KL crossing | 8.431724230634262 | None |
| First barrier radius | 0.135730798331484 | 3.520858817003056 |

## Findings and discriminating observations

* **High, external prediction.** [Lu and Raz, Fig. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC5441807/#fig04) and [Teza et al., Fig. 8a, pp. 19–20](https://digibug.ugr.es/bitstream/handle/10481/108662/1-s2.0-S0370157325002984-main.pdf?isAllowed=y&sequence=1#page=20) require a smaller cold slow amplitude. Instead it is 0.38026490 versus 0.27451190 and $D_c-D_h=+0.004558596839$ at $\tau=.77$. Lorenz dominance goes the other way for the entire time range. A common rate factor cannot fix this. Identifying what generated the illustration requires the actual generator, unrounded inputs or underlying trajectories. Changing only $T_c$ to .1 gives a genuine crossing at 1.43183772.
* **Moderate, external cooling conflict.** In the [2017 sufficient-condition example](https://pmc.ncbi.nlm.nih.gov/articles/PMC5441807/) the quoted peak .418 has slope −.01931734. [Teza et al., Fig. 5b and text after Eq. 19](https://arxiv.org/html/2502.01758v1) place it near .42 and display $D_h>D_c$ after crossing, opposite to the adjoining prose. The same sign appears on [published p. 16](https://digibug.ugr.es/bitstream/handle/10481/108662/1-s2.0-S0370157325002984-main.pdf?isAllowed=y&sequence=1#page=16). At .42 the slope is −.02133553 and at $\tau=10$ the gap is −.00822638. The literal maximum leaves the claimed reversal for every pair above .418 intact.
* **Low, quantifiers.** Manuscript lines 24–29 and 107–114 mean exclusion of a strict inverse order. Equality is possible for general continuous convex functions. Test $\phi(x)=(x-1.5)_+$, which gives a positive cold gap initially and zero for both at $\tau=1$. Explicitly state $D_F\ge D_N$ for this class and $D_F>D_N$ for KL at finite times.
* **Low, locator.** AUDIT.md line 27 and frozen/source.md line 9 give pp. 6–7. In [preprint v1](https://arxiv.org/pdf/1609.05271v1#page=7) the cooling example is on printed p. 7 and the heating tuple on p. 8. Its p. 14 caption swaps labels and ends inconsistently. Use the body and published definitions. Correct the live citation while preserving the frozen snapshot.

## Proof audit

The finite criterion at manuscript lines 81–105 is sound for the displayed two-exponential representation. Between ties of the dominating vector its knot test is concave in the scalar parameter. Strict cooling KL order after 16.87374802319 follows from strict interior Lorenz separation. The interval derivative on $[0,9]$ and negative gap on $[9,17]$ complete uniqueness. For the §4 control the independent Lorenz computation loses dominance over $.30663849\ldots<r<.35767717\ldots$. At $\tau=1.09$ the hinge cost reverses by −.00014952 while KL stays positive by .00091559.

The oriented determinant test at lines 143–192 uses the acute angle correctly. The larger margin stays strict at the first boundary, ruling out equal rates. Opposite perturbations of positive and negative terms attain the box extrema. Along $(d,d,-d)$ heating regains ordinary slow-weight order at $d=4.008113849756018$, so onset is local. At the first boundary the two signed slow projections agree. For a common slow amplitude $a$, fast coefficients $b_F,b_N$ and likelihood axes $u,v$, the first possible KL terms have coefficients $(b_F^2-b_N^2)/2$ at exponent $2f$ and $-a^2(b_F-b_N)\sum\pi u^2v/2$ at $2s+f$. The smaller exponent has positive coefficient in both cases.

I examined intervals.py lines 46–102, certify.py lines 52–115 and 161–380, and replay.py. The directed bounds, enlarged nearest transcendental endpoints, box coverage, derivative formula, tie tests and reported comparisons are consistent. The standalone replay passed. The physical cap matters. Setting $E_2=.149,E_3=1.49,T_c=.251,T_h=.776$ inside the decimal bins while violating $B_{13}\ge E_3$ gives ratio .80911 and KL crossing 1.42046. The nearest cooling barrier shift to .418 crosses at 13.425946. Both shorter fits printed at lines 239–241 reproduce .418 and 9 to within $5\times10^{-11}$. The time tolerance remains an explicit assumption.

**Additional result outside the packet.** [Independent argument](ROUNDING.md) and [exact rational inequalities](rounding_proof.py) give $D_c/D_h>27098/26825>1.01$ for every finite time on the entire stated physical heating rounding region. Run `python3 -B -S rounding_proof.py`. Six time checks at each of 256 vertices serve as stress tests. The proof covers the interior analytically.

## Scope and provenance

I read brief.md, README.md, AUDIT.md, mpemba.tex, the four rendered PDF pages, certificate.json, intervals.py, certify.py, replay.py and all seven frozen files (SHA256SUMS, inputs.json, source.md, findings.md, replicate.py, results.json, recorded-utc.txt). I did not use the optional project comparison. Source retrieval did not supply the PMC supplement, raw figures, original code or unrounded data.

[Van Vu and Hayakawa, Fig. 3](https://arxiv.org/html/2410.06686v2) already report the cooling KL and thermomajorization times and give the fixed-time convex criterion. [Taye’s range argument](https://arxiv.org/html/2610.41591v1) and [separate uniqueness example](https://arxiv.org/html/2610.40704v1) overlap with the methodology. [Avitan et al.](https://arxiv.org/abs/2603.04567), [Gelbwaser-Klimovsky](https://arxiv.org/html/2609.09988v1) and [Klich et al.](https://journals.aps.org/prx/abstract/10.1103/PhysRevX.9.021060) address rate conditions or slow-mode cancellation. I found no correction settling the printed heating discrepancy. Priority remains undetermined.
