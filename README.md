# X Factor

An autonomous research harness for problems that deserve a checkable answer. Give it a problem name, a paper URL, or your existing research objective. The model investigates prior work, chooses an approach, and keeps the evidence needed to verify or resume the result.

[Try it](#first-investigation) · [Worked investigations](#worked-investigations) · [Benchmark](evaluation/README.md) · [Engine guide](CLI.md)

[![X Factor keeps the original question in view as it moves from a focused test to wider exploration, returns to a checkable subclaim and verifies the evidence.](docs/media/framework.svg)](docs/design.md)

## First investigation

Clone this repository and open it as a project in a tool-capable coding agent. In a host supporting project skills, select **x-factor**, then enter your question. In an existing chat, explicitly ask it to **run the [X Factor skill](.agents/skills/x-factor/SKILL.md) on your objective**. The agent operates the research loop and returns a run directory, a result and its verification scope.

To check the installation from a terminal, use Python 3.10 or newer on macOS or Linux. This example replays a published representation of 42 with exact arithmetic. It requires no model or network access after cloning.

```sh
git clone https://github.com/nazeeh111/X-Factor.git
cd X-Factor
./research 'Represent 42 as a sum of three integer cubes.' --run research-runs/first
python3 xfactor.py report research-runs/first
```

Expect `verified` and the exact cube identity. New investigations use the active model and its authorized tools, or a model command of your choice. Use a fresh run directory for another question. [Native and command interfaces](CLI.md)


Stack+ users can stage the pinned skill, engine and examples together from the [Stack+ selection catalog](https://github.com/nazeeh111/Stack-Plus/blob/main/docs/stackplus-selections.md#run-an-x-factor-investigation).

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

On three privately authored, held-out research tasks, X Factor and a strong direct workflow both scored **30/30**. Both finished without user intervention. The measured work interval was **228 seconds with X Factor and 90 seconds with direct research**. The strongest demonstrated benefits were continuity and stale-evidence detection. The study offers no evidence of a general speedup or higher discovery rate. [Protocol, answers and independent scoring](evaluation/README.md)

Research status reflects the named sources and access date. Mathematical validity depends on the checker covering the original claim. A finite computation, a formal theorem and a priority search establish different things. The examples report their scope individually.

[CLI and recovery](CLI.md) · [Design and sources](docs/design.md) · [Report an issue](https://github.com/nazeeh111/X-Factor/issues) · [MIT license](LICENSE)
