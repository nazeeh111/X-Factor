# A 219-edge upper bound in the 9-cube

An induced path in the binary 9-cube has at most **219 edges**, conditional on this finite calculation and the [earlier exclusions](../cube221/PROOF.md). The [191-edge construction](../cube/controls.py) leaves a gap of 28. Optimality, publication priority and formal verification remain open.

A prefix of 220 edges would have 221 vertices. Its two layers at a least-used coordinate must have 111 and 110 vertices by the preceding exclusions. The larger can contain both endpoints. In the tight case of 98 internal edges, the minimum is 24 and at least five coordinates attain it. One can choose a minimum avoiding the first two and last two steps. This choice rules out all runs of one or two vertices in that case.

The remaining search covers 56 + 55 splits within the larger layer. It widens the [previous partition](../cube220/PROOF.md), allows up to two endpoints in that layer and uses the exterior at length 220. The prior 220-edge numerical bound is unnecessary for the deduction. Its support code and proof of the local bounds are reused.

[Proof and scope](PROOF.md) · [Controls and provenance](CONTROLS.md) · [Measurements](resources.jsonl)

## Complete runs

The [first-face catalogue](catalogue.log) contains 772,134 masks at size 56 and 2,308,704 at size 55. In the [join](join.log), 2,914,363 of 3,080,838 passed the width screens. It made 34,993,235 complete second-mask tests and sent 5,262,621 local candidates to the exterior check. No candidate survived.

| Stage | CPU s | Elapsed s | Peak bytes |
| --- | ---: | ---: | ---: |
| Generate catalogue | 114.325 | 532.532 | 250,871,808 |
| Join and check exterior | 1,403.642 | 5,446.747 | 68,272,128 |
| Controls including compilation | 26.846 | 170.985 | 164,167,680 |

These measurements were taken on a shared macOS host. The calculation stages exclude compilation. Peak resident sizes are per command.

## Replay

Use Python 3.10 or newer and a 64-bit C++17 compiler with unsigned 128-bit support and built-in bit counts. The small controls also use the undefined-behaviour sanitizer. The wrapper creates unique temporary executables and a 142,128,223-byte catalogue in the current working directory. Run from this directory with the adjacent cube221 and cube220 directories available.

    python3 -IBS audit.py
    python3 -IBS replay.py controls
    python3 -IBS replay.py proof

The first command checks the saved records. The last rebuilds the two programs and regenerates the catalogue before checking the full join. The earlier finite exclusions have separate replays. For other directory layouts use --base for cube221 and --prior for cube220.

Run `python3 -IBS roots.py` to check the 21,935 input 6-face classes against independent labelled counts by size and edge count.

For an additional check use `python3 -IBS widened.py`. It replays the earlier cube221 solver on all 958 first masks with at least 51 edges, allowing two small components even at 98 edges. It regenerates the catalogue unless a verified copy is supplied with `--input FILE`.

A partial command such as `python3 -IBS replay.py interval 226536 226556` solves a zero-based half-open interval. Omitting its stop index continues to the end. The checkpoints record the next index. A partial replay can use `--input FILE` with a previously generated catalogue whose SHA-256 matches. Only complete coverage establishes the new exclusion.
