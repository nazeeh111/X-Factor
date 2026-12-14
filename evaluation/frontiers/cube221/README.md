# A 221-edge upper bound in the 9-cube

Two implementations find that an induced path in the binary 9-cube has at most **221 edges**, conditional on the finite checks here and the three earlier size exclusions. The [191-edge construction](../cube/controls.py) leaves a gap of 30. This is a computer-assisted bound. Exact optimality, publication priority and formal verification remain open.

A longer path would have a prefix of 222 edges. Cutting it at a least-used coordinate gives at most 24 crossings. Its larger 8-cube layer has at least 112 vertices, at least its size minus 13 internal edges and at most two components of size one or two. The earlier exclusions cover [113 vertices](../cube223/REPORT.md), [114](../cube225/README.md) and [115 or more](../cube/README.md).

The remaining case, 112 vertices, admits a [104-edge local example](../cube223/README.md). This calculation asks whether such dense layers can occur inside an actual long path. It combines a weighted bound on sixteen five-dimensional faces with a necessary test for the opposite 8-cube layer. Both parts of the new search finished without a surviving candidate.

[Proof and scope](PROOF.md) · [Controls and previous sources](CONTROLS.md) · [Resource records](resources.jsonl)

## Independent calculation

A [second implementation](review/REVIEW.md) tested the same necessary condition using crossing labels, four-dimensional faces and a different upper bound on the size of the opposite layer. It retained 148,663 balanced first masks, excluded the unbalanced cases and obtained an upper bound of **108** on the opposite layer of each qualifying 112-vertex forest. The prefix would require 111. The programs share the path reduction and parts of the earlier low-dimensional enumeration. Both investigators used the same model family.

A [fresh replay](review/logs/replay-full.log) reproduced the counters and interval coverage. It used 926.86 process CPU seconds and 5,594.07 seconds of elapsed time on a shared host. To repeat it, run `python3 -B -S evaluation/frontiers/cube221/review/replay.py` from the repository root. Use `--mode recorded` for a check of the archived results or `--mode controls` for the smaller experiments. This check covers the 112-vertex case. The [220-edge candidate](../cube220/README.md) also needs a separate argument for two 111-vertex layers.

## Complete runs

| First 7-face size | Representatives | Passed width screens | Complete second-mask tests | Exterior tests | Survivors at 220–222 | CPU s | Elapsed s | Peak bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [56](balanced.log) | 172,476 | 145,007 | 4,982,861 | 136,633 | 0 | 376.800 | 1,487.187 | 251,641,856 |
| [57–64](large.log) | 3,123,513 | 2,980,136 | 1,047,960 | 0 + 0 | 0 | 373.638 | 2,901.731 | 182,009,856 |

The first row treats 112 vertices. The second tests 111 and 112 together, in that order in the exterior column. These counts include repeated candidates across batches. The earlier, smaller calculations are separate premises. The new verifier regenerated all its catalogues in each run. Elapsed times were measured on a shared machine, excluding compilation.

The exclusion at 112 uses a least-used global coordinate, a least-used split inside that layer, and a length floor of 220 edges. The additional calculation at 111 covers only inner splits with a side of size at least 57. A 56 + 55 split at 111 remains outside this result.

## Replay

Use Python 3.10 or newer and a 64-bit C++17 compiler with unsigned 128-bit support. The small controls also use the undefined-behaviour sanitizer. Run from this directory with permission to create temporary executables in the current working directory.

```sh
python3 -IBS audit.py
python3 -IBS replay.py controls
python3 -IBS replay.py proof
```

The audit checks the saved records and their digests. The last command performs both complete searches from source. The controls include a second computation of every weighted face entry, direct enumeration on small graphs, real subpaths and deliberate negative controls. They do not independently repeat the full 9-cube calculation.

For a single section use `balanced` or `large` in place of `proof`. An interrupted section prints a zero-based `next` index at every checkpoint. A command such as `python3 -IBS replay.py balanced 2048 4096` regenerates the catalogue and solves the half-open interval [2048,4096). Omitting the stop index continues to the end. Each partial run is labelled. Only complete coverage with no unresolved candidates establishes a section.

The archived runs used a copy of `join.hpp` with one extra trailing space on line 287 (SHA-256 `8b1aacd8e8cb7acc30b69b3185f1bb33699d5dbce19ec9f297e700b6150b85e8`). The source manifest covers the whitespace-cleaned file used for replay.

On macOS, running the review controls under the checkout passed the scientific tests and then failed during temporary-directory cleanup. The public launcher now uses the system temporary directory for default work. The [original launcher and manifest](https://github.com/nazeeh111/X-Factor/tree/181f51cc310e7b4d88a0e84a4d2799b6267b749b/evaluation/frontiers/cube221/review) preserve the exact version used for the full measurement. The recorded audit, fourteen mutation tests, source rebuilds and short controls passed with the revised launcher. The computational sources and recorded outputs are unchanged.
