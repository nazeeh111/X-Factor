# How to check a research advance

Start with an objective, a source cutoff and a result that would change a decision. Preserve units, direction, scope and assumptions. The claim “my run got 250” and the claim “250 improves what was known” require different evidence.

## From number to experiment

1. **Find the right run.** `research --trace RUN` returns the original objective, attempt and request ID, checker statement, exact metric when present, premises, file fingerprints and source records. Use `python3 xfactor.py status RUN --attempt N` to recover the certificate. Compare `dependency_sha256` to the corresponding parent's `claim_sha256`. Two identical numbers from different trials are insufficient to establish that link.
2. **Check applicability.** A current verdict covers the registered inputs and the proposition tested by the chosen verifier. A subclaim can be correct while the original question remains open. A list of URLs is a set of leads. Inspect the particular source version, locator and reasoning behind a literature comparison.
3. **Challenge the conclusion.** Try a nearby wrong input and an easy positive control. For a claim of optimality supply both a feasible witness and a matching obstruction. A negative result on a search region needs evidence covering every case in that region.
4. **Retest on change.** After checking the command and its permissions, use `research --retest RUN` to revisit affected conclusions. The trace also gives `retest_argv` for a full registered replay. To reproduce elsewhere, export a [detached package](passes.md#reproduce-a-checked-certificate-on-another-machine) and verify the supporting requests in order. Review the entire program before executing it.
5. **Report the timing.** Distinguish an earlier result, something verified by the investigator before the cutoff, and a subsequent finding during review. A repair after the cutoff changes the current understanding. It earns no credit inside the original trial.

The design responds to two different risks. In [Into the Unknown](https://arxiv.org/abs/2610.19159), 114 of 135 submissions failed the integrity check and none met all of the scientists' conditions. [Beyond fabrication](https://arxiv.org/abs/2610.38691) traces many unsupported numbers to another experiment, run or metric in the agent's own files. The [nine-cube replay](../evaluation/discovery-and-transfer/discovery/credit.py) checks the archived submission times, proof reviews and file digests. The [lineage tests](../tests/test_lineage.py) give two sources the same measured number, change only one, and check which descendants lost support.

## What earlier work implies

Look beyond the headline record. Check equivalent formulations, a table specialized to the problem, consequences of integrality, a dual certificate and a stronger result on a superset. For a construction, account for relabelings, symmetry and known families. If source access or scope is incomplete, say so. Use the [comparability contract](../CLI.md#live-sources-and-research-pathways) for exact integer or rational bounds. A reported implication can withhold credit. Its derivation still needs independent review.

The [nine-cube investigators](../evaluation/discovery-and-transfer/README.md) started with 255. The best on-time unrestricted proof gave 250. The earlier [seven-face classification](https://arxiv.org/html/2607.15270v3#A4.SS1) already gives local information from which the archive derived 247. A separate [later argument](../evaluation/frontiers/cube/review/literature-244.md) gives 244. The [Leaps in Bounds certificate](https://github.com/daniel-munro/leaps-in-bounds/blob/main/certificates/snake-in-the-box/snake-in-the-box-9-upper-247.yml) uses a different 247 argument. Two later searches support a conditional [upper bound of 219](../evaluation/frontiers/prefix/README.md). They share some lower-dimensional code and require earlier finite exclusions. The [full replay and five independent challenges](../evaluation/frontiers/prefix-check/README.md) document those dependencies. Priority remains open.

## Which approaches were compared?

| Approach | Reason to consider it | Evidence here |
|---|---|---|
| Direct investigation and a small optional ledger | Avoid paying a workflow cost for an answer available in one step | [Native comparisons](../evaluation/replication/protocol.md). Treat startup time as part of the experiment. |
| Always recheck, restart or reuse selected results | A source correction can leave a statement true and invalidate another statement using the same data | [Paired measurements](../evaluation/retest/README.md). Selective replay costs fewer checker calls. All eligible checks can still win on elapsed time. |
| Prose comparison or exact arithmetic | A researcher may compare to an obsolete number or reverse an inequality | [Local inference experiment](../evaluation/decision-cost/README.md). Longer prompts did not improve decisions. Keep the direct calculation independently inspectable. |
| Reuse a search trajectory | [AIDE](https://arxiv.org/abs/2502.13138) explores a tree of programs. [ReasoningBank](https://arxiv.org/abs/2509.25140) extracts experience from both successes and failures. | A run can retrieve prior records, failed approaches and certificates. External records remain historical leads. Replaying a stale verdict as evidence would bias later work. |
| Evolve programs against an objective | [AlphaEvolve](https://arxiv.org/abs/2506.13131) and [ShinkaEvolve](https://arxiv.org/abs/2509.19349) make repeated feedback useful for a cheap, reliable evaluator. | The [probe](probe.md) lets the model choose batches. The supplied public reproducibility metric cannot establish scientific validity. These external systems were design references, with no matched end-to-end run claimed. |
| Separate generation, correction and verification | [ARIS](https://arxiv.org/abs/2605.03042) uses adversarial review. [Build systems à la carte](https://www.microsoft.com/en-us/research/publication/build-systems-a-la-carte/) studies rebuilding under dependencies. | Evidence-first review and explicit dependencies let a fresh reviewer challenge a claim and an operator rerun a selected check. A shared model family remains a possible common source of errors. |

## Evaluation boundaries

[RE-Bench](https://arxiv.org/abs/2411.15114) shows the importance of time allowance. [FIRE-Bench](https://proceedings.mlr.press/v306/wang26d.html) treats rediscovery as an evaluable outcome. [DeltaScience](https://arxiv.org/abs/2611.35868) separates governance, task versions and repeated evaluation. These examples motivate retaining failures, reporting the entire budget and retiring public tasks from future blinded comparisons. Scores in this repository cannot be compared numerically to those benchmarks.

Keep the [historical fixed cases](../evaluation/README.md) for upgrades. Record new claims on a new cutoff. If a released case has become easy, retain the original score, move the next question beyond the checked result and obtain a fresh assessment before opening it. A public extension can show useful work even when no head-to-head inference is possible.
