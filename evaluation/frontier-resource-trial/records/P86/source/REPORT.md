# P86 sampling array

The verified lower bound is **256** in squared lattice units, an increase from the supplied 170. The witness has 46 distinct lattice points inside the 96×96 square and outside all eight closed exclusion disks. The minimum across all 1,035 pairs is 256. The global optimum is between 256 and 356. To exclude squared spacing 357, place an open disk of radius √357/2 at each of the 46 sites. The disks are disjoint and fit inside the rounded expansion of the 95×95 coordinate square. Writing the disk radius as r, comparison of areas requires 45πr² ≤ 9,025 + 380r. At r = √357/2 the left side is greater than 12,617 by π > 3.1415, while the right side is less than 12,616 by √357 < 18.895.

The search used discrete simulated annealing with a squared penalty for short pairs. After each improvement, it raised the target and sealed the new witness. The search also scheduled perturbations and seeded, randomized farthest-point layouts. A second annealer tested higher target distances to exert additional spacing pressure. A local constraint search assigned one site per neighborhood of an incumbent site and pruned domains by pairwise compatibility.

The original native verifier expected a top-level certificate while the engine passed an envelope containing the response. The public checker and seals succeeded directly. A thin forwarding adapter left the checker and fixture unchanged, and the bridged native run verified the same lower bound.

From this directory, reproduce and check the incumbent-derived result with:

```sh
c++ -O3 -std=c++17 search.cpp -o search
REPLAY_OUTPUT=replay.json ./search 8 86
python3 check.py replay.json
python3 verify.py replay.json
```

An existing `answer.json` can be checked without running the search. The embedded clock seal is only meaningful during the original timed trial.
