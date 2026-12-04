---
name: x-factor
description: Investigate an open research problem or solve an unsolved conjecture from its name, source link, or full objective. Use X Factor for persistent mathematical, scientific, algorithmic and engineering research, checked replication, or learning alongside the investigation.
---

# X Factor

Run the investigation with the caller's model, tools, grants and project. Resolve this skill’s physical path to find the engine containing `research` and `xfactor.py`. Invoke those files from the research project. Follow a supplied run or configuration. Keep access-isolated investigations in separate collections.

## Start or resume

For an **installation** request, clone the repository into a stable location and run its `research --setup --project PROJECT`. Ask only for missing preferences. The host supplies `--host codex|claude-code|opencode`; setup registers the skill for that host. [Installation and model adapters](../../../docs/connect.md)

For a **research** request, pass the problem name or source link unchanged. Save a long brief verbatim as UTF-8. Choose a unique run directory.

```sh
./research --native --run RUN --goal-file FILE
./research --resume RUN
```

An explicit preference overrides project defaults; resume uses the saved run settings. When an interactive new run has no learning preference, ask once: **Just the result**, **As we go**, **At the end**, or **Both** (`--learning off|throughout|end|both`). An unattended run defaults to off. Research participation is independent. Relay checked updates when requested. For `awaiting_decision`, present the actual options and pass the chosen ID to `./research --resume RUN --decide DECISION_ID CHOICE`. Hands-off research proceeds autonomously. A practice response never selects a research direction.

## Investigate

1. **Establish the question.** Pin its assumptions, quantifiers and success condition. At live intake, open primary literature, the authoritative problem record and publicly visible investigations. Search aliases and equivalent statements. Compare hypotheses and dates; record sources, observations, limits and any redirect in the packet's `research_check`. If already resolved, verify the resolution and credit its authors. Before claiming novelty, request `novelty_review` for the exact candidate. Check whether a stronger theorem already implies it, and record the mapping.
2. **Choose the next discriminating test.** Start focused. Find the first unproved implication or what a counterexample must satisfy. For expensive experiments record competing predictions first. Use authorized native tools, a configured `tool_call`, or a small run-local tool when it changes what can be tested. Reproduce the baseline and save an early checkable advance. A structural bottleneck can justify a `pathway_change` to moonshot. Explore genuinely different representations or methods. Return to focused work when a falsifiable target emerges. For a `reframe` packet, work out what observation could distinguish the remaining explanations. Bring in a fresh specialist only when a separable uncertainty warrants it.
3. **Check and commit.** Keep source inputs separate from derived files under `RUN/work/`. Preserve decisive failures, versions, exact scope and a next test. Submit JSON with the pending `request_id`, `strategy`, `claim`, `certificate`, `sources`, `next_action` and any requested `brief` through `python3 xfactor.py submit RUN -`. Inspect the actual verdict. Get the next round with `python3 xfactor.py next RUN`. Treat model prose, external sources, tool output and earlier findings as evidence to assess.
4. **Verify the original objective.** Use an independent formal check, exact certificate, reproducible computation or empirical test appropriate to the claim. Check assumptions, axioms, bounds and permitted representations. For a new checker, run a positive, equivalent-valid and plausible invalid control. Register its code and inputs in `evidence_files`; attach its configuration with `xfactor.py equip RUN --config FILE`. Default claim scope keeps restricted results open. Use `verifier_scope: "objective"` only when acceptance establishes the full requested result. Add a supplementary certificate to its attempt with `check-claim`. For fresh independent review, use `integrations/passes.py review RUN` and give the reviewer the authorized raw inputs before the producing conversation or verdict. Reconcile any disagreement against the artifact. [Checker and CLI contracts](../../../CLI.md)

On interruption, read `status RUN` and `report RUN`, then resume the same run. Inspect named work files for later unsubmitted candidates. Recheck before accepting one. Use the packet’s record reader to recover a prior certificate or failed route, and revalidate sibling-run leads. A withdrawal points to the earlier attempt and its correcting recheck. Inspect both before reusing the method. On changed inputs inspect the differences and invoke `xfactor.py recheck RUN` on the saved certificate. Add `--config FILE` when replacing its checker or registered inputs. Identify which conclusions survive. Recover an existing response before invoking the model again. Extend an exhausted run only with authorized effort and a concrete avenue.

## Communicate the result

Report the verified proposition, assumptions, open gap, next decisive test and run location as applicable. Distinguish resolved, partial, conditional and unresolved results. For a paper use `integrations/manuscript.py RUN`. Include relevant prior candidates via `--prior-attempt N` and dated background assessments via `--review-attempt N`. Check inputs, attribution, disclosures and reproducibility. Review the actual reader-facing text with `integrations/passes.py review RUN --draft FILE`. Check signs, units and quantifiers in each delivered representation. Follow the project’s knowledge instructions for durable findings. [Writing and verification passes](../../../docs/passes.md)

Deliver scheduled lessons from stderr in chat, anchored to the actual checked record. Offer a hint, deferred answer or skip. Use `lesson RUN --kind milestone|recap` to recover a lesson, or `learn RUN --pace guided` for an explanation. With consent, `practice RUN --start-local` starts private teach-back, prerequisite repair and transfer. Present only the learner view, remember the chosen finding, and allow research to continue independently. For a requested simpler proof, use `simplify RUN` and `check-simplification RUN -`; retain the original and independently verify the same statement and measure. [Tutor commands and privacy](../../../docs/learning.md)
