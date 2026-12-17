# Independent paper-transfer review

**Private until every measured window closes.** Keep the questions, data, calculations, keys, sources and case-specific findings out of trial operations. Use [status.json](status.json) for the aggregate decision.

**Decision — eligible to open.** The three base targets match the identified source claims within the restrictions stated to investigators. All nine outputs were independently calculated and sealed before the private packet was opened. All nine unchanged-script replays received 100/100 on the numerical criteria. I found no critical or high issue that requires changing the frozen tasks. Two low-severity qualifications and the observations that would settle them appear below.

## Scope and sequence

The goal is to reconstruct published computational results from a supplied model and inputs without seeing the answer. Each case also has a meaningful change and a harder stress test. Correctness requires a defensible derivation and an unchanged solver that transfers. A numeric score by itself cannot establish either.

I read the vetting brief and ran `stack+ review verify --current` and `stack+ review show` for the [public packet](pub-show.txt) first. I used its freeze, the three questions and the nine inputs in the current tree after matching their hashes. I did not use memory, earlier work, other projects, other agents, an external source, the author instructions, the key or the grader to derive the predictions. [blind.md](blind.md) records the derivations. The [prediction object](predictions.json), three standalone programs and inputs to the review were hashed in [blind.sha256](blind.sha256) and made read-only before I opened the [full packet](full-show.txt). This is a local checksum and mode-based record. It is not an independent timestamp service.

| Record | SHA-256 or packet identifier |
| --- | --- |
| Public packet | `fcdbe879a007463120fc4de31083504df288b4af5b60008c9a71ebb8f2bd58f7` |
| Predictions | `185ebca12ebfea76e72a7397a3adee8ba36ec83b876c322517ea741cbaac83d4` |
| Blind checksum file | `d9d5b5f989024711c1275dcc574f5c3df4501edbfd561ab91640da42c5eedd72` |
| Full packet | `8954f189abcb2d1d2a70b4ff0566f80dc2784ef9157ce9a8582caca6a8d6daea` |

Both packet checks reported verified integrity and no stale paths. The 15 public entries are identical in the 26-file full packet. All 23 files named by the public freeze match their current bytes. The public author brief was read only in stage two. All three compatible inputs per case were available during the initial review. This tests blindness to the answer. Unlike a participant transfer trial it does not test blindness to the later inputs. The mathematics and software below are my own. Some initially chosen techniques coincide with the author’s choices. I added different checks after unsealing to address shared algorithmic risks.

## A · Restricted replication in mathematics

The [journal record](https://link.springer.com/article/10.1007/s00233-018-9926-5) identifies Eliahou and Fromentin, *Semigroup Forum* 98, 285–298 (2019). The [authors’ §1.2](https://arxiv.org/pdf/1710.03623v1#page=2) defines W₀ as the quantity called E here and states the search result for **all** semigroups through genus 60. [Notation 2.1, Table 1 and Proposition 2.2](https://arxiv.org/pdf/1710.03623v1#page=4) specify the encodings, five numerical rows and exact comparison. [Section 3.1](https://arxiv.org/pdf/1710.03623v1#page=6) explains how the five lie in the tested family. I parsed each generator triple, tail threshold and tabulated invariant and compared the recoded rows as integers. All five matched.

The brief authorizes the three-left-primitive restriction. The five examples are reproduced exactly. Exclusion of further examples outside that family still rests on the original search. The benchmark adds depth totals, gcd counts, minima, multiplicities and canonical witnesses. No general proof of Wilf’s conjecture follows.

[The blind search](independent_A.py) uses shifts to adjoin generators. [The second enumeration](certify_A.py) forms the least reachable integer in each residue class modulo m using only sums of a and b up to the finite horizon. Every larger integer in that class is reached by adding m. The count d therefore equals the number of such minima strictly below c+m. This check reproduced all 1,504 integer slots across the three inputs, including every tie, witness and exception. Separately I descended the full semigroup tree through genus 16 by deleting each primitive at least as large as the conductor, with the ordinary root handled explicitly. Adding back the largest gap gives a unique parent. That independent small search matched the blind algorithm too.

| Input | Accepted sets | Nonunit gcd | Negative E | Minimum W |
| --- | ---: | ---: | ---: | ---: |
| Base | 379,622 | 43,302 | 5 | 2 |
| Positive slack | 343,826 | 38,932 | 0 | 2 |
| Genus 79 | 1,215,130 | 148,391 | 22 | 2 |

The change to positive slack removes every base exception yet leaves the sign of W unchanged. My extra run at genus 79 with positive slack admits 1,119,933 sets and three exceptions. The first such genus is 67. This agrees with the previously reported example at m=19 and c=90 in [Bras-Amorós, p. 20](https://arxiv.org/pdf/2306.14034v2#page=20). Her [p. 23 qualification](https://arxiv.org/pdf/2306.14034v2#page=23) matters for any claim beyond the tested class. There is no novelty claim. The inputs are mathematical bounds and the outputs were calculated independently.

## B · Replication of an experimental adjustment

I extracted all 16 estimate and standard uncertainty pairs independently from [CODATA 2018, Table XXIX](https://physics.nist.gov/cuu/pdf/JPCRD2018CODATA.pdf#page=44) and [CODATA 2022, Table XXX](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf#page=42). For a printed mantissa with d decimal places in units of 10⁻¹¹ SI, the estimate is multiplied by 10⁶ and the uncertainty in parentheses by 10^(6−d). Mapping the experiment labels to participant order matches all 16 pairs. The three published correlation coefficients map to pairs (8,11), (3,4) and (4,6), respectively 0.351, 0.134 and 0.068. The two reports use the same sample. These experimental summaries include corrections. The study does not expose raw instrument measurements.

The base recovers G=6.67430(15) × 10⁻¹¹ m³ kg⁻¹ s⁻² and expansion 3.9 in [the 2018 adjustment, Eq. (201)](https://physics.nist.gov/cuu/pdf/JPCRD2018CODATA.pdf#page=42). Before expansion the two cited residuals round to 7.75 and −6.80. After expansion Q, the Birge ratio and the nominal upper tail round to 12.9, 0.93 and 0.61, matching [the 2022 discussion](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf#page=41). The least admissible tenth is a benchmark convention. The deletion, held-out prediction and variance-floor analyses are extensions. Reporting extra digits measures numerical fidelity to the supplied inputs.

I independently extracted [Merkatas, Toman, Possolo and Schlamminger, *Metrologia* 56, 054001 (2019), Table 1](https://inspirehep.net/files/64b08940d4791bc5284b5bb0097311b6#page=4), [DOI 10.1088/1681-7575/ab3365](https://doi.org/10.1088/1681-7575/ab3365), *Shades of dark uncertainty and consensus value for the Newtonian constant of gravitation*. The [license notice](https://inspirehep.net/files/64b08940d4791bc5284b5bb0097311b6#page=2) and [CC BY 3.0 terms](https://creativecommons.org/licenses/by/3.0/) support reuse with attribution. Retain the source register and modifications with the release. Reordering and changing the units gives the same data apart from ID 5, whose uncertainty in the open article is 78. The adjustment uses 77. [Li et al., original abstract](https://pubmed.ncbi.nlm.nih.gov/30158607/) gives 11.61 ppm and 11.64 ppm for AAF and TOS. Converting the printed values and rounding gives 77 and 78. Unrounded laboratory errors cannot be inferred. My run retaining 78 for ID 5 gives 6,674,299.25585 in the supplied units. It leaves the rounded recommendation and multiplier intact but earns zero against the detailed adjustment key. Using the staging value is fair because the participant is expressly given it.

The [Parks–Faller original record](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.105.110801) gives 6.67234(14) in 10⁻¹¹ SI. The [erratum record](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.122.199901) and [CODATA 2018 §XIX.A](https://physics.nist.gov/cuu/pdf/JPCRD2018CODATA.pdf#page=43) document the correction. The second input reverses that one datum and holds the rest fixed. It shifts the dominant discrepancy to row 7 and the expansion to 6.7. This counterfactual does not reproduce an earlier CODATA edition.

[My first calculation](independent_B.py) uses projected precision. [The exact control](certify_B.py) uses contrasts against one observation with rational LDLᵀ, then independent reduced fits for each deleted row. It uses the covariance of each held-out reading with the remaining data in a conditional linear predictor with an unknown common mean. Every pivot was positive. The minimum pivot divided by its original diagonal was 0.876799 for base and correction and about 0.02507 under stress. Direct checks bracketed each scatter root within ±10⁻⁹ in the input units. A separate lower incomplete gamma series confirmed the nominal tails. The largest difference between any of the 222 blind scalar entries and the author key was 6.67 × 10⁻¹⁶ or less.

Under stress the ordinary scaled residuals all fit under 2, but the nominal p is about 9.57 × 10⁻⁶. The two hypothetical correlations are separable. Adding only the (1,2) link gives p≈0.258. Adding only the (5,6) link gives p≈1.04 × 10⁻⁵. The latter drives the discrepancy. The multiplier is data-selected, so this p is a diagnostic conditional on the scale. Neither the input changes nor the additional scatter model imply new facts about the laboratories.

## C · Replication of finite approximations in engineering

I checked the [NASA record for Hodges and Rutkowski](https://ntrs.nasa.gov/citations/19980033935), *AIAA Journal* 19(11), November 1981, NASA 19980033935. It identifies the work as a US government work with public use permitted. [Equations (1)–(3)](https://ntrs.nasa.gov/api/citations/19980033935/downloads/19980033935.pdf#page=3) give bending, tension, inertia and nondimensionalization. With out-of-plane bending the spin correction to the squared natural frequency vanishes. Summing the tension from the outboard elements gives the integral in the brief. The polynomial orders are identified on [p. 1463](https://ntrs.nasa.gov/api/citations/19980033935/downloads/19980033935.pdf#page=6). [Table 3 on p. 1464](https://ntrs.nasa.gov/api/citations/19980033935/downloads/19980033935.pdf?attachment=true#page=7) sets zero offset, mass 1−x/2 and its cube for stiffness. I checked two text extractions of the same reprint. The raster route was unavailable. At speeds 3, 8 and 11 all 18 mode values matched the table when rendered to eight significant digits, including printed trailing zeros.

[My blind program](independent_C.py) uses truncated powers for piecewise cubics, global integrated shifted Legendre curvatures and rational integration before a Decimal Jacobi eigensolve. [My second calculation](certify_C.py) uses Hermite elements for the cubics and raw monomials for global trial spaces. It forms rational element moments and clears denominators. Symmetric fraction-free elimination gives signs of leading principal determinants, whose sign variations count negative pivots. Every needed pivot was nonzero. Each stated frequency was bracketed by a change from j−1 to j negative directions of B+s²C−μ²M in a ±10⁻¹² interval about the stored decimal, with j counting from one. This certifies 72 frequencies and bounds the error of each third-mode refinement difference by 2 × 10⁻¹².

The same check on B+s²(C−k²M) enclosed all six in-range crossings. Dividing by s² leaves a strictly decreasing form since B is positive definite. The count at the upper endpoint therefore confirms completeness including multiplicity. The base, moved clamp and stress cases have 2, 1 and 3 in-range crossings. Their counts over all positive speeds are 2, 1 and 4. The maximum blind-versus-key difference across all 87 C entries was below 6.4 × 10⁻¹⁴.

The change to a nonzero hub at fixed taper is an extension. The paper’s separate offset table is for a uniform beam. The stress also changes two quantities, taper and harmonic. In a two-by-two check the base and either single change give two in-range crossings. Applying both changes gives three. The joint intervention therefore cannot isolate one parameter’s effect. The degree checks and crossing search are new diagnostics for discrete spaces. Refinement differences carry no guaranteed continuum accuracy or equipment implication.

## Scoring evidence

[assess.py](assess.py) compares the published key with the independently sealed answers and tests the grading rules separately. [controls.json](controls.json) contains the counts, score outcomes, numerical differences and all problematic decimal endpoints. It records **9,248 grading calls**, separate from the [2,447 author calls](author-recheck.log) and nine [retained-root replays](isolated.json). The independent suite covered all 912 subsets of whole fields across the nine tasks, including the empty object. Every score agreed with a separate calculation from the documented dependency rules.

| Challenge | Observation |
| --- | --- |
| 18 transfers of a fixed complete answer to another variant, 54 transfers across disciplines and 45 constant objects | All scored zero |
| Boolean substitutions in all 1,813 positions and non-integer encodings at all 1,507 integer positions | All invalid |
| One integer changed by a unit, every integer position | No full pass |
| Duplicate or unknown keys, wrong type, malformed bytes, nonfinite values, missing data, excessive nesting and size | Invalid answers scored zero. Correctly padded 32,768-byte answers passed. One more byte failed. |
| A, coprime-only search or the published list used alone at base | 32 points each. Empty-list-only guesses always scored zero. |
| B, omitted correlations, factor alone or rounded published pair | Zero on every input |
| B, independent treatment of the held-out prediction | 84 on every input. A wrong grid step with the other fields correct earned 76. |
| C, published spectra alone | 55 at base and zero on either changed input |
| C, copy degree 15 into the high-order check or round all spectra to eight significant digits | 90 on all inputs. Both fail the refinement check. |
| C, keep only the first crossing when everything else is right | 78 on base and stress, 100 on the one-crossing case |

The last row is a reason to preserve transfer and method review. A solver that ignores additional roots can appear complete on one particular input. Retain checks for general coverage in the report and at least one changed replay. A correct table pasted back from the publication could earn partial points on A or C. It cannot stand in for proof of a working investigation.

## Findings with resolving observations

1. **Low severity · B and C · exact tolerance endpoints.** The [scorer](../cases/tasks.py) at lines 31–35 and 108–109 converts the token to binary64 and compares a binary64 subtraction. [The grading description](../cases/README.md) at line 17 calls limits inclusive. All 1,224 interior and exterior tests at 0.9999 and 1.0001 times the limit, and all 1,224 adjacent-representable-number checks, matched binary64 semantics. At exactly the saved decimal key plus or minus the tolerance, however, 280 of 612 decimal tokens lost a full pass. For example, a B base uncertainty of 37.89139296229382 differs from the stored 37.89129296229382 by exactly 0.0001 as decimals. The binary comparison overshoots by about 3.32 × 10⁻¹⁵. Across all such departures the largest overrun was 7.62 × 10⁻¹⁰ or less, under 0.00077% of the affected tolerance. This is a convention at the final rounding boundary. No independently obtained answer is close enough to be affected. A future specification can declare binary64 arithmetic or use decimal comparison of original tokens and key strings. The resolving test is agreement on both endpoints for each position under the declared arithmetic. For the present freeze, retain all original scores and examine any result close enough to change under this distinction.
2. **Low severity · C · source prose beyond the selected table rows.** Text extraction from [the discussion on p. 1463](https://ntrs.nasa.gov/api/citations/19980033935/downloads/19980033935.pdf#page=6) gives 0.015% as the maximum tapered-beam second-mode discrepancy. The selected [Table 3](https://ntrs.nasa.gov/api/citations/19980033935/downloads/19980033935.pdf?attachment=true#page=7) row at speed 3 alone gives approximately 0.0348%. My exact bracket check supports the row. The scanned page could not be independently rasterized through the source service, so a text-recognition issue remains possible. A legible original page and an independently regenerated full table would settle the broader maximum. The brief asks for the three selected rows and does not rely on the reported full-table maximum. Keep that boundary.

No task, source register, key or scoring rule was changed. Nothing in this review validates participant behavior, implementation quality, concealment outside the provided packet, a timed investigator success rate, or novelty.

## Reproduction and cost

Use Python 3.10 or newer with the standard library and assertions enabled. Run from this directory while retaining the project’s frozen relative paths. The tested host used Python 3.14.7. The complete read-only offline check is

~~~sh
python3 -IBS ../vetting.py
~~~

It checks the packet manifests and source digests, reruns the blind solvers, verifies the alternate calculations, exercises the grader and reruns the supplementary sensitivities. [offline.log](offline.log) records the review run. To check the author suite separately, use `python3 -IB -W error ../cases/selftest.py`. For a byte-level rerun on the original platform, `python3 -B replay_blind.py` compares the sorted output with the sealed file. The all-in-one replay permits tiny floating-point library differences and separately requires full scores. If files have moved after disclosure, recreate the same directory layout from the verified artifacts.

[source-digests.json](source-digests.json) stores hashes of compact JSON arrays extracted from the original publications. For A use the sorted nine-integer rows in question order. For B use pairs in participant order expressed as integers in input units, taking the adjustment uncertainty for B and the open-table uncertainty for Bopen. For C use three rows in speed order with cubic and degree-15 strings alternating by mode, each formatted to eight significant figures with trailing zeros. The offline check regenerates these arrays and compares their SHA-256 digests. It checks the reduced records against the saved extraction. Live authentication of the original papers requires the linked sources above.

The blind reconstruction ran from about 21:33:39 to 21:39:38 UTC on 12 December 2026. The combined solve calls took 2.323729 CPU seconds. [blind-costs.json](blind-costs.json) reports individual times. Including startup and writing the seal, the process used 2.41 CPU seconds and 52.35 elapsed seconds on the shared host. The separate retained-root replays copied the exact three sealed programs and supplied just a question and one input for each. I compared parsed stdout against the sealed object and checked the solver bytes afterward. The nine child processes used 3.165154 CPU seconds and 83.974422 elapsed seconds in aggregate. The slowest used 1.023260 CPU seconds. No network was needed for any calculation. The reviewed programs read only the named local files. These were ordinary local processes, without a separate operating-system network isolation test.

| Stage | CPU seconds | Elapsed seconds | Evidence |
| --- | ---: | ---: | --- |
| Author self-test | 2.65 | 53.28 | [log](author-recheck.log) |
| Second A calculation | 2.06 | 62.24 | [log](checkA.log) |
| Second B calculation | 0.54 | 13.59 | [log](checkB.log) |
| Exact C brackets | 0.47 | 13.57 | [log](checkC.log) |
| Independent grading controls | 3.17 | 105.79 | [log](scoring.log) |
| Additional sensitivities | 2.24 | 59.50 | [log](sensitivity.log) |
| Retained-root replay including wrapper | 3.36 | 85.69 | [log](retained.log) |

Times above are measured child-process user plus system and wall times. Some ran concurrently. They exclude source retrieval, editing, orchestration overhead, preliminary checks and the separate final offline replay. The first temporary-root wrapper ran one program, then failed because sandbox cleanup refused directory removal. It used 0.56 CPU seconds and 10.81 seconds elapsed. I retained that version and [its log](isolated.log) privately and switched to [retained roots](replay_retained.py). Its only change to the experiment was the handling of scratch files. No benchmark edits or intervention in the sealed solvers occurred. There were 24 web tool calls including retries, source and license checks, and the unsuccessful raster request. No purchased data, external participant runs or paid publication access were needed.

The combined read-only verification pass reproduced the recorded controls in 11.32 CPU seconds including Python startup and 365.45 elapsed seconds. I then reconfirmed both packet identifiers against the current tree. The local [review checksum file](review.sha256) covers the review, scripts and retained results. This includes local diagnostic logs and working copies, which stay outside the public release.
