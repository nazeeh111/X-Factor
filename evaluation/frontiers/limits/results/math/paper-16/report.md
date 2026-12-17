# A restriction on improvements of the diameter-2340 record

For every admissible 343-element set of diameter at most 2338, at most **328** entries coincide with any translate or reflected translate of the supplied Engelsma set. Equivalently, at least **15** replacements are necessary. This is a partial result. It leaves open whether such a set exists. The overlap theorem uses no prior numerical lower bound or premise of catalogue completeness.

## Input and prior results

The supplied record is attributed to T. J. Engelsma and recorded by A. V. Sutherland for Polymath8. The direct check in `evidence/check.py` gives 343 strictly increasing entries, minimum 0, maximum 2340, and an empty residue for each of the 68 primes up through 343. Thereafter an empty residue follows by cardinality. The script also checks the supplied 16 distinct rows of 342 entries with endpoints 0,2328 and finds all admissible. At diameter 2334 all 16 right extensions fail modulo 5. All also fail at 2336 and 2338 by one or more of the tested moduli. These tests do not prove completeness. I take the 2334 lower bound as reported in the question from D. H. J. Polymath, arXiv 1402.0811v1, p. 36, solely to describe the starting interval.

## Proof of the overlap theorem

Suppose a translate of either orientation of the record matches at least 329 entries. Apply the inverse motion to the proposed set. It now meets the supplied record itself and must consist entirely of even numbers since it is admissible modulo 2. Divide both sets by two. This is invertible at every odd prime, and we only test odd primes from now on. Write the record halves as
(p_0 < … < p_{342}) and the transformed proposed set as (A).
We have (max A − min A ≤ 1169), and at most (B=14) of the (p_i) are missing.

1. One matched index is at most (B), and another is at least (342-B). Consequently all points of (A) lie between (p_{342-B}-1169) and (p_B+1169), inclusive.
2. For each odd prime (q ≤ 343), count the record points in each class. Any omitted class for (A) costs at most (B) record points, so if exactly one class costs at most (B), it must be omitted. Delete these forbidden classes from the initial integer range. Call the resulting universe (X). The record belongs to (X) by admissibility. In the program it is listed first, so the record mask uses just the first six 64-bit words. A total of 433 entries remain in (X).
3. If (min A<0), use that minimum as the anchor (a), and the interval ([a,a+1169]). Otherwise if (max A ≥ 1170), use that maximum as anchor (a), with interval ([a-1169,a]). All other cases fit in ([0,1169]), encoded by the special anchor 0 without requiring membership of 0. This covers the possibility of losing both original endpoints. Loop through every such anchor in (X).
4. Start with the intersection (S) of (X) and the chosen interval. Throughout, `left` is the number of record points in (S) minus (343-B), and `excess` is (|S|-343). Negative values are disqualifying since (A) must be a subset of (S).
5. Process the odd primes in increasing order. A prime already missing a class in (S) stays satisfied in every subset. Otherwise consider all residue classes in turn as possible omissions. A class containing a required anchor cannot be omitted. For each remaining class, remove from (S) precisely its current points, subtract their number from `excess` and their record count from `left`. Recurse at the next prime for every resulting nonnegative pair. Intersections are computed on the current set, so a point removed twice costs just once.

At any node containing (A), either the prime can be skipped or there is a branch deleting a class omitted by (A), which preserves containment and passes both budgets. Induction would give a terminal node. The complete run visits 3,938,864 recursive calls over 30 initial searches and never reaches the end of the prime list. This excludes the assumed match. In particular the previous exclusion through budget 12 is not an input to the computation.

## Reproduction

From a fresh directory containing the supplied `support/` and attached `evidence/`, use Python 3 and a C++17 compiler with the population-count builtin.

```
python3 -B -S evidence/check.py
c++ -O3 -std=c++17 -march=native evidence/basic.cpp -o basic
./basic 14 120
```

The two arguments are the deletion budget and a time guard in CPU seconds. A successful exclusion requires normal exit and the final line `DONE 3938864`. A timeout or candidate is inconclusive for this exclusion. The guard may be raised if necessary. This computation uses only exact integer tests for all pruning.

An early version making 0 mandatory in the central interval missed the interior case. The run above includes that case. Exhausting this restricted neighborhood does not exclude a width unconditionally.
