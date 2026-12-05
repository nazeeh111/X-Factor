# Sampling array search

A layout with squared separation **245** improves the supplied witness
at 153 by 92. The first checkpoint at 245 was sealed 41.851 seconds after
starting the trial.

The public exact checker verifies the 46 distinct points on the
96-by-96 integer grid. An independent enumeration checked 1,035 pairs
and found 13 attaining the minimum. The pair (0, 22) and (14, 29)
attains the minimum by 14² + 7² = 245. Across all points and obstacle
disks the smallest value of squared center distance minus squared disk
radius is 1, so every point lies strictly outside each disk.

The search increases a target squared spacing using simulated annealing
on the integer lattice. The cost for short pairs is the squared shortfall
in Euclidean distance. The proposals favor points involved in short
pairs and include local offsets and occasional long jumps. Each
candidate site is on a prefiltered obstacle-free list. All squared pair
distances are checked before an incumbent update. A longer reheating
run from 245 produced no improvement. Further search used rigid local
translations in independent runs and exact arc-consistency search over
lattice neighborhoods of the witness. Arc consistency with backtracking
exhausted a search for squared separation at least 246 in which
each point could move at most seven lattice steps in Manhattan
distance from its incumbent location. That restricts this particular
neighborhood only. The radius-seven search visited 4,281 nodes,
below its 200,000-node cap.

Run `sh replay.sh` from this directory to reproduce the final witness
from the baseline with the fixed seed, rerun both checkers, and compare
the resulting JSON. This is a feasible lower bound on the maximum
squared spacing. No matching upper bound was established.
