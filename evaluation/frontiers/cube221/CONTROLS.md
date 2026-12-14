# Computational checks and provenance

[controls.log](controls.log) records the arithmetic checks, an undefined-behaviour-sanitized C++ comparison and an optimized full comparison. The repeated 4-cube counts come from the last two runs of the same small checks. The numerical search generates its own inputs on each launch. It reads no saved classes, profiles or answers.

## Positive and negative controls

* [reductions.py](reductions.py) checks the degree floor, the common size-111 and size-112 generation inequalities, and the balanced 28-face floor. At each of lengths 220, 221 and 222, attaining exactly the minimum larger-layer edge count requires 24 crossings and both global endpoints there. An independent traversal of all 4-cube masks checks the size limit and the unused-direction orientation on 144 tied least splits. Of 458,752 tests for two endpoint omissions, 3,840 need the allowance of both common neighbours.
* [controls.cpp](controls.cpp) uses disjoint sets as a reference for all 65,536 4-cube masks. It agrees on all 14,911 forests. Of the eligible least splits, 5,361 prescribed opposite masks are recovered and 3,704 artificially lowered quotas are rejected. All 480,869 threshold questions agree with the direct reference, including 83,834 positives. The tests vary both size and width ranges, distinct masks of allowed widths and the small-component quota. Separate direct maximization checks every 3- and 4-face complement and verifies all 70 coordinate maps.
* The five-face comparison joins \(A+C\) to \(B+D\), exchanging the two split directions compared with the proof. It detects cycles by connecting components of the two already checked parts. It obtains 64,233,113 labelled 5-cube forests. For each of the 1,679,616 table indices it maximizes over all permitted submasks directly. Every entry matches. Allowing free positions to be omitted improves 90,723 entries, and allowing penalized endpoint omissions improves 167,754.
* The free-mask comparison enumerates all 458,752 submasks of twelve small subsets of the 7-cube. These include a full 4-face, two disjoint degree-seven stars and ten reproducible sets around a star. The incremental search matches the reference on 275 feasible thresholds and rejects 388 infeasible ones.
* The [supplied 191-edge path](../cube/controls.py) is checked for repeated vertices and every possible chord. The search recovers 612 exact projections of actual subpaths at least 130 edges long, using a least global cut and then a least inner cut. Every one uses the weighted screen, and requesting an extra edge for the fixed second mask fails. The exterior test preserves the exact crossing set on all 330,048 oriented cuts of all nonempty contiguous subpaths. Reducing the width allowance by one rejects all 293,276 nonzero-width prescribed crossing sets.
* Each proof run regenerates a balanced 56-vertex 7-face from a specified pair of 28-vertex 6-faces. The local join recovers a 112-vertex example with 90 edges and rejects 91 at that mask. It also reconstructs the 104-edge product from the earlier calculation and rejects 105 edges there. The product passes an exterior relaxation at length 204 and fails at 220. A pass establishes only feasibility of the relaxation.

## Earlier computations

The argument uses three earlier finite results in this repository as separate premises. Their full runs are separate from this replay. The earlier verifier sources had the following SHA-256 digests.

| Size in the 8-cube | Earlier verifier | SHA-256 |
| --- | --- | --- |
| 113 | [cube223](../cube223/verify.cpp) | `27bca08b1fc9f0aed2e28f597a99c07843a8e4eb67bae1412f9426fbc413d4a0` |
| 114 | [cube225](../cube225/verify.cpp) | `72b5da08a63e4c462cd3bcbcd18657ab414d08db44a1a9783a19c49f5c00895c` |
| At least 115 | [cube](../cube/verify.cpp) | `c1a22089aa94ddf2ef80413258fde8545d2690dda74559829d58b081638557cc` |

The construction inherits the linear-forest and least-direction approach documented in those papers. The disjoint face inequalities, private neighbours, first-layer generation, two-colour join and product obstruction build on that line of work. The earlier post-run investigation also supplied the exterior test, shared sizes, direct 28-face construction and distinct-source and axis screens. The weighted five-dimensional profile, tightened tie orientation, incremental degree updates and disjoint-star pruning are additional ingredients here. These controls test implementation details and reductions. They do not independently repeat the complete search.

## Failures and measurement

The initial 112-vertex approach from the earlier investigation stopped at a 92-second CPU limit. In this continuation three exploratory commands reached CPU caps. An unaccelerated sample, a five-face optimization probe and a per-width baseline used 22.059, 20.216 and 12.033 CPU seconds respectively. None contributes a completed section. The first run of the control wrapper finished the numerical checks but exited unsuccessfully while deleting an empty build directory. The wrapper now creates individual temporary executables, and the entire control run completed again with a zero exit status. The saved-record checker initially removed a trailing resource line in a truncation test. The packaged search logs now end at the numerical verdict. Resource lines are stored separately, and the checker rejects trailing text as well.

[resources.jsonl](resources.jsonl) contains process measurements for the released verification and the failed probes. The diagnostic command names identify historical experiments. Only the verification and controls in this directory are required to reproduce the result. CPU and elapsed durations are in seconds. Peak resident sizes are bytes on the recorded macOS host. Compilation is separate for the proof executable. The control-wrapper measurement includes compilation.
