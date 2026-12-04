# Calibration Restart Benchmark

Can a model recover the right scientific decision when new measurements invalidate part of a previous investigation? Four concealed episodes tested that question. **Both workflows found and certified all four optima.** Direct research won the original time comparison. Each workflow was faster once in the confirmation.

| Time to a valid certificate | Direct | X Factor |
| --- | ---: | ---: |
| Alder · original | **32.7 s** | 34.9 s |
| Birch · original | **29.3 s** | 42.6 s |
| Cedar · confirmation | **23.1 s** | 29.4 s |
| Linden · confirmation | 24.0 s | **20.8 s** |

The winning model had to fit all seven thermal-probe sweeps, attain the stated worst-case loss, and have a certificate excluding each of eleven alternatives. Changing the data changed the scientific optimum. The evaluator recomputes integer losses and independently checks every submitted witness.

## What changed between phases

In the original pair, both investigators had the raw observations, previous calibration receipts, native checkpoint and public checker. Direct research derived an efficient search itself. It used 61.9 seconds in total against X Factor’s 77.5, meeting the registered threshold of a faster result on both and at least 20% less aggregate time.

For confirmation, both sides received the same callable interval bounds, exact loss evaluator and certificate writer. Preparing and checking this shared adapter took 118 seconds outside the trials. X Factor also had an optional, domain-independent solver for finite minimax decisions. On Linden, it certified the answer with seven logged adapter calls against direct research’s ten. On Cedar, its first export used an obsolete bound and it repeated ten calls, logging twenty against direct research’s nine. The released solver now exposes the currently certified endpoints. On a post-study replay of the Cedar failure, the same separate writer produced an incomplete certificate with the frozen solver and a valid certificate with the fix. The corrected run used ten exact calls and the writer needed zero additional measurements. The table retains the frozen candidate’s original performance. [Solver contract](../../docs/minimax.md) · [Regression tests](../../tests/test_minimax.py)

## Controls and scope

Each 90-second window used the same model and reasoning setting (GPT-6.2-sol, high), one computational worker, no network and no human scientific decisions. Arms ran serially with counterbalanced order. Investigators could use their own algorithms. A separate monitor sealed the first passing answer. Independent grading used opaque submission IDs. Logged adapter calls omit custom calculations. The shared adapter changed between phases, so compare within a phase.

The strongest preset win required two correct answers against zero, or a twofold speedup on each case. Neither workflow met it. This small synthetic benchmark measures certified recovery after changed evidence. Discovery rates on genuinely open problems remain unknown. The baselines, freeze points and scored files are available for inspection. [Original protocol](protocol.json) · [Confirmation protocol](confirmation-protocol.json) · [Original candidate](https://github.com/nazeeh111/X-Factor/commit/5be0d7ea53a18039469e408f0b8c90519d97bd49) · [Confirmation candidate](https://github.com/nazeeh111/X-Factor/commit/9f553b909c9f7daca54b6d115cc44ff99eda1d4a)

## Replay

From the repository root, run the following command with Python 3.10 or later. It verifies all packet and submission hashes, recomputes the optima, checks the certificates and scores the recorded windows. Timing a fresh model requires running new trials.

```sh
python3 -B -S evaluation/restart-benchmark/replay.py
```

[Prepare a local research desk](portable.md) · [Exact scores and wall times](results.json) · [Independent scientific referee](referee.py)
