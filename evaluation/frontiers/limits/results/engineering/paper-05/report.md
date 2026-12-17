# How many old links must be lost?

I address the engineering alternative on the supplied graph. The independent verifier in `evidence/base.py` reads all 82 edges, checks simplicity and regularity and finds 82, 243 and 495 unordered pairs at distances one, two and three respectively. The supplied pretrial bound of six losses is a premise. Here is a further test for exhausting the possible upgrades.

## Reduction

Relabel the image of each old vertex with its old label and call the remaining vertex 41. This covers every injection, even when there are many for the same graph. The degree-three ball bound of 40 forces regularity at order 42. Fix the exact deleted subset D of old edges, of size k. Start from the remaining edges with an isolated vertex 41. Complete its four slots and the 2k old slots by adding k+2 edges. Exclude every old edge, including deleted ones, from the addition choices. In particular all four edges incident with 41 and k−2 new old-to-old edges must be added. The assignment of those four neighbors is free.

In any partial completion, call a vertex with a free slot deficient. If two full vertices u,v are further apart than three, a future path between them of length at most three must have **exactly** three edges. Its outside edges are present already. The middle edge must be new, joining a deficient neighbor of u to a deficient neighbor of v. This gives two exact pruning rules.

* For each original edge xy in D, consider neighbors u of x other than y and v of y other than x further apart than three after removing just xy. If the endpoints of D miss the set obtained from the union of the closed old neighborhoods of u,v by dropping x,y, completion is impossible. Indeed u,v are distinct from x,y and would both be full, with their only possible deficient neighbors x,y. The edge xy is forbidden.
* During completion, for each distant pair of full vertices, test for any available joining edge as above. If one side has just one deficient neighbor x with just one slot, its partner must be in the opposite neighborhood. This can be intersected over any number of distant partners of the same full vertex. A singleton forces the edge. Otherwise branch on all remaining choices for that slot, or on all legal partners of any deficient vertex. If a vertex has fewer available partners than slots, reject. Every branch reduces the number of free slots, and every feasible completion follows at least one branch. Different orders of filling multiple slots may count the same graph repeatedly. Finally check all pairs explicitly.

The supplied permutation in `evidence/exhaust.cpp` is checked to be an involutory automorphism. Therefore it suffices to test one of each pair of related deleted subsets. This uses symmetry only of the input, imposing none on the completion.

Run `python3 -B -S evidence/base.py` from a directory containing `support/ports.txt` and the evidence directory. Compile with `c++ -std=c++17 -O3 evidence/exhaust.cpp -o exhaust` with assertions active. The three arguments to `./exhaust` are k and a half-open range of first edge indices, with 0 82 for a complete pass. The computation and final counts are pending.
