# Restricting improvements to H(343) by overlap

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
