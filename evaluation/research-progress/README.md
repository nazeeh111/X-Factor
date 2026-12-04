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

## Five-minute research comparisons

Each arm had one fresh GPT-6.2-Sol context, high reasoning effort, the same inputs and local tools, and a five-minute submission clock. Both workflows could write programs, keep intermediate results and change methods. There was one matched pair per public problem. The study has no per-arm token or CPU accounting. [Study record](#what-was-held-fixed)

### Public open problems

| Submitted result | Direct | X Factor |
| --- | ---: | ---: |
| Cube deletion radius | 8 | 9 |
| Sorting network size | 51 | 51 |

Both cube witnesses have 682 edges. The published computer-assisted upper bound is 683. On sorting, both 50-comparator near misses failed on six of 16,384 binary inputs. Both research reports supplied an exclusion for the same fixed 35-comparator prefix. Every suffix of 15 or fewer comparators fails for that prefix. A suffix of 16 succeeds.

For the cube, “through 9” covers **every** choice of at most nine incumbent edges to delete and **arbitrary** additions. A separately written search reproduced the nine-deletion exclusion. Any 683-edge solution must differ from the supplied construction and its cube-automorphic images by at least 21 edges. Priority remains unestablished from the public sources reviewed. [Cube proof and replay](frontier/PUBLIC-EXCHANGE-REPORT.md) · [Sorting proof and replay](sorting/review/REVIEW.md)

### Unfamiliar finite problems

| Submitted result | Direct | X Factor |
| --- | ---: | ---: |
| Packing | 3073–3234 | 3073–3353 |
| Telemetry, pair 1 | 109 | 109 |
| Telemetry, pair 2 | 109 | 109 |

The supplied packing interval was 2693–4088. The telemetry interval was 76–118. All five telemetry researchers supplied a 109-point installation and a separate proof excluding 110. A new exact checker reproduced both thresholds. The public certificate format alone reached 113. [Independent telemetry replay](review/telemetry/REPORT.md)

Intervals show an achieved feasible value and a certified upper bound. Equal endpoints mean the submitted evidence establishes the optimum. Both packing arms found the same construction. The direct arm used an exhaustive split to certify 3234. X Factor's primary checker recorded only 3359 even though its research files contained a valid bound of 3353.

That failure led to a runtime change. A second trusted checker can now register a result against a saved attempt while preserving the primary verdict. Replaying the same packing evidence exposed the 3353 bound in the research record and withdrew it when an input changed. The repair surfaced an existing result from the submitted files. [Reproduce the failure and repair](replay_claim.py)

## When a known answer has the wrong domain

A project card named “Sum of three cubes for 42” required nonnegative integers. An earlier launcher certified the project using the published signed witness, whose first integer is negative. A matching project card now takes precedence. Reopening an affected historical run retains the signed identity as a subclaim. The ordinary signed problem still recognizes the published solution. [Launcher regression](../../tests/test_frontdoor.py) · [Booker and Sutherland](https://arxiv.org/abs/2007.01209)

The restricted problem has no solution. Every candidate integer is below 4, since the cube of 4 exceeds 42. None of the 64 ordered triples in that range works. Lean checked the full theorem quantified over natural numbers and reported only `propext` and `Quot.sound`. With the example’s Lean toolchain installed, run the following from the repository root. [Proof source](CatalogScope.lean)

```sh
(cd examples/passes && lean ../../evaluation/research-progress/CatalogScope.lean)
```
