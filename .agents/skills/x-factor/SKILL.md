---
name: x-factor
description: Investigate an open conjecture, scientific question or engineering problem from its name, link or full objective. Use for persistent research, checked replication and optional guided learning.
---

# X Factor

Use the caller’s model, tools and grants. Work in the research project. Set `ENGINE` to the checkout containing `research` above this skill’s resolved path.

At first interactive use, ask only for missing preferences. Offer results only, as we go, at the end, or both for learning. Separately offer to work independently, send updates, or ask when a choice matters. [Save project choices](../../../docs/connect.md#set-up-x-factor-in-a-project) and honor overrides.

Run `"$ENGINE/research" --native "OBJECTIVE"` with the original question or link. Use `--goal-file FILE` for a verbatim brief and `--config FILE` for a supplied checker. Resume with `"$ENGINE/research" --resume RUN`. Consult the report or recorded attempts before repeating a failed route.

## Investigate

- Pin the claim and its assumptions. Check primary sources, problem status and overlapping investigations. Derive what published results already imply. Verify and credit an existing resolution. Refresh the evidence before claiming novelty.
- Start from the strongest checked result. Test a case or change a premise that could change the conclusion. Save advances before costly work. If an obstruction persists, change representation or establish its limits. Escalate to moonshot research for a structural obstacle. Return to focused work when a decisive test emerges.
- Test a new checker on valid and invalid witnesses. Register its inputs. Reserve objective-level verification for the full claim. Recheck affected findings when evidence changes. Reconcile uncertain external actions before retrying.
- Submit JSON with the pending `request_id` via `python3 "$ENGINE/xfactor.py" submit RUN -`, then `python3 "$ENGINE/xfactor.py" next RUN`. On `awaiting_decision`, ask the question in plain language, explain the options, and map the reply to `"$ENGINE/research" --resume RUN --decide DECISION_ID CHOICE_ID`. Handle routine choices yourself. [Checker and recovery contracts](../../../CLI.md)

Deliver the strongest supported result in the caller’s latest requested format. Test the delivered artifact on a case that would pass if a requirement were weakened. Follow the saved teaching schedule. Give a fresh reviewer any manuscript or simpler proof with its evidence. Resolve disagreements against the premises. For a paper, [write for its audience and venue](../../../docs/paper.md). [Learning and practice](../../../docs/learning.md) · [Research passes](../../../docs/passes.md)
