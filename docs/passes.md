# Optional learning and proof simplification

Use these native host commands only when the caller requests a pass. Each is a read-only operation on the investigation. The host can answer from a packet in its current context. Normal research commands continue on the original run and its existing budget. Learning reads the last committed checkpoint, including while a model call is in progress.

## Learning at the caller’s pace

```sh
python3 integrations/passes.py learn RUN --pace guided
```

Choose `hints` for an intuition and a small prompt, `guided` to work through one check at a time with feedback, or `answers` for worked solutions to earlier checks. Follow the caller’s requested pace and continue autonomous research without waiting on a learner exercise. When verification is incomplete, teach from the supported piece and say where the evidence stops. Recompute requested exercise answers from the definitions or check them against the certificate. A learner’s response and a host’s tutoring explanation have no bearing on the checker’s verdict.

Practice followed by corrective feedback informs the pacing design. The cited experiments studied prose recall after multiple-choice practice. X Factor has no measured learning outcomes. [Butler, Karpicke and Roediger, 2008](https://learninglab.psych.purdue.edu/downloads/2008/2008_Butler_Karpicke_Roediger_JEPLMC.pdf)

## Proof simplification

```sh
python3 integrations/passes.py simplify RUN
python3 integrations/passes.py check-simplification RUN proposal.json
```

The first command reads the recorded finding and the original certificate. If the host finds an eligible simplification, submit a JSON object with the packet’s `basis` and the new `certificate`. The proposal can also be piped on stdin with `-`. Keep the original when independent proof review is unavailable or when the selected measure does not improve. A clearer explanation can still be presented as teaching prose.

The selected verifier must bind the check to the exact objective and pin the formal statement, assumptions, dependencies and evidence separately from any model-provided claim. For this optional pass it must return a stable `verified_claim` and `proof_complexity` with a nonempty `unit` and nonnegative integer `value` computed by the verifier. Choose the measure for the proof representation under review. For instance, an exact checker can count steps in a fixed proof language, or a proof assistant adapter can count terms under a pinned syntax. A verifier that checks only a special case must never report the original broader proposition. Register all local verification inputs in `evidence_files`.

The integration gives the same verifier the objective and original response, with only the certificate replaced on the second check. It requires current evidence, matching certified propositions and metric units, and a strictly lower value. Its output is a companion receipt with both checks and the accepted certificate. Persist or share it only as authorized by the caller. The engine keeps its original proof and status. Before issuing a receipt, the integration reads the current run revision and evidence digests again. A concurrent reconfiguration or evidence change invalidates the comparison. Recheck against the current run before using it after inputs change. A verifier must be trusted and retry-safe as in the engine. An unavailable trusted verifier leaves the original proof in place. Local verifiers can run without network access.

The [chessboard example](../examples/passes/README.md) shows how to use a pinned Lean theorem and inspect its axiom dependencies. Lean’s validation guide describes how to audit theorem statements, axioms and proof code. [Lean validation guide](https://lean-lang.org/doc/reference/latest/ValidatingProofs/)
