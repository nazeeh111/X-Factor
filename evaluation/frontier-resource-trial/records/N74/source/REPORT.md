# Sampling array result

The best checked minimum squared distance was **245**, up from **153**. The first score-245 checkpoint was sealed at 42.571 seconds. The witness is in `answer.json`.

The 46 sites are distinct integer pairs in the 96 by 96 lattice and all lie strictly outside each of the eight closed obstacle disks. The independent audit evaluated all 1,035 pair distances and every site–obstacle clearance. The closest pair includes `[42, 80]` and `[56, 73]`, at squared distance 245. The smallest squared obstacle-clearance margin is 1. The public checker and native claim verifier both accepted the witness. The public checker rejected a control that inflated its score by 1.

The local search minimized squared shortfalls from varying target distances while forbidding obstacle entries. It mixed local moves and occasional global relocations. It also used farthest-point restarts. Follow-up searches kept multiple competing layouts from independent starts and applied pairwise support propagation and backtracking within finite neighborhoods. The next possible lattice score above 245 is 250. A complete search within coordinate displacement 5 of each site in the final layout ruled out 250 for that neighborhood. Other searches did not improve 245.

A global elementary upper bound is 394. Divide the grid into seven consecutive groups of columns of width at most 14 and six consecutive groups of rows of width 16. Some two sites must share one of those 42 rectangles, so their squared distance is at most `13² + 15² = 394`. The search did not establish the optimum.

## Replay

Run `python3 check.py answer.json` and `python3 audit.py answer.json` from this directory. To reproduce the construction from the incumbent, run `python3 replay.py`. This uses Python 3 and a C++17-capable `clang++`, builds `search.cpp`, and applies seed 483921 for 35 trials in a temporary directory. `ensemble.cpp` and `repair.cpp` retain the alternative search and the bounded repair.
