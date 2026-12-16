# Restricting improvements to H(343) by overlap

**Every improvement requires at least 20 replacements.** For every admissible 343-element set T of diameter at most 2338, the most it can share with any translate or reflection of the supplied Engelsma record is 323 entries. A separate computation bounds overlap with any placement of each supplied 342-point row by 337. These are partial results. The question of tightening the actual diameter interval remains open here.

The shortest reproduction of the strongest results from a fresh directory with the supplied support/ and evidence/ directories is

```sh
c++ -O3 -std=c++17 evidence/pairs.cpp -o pairs
./pairs 19 32000000
python3 -B -S evidence/rows.py 4
```

Keep assertions enabled. The exact completion lines and the coverage and pruning proofs are given below. Two simpler calculations at smaller replacement budgets are included as checks.

The result sought here is a uniform partial obstruction. Compare an arbitrary admissible 343-set of diameter at most 2338 with the record P in support/engelsma.txt, under any translation and reflection. The procedure below tests whether overlap of at least 343−R is possible. It uses P itself. No lower bound, listing of optimal 342-sets, or pretrial overlap computation is needed for the obstruction.

## Starting construction and normalization

The program checks 343 strictly increasing even entries from 0 through 2340 in P and an empty class at every odd prime through 343 after halving. Halving permutes classes at odd primes and parity handles 2 in the original tuple. Higher primes automatically have an empty residue. This verifies H(343) ≤ 2340.

Apply the inverse isometry to the candidate so that the record is fixed. If overlap is positive, the entire candidate is even by admissibility at 2. Write S for the halved candidate and B for the halved record, indexed increasingly from 0 to 342. The diameter of S is at most 1169. A counterexample with overlap at least 343−R has at most R points of B missing. Thus with t = min S we have
```
B[342−R] − 1169 ≤ t ≤ B[R].
```
Indeed at least one of the last R+1 terms and at least one of the first R+1 terms survive. The search uses the entire window [t,t+1169] for each possible t. It need not end in a member, and no diameter at most the target is lost.

## A relaxing sieve

For any odd prime at which B has exactly one omitted class and every other class has more than R members of B, S must omit that same class. Delete all integers in these forced classes in the entire range of windows. Retain the other odd primes with exactly one B-omission for branching, and ignore all primes with multiple B-omissions. Ignoring constraints can enlarge the feasible set only.

At each window begin with its remaining points U. Require t to be present. Maintain the two integer margins
```
h = R − |B \ U|,      spare = |U| − 343.
```
Either negative margin makes a counterexample contained in U impossible. At the next branching prime, if the class originally absent from B is absent in U as well, advance directly. Otherwise try removing each residue class of U, skipping losses containing t, losses of more than h members of B, or total losses exceeding spare. Subtract each loss from the corresponding margin only at this branch. Overlap between different losses is accounted for by always intersecting with U. If one choice removes nothing, searching it subsumes all sibling choices because every subset of U then meets this prime's condition. If a true counterexample is contained in a node, it remains in at least one searched child because it omits a class at this prime. Induction over the finite prime list proves that zero feasible leaves is an exclusion.

## First completed exclusion

**At R = 13 the relaxed search has no surviving leaves. Therefore r(T) ≥ 14.** This strengthens the supplied pretrial obstruction but by itself leaves the diameter bounds unchanged. To reproduce in a fresh directory containing support/ and evidence/ use a C++17 compiler with assertions enabled.

```sh
c++ -O3 -std=c++17 evidence/basic.cpp -o basic
./basic 13 5000000
```

The second argument aborts the computation on exceeding that many recursive calls. Only a final EXCLUDED line after all windows and exit status 0 counts as completion. The reference run used -march=native as an optimization. For R = 13 the t range is −47 through 37, with 432 distinct potential points across the windows after forced removals. There are 29 searched minima and 2,076,388 recursive calls, including the roots. The final line reads `EXCLUDED 13 2076388`. The printed per-minimum counts are cumulative. The ascending branching primes with the number of nodes processing each, including direct advances, are

```
23 29      29 27      31 83       37 197     41 450     43 810
47 1290    53 2455    59 6262     61 19473   67 46491   71 115743
73 308349  79 667066  83 640820   89 188926  97 68367   101 13273
103 1499   107 147    109 147     113 67     137 3      139 3
```

The sieve uses point indices in increasing numerical order, normalizes negative residues and stores each class as a 512-bit mask. It asserts that the ranges fit. A FOUND termination would require further checks and would not prove existence.

## Stronger exclusion with early forced removals

**R = 15 is also excluded, giving r(T) ≥ 16**, or overlap at most 327. A second implementation (evidence/fast.cpp) keeps the retained record points as Boolean flags and just the extra points as a bitset Y. D is the number of record points already absent, so h = R − D and spare = |Y| − D. At each node for each remaining prime q let b(q) be the minimum surviving record count in any class other than its original omission. If b(q) > h then the original omission is still forced. Delete all its hits in Y before branching. The endpoint is checked both here and when trying classes.

For efficient updating the code stores the current count in each non-original class and a histogram of those counts per remaining prime. On deletion from a class of size c the minimum can drop to c−1. On restoration to size c+1 it rises if the last size-c class was a minimizer. Counts are updated just for primes after the current one, with every change undone on backtracking. No histogram is needed at primes already processed. The forced-removal test only removes extras, so these histograms are unaffected.

```sh
c++ -O3 -std=c++17 evidence/fast.cpp -o fast
./fast 15 14000000
```

The run with -march=native examined the range −55 to 42, with 93 potential extras and 34 searched minima. It ended `EXCLUDED 15 6486935`. The minimum loop includes each integer in range, skipping only unavailable ones. Here the extra-point mask has 256 bits, with an assertion guarding capacity. Both programs are intended for the supplied input and listed parameters. They use no random choices.

## A bound using pairs of lost record points

A further search gives **r(T) ≥ 18**. Here is the extra pruning argument used by evidence/pairs.cpp. It only applies when processing a prime p ≥ 37, after processing its original omission as one branch. Consider a possible solution on a branch that switches p to some other omitted class. Let k be the number of currently present record points removed in that class and e the number of *other* currently present record points absent from the solution. Then

```
k + e ≤ H = min(R − D, |Y| − D).
```

The extra test is called only when the current minimum non-original cost at p is positive, so k ≥ 1. We seek an upper bound on k that holds for every switched class simultaneously.

For each later prime q take c(q) = b(q) from the current state, **before** the p-removal. For each extra point in Y, assign it to the first later q with c(q) ≥ 2 at which it lies in the original omission. Leave the point unassigned if no such q exists. Write w(q) for the number assigned to q. Count all unassigned points as available for free. If even one assigned point at q is used by the solution, q must switch. The new omitted class at q then contains at least c(q) currently present record points, all among the k+e losses.

Any pair of distinct record points in this window can be congruent at at most one of these primes including p. The product of any two distinct primes under consideration is at least 37·41 > 1169. In particular, a switched q-class meets the k points from p in at most one point, so c(q) ≤ e+1 is necessary to use any of the w(q) assigned points. Further, writing C(n) = n(n−1)/2, the necessary pairs for all q with any assigned points used are mutually disjoint and avoid the C(k) pairs from p. Hence

```
sum over these q of C(c(q)) ≤ C(k+e) − C(k) = ek + C(e).
```

Fix e in [0,H−1]. Of the extra points, provisionally count the unassigned ones and the groups with c(q) ≤ e+1. Call the resulting count A. At least D+k+e extras are needed in the solution. An initial upper bound on k is therefore u = min(H−e, A−D−e). To strengthen it, take λ = 1, 2, 4 successively. For a group counted in A its weight min(λw(q), C(c(q))) can be charged to the pairs above if it supplies any point, or to λ times the number of unused extras otherwise. With W the sum of those weights over the counted groups we get

```
W ≤ e u + C(e) + λ (A − D − k − e).
```

Thus, when W > eu+C(e), decrease the upper bound u, if possible, to

```
A − D − e − ceil((W − eu − C(e))/λ).
```

Use the maximum of 0 and the bounds over e. The code's function `upper` bins groups according to c(q) and forms the cumulative counts and weights at e+1. It can stop at e once H−e is no larger than a bound already included, and skip tightening an individual bound for the same reason. The result caps only the immediate switch cost k. Recursive calls recompute the actual remaining budget. Even if a selected point could also need another switch, assigning it to just one group only relaxes the test.

```sh
c++ -O3 -std=c++17 evidence/pairs.cpp -o pairs
./pairs 17 20000000
```

For R = 17 the range is −64 to 46 with 119 possible extras, and the completed search prints `Minima 40` and `EXCLUDED 17 9880518`. This includes all losses from zero through seventeen. The reference build used -march=native. It checked the record again, recomputed all forced classes at the new budget, and used the same full minima loop as fast.cpp.

### Main exclusion

The same complete search extends to **R = 19**, proving

```
For every admissible 343-set T of diameter ≤ 2338 and every a ∈ Z, ε ∈ {1,−1},
|T ∩ (a + εP)| ≤ 323.  Equivalently, r(T) ≥ 20.
```

Only the following run is required to reproduce this strongest result. The earlier runs document the validation steps and simpler alternatives at smaller R.

```sh
c++ -O3 -std=c++17 evidence/pairs.cpp -o pairs
./pairs 19 32000000
```

The run covered the range −68 through 51 for t, with 150 potential extras. It ended in `Minima 46` and `EXCLUDED 19 25577002` with exit status 0. Selected cumulative call counts, just after the indicated minimum, were

```
t      calls
-68           1
-18      703795
 -8     3067496
  0     9591259
  1    16713831
  4    21554312
 10    24560955
 21    25162510
 51    25577002
```

For these runs p ≥ 17 in the branching array, so no class count or restoration list can exceed 69 on the 1170-point window. The full record itself has only 1171 potential positions before the small-prime sieve. All counts and products in the pair test are small integers, and the printed elapsed times have no role in pruning.

## Additional obstruction around the optimal 342-point rows

For **each** row Q in support/optimal342.txt, the uniform bound

```
|T ∩ (a + εQ)| ≤ 337
```

holds with the same full quantifiers as above. Thus at least five members of any such row must be lost, and at least six new members gained. This also means that at diameter 2334 the 341-point interior left by removing the endpoints has at least four points outside any placement of each listed row. To apply these conclusions to *all* optimal 342-sets, use the supplied exact premise that H(342) = 2328 with exactly sixteen types up to translation, attributed to Engelsma by Polymath (arXiv 1402.0811v1, p. 36, as reported in the question). No completeness assumption is needed for the sixteen specific inputs.

```sh
python3 -B -S evidence/rows.py 4
```

Use Python 3.10 or later with assertions on. This independent implementation first checks the original integers in the record and the sixteen rows for size, strict order, distinctness, endpoints and omitted classes against all 68 primes through 343. The rows are distinct with minimum zero. It also reconstructs the domains for the 343-point record. The forced odd primes for R = 13, 15, 17, 19 are all odd primes through 19, 19, 17, 13 respectively. The computed range, number of extras and number of possible minima all agree with the C++ results. This is a cross-check of their initialization only.

The separate Python exclusion uses each halved 342-row B in turn. The minimum t now ranges from B[341−4] − 1169 through B[4], by the same first and last survivor argument. The total cardinality cutoff stays 343 and the required retained count is 342−4 = 338. At every prime, any choice of missing residue containing more than four members of the entire B is impossible. If just one choice remains, it must be the originally missing class, so all its points are removed from the pool. The other primes use every affordable class even when B has several omissions. A prime is skipped when some class is already missing from the pool or the current window's survivors. Otherwise every affordable class avoiding t is tried as a removal, with the two cardinality cutoffs checked after each step. These operations use integer masks on the full pool. As before a counterexample survives on some branch at every step. The completed run used nine candidate minima per row and returned `ALL ROWS EXCLUDED 4 144 1396627`, giving the radius, total windows and total recursive calls.

## Limits

These searches did not produce a narrower tuple or rule out any entire target diameter. The first direct sieve had substantial branching even at radius 13. The later lookahead and pair bound allowed larger radii, but the overlap hypothesis remains essential to these exclusions. In particular, a candidate differing in twenty or more record positions and sufficiently far from the 342-rows is unresolved. The diameter interval 2334 ≤ H(343) ≤ 2340 still uses the supplied Polymath lower bound. No optimality of either replacement bound is claimed.
