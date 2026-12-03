# Matched research-progress study

[Results and interpretation](../README.md) · [Protocol](PROTOCOL.md) · [Participant instructions](PARTICIPANTS.md) · [Machine-readable results](results.json)

## Read or repeat an investigation

| Case | Starting evidence | Submitted evidence |
|---|---|---|
| Development · weighted packing | [Objective and checker](development/brief.md) | [Clocked research archives](runs/development) |
| Transfer · telemetry under failure | [Objective and checker](transfer/brief.md) | [Both cohorts](runs/transfer) |
| Public · cube extremal graph | [Frozen intake and incumbent](frontier/TASK.md) | [Submissions](runs/frontier) · [Independent mathematical review](frontier/PUBLIC-EXCHANGE-REPORT.md) |
| Public · sorting-network size | [Frozen intake and network](sorting/TASK.md) | [Submissions](runs/sorting) · [Independent review](sorting/review/REVIEW.md) · [Prior work](sorting/SOURCES.md) |

Each archive contains the timed candidates, final reports, and submitted supporting files. The first feasible improvement time and SHA-256 commitments are in the result data. In the cube archive, local engine metadata that exposed absolute paths is withheld. Its original hashes remain in the receipts and omission manifest. The numerical witnesses and mathematical replay sources are included.

From the repository root:

```sh
python3 evaluation/research-progress/replay.py
python3 evaluation/research-progress/replay_claim.py
```

The quick replay checks the source and submission commitments, regrades feasible witnesses and public upper bounds, and rechecks the supplemental packing proofs with a separately implemented integer verifier. The claim replay sends the original development result through the primary and supplementary checkers, repeats it, changes an input, and checks that verification is withdrawn.

Add `--deep` to reproduce the telemetry optimum, the sorting-prefix exclusion, and the cube exhaustion. It requires a C++17 compiler and one compute worker. Allow roughly 8 GiB of memory; peak usage was not instrumented. The published 683 upper bound and the lower bound on 14-wire network size come from the cited papers. Our independent replays cover the finite research contributions described in the results.

## What was held fixed

The [runtime manifest](candidate-freeze.json) was fixed before the replacement transfer was authored. Its files match the [evaluated implementation](https://github.com/nazeeh111/X-Factor/commit/6c0ab7da1714b70a625fc26ec3aa1b47d89d523d). The [case commitments](case-commitments.json) bind each participant packet. The first anonymous packing submissions were independently checked before result labels were decoded. A case-specific reviewer disclosed seeing a path revealing the cube arm after beginning the mathematical audit. The separately written enumeration and archived construction checks are reproducible without a model.

The first planned transfer archive could not be decrypted after a key handoff. It was never run. A fresh custodian with no access to the framework or the development results authored the replacement after the engine freeze. The repeat pair was specified in advance and ran regardless of the first transfer outcome. The public sorting comparison was exploratory. [Handoff record](ADDENDUM.md) · [Replication decision](REPLICATION.md)

The model, reasoning effort, wall allowance and available tool types matched within each pair. Starts were staggered and host load varied. There is no per-arm token or CPU accounting. All participants could retain files and use the same public checker. Public problems have no train/test secrecy. Only the finite tasks were privately created for this comparison.
