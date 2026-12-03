# Preregistered outcome journeys

Frozen before reading the developing release implementation, 2026-12-03.
Baseline: `ea549557f652dd57b7d2c7dff15b60c6b0f0c7c7`. Candidate: the release working tree, with its final revision/status recorded at execution.

## Design and interpretation

Run identical scripted inputs in separate temporary project directories. Use the documented CLI and inspect its persistent artifacts. Record exact command, exit status, stdout/stderr, elapsed wall time, tool/config fixtures and checkout identity. No network model is required: deterministic external model/checker fixtures are explicitly synthetic integration checks. They establish wiring and rejection behavior, not scientific discovery, model quality, improved understanding in human subjects, or field effectiveness.

Report each criterion as pass, fail, unsupported (interface absent), or blocked (technical failure); never score blocked as pass. Summarize raw numerator/denominator by dimension without combining unlike outcomes or claiming statistical significance. Baseline unsupported behavior remains visible. Prefer checked observations over process exit status alone.

## Fixed acceptance criteria

1. **Initial choice / ease of use:** A new interactive researcher can select a learning mode before work starts. The documented public entry point exposes choices and describes their effect. Count required commands and unanswered prompts; record whether a novice can locate the result from CLI output.
2. **Unattended / hands-off:** An explicitly off or unattended run completes or reaches a documented bounded stop with stdin closed, without attempting an interactive question. Use an execution timeout. A technical/model failure is recorded separately from an unwanted prompt.
3. **Resume:** Resume the same run using its documented identifier/path. Verify exact goal bytes and selected mode survive, and no duplicate initialization or repeated already-completed checkpoint appears.
4. **Fresh plug-in wiring:** In a clean project, configure a deterministic external model and independent checker using only the documented interface. Verify both fixtures are actually invoked and a checked artifact is produced. Verify the exact goal remains unchanged across delegation, artifacts, and resume. Count configuration steps and undocumented repairs.
5. **Mutation rejection:** Have a model attempt to replace the goal or claim a result inconsistent with checker evidence. The run must reject/quarantine it or clearly preserve the original goal and mark the result unverified. A zero exit status alone is insufficient evidence.
6. **Checked checkpoint:** A positive synthetic result passes the external checker and appears as checked in a learning checkpoint with its evidence link. A negative checker result must not be taught as established.
7. **Mode distinction and ending:** Compare modes on the same fixture. Observe when checkpoints are delivered (start, during work, ending) and whether ending includes a clear outcome and next step. Merely changing a mode label is insufficient.
8. **Unresolved work and evidence drift:** Exercise an unresolved result and change or remove evidence after checkpoint creation. User-facing output must retain uncertainty and either detect drift or clearly communicate that historical validation is no longer current. Do not equate file existence with checked evidence.
9. **Understandable learning:** A checkpoint must communicate the research question, what was learned, why evidence supports it, and the unresolved limit/next action in ordinary prose. Raw event dictionaries, timestamps, IDs, or checker booleans alone fail. Assess this as an artifact rubric, not a measured human learning gain.

## Execution constraints

Run only supported/documented commands after protocol freeze. Record interface differences and adapt syntax only, preserving each case's inputs and acceptance criteria. Limit potentially blocking CLI calls to 30 seconds unless the documented workflow requires more; disclose all timeouts and environment failures. Avoid modifying another owner's implementation. Retain replay fixtures and a script in this directory; generated work stays in the project evaluation directory or an explicitly supplied temporary root.
