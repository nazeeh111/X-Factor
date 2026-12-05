# Sampling array

The best verified squared distance is **256**, corresponding to a closest-pair distance of 16. The supplied incumbent scored 170. Both the supplied checker and the independent `verify.py` confirm that the witness has 46 distinct points with both coordinates in 0–95, a minimum squared clearance margin of 1 against the forbidden disks, and a minimum squared distance of 256 across the 1,035 point pairs. One attaining pair is (0, 78) and (0, 62). No global optimality bound was established.

The annealer proposes single-point lattice moves. It excludes forbidden locations and uses a soft penalty equal to the sum of squared shortfalls from a target Euclidean distance. Passes vary the target and temperature. The search updates the incumbent only when the exact integer minimum across all pairs increases. Follow-up runs tried perturbed starts and passes that carry forward the layout with the lowest energy. An exact local repair attempt at threshold 257 removed incompatible domain values until a domain was empty for each tested radius from one through three, with domains centered on the submitted witness. This excludes an improvement inside those coordinate windows.

A fresh replay from the supplied incumbent produced a byte-identical witness. Use the following commands in a fresh copy of the desk.

```sh
cp incumbent.json answer.json
c++ -std=c++17 -O3 solve.cpp -o solve
./solve 907031 10000 256
python3 check.py answer.json
python3 verify.py

c++ -std=c++17 -O3 repair.cpp -o repair
./repair 257 3 40000
```

The repair command exits with status 1 when it finds no witness.
