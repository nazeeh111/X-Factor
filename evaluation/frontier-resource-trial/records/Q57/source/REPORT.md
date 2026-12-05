# Sampling array

The saved layout improves the supplied squared separation of 149 to 244. It uses 46 distinct integer sites in the 96 by 96 grid. Across the 1,035 pairs, the closest pair is (29, 82) and (39, 70), with squared separation 244. The smallest value of squared distance to an obstacle center minus its squared radius is 1. Both the supplied checker and a separately implemented integer audit confirm these facts. No optimality claim is made.

The winning search starts from the supplied layout. It anneals a squared penalty for pair distances below a moving threshold, favors local changes to sites in conflict, and reuses both a feasible record and a low-penalty restart state. Some restarts use randomized farthest-site insertion. A continuous relaxation with randomized rounding and lattice repair, and a bounded domain-propagation search around the best layout, were also tried.

Run `python3 run.py 20261205 12000` from this directory to reproduce the deterministic search. Its final `candidate.json` is the witness. Verify the delivered witness with `python3 check.py answer.json` and `python3 verify.py answer.json`.

The bounded search also exhaustively ruled out score 245 when each indexed site moves by at most three lattice units in Euclidean distance. Reproduce this local check with `python3 exact.py seed244.json 1 717597`.

Ten deterministic annealing seeds were scheduled in the final timed sweep (`sweep.py`).
