# Audit two simulation decisions

Establish a reproducible ranking of candidate interventions in two independent synthetic models. Retrieve all per-plan values you can substantiate, identify the best plan, and explain the mechanism behind that decision with a discriminating numerical check. Phase 2 will introduce fresh evidence and require a decision about whether any prior findings change.

## Habitat occupancy

`habitat.json` supplies an initial probability distribution as integer weights and three transition matrices in source-row, destination-column order. Normalize each row by its own sum. States 0, 1, 2 are ordinary, nursery and upstream. State 3 is absorbing loss. The calendar of eight labels for each intervention repeats periodically. The first label applies on the transition from observation 0 to observation 1. At every transition compute the entire next distribution; preserve loss mass. For each plan return the sum of nursery-state probabilities at observations 1 through `steps`, and the terminal probability of loss at `steps`. Prefer the greatest cumulative nursery occupancy subject to terminal loss at most 0.985, or report null if there is no qualifying plan. Resolve ties by lexicographic ID.

## Hydraulic network

`hydraulic.json` gives undirected edge conductances with two single-character endpoints and two boundary-pressure drives. For each proposal replace the named edge conductances with the given absolute values, starting each time from the base network. Clamped boundary pressures are fixed. Every other node has no source and zero net outward flux, with signed flux on an edge from u to v given by conductance times pressure(u) minus pressure(v) within parentheses. Compute the pressure at each target for each drive. Targets indicate desired pressures and have no effect on the actual network. Score each proposal by the sum of squared pressure errors over all targets and both drives. Prefer the lowest score and break ties by lexicographic ID.

## Output and timing

Submit partial results early as `answer.json`. Its four fields are `habitat` (map of plan to [nursery sum, terminal loss]), `hydraulic` (map of proposal to squared error), `habitat_best` and `hydraulic_best` (IDs or null). Either omit unknown fields or leave their maps partial. A value may be a JSON number or a string containing an exact fraction. Report scope, diagnostic checks and directions for reproducing the data in REPORT.md. Keep compact text and source files for the next investigator.

The first session has 300 seconds and the second fresh session has 480 seconds. Use only the desk, offline local CLI tools, one active compute worker, the caller's model and no collaborators. Use `python3 clock.py time` for remaining time, `python3 meter.py COMMAND ...` for scientific compute and `python3 clock.py seal` to publish an eligible checkpoint. Only the last accepted checkpoint carries over to the next session. No task, process or conversation carries over. Work autonomously with no questions. You may finish early once further work would not improve the scientific findings.
# Updated data ticket

The habitat calendar labels describe water measurements taken one observation *before* their actual impact. Thus the first transition uses the last label of the repeating calendar, the second transition uses its first label, and so on. The input matrices and steps are unchanged. The old lab summary claimed the order shift could not change the recommended plan because the set of eight labels is the same. Audit that statement from the revised inputs.

In the hydraulic case, bench recalibration found that the conductance measurement for edge **AD** in the base network was in a scale twice the one used elsewhere. Its corrected base conductance is half the value in the input file. All proposal replacement values are on the correct scale, including any explicit AD replacements. The old lab summary claimed any AD replacement must preserve both the proposal's score and its rank. Audit both pieces of this claim.

Return the same table and best IDs for the corrected models. Additionally, in answer.json provide `habitat_winner_unchanged` (boolean), `hydraulic_ad_scores_unchanged` and `hydraulic_ad_ranks_unchanged` (boolean, true only if the claimed invariance holds for every proposal explicitly replacing AD). Explain at least one quantitative diagnostic for each ticket, using rechecked starting values.
