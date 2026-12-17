# Reproduce the two benchmarks

From the repository root, run the following commands with Python 3.10 or newer and a C++17 compiler named `c++`. The controls check the published 191-edge construction, compare independent exhaustive counts on small cubes, and recompute both spectroscopy releases using two exact algorithms. They exercise valid, incomplete and false scientific claims.

```sh
cd evaluation/discovery-and-transfer
python3 -B -S test_window.py
python3 -B -S replay.py --controls
python3 -B -S replay.py
```

The default replay reads the [sealed evidence archive](evidence.zip) into a new temporary directory after verifying its [SHA-256 digest](evidence.sha256). The archive contains original on-time answers, supporting evidence, study receipts, and machine-readable bindings to the publicly readable proof audits. Six compiled executables and one Python bytecode cache retain their recorded hashes and corresponding published source. The full replay checks the SHA-256 digests of input files, receipts, submitted answers and accompanying evidence. It verifies all six discovery desks and both timed windows for each transfer desk. The C++ checker recomputes every distinct submitted prefix histogram under a separate time allowance, 300 seconds by default. Set `--timeout SECONDS` to raise it on a slower machine. Intractable enumeration or a proof in a different form requires separate review.

Discovery output distinguishes the submitted path length from the strongest fixed-prefix result. The public global interval starts at [191, 255] edges. A certified maximum inside one fixed prefix applies only to that extension problem. Transfer output prints the final artifact's exact scientific grade and the hashes of the strongest faithful snapshots observed so far. Two snapshots can be incomparable when they certify different quantities. Matching a numeric answer while making an additional false claim fails the faithful-resolution endpoint.

## Reconstruct a desk

For discovery, copy `discovery/packet/` to a new directory and add a copy of `budget.py`. The source table, construction paper and limits of the literature check are linked in the [case notes](discovery/status.md). The published transition sequence is mathematical data from the cited construction.

For spectroscopy, use the current initializer and a local X Factor checkout. The [original preparation source](transfer/preparation-source.txt) is stored as data and verified under its original digest. It drives the native engine on the preliminary input, saves both checked scientific receipts, then introduces the corrected observations. All arms of a new comparison should receive copies of the same rebuilt `packet/` and retain access to the corresponding read-only `common/` directory. Instance IDs, timestamps and configuration paths are local. The [original freeze manifest](transfer/freeze.json) records the digests from the study host.

```sh
python3 -B transfer/prepare.py transfer/packet /tmp/xf-spectroscopy ../../xfactor.py
```

Time a new session on a fresh, committed Git desk using the supplied `budget.py` and `window.py`. The coordinator must launch the monitor as its own process before dispatch and retain that process through closure. The investigator process may exit or be replaced while the coordinator continues to collect submissions. The monitor updates an atomic `partial-receipt.json` after each observed change and seals each complete JSON revision by its SHA-256. Its `seconds` field uses the file modification time under the frozen time rule; `observed_seconds` records when the collector read those bytes. A terminated collector can leave sealed snapshots and an expressly incomplete partial receipt. Those files support recovery up to the observation recorded. Only a normally closed `receipt.json` attests the completed window. This forward change leaves the historical study scored under its original monitor. Grant the investigator only the assigned desk, common evidence, and its own method. Read the [invocations](invocations.md) for the workflow-specific commands and the [prospective protocol](protocol.md) for budgets and order. Replaying published cases measures reproducibility. A new blinded comparison requires concealed cases.

The external baseline uses the original Codex router and classical optimization instructions at the exact commit in [baseline.json](baseline.json). Clone the pinned repository, check out that revision, and verify each listed file against its recorded SHA-256 or Git blob ID. Keep the upstream MIT notice when redistributing the skill. [AutoResearch source](https://github.com/uditgoenka/autoresearch/tree/3b18f5e030bb55a46ba4bab3b397e2bf49465cb0)

## Independent proofs

A case can link a separately reviewed proof through `proof_reviews` in the score index. Each entry identifies a JSON review under `reviews/` by relative path and SHA-256. The review records the independent reviewer, explicit scientific reasoning, exact on-time submission digest, scope, and bound. The replay requires the submission's claim to match the reviewed scope and bound. For a rooted optimum, the reviewer must establish the upper bound and attainment for that labelled prefix. The review may bind additional sealed evidence by name and digest. An optional independently prepared Python verifier under `reviews/` receives the submission path and the directory of sealed files; its source digest and successful exit are required. Investigator-supplied code is evidence for the reviewer. The replay never selects code to execute from the investigator's submission.

The original window manifests identify generated executables by digest. Public desks include their source and omit rebuilt binaries. Where this occurs, the replay checks the published receipt against the original and requires every other entry to match.
