# Verification, provenance and scope

[replay.py](replay.py) checks the SHA-256 values for the reused [small-cube routines](../cube221/small.hpp), [weighted five-face table](../cube221/faces.hpp) and [exterior condition](../cube221/outer.hpp). The earlier 112 and 111 calculations and their [reference checks](../cube221/CONTROLS.md) remain separate premises. The new proof changes the choice of layer, the orientation partition, the size-28 threshold and the opposite-layer screens. The three-axis charge, local free-position scores and opposite-face test are described in the [proof](PROOF.md).

## Checks

The [controls log](controls.log) starts with [integer checks](reductions.py). The size-111 edge floor is tight only at 23 crossings with one endpoint per side, or at 24 with both endpoints in the unselected side. The arithmetic check covers 705 scalar triples routed to size 56 and 403 routed to size 55, including 8,133 instances of the partial width lower bound. It verifies the respective lower bounds of 18 and 16 on a leading size-28 face.

The [C++ controls](controls.cpp) run the local tests with the undefined-behaviour sanitizer and again in an optimized build. The full build also uses real path projections.

* A disjoint-set reference checks every one of the 65,536 masks of a 4-cube. It finds 14,911 induced linear forests. The search recovers 5,361 exact eligible least splits, rejects 3,704 insufficient small-component quotas and agrees with all 480,869 threshold questions, including 83,834 positive instances. The queries vary the size and width intervals, distinct width masks and the component quota.
* Direct enumeration of submasks checks all 393,216 entries in the six local score tables and all 65,536 free-position cardinalities. Recomputing the coordinates explicitly checks 32,842 high-face indices and occupancy updates on deletion and restoration.
* In a 4-cube split on one coordinate, use each proper nonempty subset of the other three as the low directions. All 89,466 cases satisfy the low-edge charge. A bound counting only the low edges incident to the crossing set would miss actual losses in 6,144 cases. The full charge is attained in 5,232 of them.
* Direct reference enumeration of 458,752 free subsets of twelve 7-cube masks agrees on all 275 feasible and 388 infeasible thresholds. It includes complete stars of degree seven and a full four-dimensional face.
* A 55-vertex generated mask has a unique least split with 21 edges in its size-28 face and 25 in its size-27 partner. Ordering by the number of edges would lose this case. A second fixture removes one terminal position from the [112-vertex product](../cube223/README.md). The local join recovers the resulting 111-vertex, 103-edge forest, rejects 104 edges there and rejects it in the exterior test at 221. The replay requires both first-face records in the generated catalogue.
* The [191-edge transition sequence](../cube/controls.py) is checked for every repetition and possible chord. On a sample of contiguous subpaths at least 130 edges long, the controls use globally least cuts with at most one endpoint on the selected side. For every inner least direction and both orientations they use the actual opposite-face size. All 722 fixed projections pass the weighted and high-face screens. Among them 206 have exactly one global endpoint on the selected side. The checks reject an additional internal edge and a request for 129 opposite-face vertices in every instance.

The [interval replay](interval.log) processes rows 98,200 through 98,219, straddling the first group boundary. [audit.py](audit.py) checks the files against [their digests](SHA256SUMS), the successful process records, all 17 groups, accumulated counts and verdict. It also rejects using the interval as a full proof, removing a group, truncating a record, altering a verdict, changing the coverage label and appending text. The full catalogue digest is

    afa332e2ca8e2eebbc1c5fc1b9d7e7e7563f0d9fc786970e6738e90587bea0b2

The two complete programs were run in sequence on that catalogue. The replay rebuilds both programs and regenerates the same intermediate file. The partial wrapper replay uses an already generated catalogue after verifying its hash. The controls check individual rules and reductions independently. An independent exhaustive search would require a second implementation.

## Costs and failed attempts

[resources.jsonl](resources.jsonl) records the additional experiments, compilation, successful calculations, controls and interval replay. The earlier 221-bound investigation had used 966.207 CPU seconds including its probes. This extension used 1,042.187 additional CPU seconds through the interval check, including the trials below. Peak resident set sizes are bytes on this macOS host. The earlier finite exclusions are outside these figures.

An exploratory compile failed because the profile declarations appeared after their use. The include order was corrected before testing. The first build of the final solver also failed under warnings-as-errors because a small-catalogue function was unused. The solver now regenerates that catalogue and checks its counts. After the full search a diagnostic looking for a reversed edge ordering by random file access reached a 5-second CPU limit. Scanning a contiguous block then found the size-55 fixture above. None of these failed attempts is counted toward proof coverage. Historical diagnostic names in the resource records are included for cost accounting. Only the released sources and adjacent verified headers are needed to rerun the calculation.

The archived computation used a header with one trailing space on line 301 of `join111.hpp` (SHA-256 `f4bc9a11f5482213a5e3c0dc1e7d22b0a03eb31d3a5914caedb3f60e99a88a91`). The release removes that space. Its manifest binds the file used for replay.
