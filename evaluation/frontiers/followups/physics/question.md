# How much shared error changes the gravitation comparison?

NIST's four 2026 determinations used a balance related to the BIPM-14 apparatus. One recent comparison discards the older BIPM-14 row, then tests the four newer measurements together. It also reports the full archive assuming zero correlations between archives. Keep **all** the data. How much unmeasured dependence between those two experiments would suffice to make the joint predictive comparison significant at 5%?

The data in `support/observations.json` give 16 older values x, their covariance S, four newer values y and their covariance T. Use the printed numbers exactly. Entries in archive.obs are values and standard uncertainties. The archive.links triples contain two **one-based** row numbers and their correlation. All unlisted correlations within the archive are zero. Each new standard uncertainty is its estimate multiplied by the supplied integer and divided by 10,000,000. Divide the supplied correlation matrix by 100. Multiply each correlation by the two standard uncertainties to form a covariance. All measurements share the units in the file.

Use the Gaussian model with one true mean and one unknown common multiplier of the **entire** covariance. Before applying that scalar multiplier, the full covariance has blocks S and T and upper-right block $e_j b^T$, where $e_j$ selects the one-based apparatus_id in the file. The older row j is uncorrelated with every other older row. Write

$$
r(b)=\sqrt{b^T T^{-1} b/S_{jj}}.
$$

Allow either sign in each component and require positive definiteness, equivalently $r(b)<1$. Treat the constructed S, T and, for each reference calculation, b as fixed under hypothetical repetition. Do not recompute uncertainties from simulated outcomes. The model does not imply all correlations in this ball are physically likely.

For a vector z and its unscaled covariance V, let Q be the minimum of $(z-\mu\mathbf1)^TV^{-1}(z-\mu\mathbf1)$ over one common mean. Write $Q_A$ for the 16-point fit and $Q_{20}(b)$ for the joint fit. For a fixed b, use the upper tail of $F_{4,15}$ at

$$
F(b)=\frac{(Q_{20}(b)-Q_A)/4}{Q_A/15}.
$$

Explain why this is an appropriate reference at fixed b. Find the **infimum of r(b)** over all permitted b with upper tail at most 0.05. Give a verifiable lower bound and an explicit compatible covariance vector near it. Aim for a gap below 0.0001. Establish any global bound over the full continuum, including all directions. A local optimizer, a grid or a single plausible covariance cannot establish the lower bound. Distinguish numerical search from proof, and an after-the-fact sensitivity threshold from a test with fixed, independently known correlations. Report useful smaller advances with reproducible checks.

## Starting evidence

[Schlamminger and colleagues, Metrologia 2026, Tables 16–18](https://doi.org/10.1088/1681-7575/ae570f) supply the newer summaries. [CODATA 2018, Table XXIX, section XIX](https://physics.nist.gov/cuu/pdf/JPCRD2018CODATA.pdf#page=44) and [CODATA 2022, Table XXX](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf#page=42) document the older ones. The HUST uncertainties used here are 77 and 78. [Kumar, arXiv:2610.04707v1, Tables 1 and 4](https://arxiv.org/html/2610.04707v1) gives a full-archive mean near 6.674300 × 10⁻¹¹ SI and a predictive upper tail near 0.486 with zero cross-correlation under uniform scaling. The lineage-excluded comparison gives about 0.382. Published normalizations and exact input precision may differ from this exercise. Repeating a published value by itself is a control.

Use only the supplied material. Explain what this analysis can tell us about shared apparatus effects. Do not infer actual shared error from a hypothetical covariance.
