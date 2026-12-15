# New problems at published limits

Three open questions replace earlier cases that nearly every investigator could answer. The older tasks remain available for comparisons across releases. Each new question states the starting results and the exact milestones recognized by an independent reviewer.

| Starting point | Question |
|---|---|
| [A 343-term admissible tuple](math/question.md) | Can a narrower tuple differ from the supplied example in only a few places? Can either bound on H(343) be improved? |
| [Thermal reversal in four states](physics/question.md) | Can reversal survive a smaller energy range or a hotter preparation closer to bath temperature when each three-level test fails? |
| [A three-hop network](engineering/question.md) | Can a larger network meet the same port and path limits? How much of one installation would have to change? |

[What the specialists ruled out before assignment](review/README.md) · [Protocol](protocol.md) · [Assessment](assessment.md) · [Order, versions and digests](pins.json)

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
