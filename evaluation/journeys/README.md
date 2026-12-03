# Outcome journeys: baseline and release candidate

The release candidate adds working initial learning choices, distinct automatic delivery schedules and readable evidence-grounded checkpoints. Existing external model/checker wiring, exact-goal preservation and evidence-drift detection also passed the common baseline cases. These are synthetic integration and artifact observations, **not measured human learning gains, field effectiveness, discovery rates or a speedup**.

The [protocol](PROTOCOL.md) was frozen before reading the developing implementation. Baseline: `ea549557f652dd57b7d2c7dff15b60c6b0f0c7c7`. The final candidate was an isolated copy of runtime files from working tree HEAD `e069adfeee2a0bc270be7292940390d146c23c05`; that HEAD alone does not identify its uncommitted changes. The [source manifest](results/candidate-source-manifest.json) identifies the tested files. Its runtime hashes stayed unchanged throughout the final main replay. The baseline was extracted with `git archive`; neither test project depended on installed Python packages or a network model.

| Preregistered outcome | Baseline observation | Pinned candidate observation |
| --- | --- | --- |
| Choose learning before work | No initial choice or `--learning` interface | Real pseudo-terminal presents four choices before run initialization; `both` accepted |
| Unattended/off | Default with stdin closed completes, 3/3 fixtures; explicit mode unsupported | Default/off with stdin closed completes, 6/6 fixtures; no learning question or lesson |
| Resume | Same exact goal, no duplicate model call, 3/3 supported fixtures | Same exact goal, no duplicate model call, 15/15; terminal choice persists and can change to `end`; unchanged finished resumes do not repeat lessons |
| Fresh external model/checker | Both processes invoked with byte-exact CRLF goal, 3/3 | Both processes invoked with byte-exact CRLF goal, 15/15 |
| Mutation and incorrect certificate | Original goal preserved; wrong result unresolved, 1/1 | Original goal preserved; wrong result unresolved, 5/5 modes. Extra model `objective` is ignored rather than treated as a new goal |
| Checked checkpoint | Manual `learn` returns grounded JSON instruction packet | Automatic Markdown has checker finding, certificate, linked history and evidence hash; rejected and unresolved results retain uncertainty |
| Distinct timing / ending | Two-round default: no milestone or recap | Off 0/0; throughout 2/0; end 0/1; both 2/1 (milestones/recaps). In throughout/both, first checkpoint precedes second model invocation |
| Evidence drift | Changed checker withdraws verification in report, 1/1 | Changed checker withdraws verification in report and lesson, 5/5; lesson current state says `needs_recheck`; successful explicit recheck restores credit |
| Understandable learning | Native host must turn JSON instructions into teaching | Ordinary prose identifies question, checked scope and next test; certificate-specific perturbation exercise supplies a basic learning action. Conceptual explanation and worked guidance remain shallow; see limitation below |

The main replay contains 25 baseline calls and 65 final candidate calls. On common default cases, both pass all 19 integration assertions. Twelve baseline mode requests are unsupported, not failed research attempts. The candidate passes all 95 integration assertions across the expanded matrix. These totals exclude qualitative rubric judgments and do not combine into a performance score. [Compact results](results/summary.json), [normalized checkpoint excerpts](results/illustrative-checkpoints.md), environment and source manifest are public. Exact commands, outputs, exit statuses, wall times and first-pass failures are retained locally under ignored `.work/`; replay regenerates them. Wall times are resource logs, not a speed comparison between unequal workloads. Environment: Python 3.14.7 on macOS, standard library, deterministic external subprocesses, no network model calls.

## Interpretation and remaining limits

The intended behavior serves both hands-off users (off, closed stdin, bounded execution, resumable goal) and learners (early choice, checked milestones, recap, optional exercise). The benchmark confirms those mechanics in the consuming CLI. It does not test a representative novice population or active-model research quality.

The initial candidate passed the mechanical checks but had three consequential divergences: generic teaching text without a certificate-specific exercise, a stale lesson header saying `verified` alongside an unresolved current finding, and repeated recaps on unchanged completed resumes. The assigned owners repaired these. Final readback confirms a concrete `[2,3]` to `[3,3]` perturbation exercise, `needs_recheck` after drift, and no duplicate terminal lessons. First-pass outputs remain in ignored `.work/retained-public-raw/` to distinguish improvements from original results.

**Independent review of the pinned candidate.** `--answers` gives guidance to identify and recompute the relevant relation; it does not work out `3 × 3 = 9`, explain why this fails the goal of 6, or discuss why primality must also be checked. The artifact clears a basic actionable learning-delivery rubric, but this is weak evidence for insight or understanding. The resolving observation would be a concrete explanation and worked check against the actual certificate, then a held-out learner study if claiming learning efficacy. [Normalized worked-guidance readback](results/worked-guidance.md).

The separate [plug-in example](../../examples/plug-in/README.md) was copied into a fresh project directory and invoked through the real candidate front door. Its model adapter requested the external route-search capability; an independent checker certified the synthetic minimum of 7 after two rounds. The documented repository test also passed and rejected a feasible cost-8 route presented as optimal and a changed objective. This is deterministic model-adapter/tool/checker integration, not an inference-model benchmark. Its full copied-project transcript is retained under ignored `.work/`. The [prior-finding recovery control](../transfer/README.md) is a separate evaluation and is not included in the journey scores.

## Technical failures and controls

- The first baseline fixture used absolute `evidence_files` paths. The engine rejected them before checker execution. The fixture was repaired to config-relative `checker.py` for both versions; original failed commands are retained in `baseline-results-*`.
- The first pseudo-terminal inherited `CODEX_THREAD_ID`, so it correctly took the host/noninteractive route without asking. The standalone terminal control removes only that variable. A subsequent test-driver prompt detector looked for `learning` while the actual prompt said `learn`; it timed out at 30 seconds. The detector was repaired to wait for `Choose`. Those exploratory failures are retained; neither is scored as a product defect.
- An exploratory final run detected `integrations/notebook.py` changing concurrently. It is not the pinned result. The final result uses a frozen runtime copy, verifies unchanged hashes and retains the manifest.
- The copied plug-in regression script assumes the repository layout and could not locate `research` outside it. The copied project itself ran successfully; the regression was then run using its documented repository command. This distinguishes config portability from regression-script portability.
- The baseline archive inherits a parent Git directory if queried directly. Its revision is supplied explicitly to the replay; it is not inferred from the enclosing checkout.

## Replay

Use fresh output directories; existing directories are deliberately refused. Keep generated work under this evaluation's ignored `.work/` directory.

```sh
mkdir -p evaluation/journeys/.work/baseline
git archive ea549557f652dd57b7d2c7dff15b60c6b0f0c7c7 | tar -x -C evaluation/journeys/.work/baseline
python3 evaluation/journeys/replay.py --repo evaluation/journeys/.work/baseline --output evaluation/journeys/.work/replay-baseline --label baseline --revision ea549557f652dd57b7d2c7dff15b60c6b0f0c7c7
python3 evaluation/journeys/replay.py --repo . --output evaluation/journeys/.work/replay-candidate --label candidate
python3 evaluation/journeys/terminal.py --repo . --output evaluation/journeys/.work/replay-terminal
python3 evaluation/journeys/timing.py --repo . --output evaluation/journeys/.work/replay-timing
python3 -S examples/plug-in/test.py
```

For the baseline timing/terminal controls, point `--repo` to the extracted baseline and use `--baseline` with `timing.py`. Public excerpts normalize local paths. Replay retains exact paths and process metadata locally for diagnosis.

## Shipping version

The same 65-command replay on a clean copy of the final runtime passed all 95 assertions. The terminal and delivery-timing controls also passed. The nine preregistered criteria concern observable behavior. The 95 assertions test those criteria across fixtures and modes; they are not 95 independent scientific problems. [Tested runtime hashes](results/release-runtime.json)

The final release also exercised a user-supplied alternative certificate with the same trusted route verifier, preserving the original run byte for byte. This provides actual checker feedback on a prediction. A generic verifier may still have little to say about *why* its result holds. Explanatory depth depends on the supplied evidence, the verifier's diagnostics and the teaching model. The copied plug-in regression now passes with an explicit `X_FACTOR_ROOT`. A separate native field test documents the initial choice and the actual explanations delivered to a simulated researcher. [Plug-in walkthrough](../../examples/plug-in/README.md) · [Native learning journey](../../examples/learning-journey/README.md)
