# A 220-edge upper bound in the 9-cube

An induced path in the binary 9-cube has at most **220 edges**, conditional on the finite checks here and the [preceding exclusions](../cube221/PROOF.md). The [191-edge construction](../cube/controls.py) leaves a gap of 29 edges. The result is computer-assisted. Optimality, publication priority and formal verification remain open.

Take a prefix of 221 edges. At a least-used coordinate the previous exclusions force both layers to have exactly 111 vertices. Select one containing at most one endpoint. This gives at least 99 internal edges and at most one component of size one or two. The previous calculation covered every least inner split having a side of size at least 57. The remaining 56 + 55 case is excluded here by combining the two possible orientations, local estimates on parallel faces and a necessary condition on the opposite layer.

[Proof](PROOF.md) · [Checks and provenance](CONTROLS.md) · [Measurements](resources.jsonl)

## Complete computation

The [catalogue](catalogue.log) generated 362,195 first masks at size 56 and 2,308,704 at size 55. In the [join](join.log), 2,267,661 of 2,670,899 passed the width screens. The program made 6,415,715 complete second-mask tests, sent 676,064 local candidates to the exterior check and reported 0, 0, 0 survivors at thresholds 220, 221 and 222 respectively. This proof uses the count at 221. A 220-edge prefix could put both endpoints in its larger layer, outside the chosen endpoint restriction.

| Stage | CPU s | Elapsed s | Peak bytes |
| --- | ---: | ---: | ---: |
| Generate catalogue | 100.878 | 667.914 | 235,782,144 |
| Join and check exterior | 674.807 | 4,410.459 | 65,454,080 |
| Controls including compilation | 25.109 | 133.130 | 174,833,664 |

These are measurements on a shared macOS host. The first two rows exclude compilation. Peak usage is recorded separately per command.

A [Linux rerun](https://github.com/nazeeh111/X-Factor/actions/runs/49258172482/job/151545078285) regenerated the catalogue and reproduced the counts. The full join used 472.615 process CPU seconds. This was the same implementation on another platform. A separate [112-vertex calculation](../cube221/review/REVIEW.md) checks an earlier premise. The 111-vertex exclusion still needs a second implementation.

## Replay

Use Python 3.10 or newer, GCC or Clang with C++17 and unsigned 128-bit support, and the undefined-behaviour sanitizer for the small controls. Run from this directory with permission to create temporary executables and a 123,155,400-byte catalogue. The wrapper verifies the source headers in the adjacent cube221 directory. Use the --base option if it is elsewhere.

    python3 -IBS audit.py
    python3 -IBS replay.py controls
    python3 -IBS replay.py proof

The first command checks saved records and negative controls. The last command regenerates the catalogue, verifies its SHA-256 and runs the complete join. The previous finite exclusions are separate premises with their own replays.

For a partial run use `python3 -IBS replay.py interval 98200 98220`. Indices start at zero and the upper limit is exclusive. Omitting the upper limit continues through the last row. The checkpoints in the join give the next index. A partial replay can reuse a catalogue produced by the same source by adding `--input FILE`. The digest must match. Only the full calculation establishes the exclusion.
