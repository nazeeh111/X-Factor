# Returning to evidence after a correction

A ten-claim spectroscopy run exposed a failure in an existing experiment. A changed moment withdrew the count for one panel. The original search could skip withdrawals with grouped inputs and return another panel's result. After repairing the manifest checks, asking for the range of panel 0 still returned the range of panel 1. The intervals happened to be equal. A dependent storage calculation lost support when its count changed. The same conditions should be recognizable in other subject areas.

## Before exposure

The spectroscopy queries, engine tests and earlier benchmarks are development material. A separate author using a fresh context has been assigned public scientific sources and a description of the memory API. They cannot inspect the proposed rankers or run the engine. They are to commit a digest over a sealed test with at least 24 prompts, positive and negative controls, and at least three domains. Their task is to check the correctness of evidence selection. No user research, web search or live model generation at scoring time. [Author instructions](author.md).

The unit is a scientific question against its specified ledger and evidence at the time of the query. Questions sharing a source or ledger are correlated. Reorderings are robustness checks on the same examples. Count all authored cases, report ties, misses and unsafe reuse, preserve a wrong or absent answer even if a later fix recovers it, and disclose any disagreement with the scoring key. Reject a result as scientific credit if it treats an unchecked suggestion or a withdrawn value as verified. The scorer and transfer prompts will be opened only after all four versions are fixed.

| Variant | Evidence handling | Prediction |
| --- | --- | --- |
| Original | [Engine used by the long investigations](https://github.com/nazeeh111/X-Factor/tree/a8a0e2025f5745bda32374b209317bfa47c38009) | Can miss grouped checker feedback. |
| Groups | [Manifest repair and file reuse](https://github.com/nazeeh111/X-Factor/tree/842e81f29fdfb1e6dcd174977a686e359f53bd05) | Fewer omitted diagnostics. Equal project-level vocabulary can still select the wrong event. |
| Specific | Groups with [the frozen patch](specific.patch) | Prefer overlap with the statement, neighbouring terms and qualifications inside each investigation. Ties across investigations can still depend on the path. |
| Guarded | The engine in the registration commit | Use the tie rule across records, point to registered dependents of a withdrawn result, check current local evidence even without groups, and delay file access until a claim matches. This may help with corrections and cost more than the simpler variants. |

The [runtime digests](pins.json) use the same 49 files as the long investigations. The specific variant changes no access rules. All versions receive equal source bytes, public settings, tool access and a limit of three leads. Historical material remains unresolved until rechecked. Material outside project grants is out of scope.

## Outcomes

Use the first returned lead as the primary location test. Also report coverage among the first three, abstentions on unrelated prompts, any unsafe reinstatement or leakage, and available size and cost measurements. Compare by question, preserving source or domain groupings. If a question requires several pieces of evidence, report partial coverage separately from retrieving the entire set. Do not count an answer that came from a different scope merely because its number was correct.

Measure method execution separately from preparing the questions, cold import and grading. Repeated rounds and order changes can show variation or nondeterminism. They do not increase the number of independent questions. Inspect failure mechanisms before selecting an implementation. An order effect may indicate filename bias. A shared result across all variants may instead reflect an easy corpus or loss of the needed evidence before retrieval. Retain fixes for reproducible correctness defects. Additional ranking machinery requires demonstrable utility on previously unseen or specifically challenged cases. Do not present any selection based on this set as fresh confirmation.

No hypothesis of general superiority, causal interpretation, model performance estimate, new research discovery or external reliability guarantee follows from a point lookup. Later changes need new held-out cases.

## Why test corrections directly?

[LongMemEval](https://arxiv.org/abs/2410.10813) separates changing knowledge and abstention from extraction. [Supersede](https://arxiv.org/abs/2606.27472) tests another failure mode, where systems act on an outdated fact even though a correction is in the history. Those tasks concern assistants and updates. Here a prior checker result can also lose support through a changed premise or a reconfigured verifier. They motivate the controls. Their reported scores cannot be transferred to research ledgers.
