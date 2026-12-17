# A nine-cube snake has at most 223 edges

Suppose there were a longer induced path. Take a prefix of 224 edges. A least-used coordinate accounts for at most 24 of them. Cutting there gives two induced linear forests in the 8-cube. At least one layer has 113 or more vertices. A one-vertex run internal to the path would immediately undo the crossing. A two-vertex internal run would make a chord across the cut. Consequently at most two components in the layer have just one or two vertices.

If the layer has v vertices, f internal edges, p global endpoints and k crossings, summing degrees gives 2f + k = 2v − p. Thus f ≥ v − 13. The following three finite exclusions give a contradiction in every possible larger layer.

| Vertices | Required internal edges | Maximum permitted by the search | Evidence |
| --- | ---: | ---: | --- |
| 113 | 100 | 99 | [New argument and search](REPORT.md) and [independent verification](review/REVIEW.md) |
| 114 | 101 | 100 | [Previous exclusion](../cube225/README.md) |
| ≥115 | ≥102 | 101 | [Original layered proof](../cube/README.md) |

This is an unrestricted, computer-assisted upper bound. The [191-edge construction](../cube/controls.py) still leaves a gap of 32. An independent derivation here means another investigator and code path on the same host. Both share the graph definition, the reduction and some earlier ingredients. Correct implementation and execution are assumptions. Neither program is a formal proof checked by a proof assistant.

## Reproduce

From the repository root with Python 3.10+, a C++17 compiler with unsigned 128-bit integers, and a writable temporary directory, run the small controls, then the two complete searches.

```sh
python3 -IBS evaluation/frontiers/cube223/replay.py controls
python3 -IBS evaluation/frontiers/cube223/replay.py both
```

Use `first` or `second` in place of `both` to run them separately. The first run recomputes the 113-vertex exclusion directly. The second regenerates and reads all eight catalogues. It verifies the recorded checksums on little-endian machines, then launches a fresh exhaustive traversal. The generated catalogues are temporary. The [earlier full replay](../replay.py) and [additional 114-vertex checks](../cube225/README.md) cover the other two premises.

| Search | First-layer masks | Final tests | Surviving counterexamples | CPU s | Elapsed s |
| --- | ---: | ---: | ---: | ---: | ---: |
| [First](full113.log) | 4,128,464 | 1,805,160 | 0 | 185.78 | 3,190.27 |
| [Independent](review/full113.log) | 4,507,843 | 695,409 | 0 | 160.85 | 4,685.84 |

Symmetry handling and filters differ, so the intermediate and final counts need not agree. The times cover one successful calculation each, including the [second catalogue generation](review/gen.log). The [first ledger](resources.jsonl) includes an unsuccessful eight-CPU-second pilot. The [second ledger](review/cost.jsonl) includes 250.42 CPU seconds on this exclusion with compilation, exploratory work and diagnostics. The proofs ran on a heavily shared machine.

## What this excludes and what failed

The same local lemma is **false on 112 vertices**. Start with the 5-cube path

```text
2 6 4 12 13 9 1 17 21 23 31 27 26 24
```

Swap bits 1 and 2, then flip bit 0, to obtain a disjoint second path. Put the first path at even-parity labels of three new coordinates and the second at odd labels. This gives eight induced paths with 14 vertices each, hence 104 edges. Removing one endpoint leaves a 111-vertex example with 103 edges. The [control](controls.py) checks every vertex and edge of both examples. An [independent attachment test](review/more/EXTENSION.md) bounds the opposite layer for the specific 112-vertex example by 91 vertices. The example breaks a local shortcut while leaving open a stronger argument about entire paths.

The supplied starting bound of 255 was obsolete. Earlier results imply [247](../../discovery-and-transfer/discovery/literature-bound.md) and a [later deduction](../cube/review/literature-244.md) gives 244. A [separate formal certificate](https://leapsinbounds.org/constants/snake-in-the-box-9/) gives 247. The earlier 227 and 225 calculations and a face restriction from [timed C1 work](../continuations/README.md) preceded this search. The 223 result is post-run research. It earns no retrospective trial credit. A December 12 literature and status check found no matching unrestricted bound. Publication priority and the exact maximum are unestablished.
