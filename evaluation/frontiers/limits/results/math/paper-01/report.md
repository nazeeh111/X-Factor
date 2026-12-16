# A neighbourhood of the supplied record excluded

**Claim.** If T is an admissible set of 343 distinct integers and has diameter at most 2338, then r(T) is at least **23**. Thus no improvement on diameter 2340 can retain 321 or more entries of the supplied record in any translation or reflection. This does not rule out an improvement at larger distance.

## Premises and checks

I use the given H(343) ≥ 2334, H(342) = 2328 and the completeness up to translation of the 16 supplied optimal 342-tuples. I do not assume the reported bound on r. The verification routine in `evidence/exclude.cpp` uses trial division to list the primes through 343. It checks the length, strict increase, normalized endpoints and admissibility of the supplied record and the 16 distinct rows. All checks passed. For each row and d in {2334,2336,2338}, appending d or 2328−d fails admissibility in all 96 tests. Primes greater than the number of entries can never obstruct admissibility.

## Finite reduction

Suppose r(T) ≤ K. By an isometry of T we can align the comparison with the fixed supplied set P, keeping at least 343−K common entries. This handles both orientations even though P stays fixed throughout the computation. Admissibility modulo 2 and positive overlap give only even integers. The only possible diameters d are 2334, 2336 and 2338. Write a=min T and b=a+d. For the increasing record indexed from zero we must have

    P[342-K] − d ≤ a ≤ P[K].

Otherwise one end alone excludes over K entries. Deleting one extreme gives a 342-tuple of diameter at least 2328. Equality would give one of the checked forbidden extensions. Thus both extreme gaps L,R range independently through the positive even integers strictly less than d−2328. Each triple a,L,R requires a, a+L, b−R, b, excludes the two open terminal gaps, and allows only even points in [a,b].

## Exhaustion

For each placement start with all allowed points C. The two remaining budgets are |C∩P|−(343−K) and |C|−343. Either going negative is impossible for a superset C of T. Identify points by i=(x−a)/2. For an odd prime p, omitting a residue of x is equivalent to omitting a residue of i. A residue that contains a required point cannot be omitted. A class meeting C in n points including h record entries can be omitted only if n and h fit the respective budgets. A class unaffordable now can never become affordable later, since deleting its points also consumes the matching budgets.

In the first pass through primes, any already empty class suffices. Where there are zero possible classes reject, and where there is one, remove it immediately. A second pass builds the remaining constraints for depth-first search. For each still active prime, if a class has since emptied, skip the prime. Otherwise try every permitted class within budget, deleting its remaining points, updating counts of classes for later primes and recursing. Restore those counts and points on return. If total room is zero and a prime remains active, reject. Reaching the end would give a surviving pool of size at least 343, printed immediately and halting the run. No such pool occurs. This covers every possible T by following its omitted residues. The search never requires the record's omitted residues to be retained.

## Reproduction

With the supplied support files and evidence directory in a fresh working directory, run with assertions enabled

    mkdir -p build
    c++ -O3 -std=c++17 evidence/exclude.cpp -o build/exclude
    ./build/exclude 22

For K=22, 4159 gap and placement combinations reduce to 16 roots and 32,902,602 recursive calls, with final status COMPLETE. The optional second argument is a node limit (0 means unlimited), and the optional third argument restricts to one diameter (0 means all). I set the optional limit to 70,000,000 calls. The run finished without reaching it. Partial output cannot certify a bound.

No conclusion about tuples outside this neighbourhood follows. In particular, this search provides no new global bound on H(343).

## Related comparison with the published rows

There is a corollary for the 342-term optimum. For each supplied row Q one of 2+Q or 2330−Q has 330 entries in common with P (checked by direct set intersection, see `evidence/rows.py`). Thus no more than 12 entries of the aligned Q lie outside P. Any translate or reflection of Q admits the corresponding placement of P. Consequently any improved 343-tuple shares at most 320+12 = 332 entries with any placed row. At least 10 row entries would have to be removed and at least 11 new ones inserted. This inequality needs no assumption that the exhibited placement between Q and P maximizes their overlap.

## A necessary change of a small-prime residue

Normalize an improvement to minimum 0 in either orientation and choose a missing residue modulo each of 2, 3 and 5. Translate by the unique even a in [−14,14] that makes these chosen omissions coincide with the record's. This is possible by the Chinese remainder theorem, since the missing residue modulo 2 already matches and the even shifts represent all residues modulo 15. Every point now lies in [−14,2352].

For each prime through 53 the record has a unique omitted class. Sieving the whole last interval by those classes leaves just the following 21 points outside the record

    12 228 254 422 432 468 630 704 872 1142 1164 1310 1370 1392
    1428 1680 1748 1994 2168 2324 2342

The list is obtained by the direct residue check in `evidence/rows.py`. Since at least 23 points outside the record are necessary even for this particular comparison, every improvement in such a normalization **must occupy the omitted record class for some prime between 7 and 53**. This conclusion holds for every allowed initial choice of missing residues, including when there is a choice modulo 3 or 5.

To reproduce the two comparisons run `python3 evidence/rows.py`.

In fact at least **two** unique omitted residues among the primes from 7 through 139 must be occupied. The following elementary check uses the four required points. First keep a in [−14,14] only if a, b, a+L, b−R all avoid 1 modulo 3 and modulo 5 for some permitted L,R. The resulting possibilities and forced changes are

| d | a | Points forcing changes | Primes |
|---|---:|---|---|
| 2334 or 2336 | −12 | −12 | 23, 29 |
| 2334 or 2338 | −10 | −10 | 31, 43 |
| 2334 | 0 | 2334 | 7, 23 |
| 2334 | 8 | 12 | 59 |
| 2336 | −6 | −6 and either 2328 or 2324 | 11 and either 41 or 139 |
| 2336 | 12 | 12 | 59 |
| 2338 | 2 | 2334 | 7, 23 |
| 2338 | 14 | 2352 and 2348 | 19, 7 |

For example, at d=2338 the residues modulo 3 force both gaps to belong to {4,6}. At a=2, the right gap cannot be 4 since 2336 is 1 modulo 5. At a=14, it cannot be 6 since 2346 is 1 modulo 5. Every prime listed in the last column has its unique omitted record class represented by the indicated point, directly checkable from the record. The two cases with only 59 indicated also force a different change at a prime at most 53 by the preceding count.

## Reproducibility details for K=22

For convenience these are all surviving search roots after preparation, with the number of recursive calls for each. The first column is the left endpoint in record coordinates, with no reflection or positivity restriction.

| a | d | L | R | Calls |
|---:|---:|---:|---:|---:|
| 8 | 2334 | 4 | 2 | 21584239 |
| 48 | 2334 | 2 | 4 | 1189302 |
| −78 | 2336 | 2 | 6 | 60940 |
| −12 | 2336 | 2 | 2 | 41 |
| 18 | 2336 | 2 | 2 | 93 |
| 42 | 2336 | 2 | 6 | 1830415 |
| 42 | 2336 | 6 | 6 | 660852 |
| −76 | 2338 | 6 | 4 | 86 |
| −70 | 2338 | 4 | 6 | 120 |
| −58 | 2338 | 6 | 6 | 69 |
| −40 | 2338 | 4 | 4 | 1892043 |
| 44 | 2338 | 4 | 4 | 3609405 |
| 44 | 2338 | 6 | 4 | 1182223 |
| 50 | 2338 | 4 | 6 | 682227 |
| 62 | 2338 | 6 | 6 | 210509 |
| 74 | 2338 | 4 | 4 | 38 |

Earlier complete tests with K=13 and K=18 took 83,903 and 4,008,448 calls respectively, already showing that extending a local exclusion by this method grows expensive. I found no new construction. The global interval remains 2334 through 2340, and no entire normalized modulo-5 class has been excluded here.

## Independent check of a smaller neighbourhood

For K=13 I also ran the bit-mask recursion in `evidence/audit.py` using just P and the given H(343) ≥ 2334. This check does not use H(342), completeness of its optimal list or any terminal gap restriction. It keeps only the actual two endpoints mandatory. For each odd prime it drops from consideration residue masks that meet an endpoint or already cost too much overlap, and otherwise takes all choices with the two required remaining populations. The same monotonicity of the population bounds justifies these filters. Thus the weaker assertion r(T) ≥ 14 has a separate verification with fewer exact premises.

    python3 evidence/audit.py 13

The result was `complete 13 26 1281464` (replacement cap, viable endpoint windows, recursive calls).
