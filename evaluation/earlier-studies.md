# Earlier matched studies

## Research quality

**Both workflows earned full marks. Direct research finished sooner in both comparisons.**

| Matched comparison | Direct research | X Factor |
|---|---:|---:|
| Three tasks across estimation and scheduling | 30/30 · 89.6 s | 30/30 · 227.7 s |
| Fresh diagnostic-policy problem | 10/10 · ≈152 s | 10/10 · ≈208 s |

Each comparison used the same model and time allowance for both workflows. Neither required user intervention. For the three-task set, timing ran from work-directory creation to report writing. For the later problem, timing was researcher-reported. Both comparisons reached the scoring ceiling. A frontier research advantage remains unmeasured. [Three-task engine](https://github.com/nazeeh111/X-Factor/commit/ea549557f652dd57b7d2c7dff15b60c6b0f0c7c7) · [Diagnostic problem, reports, blind grades and replay](diagnostic-policy/README.md)

<details>
<summary>Task results, grading design and independent checks</summary>

| Task | Direct | X Factor | Independently checked result |
| --- | ---: | ---: | --- |
| Sensor offsets after one arbitrary error | 10/10 | 10/10 | Minimum cost 10, with three minimizers |
| Thermal identification | 10/10 | 10/10 | First sensor leaves a family of solutions. An additional reading at time 1 maximizes sensitivity to the unknown parameter. |
| Scheduling after an energy revelation | 10/10 | 10/10 | Adaptive guarantee 39, fixed guarantee 35, full-information optima 42 and 42 |

The custodian committed the prompts and rubric before revealing the tasks and withheld the answer key until both reports were committed. A separate model context graded the shuffled reports. The independent audit checked the derivations and the numerical results. Proof completeness required judgment. The published tasks now serve as regression fixtures. A new confirmatory comparison would need fresh tasks. [Prompts and rubric](bundle.json) · [Direct report](blinded/submission-1.md) · [X Factor report](blinded/submission-2.md) · [Assignment](assignment.json) · [Frozen grades](blinded-grades.json) · [Independent audit](review/fresh-reader-audit.md)

`python3 evaluation/score.py` checks the prereveal commitment and recomputes the numerical references. `python3 evaluation/review/independent_check.py` runs separately written calculations. These commands replay the scoring checks on saved reports. The original model runs and judgments are historical observations.

</details>

## Workflow reliability

When the driver was interrupted after the model returned an answer, it resumed without calling the model again. Changing a registered input withdrew the earlier verification. The **95 assertions across 65 CLI calls** test nine workflow behaviors with scripted fixtures. [Reliability tests and results](journeys/README.md)

Four large tool results previously consumed **942,279 bytes** in the next CLI packet. The same packet fell to **5,125 bytes** with observation previews. After four more rounds, the model retrieved the exact final 1,843 serialized characters of the oldest result. This measures packet bytes on one fixture. [Reproduce the measurement](journeys/observation_size.py)

## Prior finding recovery

In one controlled case, an investigation recovered an earlier checked finding after the previous run ended on a failed induction. The earlier engine missed it. The new question stayed open until the finding could be revalidated. [Before-and-after comparison](transfer/README.md)

## Learning evidence

The four schedules delivered explanations at the requested times. A native researcher also walked a simulated user through a counterexample. Understanding and retention in **human learners remain unmeasured**. [Read the actual exchange](../examples/learning-journey/README.md)

<details>
<summary>Reproduce a result from the repository root</summary>

**Answer grading** — expected totals are 30 for each workflow, 30 for the duplicate and 0 for the incorrect control.

```sh
python3 evaluation/score.py --grades evaluation/blinded-grades.json --duplicates submission-2 submission-3
```

**Workflow reliability** — use a fresh output directory. The published release passed 95/95 assertions.

```sh
python3 evaluation/journeys/replay.py --repo . --output evaluation/journeys/.work/replay-release --label release
```

**Prior finding recovery** — the finite finding should be present in the follow-up, which should still require its own intake.

```sh
python3 evaluation/transfer/replay.py
```

**Teaching schedule** — inspect milestone and recap counts for each mode.

```sh
python3 evaluation/journeys/timing.py --repo . --output evaluation/journeys/.work/replay-learning
```

</details>

## Frontier research

**Fresh open problems.** On a 37-bin convolution bound, direct research narrowly led both X Factor versions. On an order-23 Toeplitz matrix, all three reached the same determinant up to transposition. A later exact calculation excluded every other construction within seven diagonal changes of that witness. [Matched trials and certificates](search-decisions/README.md) · [Local exclusion](search-decisions/neighborhood/README.md)

**Resuming an open problem.** Three new investigators received that same matrix and exclusion. Direct research and both X Factor variants retained the incumbent. Their best alternatives were different encodings of the same archived matrix. The study led us to remove the automatic opening question and strengthen construction novelty review. [Continuation and replay](search-decisions/continuation/README.md)

**A verified advantage and a loss.** In five minutes, X Factor excluded deletions through radius 9 on the cube graph, direct through 8. Direct found a tighter weighted-packing bound, 3,234 against 3,353. Both produced a 51-comparator sorting network. [Three problems, budgets and exact checks](research-progress/README.md#five-minute-research-comparisons)

<details>
<summary>More matched frontier studies</summary>

- **Covering designs.** Direct and both X Factor releases retained 75 blocks. Their best 74-block attempts missed 108, 105 and 110 triples respectively. A valid design must miss zero. [Serial study and pilot](continuity/field/README.md)
- **Low-autocorrelation sequences.** Direct and Stack+ 01 retained the supplied energy of 578. X Factor missed its first submission and retained 578 in a supplementary run. [100-sign sequence](labs100/README.md)
- **Golomb rulers.** Both proved span 757 for the fixed-mark problem. Direct excluded a larger neighborhood around its incumbent. The unrestricted 29-mark problem stayed between 587 and 623. [Assumptions and proof](golomb-rulers/README.md)

</details>

## Scientific corrections and manuscripts

**Correcting results.** Both workflows scored 100/100 on two corrections. Direct finished in 78 and 64 seconds, X Factor in 110 and 134. Blind review still found notation errors. [Exact times and grading](revisions/README.md)

**Writing from evidence.** In an engineering revision, X Factor scored 12/12 and the pinned PaperOrchestra section writer 11/12. Their initial engineering and physics drafts tied. A second study held the prior draft fixed: direct writing scored 10/10, direct with an X Factor handoff 9/10 and the section writer with that handoff 10/10. These tests evaluate writing from supplied results. [Manuscript grades](manuscripts/README.md) · [Matched writer choice](manuscripts/writer-choice/README.md)
