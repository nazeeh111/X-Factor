# Recheck command timing

A local offline test compares released X Factor at
`c8e2690047cec8228b8336cf7d9ef939e44b8c0c` with the development
implementation of `recheck RUN --config FILE`. Both use the ordinary
native research frontend, the same Python interpreter, and the same
independent checker.

| Measured interval | Released commands | Combined commands | Released median | Combined median | Paired median saving |
|---|---:|---:|---:|---:|---:|
| Install configuration and recheck the saved certificate | 2 | 1 | 130.21 ms | 73.37 ms | 56.85 ms |
| Continue through a fresh request and corrected certificate | 4 | 3 | 260.80 ms | 195.00 ms | 65.53 ms |

The first timed interval runs `equip` followed by `recheck` on the
release and `recheck --config` on the development implementation. The
second interval includes those operations, `next`, and `submit`. Each
pair begins from a fresh native run. The synthetic source records 42, which
the original checker verifies. The source is then edited to 43 before
native resume. The replacement checker applies the same rule, refusing the
saved 42 certificate and accepting the corrected 43 certificate. Both paths
check claim scope, the original objective, tracked evidence, the corrected
request ID, and the attempt budget.

The local run alternated path order across 20 measured pairs after one warmup
pair. Timing uses the monotonic wall clock and includes CLI startup, state I/O,
and verifier calls. The paired saving is the median of the within-pair
differences. The original output preserved aggregate measurements only.
This test measures local CLI overhead. It uses a scripted native response and
does not measure model inference or human-facing publication time.
[Recorded timing summary](recorded-results.json)

From the repository root, run the default 20-pair comparison or a one-pair
smoke check. Git history must include the reference revision. The harness
uses Python 3.10+, Git, and tar, and keeps temporary fixtures under the
ignored test run directory.

```sh
python3 -B -S evaluation/performance/recheck/replay.py
python3 -B -S evaluation/performance/recheck/replay.py --pairs 1
```
