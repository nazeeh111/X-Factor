# CLI journey benchmark

[All benchmark results](../README.md)

The December 3 release passed **95/95 assertions across 65 CLI calls** with scripted model and checker processes. Both the earlier release and the candidate passed **19/19 assertions** on the shared default cases. The later release adds working learning-mode selection, timed checkpoints and evidence-linked lessons. The study covers nine preregistered behavior criteria. Human learning and live-model research quality remain unmeasured by this replay. [Preregistered protocol](PROTOCOL.md) · [Compact results](results/summary.json)

## What the replay shows

- **Resume.** The candidate preserved the exact goal and made no duplicate model call on 15/15 resume fixtures. The final terminal controls also verified that the learning choice persists and that an unchanged finished run does not repeat a lesson.
- **Evidence drift.** Changes to a checker withdrew the previously verified result in both the report and the lesson on 5/5 candidate fixtures. A successful explicit recheck restored verification.
- **Delivery.** The off, throughout, end and both modes delivered 0/0, 2/0, 0/1 and 2/1 milestones/recaps, respectively, on the same two-round fixture. Throughout and both delivered the first checkpoint before the second model invocation.
- **Teaching.** The candidate's prose identified what was checked and gave a certificate-specific exercise. It offered limited worked explanation. [Checkpoint excerpts](results/illustrative-checkpoints.md) · [Worked guidance](results/worked-guidance.md)

## Replay the release

From the repository root, use Python 3 and a fresh output directory. Expect 65 calls and 95 passing assertions with the tested release runtime. The original run used Python 3.14.7 on macOS with the standard library and no network model.

```sh
python3 evaluation/journeys/replay.py --repo . --output evaluation/journeys/.work/replay-release --label release
```

For an exact historical runtime, run from a checkout of [`27aff0f`](https://github.com/nazeeh111/X-Factor/commit/27aff0f09c47f0f6d804439c02a0c1822f72f06b). Its files match the [release runtime hashes](results/release-runtime.json). The preregistered baseline was archived from [`ea54955`](https://github.com/nazeeh111/X-Factor/commit/ea549557f652dd57b7d2c7dff15b60c6b0f0c7c7). The earlier candidate was an isolated working-tree copy based on `e069adf` with uncommitted changes identified by the [candidate source manifest](results/candidate-source-manifest.json). The main candidate replay verified that the source hashes stayed unchanged. The shipping runtime repeated the 65-call replay and the terminal and timing controls. [Replay environment](results/environment.json)

<details>
<summary>Outcome matrix and controls</summary>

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

### Interpretation and remaining limits

The intended behavior serves both hands-off users (off, closed stdin, bounded execution, resumable goal) and learners (early choice, checked milestones, recap, optional exercise). The benchmark confirms those mechanics in the consuming CLI. It does not test a representative novice population or active-model research quality.

The initial candidate passed the mechanical checks but had three consequential divergences: generic teaching text without a certificate-specific exercise, a stale lesson header saying `verified` alongside an unresolved current finding, and repeated recaps on unchanged completed resumes. The assigned owners repaired these. Final readback confirms a concrete `[2,3]` to `[3,3]` perturbation exercise, `needs_recheck` after drift, and no duplicate terminal lessons. First-pass outputs remain in ignored `.work/retained-public-raw/` to distinguish improvements from original results.

**Independent review of the pinned candidate.** `--answers` gives guidance to identify and recompute the relevant relation; it does not work out `3 × 3 = 9`, explain why this fails the goal of 6, or discuss why primality must also be checked. The artifact clears a basic actionable learning-delivery rubric, but this is weak evidence for insight or understanding. The resolving observation would be a concrete explanation and worked check against the actual certificate, then a held-out learner study if claiming learning efficacy. [Normalized worked-guidance readback](results/worked-guidance.md).

The separate [plug-in example](../../examples/plug-in/README.md) was copied into a fresh project directory and invoked through the real candidate front door. Its model adapter requested the external route-search capability; an independent checker certified the synthetic minimum of 7 after two rounds. The documented repository test also passed and rejected a feasible cost-8 route presented as optimal and a changed objective. This is deterministic model-adapter/tool/checker integration, not an inference-model benchmark. Its full copied-project transcript is retained under ignored `.work/`. The [prior-finding recovery control](../transfer/README.md) is a separate evaluation and is not included in the journey scores.

### Technical failures and controls

- The first baseline fixture used absolute `evidence_files` paths. The engine rejected them before checker execution. The fixture was repaired to config-relative `checker.py` for both versions; original failed commands are retained in `baseline-results-*`.
- The first pseudo-terminal inherited `CODEX_THREAD_ID`, so it correctly took the host/noninteractive route without asking. The standalone terminal control removes only that variable. A subsequent test-driver prompt detector looked for `learning` while the actual prompt said `learn`; it timed out at 30 seconds. The detector was repaired to wait for `Choose`. Those exploratory failures are retained; neither is scored as a product defect.
- An exploratory final run detected `integrations/notebook.py` changing concurrently. It is not the pinned result. The final result uses a frozen runtime copy, verifies unchanged hashes and retains the manifest.
- The copied plug-in regression script assumes the repository layout and could not locate `research` outside it. The copied project itself ran successfully; the regression was then run using its documented repository command. This distinguishes config portability from regression-script portability.
- The baseline archive inherits a parent Git directory if queried directly. Its revision is supplied explicitly to the replay; it is not inferred from the enclosing checkout.

</details>

<details>
<summary>Replay the baseline and individual controls</summary>

Use fresh output directories; existing directories are deliberately refused. Keep generated work under this evaluation's ignored `.work/` directory.

```sh
mkdir -p evaluation/journeys/.work/baseline
git archive ea549557f652dd57b7d2c7dff15b60c6b0f0c7c7 | tar -x -C evaluation/journeys/.work/baseline
python3 evaluation/journeys/replay.py --repo evaluation/journeys/.work/baseline --output evaluation/journeys/.work/replay-baseline --label baseline --revision ea549557f652dd57b7d2c7dff15b60c6b0f0c7c7
python3 evaluation/journeys/replay.py --repo . --output evaluation/journeys/.work/replay-release --label release
python3 evaluation/journeys/terminal.py --repo . --output evaluation/journeys/.work/replay-terminal
python3 evaluation/journeys/timing.py --repo . --output evaluation/journeys/.work/replay-timing
python3 -S examples/plug-in/test.py
```

For the baseline timing/terminal controls, point `--repo` to the extracted baseline and use `--baseline` with `timing.py`. Public excerpts normalize local paths. Replay retains exact paths and process metadata locally for diagnosis.

</details>

## Learning with a live host

The final release also exercised a user-supplied alternative certificate with the same trusted route verifier, preserving the original run byte for byte. This provides actual checker feedback on a prediction. A generic verifier may still have little to say about *why* its result holds. Explanatory depth depends on the supplied evidence, the verifier's diagnostics and the teaching model. The copied plug-in regression now passes with an explicit `X_FACTOR_ROOT`. A separate native field test documents the initial choice and the actual explanations delivered to a simulated researcher. [Plug-in walkthrough](../../examples/plug-in/README.md) · [Native learning journey](../../examples/learning-journey/README.md)
