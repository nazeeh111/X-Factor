# Minimum spacing of the sampling array

The checked layout in `answer.json` attains **244** squared separation, up from the supplied score of 149. The layout has 46 distinct integer sites in the 96 by 96 grid. Independent geometric recheck: 46 sites, 1035 pairs, minimum pair (244, [7, 26], [17, 14]); minimum squared obstacle margin 1. The positive obstacle margin places every site strictly outside every exclusion disk.

The primary search uses single-site simulated annealing against the sum of penalties for pairwise distances below a changing target. It initializes from the supplied incumbent and periodically starts from a randomized greedy farthest-point layout. Each accepted move updates only the affected pair penalties. The targeted follow-ups varied the pair penalties, restarted from a pool of alternate feasible layouts, tested bounded displacements by arc consistency and backtracking, and proposed translations of multiple neighboring sites together. Arc consistency alone rejected 244 for the domain in which every site may move by up to three grid units per coordinate from its corresponding site in the saved layout. Collective translations reached 244 from the 242 layout. The next possible lattice squared distance is 245. No optimality bound was established.

## Replay

Run from the desk with a C++17 compiler and Python 3.

```sh
c++ -O3 -std=c++17 solve.cpp -o solve
./solve 3000
cp candidate.json replay-start.json
c++ -O3 -std=c++17 collective.cpp -o collective
./collective 13000 438713 0 replay-start.json
python3 check.py candidate.json
python3 verify.py answer.json
```

The default pseudorandom seed is embedded in the source. The pinned certificate can also be checked directly with `python3 check.py answer.json`.

The standalone public checker and the independent geometric recheck both passed. The native submission recorded an unresolved integration result because the engine passes the witness in `response.certificate`, while the pinned checker expects a top-level `certificate`. Calling the pinned native checker with that top-level envelope independently returned `verified`.
