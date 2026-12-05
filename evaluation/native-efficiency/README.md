# Time to a verified calibration handoff

Three fresh assistants used the same supplied calibration evidence, Python runtime, tool permissions and time allowance. The direct assistant was asked to use its strongest method. The other two followed frozen versions of the X Factor skill. Each case asks which next reading can resolve two plausible instrument responses.

See the [prospective protocol](PROTOCOL.md), [dispatch instructions](DISPATCH.md), [common brief](cases/BRIEF.md), and [external numerical judge](judge.py). The wall clock includes agent dispatch and the common clean replay. Each handoff must recreate its deliverable, supply feasible endpoint witnesses, and reject an altered answer with an independent checker. Inspect the scientific report and checker implementation as a separate qualitative gate.

## Original cohort

| Workflow | Route actually used | Verified seconds | Files outside delivery | Bytes outside delivery |
|---|---|---:|---:|---:|
| Strong direct | Direct calculation | 94.212 | 0 | 0 |
| Public original | Recorded run | 183.553 | 27 | 100,917 |
| First candidate | Recorded run | 152.334 | 23 | 45,210 |

All three reports identify unresolved safety for both instruments. Amber's best setting still admits overlap of 0.75 mV. Lilac's best setting separates the modes by 0.625 mm. Each solver optimized jointly feasible calibration parameters, supplied endpoint witnesses and interpreted both admissible and impossible observations. The direct checker independently formed slope envelopes. The two recorded checkers projected the constraints onto the predicted reading. All three rejected an externally altered endpoint. [Direct report](records/V/report.md) · [Original report](records/W/report.md) · [First candidate report](records/C/report.md)

The first candidate saved 31.219 s relative to the original on this handoff and took 58.122 s longer than direct work. It chose to record the research and used the experimental combined submission with a late checker. The final release dropped that submission path. Both recorded researchers encountered macOS sandbox errors cleaning project-local temporary replay directories. Both recovered, and the external evaluator accepted their independent clean replays. The original's default launch also selected the outer Git project. The table counts its in-project files; that unused outer run added four files and 7,474 bytes. Both researchers also put an optional native archive inside the delivery folder (16,728 and 12,678 bytes, respectively). Empty directories and infrastructure files contribute no file count. This accounting measures persisted workflow output, without attributing individual seconds to particular steps.

The first candidate's routing ambiguity prompted a [registered same-case retest](RETEST.md). A fresh participant using clarified revision `a261b43` completed every calibration gate in **95.578 s**. It followed the direct route, created zero native runs and left five scientific replay scratch files totaling 9,077 bytes. The original strong direct result was 94.212 s. The same-case retest supports the routing change, without establishing a speed advantage over direct research. [Retest report](records/J/report.md) A separate [interrupted encoder trial](durable/README.md) measures two researchers exchanging a durable checkpoint.

## Reproduce

Run the frozen artifacts from the repository root.

```sh
python3 evaluation/native-efficiency/replay.py
```

The scientific endpoints and tamper control can be checked again locally. The original wall-clock times describe the sessions that produced the artifacts. The two cases in each handoff have one shared timer. These observations do not estimate a general model or workflow speedup.

To reconstruct any exact runtime and its visible materials, use a full clone containing public parent `9853134` and an empty destination. For example, `python3 evaluation/native-efficiency/reconstruct.py ec1fb97 /tmp/xfactor-prototype` rebuilds the experimental retry-check revision. The accepted revision names are `9853134` (original), `0ce7e4f` (first candidate), `ec1fb97` (retry-check prototype), `68ee118` (recorded method) and `a261b43` (routing clarification). The rebuild verifies the fingerprint of all distributed runtime, skill and documentation files. A checkout with the identical original tree under a different commit can pass it with `--base`.

An exploratory timestamp comparison found the last write among the six accepted scientific files at 91.704 s for direct, 116.786 s for the original, and 108.707 s for the first candidate. READY followed 2.429 s, 66.684 s and 43.553 s later, respectively. The later READY and external clean checks are the validated endpoints. These file timestamps cannot establish when each scientific claim was first correct.
