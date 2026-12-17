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

For K=22, 4159 gap and placement combinations reduce to 16 roots and 32,902,602 recursive calls, with final status COMPLETE. The optional second argument is a node limit (0 means unlimited), and the optional third argument restricts to one diameter (0 means all). The same completed counts were obtained with a 70,000,000 node limit. Partial output cannot certify a bound.

No conclusion about tuples outside this neighbourhood follows. In particular, this search provides no new global bound on H(343).
