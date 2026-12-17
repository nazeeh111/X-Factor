# Thirty-two investigations at published limits

**Native use and AutoResearch each reached a verified milestone in six of six assignments. X Factor reached five of six**, as did the original software and the shorter instructions. The task order, checkpoints, methods, arm sizes and milestones were [fixed before assignment](protocol.md). Two blind readers per field agreed on the grade and central-error flag for all 64 observations. The same provider supplied investigators and reviewers. This is evidence from independent contexts and checks, with possible shared model errors.

## Which results survived review?

The links distinguish the original claims from deductions made later. All bounds below require the stated mathematical arguments. Running the checks verifies the computational portions. No search here establishes publication priority.

* **Mathematics.** [Current, paper 06](results/math/paper-06/report.md) showed that a narrower 343-term admissible tuple must replace **at least 30 entries** of the supplied record under every shift and reflection. This uses the reported completeness of the 16 optimal 342-tuples. [MathRSI, paper 21](results/math/paper-21/report.md) obtained **20** without that catalogue assumption. Neither improves the interval $2334\le H(343)\le2340$. The [later review](prior/math/REVIEW.md) derives an additional consequence for each listed row.
* **Physics.** [Current, paper 08](results/physics/paper-08/report.md) gives a criterion for strict thermal reversal with all triplet margins positive. At fixed hot inverse-temperature ratio $h$ and energy span $L$ there is such a system exactly when $((1-h)L-1)e^{-hL}>3$. This excludes $h\ge0.10$. It does not promise prescribed margins throughout the possible region. [AutoResearch, paper 06](results/physics/paper-06/report.md) separately supports $G<0.0097$ at span at most six and $m\ge0.001$. One decimal inequality after (12) is false. The [post-run check](prior/physics/REVIEW.md) obtains an upper bound of $0.521424p$ in place of $0.52p$, still below the required $0.9835p$. The main exclusion survives and the original text remains unchanged.
* **Engineering.** [Native, paper 06](results/engineering/paper-06/report.md), [Frozen, paper 15](results/engineering/paper-15/report.md) and [AutoResearch, paper 16](results/engineering/paper-16/report.md) independently excluded 49 and 50 vertices under the [four-port, three-hop model](engineering/question.md). Together with the earlier upper bound of 50 and supplied 41-vertex graph, this supports **41 to 48**. A qualifying upgrade to 42 must lose at least seven original links under every injection. These restrictions do not imply such an upgrade exists. [Later spectral and prior-work challenge](prior/engineering/REVIEW.md)

## What the workflow comparison tells us

| Workflow offered | Success by 900 s | Success at close | Top grade at close | Charged seconds per closing success | Charged child CPU seconds per closing success |
|---|---:|---:|---:|---:|---:|
| Current X Factor | 4/6 | 5/6 | 3 | 3,073.66 | 76.14 |
| Native | 5/6 | 6/6 | 4 | 2,609.23 | 25.98 |
| Original X Factor | 4/6 | 5/6 | 3 | 3,040.51 | 45.69 |
| Short instructions | 4/6 | 5/6 | 2 | 3,131.80 | 36.86 |
| AutoResearch | 5/6 | 6/6 | 4 | 2,572.78 | 26.50 |
| MathRSI, math only | 2/2 | 2/2 | 0 | 2,615.53 | 47.02 |

The costs include unsuccessful assignments. Current lost one engineering pair to Native and tied the other five. Its interrupted command was charged the full 240 CPU seconds. Restricting credit to signed finishes reverses that comparison. Native had usable saved evidence at two deadlines. The full registered comparison credits it. The results do not isolate model inference costs or justify a general ranking.

Only three trials recorded a ledger. The short skill saved 433 offered tokens per assignment and met the minimum scientific gate, with one fewer top grade. Both versions then passed [six fresh operating tests each](../../skill-transfer/README.md). The active installation now uses Short. In the tables Current always means the longer text at the registered revision. Repetition of a common implication counts once in the [secondary analysis](results.md#repeated-findings). At closure 29 of 32 assignments reached level 2 or higher. These public cases now serve as regression tests. Stronger future tests need a fresh question and a fresh seal.

[Every assignment and comparison](results.md) · [Timing, failures and limits](operation.md) · [Pretrial assessment](review/README.md) · [Milestones](assessment.md) · [Order and inputs](pins.json) · [Review seals](release.json)

## Replay or inspect a review

Use Python 3.10 or later from the repository root. The first two commands check the evidence and recompute the scoring without running an investigator's code. The third rebuilds one anonymous packet in a new directory.

```sh
B=evaluation/frontiers/limits
python3 -IBS "$B/replay.py"
python3 -IBS "$B/negative.py"
work="$(mktemp -d)"
python3 -IBS "$B/replay.py" --packet physics "$work/packet"
```

For a fresh technical replay, inspect the selected programs first. Some compile or run submitted code. Use an isolated scratch environment with C++17, ample time, no network and no private data. The reviewers' reports document the exact computations, successful and failed attempts and analytical limits.

| Packet name | First reading | Second reading |
|---|---|---|
| `math` | [Coverage and sieve checks](results/first/math/REVIEW.md) | [Different enumeration](results/second/math/REVIEW.md) |
| `physics` | [Intervals and proofs](results/first/physics/REVIEW.md) | [Independent bounds](results/second/physics/REVIEW.md) |
| `engineering` | [Graph and spectral tests](results/first/engineering/REVIEW.md) | [Second exclusion checks](results/second/engineering/REVIEW.md) |

```sh
review="$PWD/$B/results"
(cd "$work" && python3 -IBS "$review/first/physics/verify.py" "$work/packet")
(cd "$work" && python3 -IBS "$review/second/physics/verify.py" "$work/packet")
```

Use a different empty packet directory for each field. To check the two extra calculations from post-run review, use `(cd "$B/math" && python3 -IBS ../prior/math/compare.py)` and `python3 -IBS "$B/prior/physics/check.py"`.

## Run a control

Use a POSIX host with Python 3.10+ and C++17. From the repository root, display the registered order and stage the three native controls. These checks use no research model. They test the clock, isolation, changed inputs, the compiler and the difference between a complete submission and verified evidence.

```sh
B=evaluation/frontiers/limits
python3 -IBS "$B/bench.py"
python3 -IBS "$B/controls.py"
```

For all 16 task and workflow combinations, supply the paths to two complete X Factor checkouts, the [MathRSI checkout](https://github.com/lisresearchgroup/math-rsi/tree/8db0fda3c6357d7e6d132e1a67956b36a8d7ba2d) and a directory containing the [pinned AutoResearch files](../../discovery-and-transfer/baseline.json). In the latter directory put the upstream LICENSE at the root alongside the contents of `.agents/skills/autoresearch`. The two X Factor versions are pinned in the [protocol](protocol.md). The controller rejects different bytes.

```sh
python3 -IBS "$B/controls.py" --current "$CURRENT" --frozen "$FROZEN" --mathrsi "$MATHRSI" --auto "$AUTO"
```

The instruction comparison uses the same engine in both workflows. Their full skill files have 574 and 141 tokens respectively, including front matter and line breaks. The historical skill has 1,111. Counts use tiktoken 0.14.0, `o200k_base`, `encode_ordinary` on the UTF-8 file. A count measures the text supplied. It cannot establish what the model read or what the provider charged.

## Run one investigation

In an empty private store run `python3 -IBS "$B/bench.py" ID --store STORE --source SOURCE`. Supply the relevant method source above, using the same current revision for the shorter instructions. Omit `--source` for Native. Leave the observer running. After setup, deliver the [launch request](launch.txt) to a clean investigator, substituting the absolute path of `STORE/desks/ID` for the one placeholder. Keep the investigator away from the wider checkout, other runs and reviewer files. The per-run home for child tool caches is separate from the project being investigated. Direct shell access depends on investigator compliance. Deploy the observer and solver in separate access domains when stronger isolation is required.

For an interrupted observer use the same ID and store with `--recover`. The observer never restarts a clock. After an opened session it waits for the original limit before it can record an interruption. Keep those assignments and their costs. The two checkpoints are observations of a single investigation. Publishing the problems permits replay and makes them unsuitable for a new blind claim.
