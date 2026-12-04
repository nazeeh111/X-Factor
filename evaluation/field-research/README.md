# Field investigations

These studies started from a problem name or source URL. Each directory includes the original scope, source attribution, replay instructions, and the limits of the finding.

| Starting point | Independently checked outcome |
|---|---|
| [Markovian Mpemba relaxation](three-state-relaxation/README.md) | An exact three-state crossing and a separate numerical replication of a published figure. The printed parameters give a turning point near 0.40095 versus the paper's approximately 0.418. Parameter rounding remains a possible explanation. |
| [Open Quantum Problems O12](triplet-reduction/README.md) | Exact arithmetic confirmed a previously published four-state counterexample to the finite-temperature triplet implication. The Omega Institute and Samuil Petkov supplied the prior constructions. |
| [Taillard ta32js job shop](ta32/README.md) | The published schedule of length 1783 is feasible. Independent checks exclude improvements that reorder any one machine alone. Six of 105 two-machine choices survive a necessary test. The unrestricted interval remains 1774–1783. |

Replay all three studies from the repository root with Python 3.10 or later.

```sh
python3 -B -S evaluation/field-research/replay.py
```

The offline replay runs the original and independent checks, including the published physics benchmark, both triplet witnesses, and the full Ta32 two-swap search. It reports the failing check and its error if a replay fails.

The physics paper is available as [PDF](three-state-relaxation/mpemba-research-note.pdf) and [LaTeX](three-state-relaxation/mpemba-research-note.tex). The formalization cited for O12 was inspected in source form. The independent local checks used rational arithmetic; no local Lean replay of that upstream formalization is claimed.
