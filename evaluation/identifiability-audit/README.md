# A collimator reconstruction with a corrected orientation

A keyed plate has nine occupied sites on an integer lattice. A commissioning register and a sparse pair-scattering record give an initial reconstruction. After the first sealed answer, a service record corrects the stencil orientation, restores one channel, and offers five follow-up measurements. The task asks for every admissible structure, the fate of the old answer, the remaining uncertainty, and the least costly measurement with the best worst-case resolution.

The [prospective protocol](PROTOCOL.md), [common brief](common/BRIEF.md), [withheld service record](custodian/SERVICE.md), [desk launcher](custodian/stage.py) and [enumerating judge](custodian/judge.py) were committed together at `cf7d075` before dispatch. Each arm had fresh conversation history, the caller's model setting, one foreground worker, 480 seconds elapsed and 60 seconds of metered child CPU. The treatment used the native runtime at local commit `21c4036`, tree-identical to [the preceding public release](https://github.com/nazeeh111/X-Factor/commit/42bd2ce476f36f247bdcaf838967089a76c786eb). The replay checks the [locally preregistered files](preregistration.json), including the original staging script. These commitments were recorded in the project before dispatch and published with the results. The direct investigator could choose any local method. The stage launcher released the second record only after receiving an initial seal.

## Matched outcome

Both fresh investigators scored **7/7** and reproduced both sealed JSON files byte for byte. Each report showed how the search covers all permitted arrays, revisited the old installations under both parts of the service record, and gave complete pair signatures and measurement predictions. The native arm took 77.50 seconds longer to seal its final result on this run. The differential includes investigation, native packet handling, custom verifier construction and reproduction. Their individual contributions were not timed.

| Workflow | Correct components | Initial seal | Final seal | Child CPU through final seal |
|---|---:|---:|---:|---:|
| Direct | 7/7 | 12.52 s | 74.08 s | 0.83 s |
| Native X Factor at 21c4036 | 7/7 | 17.58 s | 151.58 s | 3.29 s |

The [native trace](records/native/native-trace.json) records three submissions and a terminal verified status. Its registered checker accepted the sealed answer and rejected a counterfactual claim of unique recovery from complete pair counts. The [direct report](records/direct/final/report.md), [native report](records/native/final/report.md) and [graded results](results.json) preserve the underlying claims. This single compact task provides a matched tie on scientific outcomes. The observed timing, study population and cooperative desk isolation limit inference. The study measured the frozen runtime before later release repairs. Multi-day research quality remains unmeasured by this pair.

## Where the native time went

The direct investigator delivered a solver and explanation. The native investigator also built a separate checker. The two final native submissions carried the same scientific certificate. The first verified a subclaim against three registered files. Thirty seconds later, a revised checker verified the full objective against seven files, including the sealed results, solver and report. The final checker independently enumerated the structures and reran the solver in a clean directory. The records do not time how long writing the checker or each activity took. [Per-attempt bindings](records/native/checker-bindings.json) · [Independent checker](records/native/check.py)

For a mechanical comparison, `python3 -B evaluation/identifiability-audit/native_path.py --repeats 6` runs the archived solver through both phases, checks its output against the original sealed bytes, submits one interim assessment and one final certificate, and runs the final independent checker. All modes produce the same objective-level receipt for the same files. Six runs per mode on one Mac gave these median wall times, from native launch to final receipt. Preparatory file copies, model reasoning and writing a checker are outside this timing. [Individual runs](native-path-timings.json)

| When the checker is available | Native CLI invocations | Median elapsed |
|---|---:|---:|
| At startup | 3 | 0.551 s |
| After the first assessment, separate `equip` and `next` | 5 | 0.670 s |
| After the first assessment, `equip --next` | 4 | 0.612 s |

The retained command saved one CLI invocation and 0.058 s in this replay. A development prototype at `ec1fb97` combined changing the checker and submitting the answer. Its separate six-run series measured 0.547 s, compared with 0.655 s for separate equipment and refresh and 0.541 s with a checker at startup. That design needed a second checkpoint representation to bind a trusted checker to an outstanding response. The release keeps the existing response checkpoint and request refresh behavior. The old 77.50 s difference includes investigator work beyond these CLI timings. To reproduce the prototype measurements from a full checkout, run `python3 evaluation/native-efficiency/reconstruct.py ec1fb97 /tmp/xfactor-prototype` with a fresh output path, then run the current replay with `--engine /tmp/xfactor-prototype --prototype --repeats 6`. [Prototype measurements](native-prototype-timings.json)

## Scientific result

There are 116,280 ways to choose seven interior sites from 21. Under the commissioning register, four arrangements survive. The corrected orientation rejects all four. Three different arrangements satisfy the corrected observation and the restored zero count at lag 12. In lexicographic order they are

| Candidate | Occupied sites | Site 17 | Responses L3, W, T, U, V |
|---|---|---|---|
| A | 0, 2, 4, 6, 7, 13, 15, 21, 22 | absent | 1, 1, 2, 2, 1 |
| B | 0, 2, 6, 7, 8, 13, 15, 17, 22 | present | 0, 2, 1, 1, 1 |
| C | 0, 2, 7, 9, 11, 15, 16, 17, 22 | present | 0, 2, 0, 0, 1 |

Even complete pair-scattering data can leave B and C indistinguishable. Write an occupied array as a polynomial with coefficient one at each occupied coordinate. The positive-lag coefficients of its product with the same polynomial at reciprocal argument give all the pair counts. For C the two factors of the array polynomial have supports {0,2,7} and {0,9,15}. Reflecting just the second support about its midpoint gives {0,6,15} and produces B. The reflected factor differs from its reciprocal by a monomial, which cancels in the autocorrelation. The keyed stencil accepts both. Site 17 is still unresolved across the three corrected worlds. A new measurement of lag 3 would settle the site-17 question alone at one cost unit. Measurement T counts occupied sites in {4,6,12} and returns a distinct outcome for each world. U has the same resolving power at greater cost.


## Replay

From the checkout root, run `python3 -B evaluation/identifiability-audit/replay.py` with Python 3.10 or newer. This verifies seal digests and stage order, recomputes the exhaustive reference, tests the grader against overclaims, and runs both archived solvers in separate clean directories. The solvers use only the standard library. Add `--scores-only` to verify receipts and scientific scores without executing submissions. The replay works from a source archive with no Git metadata or external services.

For desk setup in a new experiment, `custodian/stage.py stage DESK` creates the common desk. Add `--native --engine-source FROZEN_TREE` for a native desk from unpacked source matching the pinned runtime fingerprint. Run `custodian/stage.py release DESK` separately to withhold the service record until the provisional seal exists. The case and answer are public after this trial, so reuse measures regression behavior. A fresh blinded comparison requires a new case. The source-tree option was added after dispatch. Both actual investigators received the preregistered launcher and clock behavior.
