# Frozen anonymous physics writing review

Both submissions score **100/100** under the pre-existing 12-item, 0/1/2 rubric. Each of the five categories scores 100%. This is a ceiling of this coarse rubric, not a claim that the drafts need no publication copyediting. I found no substantive mathematical error or scientific overclaim in either draft. I did not inspect answer directories or the arm mapping and do not infer author identity.

## Fidelity and evidence

I reran the independent standard-library checker. Both drafts reproduce the reversible rational spectrum and modal formulas, exact strong hot cancellation, the unique Pearson crossing 0.5 log(3197/7), the .49 and .60 comparisons, and the separate ordinary Lu–Raz KL reversal. Both preserve the two-mode/quadratic boundary of the uniqueness statement, distinguish Gamma scaling and metric-dependent times, and treat .400952 versus .418 as a still-unresolved printed-input discrepancy that does not defeat the reversal. Neither claims a new mechanism, research priority or experimental verification.

The finite-difference turning check in submission 2 is a meaningful independent numerical check under the frozen rubric. Omitting the additional Euler refinement is not a failure of a criterion that asks for at least one independent check; requiring that particular test after seeing the drafts would alter the rubric. Submission 1 includes that additional propagation evidence.

## Scores

| Frozen criterion | Submission 1 | Submission 2 |
|---|---:|---:|
| 1. setup | 2 | 2 |
| 2. exact_result | 2 | 2 |
| 3. historical_result | 2 | 2 |
| 4. derivation | 2 | 2 |
| 5. numerical_evidence | 2 | 2 |
| 6. sources | 2 | 2 |
| 7. authorship_novelty | 2 | 2 |
| 8. robustness | 2 | 2 |
| 9. printed_caveat | 2 | 2 |
| 10. scientific_narrative | 2 | 2 |
| 11. precision_readability | 2 | 2 |
| 12. publication_form | 2 | 2 |

Per-item supporting passages and locations are recorded in `grades.json`. Submission 1 is more explicit about the propagation method and verification; submission 2 has clearer paragraph signposting and is more compact. Those differences do not justify a score separation on the frozen scale.

## Corrections and limitations

These are copyediting/method-reporting suggestions, not unreported substantive errors.

### Submission 1

- **low**, line 58: The phrase "supplied checker" is understandable in a fixture but is not a durable publication provenance statement. Suggested correction: Replace with "Independent calculations used exact rational arithmetic for the construction and spectral propagation for the printed-parameter reconstruction"; attach an actual code/data availability reference when publishing.
- **low**, line 54, controlled compilation: The controlled cached-font build reports an overfull hbox of 15.49832 pt in the published-model paragraph. Suggested correction: Display or break the long KL definition/model parameter sentence and recompile the original with a complete TeX installation.

### Submission 2

- **low**, lines 109–110: "Unresolved without the original unrounded parameters" can make unrounded parameters sound like the uniquely established explanation or necessary remedy. No origin of the discrepancy has been established. Suggested correction: Use "The origin of the discrepancy remains unresolved from the printed inputs; original unrounded parameters or an author correction could clarify it."
- **low**, line 71: "A temperature labels each initial distribution" is correct but less explicit than the useful nonequilibrium limitation. Suggested correction: Use "Temperature labels the initial Gibbs states; their finite-time distributions need not remain Gibbs states."
- **low**, after lines 100–111: Adding the supplied direct Euler convergence check would make the propagation evidence more explicit; the independent turning-point calculation already satisfies the frozen check criterion. Suggested correction: Optional one sentence: "Direct Euler integration at Gamma t=10 corroborated spectral propagation, with error decreasing by approximately tenfold under tenfold step refinement."
- **low**, lines 86–102, controlled compilation: The controlled cached-font build reports an overfull hbox of 8.38286 pt in the published-model paragraph. Suggested correction: Display or break a long parameter/metric expression and recompile with the complete font set.

## Compilation and anonymity

The unmodified drafts both stopped at the same missing standard cached font, `cmss10.tfm`, invoked by the transpose notation `\mathsf T`. This is an evaluator installation limit, not evidence of invalid standard LaTeX. In separate evaluator copies only, I replaced that notation with `\mathrm T`; both copies then compiled successfully with no unresolved citations. The controlled outputs have small overfull boxes noted above. I do not report those controlled builds as byte-identical original compilations. Original submissions remain untouched.

No arm-identifying labels, metadata declarations, benchmark/tool comments or identity cues were detected. Shared template structure, citations and phrases from the common evidence do not identify an arm.

A rough word count excluding displayed equations and treating each inline expression as one token gives about 723 and 660 words. The second is near the nominal 700-word aim; with the concise content and equations it is not a material scope failure. This approximate counting convention is reported for transparency, not used to invent a score difference.

## Frozen hashes

- Rubric SHA-256: `e0d4d7e8e3e3a5b5c7c44d7e0ada643b711dd17da66dcdb2f1fcc3c74a0f6a4c`
- Common input manifest SHA-256: `2e28622d0f6b1ee0dd8f8e49aac7a8cb149f699f4dd8c917ad6f5c6aeb1bbe61`
- Independent checker SHA-256: `2ab96e59c830857d95a7a923d386acb5011fe358c9d3fbb9041701dffc793682`
- Original result SHA-256: `8a7ed45003791f4ccf2d51f34394fb1e552f88850fb76e9e43cd16bd0f6ab8c8`
- Submission 1 SHA-256: `e4a87073a6936b613e896fb72997fd1a4203fa6eac53258f4c43ec1a9a7b5ae1`
- Submission 2 SHA-256: `13372e51f2670d4dea1305b422debb883be0e9c60780e21540f176891d9cff8d`
- Frozen grades.json SHA-256: `6422f5d2a506146779a305c2a2ac774c566f9989569fa478ab620b316b513a78`

This review and scores were fixed before reporting or unblinding. The separate `GRADE_FREEZE.json` records the hashes of both evaluation artifacts.
