# X Factor

X Factor is a research harness for tool-capable coding agents. Give it a problem, a paper URL, or a research objective. It checks prior work, tests approaches, and leaves a research record you can verify or resume.

[Start an investigation](#start-an-investigation) · [Try the plug-in example](examples/plug-in/README.md) · [See the evidence](#evidence-and-limitations)

[![Illustrative investigation trace. One branch ends at a failed test. Another yields a candidate for an independent check. The original question stays in view.](docs/media/framework.svg)](docs/design.md)

## Start an investigation

Clone [X Factor](https://github.com/nazeeh111/X-Factor), open it as a project in your coding agent, and select the [x-factor project skill](.agents/skills/x-factor/SKILL.md). Give it your objective. At the start, it asks once when you want to learn. You can also give your preference in the same sentence as the objective. [See a complete learning journey](examples/learning-journey/README.md)

- **Run hands-off** (`off`). Return the result, evidence, and remaining questions.
- **Follow along** (`throughout`). Explain decisions and findings at checkpoints.
- **Learn at the end** (`end`). Walk through the result after the investigation.
- **Do both** (`both`). Explain checkpoints and give a final walkthrough.

In an existing chat, you can ask the agent to run the x-factor skill on your objective and say, for example, “run hands-off and teach me at the end.” Each mode uses the same research objective. [Stack+ selection instructions](https://github.com/nazeeh111/Stack-Plus/blob/main/docs/stackplus-selections.md#run-an-x-factor-investigation)

For native CLI use, pass the same mode to the research command. The host model handles the research packets. [CLI and recovery](CLI.md)

```sh
./research --native --goal-file objective.md --run research-runs/problem --learning end
```

<details>
<summary>Replay an offline verification</summary>

Use Python 3.10 or newer on macOS or Linux. This run checks a published representation of 42 with exact arithmetic. Expect `verified` and the cube identity.

```sh
git clone https://github.com/nazeeh111/X-Factor.git
cd X-Factor
./research 'Represent 42 as a sum of three integer cubes.' --run research-runs/first
python3 xfactor.py report research-runs/first
```

</details>

### Read the investigation

Export a local notebook with `python3 integrations/notebook.py RUN --output notebook.html`. Open it to follow a decision back to its evidence, inspect failed attempts, or reveal a learning exercise. The file works offline and stays on your computer until you choose to share it. [Example notebook and field test](examples/learning-journey/README.md)

## How it chooses the next step

| When the evidence shows… | The model’s next action |
|---|---|
| A published result may already answer the question | Check the precise statement, reproduce the decisive argument or certificate, and credit its authors. |
| A tractable proof obligation or experiment | Work in the focused pathway and run the cheapest test that distinguishes the alternatives. |
| A structural obstacle to the full claim | Switch to moonshot research. Record the obstacle, compare different approaches and preserve the most useful failed attempts. |
| A moonshot produces a falsifiable subclaim | Switch back to focused work on that subclaim. The original objective and its quantifiers stay in the run. |
| A candidate might be new | Refresh the literature, problem status and overlapping public investigations for that precise claim. Report remaining uncertainty. |

A single model can run both pathways. A second perspective earns its place when it can distinguish competing explanations, check assumptions or independently verify evidence. Long runs resume from checkpoints and can extend the same investigation with a concrete next test. [Research behind these choices](docs/design.md)

## Worked investigations

- **Established result.** Lean checks why either pair of missing opposite corners prevents a domino tiling. Changing the missing corners can make the assertion false. [Theorem and replay](examples/chessboard/README.md)
- **Frontier result.** An Erdős–Straus investigation checked a restricted search over 179,468 primes below 100 million. The general conjecture remains open. [Finite claim, prior work and replay](examples/erdos-straus/README.md)
- **Live research.** Follow a five-round trace from prior-work search through a change of strategy to a second overlap check. The record shows why a checked subclaim can coexist with an unresolved original objective. [Dated investigation and replay](examples/live-review/README.md)
- **Learning and proof refinement.** Ask for intuition, hints or a worked answer at your own pace. Ask for a simpler proof to compare a companion argument under the same theorem and independent checker. The original research record is preserved. [Worked teaching and proof passes](examples/passes/README.md)

## Evidence and limitations

[Journey benchmark](evaluation/journeys/README.md) · [Research quality benchmark](evaluation/README.md) · [Prior finding recovery](evaluation/transfer/README.md)

On three privately authored, held-out research tasks, X Factor and a strong direct workflow both scored **30/30**. Both finished without user intervention. The measured work interval was **228 seconds with X Factor and 90 seconds with direct research**. The strongest demonstrated benefits were continuity and stale-evidence detection. The study offers no evidence of a general speedup or higher discovery rate. [Protocol, answers and independent scoring](evaluation/README.md)

Research status reflects the named sources and access date. Mathematical validity depends on the checker covering the original claim. A finite computation, a formal theorem and a priority search establish different things. The examples report their scope individually.

[CLI and recovery](CLI.md) · [Design and sources](docs/design.md) · [Report an issue](https://github.com/nazeeh111/X-Factor/issues) · [MIT license](LICENSE)
