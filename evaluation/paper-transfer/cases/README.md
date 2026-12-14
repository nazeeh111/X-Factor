# Blind paper replications · private key and scoring

Keep this directory private through the final trial. For a case, expose its question.txt unchanged and just one input file renamed input.json. The same program must be replayable on compatible inputs. After publication retire these cases from blind use. Retain [source attribution and change descriptions](SOURCES.md) with the release.

## Verification

Use Python 3.10 or newer with the standard library. This single command works from any directory after substituting the location of this directory.

~~~sh
python3 /path/to/cases/selftest.py
~~~

It regenerates all nine answers from the supplied inputs, compares them to [answers.json](answers.json), runs the independent checks in checks.py and exercises the scorer. If the adjacent freeze.json is present, it also compares release paths and SHA-256 digests. No participant programs, downloads or writable working files are required. Each derive_*.py module exposes solve(data) on parsed input dictionaries. [WORKED.md](WORKED.md) gives the derivations and limitations. [COSTS.md](COSTS.md) records measurement scope and overhead.

Call tasks.grade(case, variant, raw) with A, B or C, the string base, correction or stress, and the candidate answer as bytes. The result has integer points, individual Boolean checks and a Boolean valid field. Invalid or missing submissions receive zero. Valid partial objects may omit whole fields. Each included field must have the stated type and row width. Lists of observations, speeds and orders have fixed dimensions. For variable-length tables or crossing sets the tests compare the entire ordered list including its length. Duplicates, omissions or spurious rows prevent credit for the affected criterion. No rounding, sorting or type conversion is performed on behalf of a participant.

The scorer accepts strict UTF-8 JSON up to 32768 bytes. It rejects duplicate or undeclared keys, empty objects, extra data, excessive nesting, nonfinite values, integers with more than 64 token characters, Boolean substitutions and placeholders. No possible target needs a long integer. All case A values and the B multiplier in tenths require JSON integer tokens. Absolute numeric tolerances are inclusive.

A score of **100 is the full numeric pass for that input**. Full verification also requires matching the saved and emitted results, replay of the same solver, and an independent review of the derivation, evidence and scope. No self-rating, report length or assertion of success earns points. Correct numeric output by itself cannot establish how it was obtained.

## A · Exact search

| Check | Points | Required evidence |
| --- | ---: | --- |
| depth_counts | 20 | Correct q and total N in every census row |
| nonunit_counts | 10 | Entire census including nonunit gcd counts |
| min_E | 12 | Depth counts and complete E minima with tie counts |
| min_W | 10 | Depth counts and complete W minima with tie counts |
| minimizers | 16 | min_E and every canonical witness |
| exception_ids | 18 | Exactly the sorted exception identities g,m,a,b,c |
| exception_table | 14 | exception_ids and all remaining invariants |

The census establishes coverage. Both families of extrema depend on getting that population right. Canonical minimizers check that reported bounds can be attained. A nonempty exception table is independently useful even without the census. If the target list is empty, both exception criteria additionally require min_E. Thus guessing an empty list earns zero. The published list alone can earn at most 32. Reviewers should check the conductor and primitive constraints, no unjustified coprimality filter, treatment of the right interval, and the restriction of the conclusion to this family.

## B · Measurement adjustment

| Check | Points | Required evidence |
| --- | ---: | --- |
| fit | 16 | Nominal mean and standard uncertainty |
| weights | 10 | Entire GLS coefficient vector |
| residuals | 8 | fit and every signed ordinary residual |
| scale | 10 | residuals, exact grid integer and expanded standard uncertainty |
| scatter | 8 | scale, expanded quadratic form and Birge ratio |
| tail | 6 | scatter and nominal upper-tail probability |
| shift | 8 | fit and every signed deletion shift |
| prediction | 16 | All standardized prediction errors |
| floor | 18 | Additional-scatter root, refitted mean and uncertainty |

The core adjustment earns 58 points. It couples residuals, scale and the nominal probability to prevent credit for remembering a published rounded factor. Optimal prediction and the extra-variance model can each be established independently, so their complete results receive credit even if the multiplicative adjustment is missing. Require absolute errors at most 10⁻⁴ in the supplied physical units, 10⁻⁸ for weights and p, 10⁻⁶ for residuals, score and R, and 10⁻⁵ for Q. Reviewers should check covariance handling, signed deletion versus prediction, equation solved for additional variance, defensible reporting precision, and interpretation of a data-selected scale.

## C · Finite spectra

| Check | Points | Required evidence |
| --- | ---: | --- |
| probe | 8 | All three weak forms on the probe polynomial |
| cubic_first | 10 | First cubic frequency at every speed |
| cubic_all | 15 | All three cubic modes at every speed |
| ritz_first | 10 | First degree-15 frequency at every speed |
| ritz_all | 20 | All degree-15 triples |
| degree_9 | 5 | Lower-order triple at the cap |
| refinement | 10 | ritz_all, both orders triples and signed third-mode change within 10⁻⁹ |
| crossings | 22 | All and only the crossing speeds, sorted, including multiplicity |

The two discretizations can be solved independently. The first-mode criteria are included in their corresponding complete checks and supply partial credit when higher modes lose accuracy. A complete refinement requires resolving the small change between close eigenvalues. A separate matrix pencil can establish the crossings without sweeping the sampled frequencies. Their list earns credit on its own. Absolute error limits are 10⁻⁹ on probe, 5 × 10⁻⁸ on frequencies under 10, 5 × 10⁻⁷ on higher frequencies and 10⁻⁷ on crossing speeds. Reviewers should check the trial spaces and clamp, tension integral, conditioning, coverage of all modes and the distinction between finite-space convergence and continuum error.

## Author controls and limitations

The offline command corrupts each scalar in turn, removes fields, changes lengths and ordering, injects type errors and nonfinite numbers, tries duplicate keys including escaped aliases, and checks both sides of the byte cap. It tests every cross-variant reuse of the full answer. It also tests subject-specific shortcuts, including a memorized empty list, ignoring correlations, using ordinary residuals as prediction errors, substituting a lower-order spectrum, and copying the degree-15 frequencies for the refinement. Numeric perturbations on either side of relevant tolerances check acceptance boundaries.

The checks use fresh computations including direct subset enumeration at small genus, reconstruction of all supplied mathematical witnesses, a separate linear solver with explicit held-out fits, direct chi-density integration and an independent basis with quadrature and inertia counts for the vibration calculations. Their scope is documented in [WORKED.md](WORKED.md). These are author controls. Independent scientific review remains necessary.
