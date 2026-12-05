# Noisy checker feedback and research reframing

Two commissioning readings constrain four integer actuator gains to 48 possible vectors. Additional paired-channel aggregate readings leave all 48 possibilities. The same nominal gain vector went through two real partial checks. Only the wording of the checker's detail changed. Both continuations received the same copied checkpoint, full objective, checked evidence, ten allowed exposure profiles, and two fresh rounds. The instrument and checker use a fixed synthetic plant.

| Continuation | Reframe on the repeated result | Selected profile | Meter reading | Independently verified gains |
| --- | --- | --- | --- | --- |
| Released `82e58eb` | Absent | J7 | 16 | `[2, 3, 6, 1]` |
| Candidate | Present | J7 | 16 | `[2, 3, 6, 1]` |

Both researchers derived that J7 distinguishes all 48 possibilities before exposing the plant. Each acquired the registered observation in the first round and submitted a certificate in the second. The exact checker enumerated every compatible vector and confirmed the same unique result. This single matched control shows that the candidate surfaces the repeated checked result despite diagnostic wording changes. The researchers tied on exposure choice, verification and rounds.

Run from the repository root with Python 3.10 or newer.

```sh
python3 -B evaluation/reframing/replay.py
```

The replay assembles the released and evaluated runtimes from their pinned Git commits, seeds the two partial checks with it, and copies the checkpoint before either engine generates the next packet. It checks that only `guidance` and `reframe` differ, then submits each recorded profile and numeric certificate through the instrument and verifier and reads both reports. The public record contains the experimental decisions, checker outcomes and guidance digests. The replay uses fresh deterministic submissions to test those decisions. The model choices were historical observations. It also replays the same decisions against the installed checkout and lists the current packet fields that differ from the evaluated candidate.

If the local Git history lacks either historical commit, supply the corresponding checkout.

```sh
python3 -B evaluation/reframing/replay.py --baseline /path/to/released-checkout --evaluated /path/to/evaluated-checkout
```

A [second experiment with circular calibration masks](ring-trial/README.md) compares direct and conditional guidance on the same reconstruction and measurement choice.
