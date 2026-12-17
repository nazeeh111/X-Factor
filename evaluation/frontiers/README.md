# X-DiscoveryBench | Reproducible investigations

For the newer open problems, see the [32 timed investigations](limits/README.md), then the independently checked [thermal families](thermal-limits/README.md) and [47-node upper bound](network48/README.md). These follow-ups are separate from the trial scores.

The three investigations below began from the public X Factor research archive. The authors knew the selected problems. Separate computational reviewers received scoped source packets and challenged the proofs, assumptions, prior results and negative controls. Each reviewer used a fresh context from the same model family. These are open research records and regression cases. No blind solve rate, human peer review or claim of priority follows.

| Problem | Starting evidence | Result checked here | Still unresolved |
|---|---|---|---|
| [Induced paths in the binary 9-cube](cube/README.md) | A 191-edge construction and an archived post-trial bound of 247 | [223 edges by two enumerations](cube223/README.md) and [219 supported by two searches](prefix/README.md) after a timed contribution. The [formal deduction](face-limits/README.md) checks 244 conditional on the earlier table. | The optimum, an improved construction and whether any further reduction is possible |
| [Relaxation in a three-state system](physics/README.md) | Published Fig. 2 and Fig. 4 parameters. The earlier project replication covered cooling. | A unique cooling KL crossing near 8.43172423. For the printed heating inputs, no strict reversal under the stated convex divergences. A uniform KL comparison extends across the physical rounding region. | The authors' unrounded inputs and a complete boundary for transient reversal under parameter uncertainty |
| [Ta32 job-shop schedules](scheduling/README.md) | Posted length 1783, machine load 1774, a previous 12-row floor and partial exclusions | A shorter schedule must [change at least **14 machine orders**](ta32/README.md) and [invert at least **38 pairs**](movement/37.md) relative to the posted one. Exactly **444,299,227,924,285,440** disjoint-swap order vectors tie. | Whether any shorter schedule exists, and whether an improvement could leave one posted order unchanged |

The [open continuations](continuations/README.md) start from these findings. Their [pre-trial reviews](continuations/review/README.md) examine which new claims would change the known bounds.

In [32 follow-up investigations](followups/README.md), separate teams assessed the mathematical arguments, numerical intervals and engineering certificates without seeing the workflow labels. Physics and engineering reached the highest score in every window. Two math trials produced no answer. The [literature check](followups/sources.md) separates an earlier implication from the remaining contributions.

## Work outside the timed comparison

The [small-residue criterion](eliahou/README.md) gives a sufficient condition for nonnegativity of the Eliahou number. In particular, with exactly four left primitives $m,m+1,m+k,b$ and $2\le k\le4$, $m+k<b$, it holds at every depth. [The acceptance statement](eliahou/Check.lean) uses membership, sums, the multiplicity and conductor directly. A [later paper argument and two counting programs](eliahou/adjacent/README.md) extend the four-primitive result to a smaller residue of at most 12. The [depth calculation](depth/README.md) covers all residues through depth 24. These extensions came after the anonymous mathematics investigations and contribute no points to their scores.

The [supplemental Ta32 proofs](ta32/README.md) now exclude all 105 pairs of unchanged machine orders. A strict improvement must change at least 14 orders and reverse at least 26 pairs. Two [inversion calculations](inversions/README.md) exclude totals of 26 and 27, raising the lower bound to 28. A subsequent [split certificate](inversions/splits/README.md) and reverse-time checker exclude all totals through 36 under the same width conditions. [The next proof](movement/37.md) also excludes 37. Every improvement now requires **38 or more** pair reversals. The timed investigations began from 13 changed orders and 25 reversals.

Two programs now support a **ceiling of 221 edges**. The first [attachment calculation](cube221/README.md) rules out completing a dense 112-vertex layer to a prefix of length 222. A [separate implementation](cube221/review/REVIEW.md) bounds the opposite layer by 108 vertices where the prefix needs 111. The checks share the original reduction and some lower-dimensional code.

An additional [111-vertex search](cube220/README.md) treats two equal layers. An induced prefix of 221 edges would place 111 vertices on each side of the chosen cut, and one layer would have at most one endpoint. The new calculation ruled out that possibility. Its zero count for a weaker exterior test cannot exclude a 220-edge prefix, where the larger layer may contain both endpoints. An [independent calculation](equal/review/REVIEW.md) checked 5,585,592 first masks in 119 intervals. A second test rejected all 2,146 labelled placements requiring stronger attachment checks. Both searches use earlier finite exclusions.

A [further search](cube219/README.md) treats 111 and 110 vertices. At the tightest edge count at least five directions tie for minimum use. Choosing one outside the four steps nearest the ends forces both layers to consist of runs of at least three vertices. The calculation tested 3,080,838 first masks and 5,262,621 exterior candidates with no survivor. A separate count checked the 21,935 six-dimensional starting classes. A [Linux replay](https://github.com/nazeeh111/X-Factor/actions/runs/49279741037/job/151619150395) reproduced all 34,993,235 tests of the second mask and the complete exterior count, with 983.914 CPU seconds in the join. A [second implementation](prefix/review/METHODS.md) allows more endpoint configurations, with 6,182,936 first masks. The [fresh Linux replay](https://github.com/nazeeh111/X-Factor/actions/runs/49442522261/job/152195292086) rebuilt all 37 catalogue inputs, ran every interval from zero prior credit and tested the remaining labelled cases. The full step took 2,471 elapsed seconds using four workers. The [recorded metadata](validation/prefix.json) gives step time only. The [source chronology and native costs](validation/README.md#independent-220-edge-prefix-test) separate the partial calculation from the full replay. Both programs support **at most 219 edges**, conditional on the earlier forest bounds and the correctness of the reductions and programs. They share some lower-dimensional code. A [separate review](prefix-check/README.md) tested the reductions on small exact searches, tied directions and boundary cases. No additional trial credit is assigned.

The [114-vertex exclusion](cube225/README.md) uses a face test from a direct investigator and a subsequent search covering all remaining cases. See the [second program](cube225/review/REVIEW.md). The [113-vertex exclusion](cube223/README.md) came later. Its [counterexample on 112 vertices](cube223/review/more/EXTENSION.md) limits that argument. The timed starting point stays at [227](cube/README.md).

For the specified physical rounding region, the [power-divergence threshold](power/README.md) is near **208.564336067119**. The proof locates the unique equality, gives the greatest guaranteed integer power and checks a reversal at 209. [Mathematical review](power/review/mathematics.md) · [Interval audit](power/review/numerics.md).

## Replay

Use a POSIX environment with Python 3.10+ and a C++17 compiler named `c++` that supports unsigned 128-bit integers. No model, network, commercial solver or precompiled binary is needed. Run from the repository root.

```sh
python3 -B -S evaluation/frontiers/replay.py --quick
python3 -B -S evaluation/frontiers/replay.py
python3 -B -S evaluation/frontiers/replay.py --full
```

The first command runs controls and skips the exhaustive C++ stages. The second builds and runs both mathematical searches, checks the thermal calculations and the independent rounding proof, and verifies the scheduling certificate, count and independent refutation. The last command also checks the cube code with undefined-behavior sanitization, regenerates the scheduling tree and tests all extreme ties. Add `--task cube`, `--task physics` or `--task scheduling` to run a single problem. The runner exits on failure. It prints per-stage CPU and elapsed time, the script digest and a transcript digest. Logs containing execution times vary across hosts.

## What counts as progress

**Mathematics.** Length counts edges. Compare lower bounds only after checking the full vertex sequence and absence of chords. Accept a new upper bound only for the unrestricted domain with a complete reduction, evidence for every excluded branch and an independent audit. A rooted bound or improved search statistic earns credit only for its specified subproblem. [The historical trial](../discovery-and-transfer/README.md) remains scored against its original 255 and is also tested against 247. The [review deduction](cube/review/literature-244.md) and [independent search](cube/review/REVIEW.md) came later.

**Physics.** Reproduce parameters, units and the convention for the generator. Separate sampled values from an all-time proof. A correction to a number needs a bracket and signed checks on both sides. A proposed universal statement must survive a counterexample search, explicit finite-time reasoning and a boundary or limiting argument. [Frozen first calculation](physics/frozen/findings.md) · [Source audit](physics/AUDIT.md) · [Independent reconstruction](physics/review/REVIEW.md)

**Engineering.** Check each routing and start constraint independently. Count machine-order vectors once, regardless of waiting times. A feasible schedule below 1783 improves the upper bound. A proof that rules out a stated class of alternatives is a restricted result. Score coverage only against explicitly enumerated cases. Preserve negative tests at 1783 to detect unsound exclusions. [Certificate](scheduling/certificate.txt) · [Independent referee](scheduling/review/review.md)

## Use in evaluation

Publishing the solutions retires these instances from blinded use. Keep the named cases intact as controls after upgrades. Start any new comparison with an independently reviewed problem statement, current sources, an attempt to deduce the target from earlier work, and preregistered limits. Keep the scientific endpoint separate from process completion and time spent checking it. The [paired correction track](../replication/protocol.md) tests repeated bounded replication with a later change. The [reuse study](../retest/README.md) isolates a software component. Neither is evidence of a general discovery advantage.
