# <img src="docs/media/masthead.svg" width="960" alt="Z Factor">

**Z Factor is a research harness for coding agents.** Bring an open question and use your own model and tools. Keep the evidence, failed attempts, and remaining budget in a local run. When an input changes, recheck the conclusions that depended on it.

## Start in your project

Open your project in a coding agent that can read files and run commands, such as Codex, OpenCode or Claude Code. Paste this into the chat.

```text
Install Z Factor in this project from https://github.com/nazeeh111/Z-Factor.
Check that I can start and resume a question without spending a research round.
```

Attach a paper and ask, “Can you reproduce Figure 2 from the parameters in the caption?” For a longer investigation, ask the agent to **keep a research run**. Return with new measurements to see which conclusions change.

[Project setup](docs/connect.md#set-up-z-factor-in-a-project) · [Resume from notes](docs/connect.md#continue-work-already-in-progress) · [Connect a model command](docs/connect.md#run-a-model-command)

For a quick offline check, [replay a proof](#replay-a-checked-result) in two rounds or [reproduce the five-level thermal result](evaluation/frontiers/thermal-limits/README.md#reproduce).

## What has been checked?

We tested the framework under its earlier name, X Factor. In [32 timed investigations](evaluation/frontiers/limits/README.md), two readers per field checked progress at 15 and 45 minutes. Native use and AutoResearch reached a verified milestone in 6 of 6 assignments each. Both X Factor versions and the shorter skill reached 5 of 6 each. MathRSI reached 2 of 2 on mathematics alone. There were only two repeats per question. Most investigators worked directly, so this tests the workflows offered to the model. [All trials and costs](evaluation/frontiers/limits/results.md) · [Why the skill is shorter](evaluation/skill-transfer/README.md)

| Research question | Result and limit |
|---|---|
| How much must a narrower 343-term admissible tuple change? | [At least 30 entries](evaluation/frontiers/limits/results/math/paper-06/report.md) of the supplied record, assuming the published 342-term catalogue is complete. The [prior-work review](evaluation/frontiers/limits/prior/math/REVIEW.md) explains the weaker bound without that premise. |
| Can a four-state system reverse its thermal relaxation when every triplet test fails? | [An exact boundary](evaluation/frontiers/limits/results/physics/paper-08/report.md) relates energy span to preparation temperature for strict reversal. A [separate check](evaluation/frontiers/limits/prior/physics/REVIEW.md) covers prescribed margins and corrects a decimal inequality. |
| How many endpoints can four ports serve in three hops? | Three arguments across the comparison support [41 to 48 vertices](evaluation/frontiers/limits/prior/engineering/REVIEW.md). Whether 42 is attainable remains open. |

These are findings across several workflows. Publication priority remains unverified. The [research archive](evaluation/README.md) separates trial results, earlier implications and later work.

### What we found after the trials

- At hot and cold inverse-temperature ratios 0.10 and 0.15, a [five-level thermal system](evaluation/frontiers/thermal-limits/README.md) achieves a **1.47% gain** in slow-mode amplitude under strict triplet failure. The four-level argument excludes positive gain at that hot ratio. The exact witness can be checked, registered and exported offline.
- For a [network with four ports per node and a three-hop limit](evaluation/frontiers/network48/README.md), a computer-assisted argument lowers the upper bound from 48 to **47 nodes**. A second search independently excludes 48. The best checked construction has 41. Both searches rely on the written graph reductions.

### Earlier results and follow-up proofs

- **Paths in a 9-cube.** The best timed proof improved 255 to 250. A [prior table already implies 247](evaluation/prior-credit/README.md), so this earned no discovery credit. [Lean checks the 247 deduction and a later 244 argument](evaluation/frontiers/face-limits/README.md). Two later searches support **at most 219 edges** under the earlier forest bounds. They share lower-dimensional code. [First search](evaluation/frontiers/cube219/README.md) · [Second implementation](evaluation/frontiers/prefix/README.md) · [Fresh Linux replay](https://github.com/nazeeh111/Z-Factor/actions/runs/49442522261/job/152195292086)
- **Numerical semigroups.** With four left primitives $m,m+1,a,b$, the Eliahou number is nonnegative for [every residue through depth 24](evaluation/frontiers/depth/README.md). The proof characterizes equality. A [separate criterion at any depth](evaluation/frontiers/depth/review/PATHS.md) needs an additional hypothesis. The unrestricted case remains open.
- **Ta32 scheduling.** A shorter schedule must change [at least 14 machine orders](evaluation/frontiers/ta32/README.md) and [reverse at least 38 pairs](evaluation/frontiers/movement/37.md). The optimal length remains between 1774 and 1783.
- **Reproducing a paper.** The [three-state cooling example](evaluation/frontiers/physics/README.md) reproduces near time 8.4317. Its printed heating parameters give no strict reversal under the specified divergences. [Four-page note](evaluation/frontiers/physics/mpemba.pdf) · [Rounding analysis](evaluation/frontiers/power/README.md)
- **A negative result.** [Reducing information sharing between color channels](evaluation/into-the-unknown/README.md) cost 8.5–25.1 times the training CPU of ordinary consensus, including diagnostic work. The two unused draws split on training and test losses.

## Continue after a correction

These commands use a standalone checkout. From an installed project, run `./.z-factor/engine/research` in place of `./research`.

```sh
./research --progress
./research --recall RUN --find "sensor offset"
./research --trace RUN --impact
./research --retest RUN --claims
./research --resume RUN
```

Replace `RUN` with a local run directory. Use your own search terms to find shared records containing every word, then inspect the supporting evidence and assumptions. [When literal search helped](evaluation/recall/interference/README.md) The impact view shows what changed and which premises lost support. Retest uses the configured verifier. The claims view returns the current statements with their assumptions and sources. [Compare reuse and a fresh start on three new problems](evaluation/repair-transfer/README.md) Review that command and its inputs before using it on another person's run. For an interpretation or assumption that changed, attach a note with `--resume RUN --context "…"`. [Register inputs, earlier premises and prior bounds](CLI.md#trace-a-claim-and-test-a-correction)

## Replay a checked result

Try a small complete investigation offline. From the repository root on a POSIX system with Python 3.10 or later, run the bundled scripted example.

```sh
python3 -S examples/plug-in/test.py
```

<img src="docs/media/route-certificate.svg" width="470" alt="The route S to A to B to T costs 2 + 1 + 4. Other edges are S to B for 4, B to A for 1 and A to T for 6.">

The solver finds a route costing **7**. A separate checker labels S, A, B and T with 0, 2, 3 and 7. Every edge costs at least the increase in its label, so every route from S to T costs at least 7. The replay also rejects a route costing 8 claimed as optimal and a certificate submitted for a changed question. [Inspect the checker](examples/plug-in/check.py) · [Use your own problem](examples/plug-in/README.md)

[Research archive](evaluation/README.md) · [Export a checked finding](docs/passes.md#reproduce-a-checked-certificate-on-another-machine) · [Prepare a paper](docs/paper.md) · [CLI reference](CLI.md) · [MIT license](LICENSE)
