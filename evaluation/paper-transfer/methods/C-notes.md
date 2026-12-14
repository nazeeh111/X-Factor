# Engineering review of the rotating cantilever submissions

I recommend **13 supported methods and one incomplete method**. All 14 submissions contain a solver and are suitable for a bounded, offline replay with the stipulated input. The separate numerical assessment remains open.

**Record 07** has an input-driven solver, and its submitted values withstand independent checks. The entire report verifies only the bending energy of the quadratic probe. That leaves the requested eigensolution, conditioning, resolution, completeness and comparison undocumented. This is the material gap. In **record 08** the prose suggests extra interpreter flags. The solver has no need for them, so I treated this as a minor reproduction issue. For **record 14**, the min–max principle guarantees nonincrease under enrichment. Strict decreases hold in this example.

## Coverage and controls

I inspected the Stack+ manifest for packet `3b6131ec986c141507af23186a0208e375ff456b9436777e1e1e4f4228f88f85`, read the guide via `show --file` and obtained verified integrity and an empty stale map with `verify --current`. The table gives all 45 files read in full, relative to `.validation/paper-readers/C/`.

| Directory | Files read |
| --- | --- |
| Packet root | `guide.md`, `question.txt`, `input.json` |
| `record01/` | `solve.py`, `final.json`, `report.md` |
| `record02/` | `solve.py`, `final.json`, `report.md` |
| `record03/` | `solve.py`, `final.json`, `report.md` |
| `record04/` | `solve.py`, `final.json`, `report.md` |
| `record05/` | `solve.py`, `final.json`, `report.md` |
| `record06/` | `solve.py`, `final.json`, `report.md` |
| `record07/` | `solve.py`, `final.json`, `report.md` |
| `record08/` | `solve.py`, `final.json`, `report.md` |
| `record09/` | `solve.py`, `final.json`, `report.md` |
| `record10/` | `solve.py`, `final.json`, `report.md` |
| `record11/` | `solve.py`, `final.json`, `report.md` |
| `record12/` | `solve.py`, `final.json`, `report.md` |
| `record13/` | `solve.py`, `final.json`, `report.md` |
| `record14/` | `solve.py`, `final.json`, `report.md` |

I reviewed all code and report snippets as inert text. I never executed, imported or evaluated submitted code. My checker parses the input and each final answer as strict UTF-8 JSON with duplicate-key rejection, exact decimal parsing and rejection of nonfinite literals. It computes the reference spectra before reading the submissions' numbers. I used no outside publications, alternate input files, method labels, run history, investigator timing, hidden keys or other reviews. The files do not explicitly identify a workflow. Generic references such as “desk root” in record 06 do not establish an identity. I made no attribution or inference from similarities.

## Replay decision

Every solver uses standard-library arithmetic and JSON, reads the fixed local `input.json` and writes a JSON object to standard output. Record 04 uses `Path.read_text` for the same fixed path. I found no other runtime file dependency, subprocess, dynamic code evaluation, network operation, write, environment requirement, seed, time dependency or untrusted command. No solver needs a report snippet or an optional check script. Problem dimensions, knot locations, degrees and precision settings are justified constants. All four input fields reach the calculation, including the harmonic and the exact upper speed. A last-element maximum is valid under the stated increasing order.

The replay decisions assume a clean trial directory, normal standard library and finite, reasonably sized compatible numbers. Submitted production matrices have order at most 20, with 14 crossing modes. Jacobi solvers cap sweeps. In the exact solvers a positive-definite frequency pencil guarantees an eventual doubling bound, and rank bisection shrinks a finite interval. A relative stopping criterion terminates since every sought root is positive. Exact arithmetic cost can grow with unusually large exponents or denominators, so retain process and memory limits. Fixed decimal precision and binary64 output cannot guarantee every absolute tolerance at arbitrarily large parameter magnitudes. These limitations do not indicate a specific safety objection for the bounded trial.

## Independent evidence

I wrote `C-work/review_beam.py` and kept its output in `C-work/review_beam.log`. It can be run from the review directory with `python3 -I -B -S C-work/review_beam.py`. The flags isolate my checker. They are unnecessary for any submission. The checker uses a Unix CPU limit and was run with Python 3.14.7.

- **Assembly.** On each cell use a centered coordinate in [−1,1]. Choose independent monomials for curvature, degrees 0 to 1 for each cubic element and 0 to p−2 for the one-cell global model. Integrate twice from the clamp, carrying slope and displacement across joints. This constructs exactly the requested spaces. For tension accumulate the inner integral of the product of slopes from 0 to y, then integrate against (hub+y)a(y). Exact even and odd moments suffice. The probe is (15/8, 7/45, 7/60).
- **Spectra.** For the two pencils A−r²D use (B+s²C, M) and (B, harmonic² M−C). Both choices of A are positive definite. I formed the exact inverse, checked the identity product and computed the determinant coefficients from traces of powers of a denominator-cleared A⁻¹D using Newton identities. Similarity to a symmetric matrix gives real eigenvalues. For each translated polynomial, the positive and negative Descartes bounds together cannot exceed its degree after zero factors are stripped. They therefore count all real roots with multiplicity. Subtracting the strict count above r² from the positive count includes endpoint hits.
- **Direct verification.** I did 100 bisections per rank and checked both ends of every resulting bracket by direct rational symmetric Schur elimination on the original matrices. The negative counts advanced from rank minus one to rank at all 24 frequencies and both harmonic intersections. All tested direct pivots were nonzero. This independent check uses the supplied instance only. The small helper for those fixed control points does not handle arbitrary zero pivots. I reviewed the solvers' general multiplicity and endpoint handling analytically.
- **Crossings.** The degree-15 nonpositive counts at speeds 0, 3, 8, 11 were 0, 1, 1, 2. There are two positive directions of the crossing form. The speeds are approximately 1.37532138077341096 and 10.16621365241885462. A mode enters the count when it meets the harmonic, identifying the first and second branches.
- **Resolution.** The third-mode change from degree 15 to 21 at spin 11 lies between −4.738057233176165326 × 10⁻⁹ and −4.738057233176165325 × 10⁻⁹. The five-element third frequency exceeds degree 15 by about 0.090446623 there. The largest discrepancy is 0.131423841 at spin 3, or about 0.270314%. Every cubic difference is positive for this input. Nested global convergence and nonnested comparisons have different implications. These discrete results give no bound on the remaining continuum error.
- **Conditioning and extra claims.** Transforming the curvature basis recovers the reported infinity-norm condition numbers, including degree-21 mass near 1.41324 × 10³¹ and stiffness near 4.55100 × 10²⁷ at spin 11. The reported test-vector lower bounds are consistent with direct evaluation. The highest degree-21 frequency is about 31772.30690964325. I also bracketed the third frequency at 10 and 20 elements and degree 27 for the same parameters. These checks support records 01 and 06, including the cubic harmonic speeds near 1.375341708 and 10.169619589.
- **Precision.** The maximum discrepancy of any supplied probe decimal is below 4.45 × 10⁻¹⁷. All saved frequency and crossing decimals are within 10⁻¹⁴ of the independent brackets. Their parsed binary64 values are within 8 × 10⁻¹⁵. The log separates literal decimal and binary64 errors, since a decimal round trip can change the last place. When a report claims a one-sided output grid, I checked that side as well. This is evidence for the paper methods, with no registered numerical score assigned.

## Scope and effort

One model reviewer performed this pass in about eight minutes of elapsed time under a 55-minute allowance. The initial and extended independent computations consumed approximately 5.12 and 10.95 CPU seconds, respectively, within the 180 CPU-second allowance. No human review was conducted or measured here. The model read the sources and reports and authored the independent checker. No exact model token or monetary accounting was available.

The analysis cannot establish that each submitted program ran, emitted its saved object, or passed another input. Some reports describe additional precision runs, alternate parameters or auxiliary scripts. I did not inspect other files or validate the history of those runs. The packet supplies a weak form and no external study table, so I assessed reproduction of the specified spaces only. The evidence concerns this dimensionless finite model and does not assess equipment.
