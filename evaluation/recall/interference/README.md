# Finding the right evidence under a shared limit

**Keep literal search available.** Under identical rankings, investigators who could search by words solved 102 of 128 requests. Those who could only open or request ranked records solved 68. The first group used 222 charged evidence tokens per correct answer against 346. Both keys and the [independent count](review/scoring/review.md) agree. Access to the operation and the explanation of it changed together.

**X Factor did not lead this comparison.** The pinned offline SoMem index gave 116 full answers. Direct access, including the same literal search, gave 114 and the lowest charged evidence cost per full answer. The ranking comparison tests an option on these materials. It cannot rank entire agent systems.

[All scores and costs](results.md) · [Eight requests per session](outcomes.csv) · [96 session records](sessions.json) · [Registered rule](protocol.md) · [Independent interpretation checks](review/challenge/challenge.md)

## What the investigator had to do

An independent author provided 100 exact calculations from 20 constructed research histories. Users of the evidence could see 80 shared assessments. Each investigator received eight questions, grouped titles, an evidence allowance of 1,536 o200k_base tokens, 30 child CPU seconds and 360 elapsed seconds. Records had overlapping wording, conditions, corrections and withdrawals. Investigators could choose how to use the tools. Each positive answer required the exact rational value and the complete set of relevant references, received on time. Sixteen of the 64 questions lacked sufficient shared evidence.

There were six conditions and two blocks with changed identifiers and reversed record order. Direct had no recommendations. Frozen and Automatic used two earlier X Factor readers. Ranked used the [ranked browser at 87d45a2](https://github.com/nazeeh111/X-Factor/tree/87d45a2acb73c170aa70d2e3e39dcf9f245c5106). All four and the [SoMem BM25 component](https://github.com/Qi202/SoMem/tree/8846a91616e55c382e91c2887ab402b4cfd5c6f6) had literal search. Ranking only removed that operation from Ranked. A record was charged every time it was delivered. The experiment used fresh default model sessions. Provider build, internal inference, billing and human effort were unavailable.

| Condition | Correct / 128 | Positive / 96 | Null / 32 | Valid sessions / 16 | Charged evidence tokens per correct answer |
|---|---:|---:|---:|---:|---:|
| SoMem | 116 | 87 | 29 | 15 | 193.31 |
| Direct | 114 | 82 | 32 | 16 | 191.24 |
| Ranked | 102 | 71 | 31 | 14 | 221.96 |
| Automatic | 96 | 69 | 27 | 13 | 243.66 |
| Frozen | 95 | 65 | 30 | 14 | 233.91 |
| Ranking only | 68 | 45 | 23 | 13 | 345.60 |

The primary pairing gave 43 wins, 76 ties and 9 losses for Ranked. Three contested interpretations, all together, reduce its advantage to 96 versus 70. Each session or field removal retained the decision. Shared cases, repeated questions and highly variable machine load preclude treating 128 answers as independent trials.

## Where the losses came from

Of 576 positive requests, 139 lacked at least one delivered source. Another 18 had the sources but belonged to failed windows. **All 419 remaining requests were solved.** All non-null submitted answers were correct. A silent null strategy could get 32 points per condition. Four absences were recognizable from the title list. Correct abstentions alone give weak evidence of sound reasoning.

Nine sessions expired. A [host restart](interruption.md) lost one open session and one assignment without a start receipt. They receive zero credit and full charges. Assignment attempts 5 and 10 also encountered capacity waits before a participant was assigned. No assigned participant was replaced. All observed start times followed the registered order.

Only 6 of 15 sessions finished before the restart. All 79 assigned afterward finished. Restricting to the eight complete matched groups after restart leaves Ranked at 59/64 and Ranking only at 44/64. Restricting just this pair of methods to their eleven jointly completed sessions gives 83/88 and 60/88. Correct nulls tie there. The null advantage in the full comparison reflects lost sessions and could disappear on a different host.

## Replay

From a full checkout with Python 3.10 or later, run the following commands. No model credentials or investigator programs are needed. The last program reconstructs every input handed to the independent referee and compares its complete recalculation, including forty negative and boundary controls. Archived investigator code in the wire log is data. The input lines for the 96 desks are reconstructed on demand.

```sh
C=evaluation/recall/interference
python3 -IBS "$C/cases/controls.py"
python3 -IBS "$C/report.py"
python3 -IBS "$C/preflight.py"
python3 -IBS "$C/referee.py"
```

[Instrument and cost reconstruction](implementation.md) covers the separate preflight and index checks. To recount visible strings use `python3 -B "$C/report.py" --tokens` in an environment with tiktoken and the o200k_base data. The record prices are a separate input. [Recorded prices](measurements/prices.json) · [Panel clocks](measurements/first.cost.json) · [Independent program](review/scoring/check.py)

The integrity checks bind the recorded evidence. They cannot establish total host isolation, code or model behavior outside the instrument, the time spent thinking or publication novelty. The [preceding 767/768 case](../application/README.md) remains available for regression.
