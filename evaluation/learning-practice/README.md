# Signed-pulse practice field test

The native tutor took a simulated learner through a prediction, a prerequisite exercise, and an uncued transfer on a corrected engineering result. The host used the submitted reasoning to locate a gap and choose the next exercise, applying LearnHarness’s check and repair-or-continue pattern. [LearnHarness teaching methodology](https://github.com/amosblomqvist/learnharness/blob/main/docs/teaching-methodology.md#9-checks--after-every-reasoning-step)

The checked investigation compared ordinary and Kahan-style binary64 accumulation on eight synthetic traces. Release B restored the acquisition order of S01 and S02 without changing their pulse multiset or exact totals. Compensation matched 6 of 8 exact totals on B, down from 8 of 8 on A. Ordinary accumulation matched 4 of 8 on both releases. The tutor used the active release B assessment. [Frozen traces and verifier](pulse_checker.py)

| Step | Screened interaction | Native CLI result |
| --- | --- | --- |
| Prediction | The tutor asked for the exact integer total and the ordinary stored count for S01 and C01. The simulated learner argued that identical values and exact totals guarantee identical stored counts. With M = 2⁵⁴, S01 adds M after a unit and rounds M + 1 to M, then cancels M and stores 1. C01 cancels the large pulses before adding both units and stores 2. Both exact totals are 2. | `teachback → repair` |
| Prerequisite | The tutor isolated a +3 pulse arriving when the register held 2⁵⁶. The simulated learner compared the 3-count and 13-count distances from the exact sum to its neighbors and chose 2⁵⁶. | `repair → transfer` |
| Transfer | A fresh independent simulated learner received only the logger problem and its arithmetic facts. The response gave North = −1, South = 2, and both exact totals = 2. It identified the rounded M + 3 step and traced both histories before receiving feedback. | `transfer → complete` |

In transfer, M = 2⁵⁵ and the next representable value above it is M + 8. North adds `[+3, +M, −M, −2, +1]` and South adds `[+M, −M, −2, +1, +3]` from zero. Exact integer addition gave 2 for each trace. A software integer-rounding model and native binary64 agreed after every addition. The host authored and assessed each exercise. The CLI stored responses, enforced visibility, and carried out the resulting branch transitions. The observation covers one synthetic interaction and one successful independent response.

Before practice and while each of the initial and final answers was held privately, the manuscript packet, research report, review packet, learn packet, lesson, and notebook matched. The notebook export timestamp was the sole normalization. The primary state and registered evidence kept their digests. The public practice step omitted the response and rubric, the private directory and session used permissions `0700` and `0600`, and the saved response cleared on advance. The observed fingerprints cover those outputs and files. [Screened field fingerprints](field-fingerprints.json)

## Replay

From the repository root, run this Python 3.10+ replay on a POSIX system.

```sh
python3 evaluation/learning-practice/replay.py
```

The replay builds an isolated research run, verifies each release, rejects A's certificate against B, and submits the frozen simulated exchange to the native CLI. It compares all six research outputs before, during each of the three active answers, and after practice. It also tests that changed registered evidence blocks handoff and feedback while a response is pending, and that forgetting removes the completed session. The temporary workspace is removed at exit. The fresh run produces its own fingerprints because its identifiers, paths, and timestamps differ from the observed field run. [Replay source](replay.py)

## Plain-prompt research and opt-in practice

A fresh hosted Codex researcher received the project's instructions and one user message, “Solve Euler's sum of powers conjecture.” With learning off, it verified Lander and Parkin’s published fifth-power counterexample in two rounds. Six verifier controls passed, and a separate exact-integer calculation confirmed the identity. This exercises recognition of an existing resolution. [Original announcement](https://doi.org/10.1090/S0002-9904-1966-11654-3) · [Observed inputs and checks](plain-prompt.json)

A subsequent simulated learner mistook an unsuccessful finite search for a counterexample. The tutor assigned a prerequisite exercise, then an uncued transfer requiring three eligibility checks. All three private handoffs recovered the pending response. Across five snapshots, ten scientific files and exports retained their digests after normalizing only the notebook export time. The response and rubric stayed out of the research-facing exports. [Practice observations](plain-prompt.json)
