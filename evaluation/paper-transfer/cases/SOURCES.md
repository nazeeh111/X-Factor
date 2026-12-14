# Source and input register

This register belongs with the released materials. During blind work the trial sees only its question and one input. All explanations, data layouts, checks, and perturbations here are original. Source records were checked on 2026-12-12 UTC. No paper, figure, page image, executable, or publisher table layout is bundled.

## A · Exact exception table

Shalom Eliahou and Jean Fromentin, [Near-misses in Wilf’s conjecture](https://link.springer.com/article/10.1007/s00233-018-9926-5), *Semigroup Forum* 98, 285–298 (2019), DOI 10.1007/s00233-018-9926-5. Read the [authors’ manuscript, arXiv 1710.03623v1, pp. 1–4](https://arxiv.org/pdf/1710.03623#page=2), especially the computational result in §1.2, Notation 2.1 and [Table 1 with Proposition 2.2](https://arxiv.org/pdf/1710.03623#page=4).

The authors report five cases through genus 60 among more than ten trillion numerical semigroups. Their W₀ is denoted E here. The base reproduces every row and invariant of their table exactly in the family with three left primitives. They explicitly explain all five examples using this family in §3.1, pp. 6–8. The restriction makes a complete search within the family accessible. Recovering the list this way provides no independent exclusion of other families. The census, gcd breakdown, minima with ties, and canonical minimizers are additional calculations. All numeric inputs are mathematical bounds.

The correction removes multiples of m as possible conductors, retaining every eligible case with positive slack. The stress input increases the genus bound to 79 with all slacks admitted. Prior work already rules out extrapolating the base pattern. Maria Bras-Amorós, [On the seeds and the great-grandchildren of a numerical semigroup, arXiv 2306.14034v2, p. 20](https://arxiv.org/pdf/2306.14034#page=20), exhibits additional genus-67 examples including one with positive slack. See also [the scope qualification on p. 23](https://arxiv.org/pdf/2306.14034#page=23). No novelty claim is made here.

## B · Adjustment of physical measurements

### Target publications

Eite Tiesinga, Peter J. Mohr, David B. Newell and Barry N. Taylor, [CODATA Recommended Values of the Fundamental Physical Constants: 2018](https://doi.org/10.1063/5.0064853), *J. Phys. Chem. Ref. Data* 50, 033105 (2021). See [§XIX and Eq. (201), PDF p. 42](https://physics.nist.gov/cuu/pdf/JPCRD2018CODATA.pdf#page=42), [§XIX.A–B and Table XXIX including its correlation assumptions, PDF pp. 43–44](https://physics.nist.gov/cuu/pdf/JPCRD2018CODATA.pdf#page=44). This is an original adjustment of measurement summaries. The base reproduces its recommended G at quoted precision and the factor 3.9.

Peter J. Mohr, David B. Newell, Barry N. Taylor and Eite Tiesinga, [2022 CODATA adjustment, Rev. Mod. Phys. 97, 025002 (2025), §§XIV–XV.A and Table XXX](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf#page=41). For G the inputs and factor were retained. This supplies explicit cross-checks on the residuals, expanded chi-square, upper tail and Birge ratio. Both adjustments use the same sample. The rule of choosing the least acceptable tenth is an operational definition here. The papers report the factor and residual criterion. They do not establish this grid rule as a universal CODATA policy.

### Independent measurement record and attribution

The data can be reconstructed from Christos Merkatas, Blaza Toman, Antonio Possolo and Stephan Schlamminger, [Shades of dark uncertainty and consensus value for the Newtonian constant of gravitation](https://doi.org/10.1088/1681-7575/ab3365), *Metrologia* 56, 054001 (2019), DOI 10.1088/1681-7575/ab3365, [Table 1 and commentary, p. 4](https://iopscience.iop.org/article/10.1088/1681-7575/ab3365/pdf#page=4). The [open article and license notice](https://inspirehep.net/files/64b08940d4791bc5284b5bb0097311b6#page=2) specify [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Retain this attribution and the change description below with the released data.

The input uses only laboratory estimates and their standard uncertainties. These are real experimental summaries, some already corrected by the investigators or adjusters. No raw instrument observations are claimed. Read the two numeric columns, multiply both by one million to express them in units of 10⁻¹⁷ m³ kg⁻¹ s⁻², then order the records as follows. Participant IDs are one-based.

| IDs | Laboratory labels in ID order |
| --- | --- |
| 1–4 | BIPM-01, BIPM-14, HUST-05, HUST-09 |
| 5–8 | HUST-AAF-18, HUST-TOS-18, JILA-10 (corrected), LANL-97 |
| 9–12 | LENS-14, MSL-03, NIST-82, TR&D-96 |
| 13–16 | UCI-14, UWash-00, UWup-02, UZur-06 |

One numerical convention matters. The open table gives both 2018 HUST uncertainties as 78 in the input units. For ID 5 the adjustment uses 77. Qing Li et al., [Nature 560, 582–588 (2018), original abstract](https://pubmed.ncbi.nlm.nih.gov/30158607/), DOI 10.1038/s41586-018-0431-5, report 11.61 ppm for AAF and 11.64 ppm for TOS. Applying those printed relative uncertainties gives 77.49075924 and 77.68750176 units. Rounding these to integers gives exactly the convention in the adjustment. This calculation explains the reconstruction from printed numbers. It cannot determine the experiments’ unrounded errors. ID 7 in the open table has the old year in its name and the revised value, called JILA-18 in the adjustment.

A separate extraction from the open article supplied all 16 pairs. After the one change it matched every staged pair and the independently parsed 2022 report. The offline control reverses the change and checks the SHA-256 of the compact integer-pair array from the open article. The three links in the base file are the method parameters in the adjustment caption, mapped to the new order. This package contains no NIST reference database or article text. It uses the open measurement record above for redistribution and reports the numerical adjustment as a comparison.

The correction is a controlled **rollback** of ID 7 only. Harold V. Parks and James E. Faller, [original measurement, Phys. Rev. Lett. 105, 110801 (2010)](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.105.110801), reported 6.67234(14) in units of 10⁻¹¹ SI. Their [2019 erratum](https://doi.org/10.1103/PhysRevLett.122.199901) and §XIX.A above explain the change used in the base. Holding all other inputs fixed makes the rollback a counterfactual calculation. It does not reconstruct an earlier CODATA edition.

The stress file adds hypothetical correlations 0.955 for IDs 1 and 2 and 0.985 for IDs 5 and 6. They challenge the ordinary residual rule. They are not claims about those laboratories. The deletion, prediction and additional-scatter audits are supplementary analyses. The *Metrologia* paper considers other consensus methods. Its own multiplicative result in Table 4 uses different inputs or assumptions and must not be substituted for Eq. (201).

## C · Two finite vibration approximations

Dewey H. Hodges and Michael J. Rutkowski, [Free-Vibration Analysis of Rotating Beams by a Variable-Order Finite-Element Method](https://ntrs.nasa.gov/citations/19980033935), *AIAA Journal* 19(11), November 1981, NASA record 19980033935. The NASA record identifies a US government work permitted for public use. Read [the virtual-work equations, Eqs. (1)–(3), pp. 1460–1461](https://ntrs.nasa.gov/api/citations/19980033935/downloads/19980033935.pdf?attachment=true#page=3), [the discretization comparison on p. 1463](https://ntrs.nasa.gov/api/citations/19980033935/downloads/19980033935.pdf?attachment=true#page=6) and [Table 3 on p. 1464](https://ntrs.nasa.gov/api/citations/19980033935/downloads/19980033935.pdf?attachment=true#page=7).

The base takes the paired columns for the tapered cantilever at speeds 3, 8 and 11. The printed benchmark is precisely the first three frequencies in the five-element cubic model and the one-element degree-15 model at each speed. All 18 round to the paper’s eight significant figures. The two finite spaces are the targets even though the authors describe the latter as effectively exact. The clamp is at the axis in this table. At zero hub radius the taper coordinate in the paper coincides with x in the question.

For the correction, moving the clamp one beam length from the axis changes the centrifugal term. The mass and stiffness laws remain functions of distance from the clamp. This is an extension combining taper with hub offset. The publication’s separate nonzero-hub table uses a uniform beam. For stress the tip retains four percent of the root depth and the harmonic changes to five. The probe, degrees 9 and 21, and all harmonic crossings are added numerical diagnostics. They make no claim about any operating equipment.

Two web extractions of the NASA reprint agreed on the selected rows. A separate page raster was unavailable from the NASA endpoint. The numerical controls reproduce the selected entries directly from the equations. Exploratory comparisons found differences in some unselected cells, including the cubic second mode at speed 12. The scope here is the three named rows. No claim of a printing error or of full-table reproduction is needed.
