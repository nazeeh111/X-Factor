---
name: x-factor
description: Investigate an open research problem or solve an unsolved conjecture from its name, source link, or full objective. Use X Factor for persistent mathematical, scientific, algorithmic and engineering research, checked replication, or learning alongside the investigation.
---

# X Factor

Use the caller's model, tools, grants, project and preferences. Set `ENGINE` to the root containing `research` above this skill’s resolved physical path (in a standard project install, `ENGINE=.x-factor/engine`). Keep the research project as your working directory. Keep access-isolated investigations in separate collections.

## Start

For installation, clone into a stable location and run `"$ENGINE/research" --setup --project PROJECT --host HOST` (`codex`, `claude-code` or `opencode`). Ask only for missing preferences. Offer **just the result**, **as we go**, **at the end**, or **both**. Separately offer independent work, checked updates, or consultation on consequential decisions. Unattended runs default to results only. [Setup and model connections](../../../docs/connect.md)

For a new investigation, pass the user's problem name or URL unchanged to `"$ENGINE/research" --native "OBJECTIVE"`. Use `--goal-file FILE` for a verbatim UTF-8 brief and `--config FILE` for a supplied verifier. Follow a supplied run. A new interactive investigation without a saved learning preference asks once. Explicit choices override defaults.

## Resume

Run `"$ENGINE/research" --resume RUN`. Inspect the returned request or result. `checked_progress` points to the strongest **currently checked** comparable witness. Retrieve its exact certificate with `python3 "$ENGINE/xfactor.py" status RUN --attempt N`.

If inputs changed, inspect the difference. A `recheck_candidate` identifies a **historical** witness worth testing. Use `python3 "$ENGINE/xfactor.py" recheck RUN --attempt N` to check those exact bytes under current inputs. Revalidate sibling-run leads and later unsubmitted work before using them. The record reader or `python3 "$ENGINE/xfactor.py" report RUN` can recover the earlier evidence and failed routes when needed. Complete any saved pending response before retrying. Configure one-time external effects with `delivery: "at_most_once"` and reconcile uncertain outcomes at the destination using the operation ID.

## Investigate

1. **Establish the target.** Pin the original assumptions, quantifiers and success condition. At live intake, check primary literature, authoritative problem status and publicly visible related work. Record equivalent formulations, redirects, dates and coverage limits in `research_check`. Verify and credit an existing resolution. Before claiming novelty, request `novelty_review` for the exact candidate. Check stronger theorems and equivalent constructions.
2. **Run the next decisive experiment.** Start from the strongest supported baseline. Work a concrete case, derive a constraint, or run a computation that could change the conclusion. Keep work under `RUN/work/` and source inputs separate. Use native tools, a configured `tool_call` or a small local experiment. For a finite worst-case decision with a trusted loss-table adapter, `python3 "$ENGINE/integrations/minimax.py" --adapter FILE` can certify which alternatives minimize the maximum loss. Use its evidence with the project checker. [Interface](../../../docs/minimax.md) Submit an improved witness before a costly rerun. If successive candidates share the same obstruction, isolate the restriction they share. Try a case outside it or prove a limit that any better result must overcome. Carry the checked information into the next attempt. A structural bottleneck can justify a `pathway_change` to moonshot. Return to focused research when a falsifiable target emerges. Use a fresh specialist for a separable uncertainty.
3. **Check the original claim.** Use formal verification, exact certificates, reproducible computation or empirical testing appropriate to the question. Test a new checker on a valid witness, an equivalent valid witness and a plausible invalid one. Register its code and inputs in `evidence_files`. Use `verifier_scope: "objective"` only when acceptance establishes the whole brief. Comparable witnesses may use a checker-computed integer or exact rational `progress_metric` with explicit scope and direction. Attach a checker with `equip` and a supplementary result with `check-claim`. [Checker contracts](../../../CLI.md)
4. **Commit the finding.** Submit the pending `request_id`, strategy, claim, certificate, sources, next action and any requested brief through `python3 "$ENGINE/xfactor.py" submit RUN -`. Inspect the verdict and use `python3 "$ENGINE/xfactor.py" next RUN` to continue. Preserve decisive failures and the remaining gap. For `awaiting_decision`, present the actual choices and use `"$ENGINE/research" --resume RUN --decide DECISION_ID CHOICE`. Extend a run only with authorized effort and a concrete avenue.

## Deliver

Lead with the verified result and its scope. Identify unresolved, conditional or partial findings. Link decisive evidence. For a manuscript, start one writer from `integrations/manuscript.py RUN`. Give a fresh reviewer the artifact, original objective and authorized raw inputs. Reconcile disagreements against the evidence, including prior candidates, corrections and attribution. A simpler proof must pass an independent check of the same statement and measure. [Manuscript, review and simplification commands](../../../docs/passes.md)

Follow the selected teaching schedule. Results only needs the finding and its evidence. Relay scheduled lessons from stderr. For “why?” or “give me a hint,” use the read-only explanation or hint. For “practice with me,” offer one optional question and opt-in private practice. Use the notebook when the learner wants to follow a claim back to its source. Research decisions follow the separate participation preference. [Learning and privacy](../../../docs/learning.md)
