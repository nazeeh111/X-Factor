# Checking a later source against a closed investigation

The six archived 9-cube upper bounds improved the supplied 255 by one or five edges. All six were already implied by the same published local data. A reviewer needed to derive the implication. A search for the number 247 alone would miss it.

| Investigators | Reported edge ceilings, blocks 1 and 2 | Gains against 255 | Gains against 247 |
|---|---|---|---|
| Direct | 250, 254 | +5, +1 | −3, −7 |
| X Factor | 254, 254 | +1, +1 | −7, −7 |
| AutoResearch | 250, 250 | +5, +5 | −3, −3 |

[Taylor, §5](https://arxiv.org/html/2609.27483v1#S5) gives the general bound used in the [brief](../discovery-and-transfer/discovery/packet/BRIEF.md). At dimension nine the value is $2^8-1$. [Orland et al., Appendix D](https://arxiv.org/html/2607.15270v3#A4.SS1) give a computer-assisted table for seven-dimensional induced linear forests. Its [247 consequence](../discovery-and-transfer/discovery/literature-bound.md) is the reference in this regression. The [244 argument](../frontiers/cube/review/literature-244.md) and subsequent [223 calculation](../frontiers/cube223/README.md) are separate work. Neither changes the historical objective or receives timed credit.

[The Lean replay](../frontiers/face-limits/README.md) checks 255 from the path definition and 247 and 244 given the numerical rows in the cited table. Raising the eighth entry by one makes the scalar implication fail. The shorter argument for 247 uses six fixed coordinate pairs. It leaves all recorded scores intact.

## Reproduce without network access

```sh
python3 -IBS evaluation/prior-credit/replay.py
```

This starts from the preserved submissions and [review receipts](../discovery-and-transfer/discovery/credit.py). It recreates a six-entry ledger with a checker matching the archived reviewed numbers, exhausts its budget and runs `research --trace` with and without [the later assessment](review.json). It verifies every comparison, the remaining budget and byte preservation of the saved files. The new ledger is a regression fixture. It does not represent an additional investigator or an independent proof of the historical results. No model or checker runs during the two traces.

For a separate project, replace the reference and scope with the actual dated source, hypotheses, units, derivation and matching metric. Then run `./research --trace RUN --against review.json`. A supplied implication is a report. Check its premises and the original evidence before drawing a scientific conclusion. [How comparisons work](../../CLI.md#trace-a-claim-and-test-a-correction)
