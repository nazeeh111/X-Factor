# Direct research and X Factor on two open problems

Direct research produced the smallest convolution bound by less than two ten-billionths. On the matrix problem, the three submitted matrices were identical up to transposition. The revised loop retained better earlier witnesses in a controlled test, but it did not beat direct research on either scientific endpoint.

## Matched results

| Workflow | 37-bin upper bound ↓ |
| --- | ---: |
| Direct research | 1.5223530023866 |
| Released X Factor | 1.5223530024688 |
| Revised X Factor | 1.5223530025785 |

The entries are rounded for display. The ranking uses [exact fractions](results.json).

**Order-23 absolute determinant.** Direct research, released X Factor and the revised loop tied exactly at **2,501,739,991,269,376**. A larger magnitude gives a stronger lower bound.

All six investigators submitted within their windows. Scientific setup and searches ran on one shared host with a single worker per investigator. No human supplied scientific decisions during the windows.

Two specialists selected and checked the problems independently of the framework developer. The task identities were withheld until the [candidate was frozen](https://github.com/nazeeh111/X-Factor/commit/5abcc30ccc82e76c9f02b42dbe1d8c8eefd08585). Each problem had three fresh investigators using the same model, high reasoning effort and a five-minute allowance. Direct research could write code, save witnesses, and change methods. The two X Factor investigators used their assigned native workflow.

## Why earlier studies tied

The LABS100 researcher spent a long round exploring one incumbent's neighborhoods. The first checked construction arrived at 131.918 seconds. A second equal result arrived at 237.975 seconds, leaving 2.025 seconds for the release's repeated-result guidance to affect a 240-second search. Direct research and Stack+ 01 also retained the supplied sequence. Longer persistence in that same neighborhood was never shown to improve the objective. [Timing extraction](historical-timing.json) · [Original trial](../labs100/README.md)

Other ties had different causes. Both telemetry investigators reached the exact optimum. Both sorting-network investigators excluded the same fixed prefix while leaving unrestricted alternatives open. On the cube graph, a counting lemma made deeper work in the existing family productive. These observations motivated an early feasibility test before an expensive search. They give no basis for switching methods merely because several attempts failed. [Prior scientific comparisons](../research-progress/README.md)

A separate replay tested the loss of a good candidate across rounds. With lower-is-better checked residuals `8, 5, 6, 7, 8, 9, 10, 10`, the released next packet displayed `8, 9, 10, 10`. The candidate located attempt 2 at 5 and withdrew the comparison when the source data changed. This establishes a retrieval improvement; the research comparison below tests scientific outcomes.

## What the evidence supports

**Convolution.** All three researchers used multistart sequential linear programming, with extra starts and integer polishing. After rescaling to unit mass and allowing reflection, every pair of submitted profiles differed by less than 1.37 × 10⁻⁹ in total absolute bin mass. Direct research produced the smallest fraction; the full score spread was 1.92 × 10⁻¹⁰. This is concrete evidence of convergence to almost the same construction. Published unrestricted constructions on finer grids already give bounds below 1.503. [Current construction register](https://teorth.github.io/optimizationproblems/constants/1a.html)

**Determinant.** Each researcher used circulant seeds followed by changes to the Toeplitz diagonals. Direct research and the release submitted byte-identical certificates. The candidate's matrix was their transpose. The common absolute determinant **2,501,739,991,269,376** exceeds Brent and Yedidia's exact sign-circulant maximum by **115,880,436,432,896**, about **4.86%**. This establishes a lower bound for the Toeplitz class. The unrestricted order-23 incumbent remains higher. We found no matching Toeplitz upper bound and established no worldwide priority. [Prior-construction checks](prior/README.md) · [Toeplitz sequence](https://oeis.org/A215724) · [Unrestricted problem](https://few-shots.ai/problems/p012)

**Engineering decision.** Keep the scoped incumbent in the packet: an independently reproduced regression showed the best witness disappearing from the recent view. At this stage we kept the feasibility question provisionally. A later [matched continuation](continuation/README.md) tested that choice and removed the automatic question. These two cases showed no discovery advantage from the revised loop over the release. They did identify an avoidable handoff cost: the candidate's determinant investigator submitted the same witness a second time after further searches. The shipping version can retrieve that exact checked certificate with `status RUN --attempt N`. We verified that handoff on a copy of the timed run. This later change, the delivery safeguards and the Lean syntax improvement were tested separately from these six model runs.

For the structural comparisons, run `python3 evaluation/search-decisions/compare_witnesses.py`. It compares normalized bin masses and, for Toeplitz witnesses, checks transposition, global sign and simultaneous alternating row/column signs. These diagnostics were computed after scoring.

The convolution problem produces an exact fraction. Its native packet used the early search guidance and reported the fraction as a checked statement. The integer incumbent tracker applied only to the determinant problem. After grading, the shipping engine gained exact rational comparison. Replaying the actual fractions with `python3 evaluation/search-decisions/replay_incumbent.py --check` recovered the best earlier witness and withdrew the comparison after input drift. This follow-up did not change any historical score. All arms had access to the same mathematical checker. Token use, exact hardware utilization and performance across providers were unmeasured. One draw per arm and problem cannot give a general frontier solve rate.

## What the tied determinant revealed

In a separate follow-up, we enumerated the entire Hamming ball obtained by changing up to seven of the 45 diagonal signs. **All 54,910,659 other assignments had strictly smaller absolute determinants.** Any superior witness must therefore differ in at least eight diagonal signs from the common construction, including its equivalent orientations. This converts the local-search plateau into a checked condition for further work. The full Toeplitz optimum is still unknown.

Two independent arithmetic methods reproduced the result. The independent modular run originally reached its eight-minute cap partway through the seventh shell; a separate verification covered its remaining 11,984,054 masks. Neither follow-up is credited to a timed research arm. [Proof, shell maxima, coverage and reproduction](neighborhood/README.md)

## Replay

```sh
python3 -B evaluation/search-decisions/replay.py
```

The replay checks serial windows, frozen inputs, submission digests and two exact calculations per witness. The independent verifier uses integrated density jumps for the convolution and Newton identities for the determinant. [Protocol and repeat instructions](PROTOCOL.md) · [Timing receipts](timing.json) · [Exact scores](results.json)
