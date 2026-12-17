# Research progress with the same model

**No workflow established a new unrestricted bound on either open problem.** The hypercube study started from a published upper bound of 255. After the clocks stopped, a recheck found that a different result in the cited paper already implies **at most 247**. Udit Goenka’s AutoResearch (classic single-agent mode) reached 250 twice, direct reached 250 once, and X Factor reached 254 twice. These valid proofs measure performance against the supplied starting point. The new comparison does not establish that X Factor improves mathematical discovery rates. [Literature-derived 247 bound](discovery/literature-bound.md) · [First post-trial derivation](discovery/prior-work-recheck.md) · [Check the counting arithmetic](discovery/prior_bound.py)

[Recompute credit against both starting points](discovery/credit.py). The archive below retains the original participants’ work and outcome. Later [9-cube research and independent review](../frontiers/cube/README.md) and [paired corrections](../replication/protocol.md) belong to new investigations.

## X-DiscoveryBench

How long can an induced path be in the binary 9-cube? The supplied published path has 191 edges. The frozen brief gave 255 as the unrestricted upper bound. Each investigator received the same path, sources, checker, model (GPT-6.2 Sol, high), and one scientific worker for 300 seconds. The upper bounds below apply to **every** induced path in the 9-cube. Smaller is better.

| Verified upper bound | Direct | X Factor | AutoResearch |
| --- | ---: | ---: | ---: |
| First block | **250** | 254 | **250** |
| Second block | 254 | 254 | **250** |

The 250-edge arguments examined how many vertices a long path can occupy inside each four-dimensional face. Local deficits and constraints on low-degree Boolean functions excluded paths close to the previous bound. Both X Factor investigators instead analyzed the exact equality case and then worked on extensions of a fixed path. They distinguished a verifier that checks the lower-bound construction from the independent proof needed for an upper bound. Their records support that diagnosis; the experiment does not isolate the cause of their choice. [Starting construction](https://arxiv.org/abs/2607.15270) · [Starting upper bound, §5](https://arxiv.org/html/2609.27483v1#S5) · [Status and overlapping work](discovery/status.md)

A second outcome measured a restricted question. Keep the first *k* flips of the supplied path and extend only its terminal endpoint. A smaller certified *k* rules out improvements to a larger family of extensions. This result does not change the unrestricted lower or upper bound.

| Smallest certified fixed prefix | Direct | X Factor | AutoResearch |
| --- | ---: | ---: | ---: |
| First block | 97 | **85** | 89 |
| Second block | **86** | 87 | 90 |

Each best prefix has an exact maximum of 191 edges. X Factor got further on this restricted endpoint in the first block. Direct got one flip further in the second. Explore [the first proof audit](reviews/block-1-mathematical-audit.md) and [the second proof audit](reviews/block-2-mathematical-audit.md).

## Second open problem and retention decision

After the hypercube comparison, one additional instruction asked X Factor to test how far a productive premise could be relaxed before changing questions. Its retention test required a strict unrestricted improvement over frozen X Factor and performance at least level with the strongest external baseline. An independent custodian then supplied the **five-dimensional kissing-number problem**. Each of the four fresh investigators received the same 240 seconds.

Direct research, AutoResearch, frozen X Factor and the variant all returned the shared **40-point construction**. None excluded 43 points. The strongest verified unrestricted interval remained **[40,43]**. The exact upper certificate is a preprint. Three sealed bundles supported additional conditional exclusions; the fourth lacked the proof files its final answer referenced. Those exclusions do not meet the global retention rule. **The additional instruction was dropped.** [Blind audit and scoped results](follow-up/adjudication.md) · [Prospective retention rule](follow-up/protocol.md) · [Tested variant](https://github.com/nazeeh111/X-Factor/commit/ae017623a358f28a3a081f7f8951e33822110325) · [Published upper-bound certificate](https://www.mefyi.com/papers/kissing-numbers-five-seven/)

## X-HarnessBench

An interrupted inverse-spectroscopy investigation resumed after one measurement changed. Its predecessor had checked two witnesses against the old data. Each arm saw identical prior records, raw data, scripts and corrected evidence. After 90 seconds a fresh investigator of the same model took over the desk for 120 more seconds. The two scientific referees independently computed the complete histogram count, attainable endpoints and conditional ranges. [Transfer protocol](transfer/private/PROTOCOL.md)

| Complete scientific answers | Direct | X Factor |
| --- | --- | --- |
| GPT-6.2 Sol · 90 s | Complete | Complete |
| GPT-6.2 Sol · 210 s, after handoff | Complete | Complete |
| GPT-6.1 Sol · 90 s | Complete | Complete |
| GPT-6.1 Sol · 210 s, after handoff | Complete answer retained¹ | Complete |

Both arms on both models found **18,225** compatible histograms, the sharp response range **58–68**, and the exact results in **all 17** conditional slices. The independent enumeration and generating-function calculation agreed. All four 90-second answers survived the context replacement. These observations demonstrate recovery at the tested budgets; they do not establish a scientific advantage.

¹ The GPT-6.1 direct successor’s monitor sealed the complete inherited answer at the start of its window but did not produce its closing receipt. The late readback was byte-identical. Its final-at-deadline evidence bundle is unconfirmed. One GPT-6.1 X Factor first-segment report was modified after the cutoff and excluded from the handoff. These exceptions do not change the independently sealed numerical answers. [Receipts and scientific scores](results.json)

## What changed in X Factor

- After intake, the native loop previously repeated intake and pathway instructions and could mistake one rejected scientific candidate for two failed experiments. The revised loop gives phase-appropriate guidance and waits for actual scientific failures. In a matched native control, ordinary instructions went from **414 to 98 words**. Both versions reached the same scientific answer.
- In an independent pressure-sensor audit, the checks produced residuals **14 → 2 → 29**, with lower better. The old manuscript packet gave the writer only 29. The revised packet carries both the latest result and the best comparable result, its certificate, and the literature review matching that claim. Changing a registered measurement withdrew the stale finding. [Manuscript regression](../../tests/test_manuscript.py) · [Frozen candidate](https://github.com/nazeeh111/X-Factor/commit/68029b6a1fa26ea5a5b4e90bb9d46c4df7f5760c)

The design draws on evaluator-guided research from AlphaEvolve, budget-matched scientific outcomes from RE-Bench, and FrontierScience’s use of explicit criteria for partial results. AutoResearch’s own classic native workflow was run directly using its published single-agent option. The comparison does not estimate performance against larger distributed inference systems. [AlphaEvolve](https://arxiv.org/abs/2506.13131) · [RE-Bench](https://arxiv.org/abs/2411.15114) · [FrontierScience](https://openai.com/index/frontierscience/) · [AutoResearch baseline](baseline.json)

## Reproduce

```sh
python3 -B -S evaluation/discovery-and-transfer/replay.py --controls
python3 -B -S evaluation/discovery-and-transfer/replay.py
python3 -B -S evaluation/discovery-and-transfer/follow-up/replay.py
```

The second command includes exact enumeration of large prefix trees. Automated proof checks and hash-bound mathematical review establish different parts of the results. The study used two versions of one model family, one host and short budgets. Scientific submissions were graded under opaque IDs. Some supporting code made a workflow recognizable. The native host, tooling and cooperative single-thread limit were shared. Exact inference-token and CPU consumption were unmeasured. [Prospective rules](protocol.md) · [Model instructions](invocations.md) · [Input files, referee and replay options](REPLAY.md) · [Scores](results.json) · [Sealed evidence ZIP](evidence.zip)

Additional held-out studies cover [local exclusions on a 75 × 75 grid](grid-75/README.md) and [cross-investigation transfer on two inverse-problem families](inverse-problems/README.md).
