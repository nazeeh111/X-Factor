# Establishing the starting evidence

Before assignments, three separate specialists received draft problems and grading criteria. Each checked the primary evidence, looked for existing implications and tested potential shortcuts. Each returned a file manifest. [Review identifiers and brief hashes](reviews.json) bind those inputs. The checksums are integrity checks, with no external timestamp or attestation of authorship. The drafts here explain what changed. Only the [final problems and milestones](../assessment.md) apply to the trials.

| Question | What is already known or reproduced here | Consequence for the trial |
|---|---|---|
| [H(343)](math/review.md) | The [Polymath report, p. 36](https://arxiv.org/pdf/1402.0811v1#page=36) gives 16 optima at size 342. [Sutherland's rows](https://math.mit.edu/~drew/sequences_342_2328.txt) exclude every relevant single extension. A separate overlap search here excluded at most 12 replacements under all shifts and reflections. | The endpoint deduction assumes completeness of the published catalogue. The overlap search is independent of that assumption. A stronger overlap answer needs at least 14 replacements. |
| [Thermal reversal](physics/review.md) | [Avitan et al.](https://arxiv.org/pdf/2603.04567v1#page=3) give the criteria. [Petkov, Proposition 4 and Appendix A](https://hexagonmath.org/pdf/2611.00660v1#page=6) supply a counterexample and numerical searches. The reviewer also excluded the hot target on a continuous one-conductance family. | Require a new regime or a different family. Enforce the branch convention and distinguish numerical persistence from verified strict inequalities. |
| [Three-hop network](engineering/review.md) | [The literature](https://arxiv.org/pdf/1010.5658#page=21) excludes order 51. On [one particular 41-node graph](https://leapsinbounds.org/constants/degree-diameter-4-3/), two programs independently excluded all upgrades losing at most five links. They checked 27,285,336 five-link deletion sets each. | Require at least seven losses for stronger local credit. This statement is conditional on the existence of a 42-node upgrade. It would leave the global interval 41 to 50 unchanged. |

The conventional hot-denominator percentage increase of the absolute amplitude is about 1.223798% in Proposition 4. The trial scores the fractional decrease relative to the cold amplitude, about 1.209002%. Both use the same slow mode. The [independent rational calculation](rational.py) checks the former and rejects five altered inputs. The [review calculation](physics/check.py) checks the latter, branch boundaries and the continuous exclusion. The posted numerical targets belong to this benchmark. The [open-problem description](https://openquantumproblems.com/p/O12) alone would give an incomplete picture of prior progress.

## Reproduce the checks

From the repository root with Python 3.10+ and a C++17 compiler, run

```sh
python3 -IBS evaluation/frontiers/limits/review/replay.py
python3 -IBS evaluation/frontiers/limits/review/rational.py
```

The first program reconstructs the original packets in temporary directories, verifies each return against its manifest, then recompiles and runs the checks. It reads the 16 rows from [one shared copy](../math/optimal342.txt) and restores a single trailing space in each of two sources before verifying their original bytes. Times and display-only lines may differ. The two independent programs for the network use different pruning and completion logic. The historical [math](math/costs.md), [physics](physics/costs.md) and [engineering](engineering/costs.md) records include abandoned searches and limits. Pretrial calculations earn no investigator credit. No search reported here establishes priority.
