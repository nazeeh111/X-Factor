# A uniform obstruction near the Engelsma record for 343

**Claim.** Every admissible set of 343 distinct integers of diameter at most 2338 has replacement distance at least **21** from the supplied record, allowing all translations and both orientations. My exhaustion excluded budgets 0 through 20 together. This improves the stated pretrial bound 13. It does not yet change the interval for H(343).

I rely on the lower bounds H(343) >= 2334 and H(342) >= 2328 and the reported completeness up to translation of the sixteen optimal 342-tuples, as given in the question. The source for these premises is the supplied account of D. H. J. Polymath, arXiv 1402.0811v1, p. 36 and Engelsma's computation. No other optimality computation is required.

## Inputs and reduction

`evidence/starting.py` checks that the supplied record P has exactly 343 distinct entries, extremes 0 and 2340, and misses a residue modulo every prime through 343. Larger primes automatically have a vacant residue. The same check at 342 and diameter 2328 succeeds on all sixteen distinct rows, closed under normalized reflection. Adding a right endpoint of 2334, 2336 or 2338 to any row fails, and at 2334 the obstruction includes 5 in every case. Thus deleting either extreme of a hypothetical improvement leaves diameter at least 2330 by parity, the exact 342 premise and the row check. The script also prints diagnostics for odd primes after halving P.

Write B = P/2. Suppose T has replacement distance at most R. Select a placement attaining overlap at least 343-R, then apply the inverse translation and possible reflection to T, leaving the reference equal to P. Positive overlap forces all transformed entries even by admissibility mod 2. Divide by 2 to obtain S. For odd primes this preserves the omitted-residue condition. All remaining coordinates below are in these half units.

* The diameter d is 1167, 1168 or 1169. If a = min S and B is indexed from zero in increasing order, then B[342-R]-d <= a <= B[R]. This follows from losing at most R points beyond either end. This covers **every** shift, including negative shifts, with no restriction on which end has the shorter gap.
* Enumerate the two terminal gaps l,h independently from 1 to d-1165 inclusive. Require the four sites a, a+l, a+d-h, a+d. Delete the open terminal gaps from [a,a+d]. Write b for the number of B points absent already and reject b > R.
* For each odd prime q <= 83, B misses exactly one residue (checked). If the smallest nonempty residue count in B exceeds R, then that missing class is forced, since losing a different class costs too many points of B. Remove all such forced classes. Reject any loss of a required site. The remaining reference loss budget is c = R-b, unchanged by forced classes.

## Exhaustion proof

`evidence/radius.cpp` indexes sites internally by i = x-a. The split stage branches for each remaining prime through 83. Either retain the reference omission and remove all sites in it (unless a required site would be lost), or mark this prime changed. Changing requires the eventual omission of **some other** class avoiding all four required sites. These cases cover any feasible S even if multiple omissions are possible. For changed primes all deletions are postponed, so only non-reference sites have been removed during the split.

The following pruning is safe. For each changed prime q, let m(q) be the minimum number of currently present reference sites in an eligible other class. A residue class modulo q and one modulo p for distinct primes meet in at most 1+floor(d/(pq)) sites of the interval, by coprimality. Therefore for any subfamily F of changed primes we must lose at least

    sum_{q in F} m(q) - sum_{p<q in F} (1+floor(d/(pq)))

additional reference sites by the two-term inclusion-exclusion inequality. The code tries a subfamily seeded by the latest change, adding earlier changes with positive contribution, and rejects when this exceeds c. It also rejects individual minima above c. No claim of optimal subfamily selection is involved.

At a completed split let V be the remaining pool. We need to lose at most |V|-343 sites in total from V. A negative slack rejects, as does the analogous inclusion-exclusion bound on all sites for any prefix of changed primes. Here minimization excludes options costing more than c reference points. Primes above 83 already missing a residue on V are automatically satisfied and stay so after deletions.

For all changed primes and all unsatisfied larger primes through 343, the recursive solver enumerates eligible omitted classes. A class touching a required site is forbidden. For a changed prime the reference omission is forbidden as this case was separately covered. Any eligible empty class satisfies the prime permanently. Otherwise a choice must fit both remaining budgets by actual counts on the current pool. Zero choices rejects, and we branch on a prime with fewest choices by removing all sites in each chosen class, subtracting the two counts, and continuing with that prime discharged. A hypothetical S is never lost along the branch choosing its vacant classes. Conversely if all primes are satisfied, any excess sites can be trimmed to 343 while retaining the four endpoints and at least 343-R reference points (discard unneeded non-reference sites first). The exclusion uses only the necessity direction.

## Reproduction

Run from a fresh directory containing `support/` and `evidence/`, using Python 3 and a C++17 compiler with assertions enabled.

```
mkdir -p build
python3 -B -S evidence/starting.py
c++ -std=c++17 -O3 evidence/radius.cpp -o build/radius
./build/radius 13 83 120
```

The third argument is a CPU-seconds guard, which may be increased. An EARLY message or a nonzero exit is incomplete. The completed results at R=13 are below. A case here has passed initial range, forced omission and individual mandatory change filters. Leaves count completed splits with nonnegative slack reaching the all-site bound. Nodes include recursive solver calls.

    d    a  l h  b   leaves  nodes
    1167 4  2 1  2   1032    310876
    1167 24 1 2  8    146      3846
    1168 -39 1 3 11     1         0
    1168 21 1 3  6     96      4510
    1168 21 3 3  7     32      1410
    1169 -20 2 2 5    208     18566
    1169 22 2 2  7    289     12305
    1169 22 3 2  8    146      3821
    1169 25 2 3  9     66       964
    1169 31 3 3 11      5        17
    DONE shifts 15 cases 10 leaves 2021 nodes 356315 wins 0

The shifts counter counts gap configurations reaching the initial prime filter's end, including cases later rejected. Endpoint facts alone allow these candidates. The branching over replacements and all remaining primes is the new exclusion.

### Extension and positive control

The same solver with `./build/radius 15 83 120` also completed, an intermediate bound of at least 16 replacements. This covers 0 through 15 uniformly, superseding the first bound above. The additional endpoint configuration (1168,-6,1,1) fails before reaching a leaf.

    d    a  l h b leaves nodes
    1167 4 2 1 2 1728 1308193
    1167 24 1 2 8 544 25596
    1168 -39 1 3 11 38 236
    1168 -6 1 1 2 0 0
    1168 21 1 3 6 352 34252
    1168 21 3 3 7 192 12267
    1169 -20 2 2 5 592 111668
    1169 22 2 2 7 896 77906
    1169 22 3 2 8 544 25408
    1169 25 2 3 9 289 10509
    1169 31 3 3 11 66 1018
    DONE shifts 15 cases 11 leaves 5241 nodes 1607053 wins 0

As a positive control, `./build/radius 0 83 120 1170 1170` returned WIN with a = 0, gaps 1,5 and the 343 supplied entries. The extra command arguments restrict the run to the specified range of half-diameters. In particular the program permits the known configuration just outside the target interval.

## Faster bound for the recursive solver

The variant `evidence/fast.cpp` keeps the same split, and maintains two counts per residue of each outstanding prime, one for all sites and one for reference sites, updating them upon deletion and restoring them after recursion. It processes the first unsatisfied prime q, after dropping every already satisfied one. For each other unsatisfied prime p, take the minimum sizes from among legally available classes fitting *both* current budgets. Minimize the total-site count and the reference count separately. The bound need not be attained jointly.

To limit a prospective deletion X for q, run the same greedy two-term inclusion-exclusion bound on later primes with q already included, separately for each count. Thus for a selected subfamily F of later primes, the total cost is at least

    |X| + sum_{p in F} m(p) - sum_{p in F} (1+floor(d/(p*q)))
        - sum_{p<r in F} (1+floor(d/(p*r))).

The reference-site calculation substitutes the reference size of X and reference minima. Each sum following |X| can be computed before choosing X. In the ordered list of primes the floor term vanishes for pairs both at least 37, since 37 squared exceeds the diameter in half units. Skipping negative increments just chooses a smaller subfamily. This removes provably impossible branches without restricting feasible choices.

This version completes the uniform exclusion for R = 18.

```
c++ -std=c++17 -O3 evidence/fast.cpp -o build/fast
./build/fast 18 83 120
```

    d    a  l h b leaves nodes
    1167 4 2 1 2 3520 2095288
    1167 24 1 2 8 2097 84148
    1168 -39 1 3 11 251 1570
    1168 -6 1 1 2 0 0
    1168 21 1 3 6 864 88295
    1168 21 3 3 7 672 33062
    1169 -20 2 2 5 1728 162029
    1169 22 2 2 7 2768 271315
    1169 22 3 2 8 2097 85379
    1169 25 2 3 9 1457 41573
    1169 31 3 3 11 544 8801
    DONE shifts 20 cases 11 leaves 15998 nodes 2871460 wins 0

The full R = 20 run also completed. The final result **r(T) >= 21** uses this run alone, without relying on the smaller runs. To reproduce it, use `./build/fast 20 83 120`. For this budget, omissions up through 13 are forced, and the code splits on 17 and 19 too. Some additional shifts pass the early filters but are excluded before a leaf.

    d    a  l h b leaves nodes
    1167 4 2 1 2 5632 5372379
    1167 24 1 2 8 3553 287004
    1168 -39 1 3 11 659 8888
    1168 -6 1 1 2 0 0
    1168 9 1 1 4 1 0
    1168 21 1 3 6 1344 423589
    1168 21 3 3 7 1056 153003
    1169 -38 3 2 10 0 0
    1169 -35 2 3 9 0 0
    1169 -29 3 3 7 0 0
    1169 -20 2 2 5 2928 413849
    1169 22 2 2 7 4320 872462
    1169 22 3 2 8 3553 288695
    1169 25 2 3 9 2768 166052
    1169 31 3 3 11 1457 45380
    DONE shifts 34 cases 15 leaves 27271 nodes 8031301 wins 0

## A consequence for every optimal 342-tuple

There is an additional common feature of the examples. In half units, the supplied record can be reflected and placed at [158,1328] by mapping x to 158+(2340-x)/2 in the original notation. Every one of the sixteen rows in half units can be reflected if needed and placed at [163,1327]. In these coordinates, the record and each row overlap in 330 sites, and all their entries are coprime to every odd prime through 53. The individual alignments and counts can be checked by `python3 -B -S evidence/centers.py`.

For any placement of a published row in the original units, one can place the record so the two sets overlap in 330 sites. At most twelve of that row's sites lie outside the aligned record. The uniform bound 21 above therefore also proves that **at most 334 sites of any translated or reflected optimal 342-tuple** can lie in a proposed improvement. Indeed at most 322 can be shared with its aligned record. This rules out deleting fewer than eight entries of an optimal row and filling to size 343. The argument applies to all optimal rows under the stated completeness premise.

## Excluding an entire family of small-prime sieves, independently of overlap

**Additional obstruction.** For every putative improvement T and every integer C within 2,000,000 of its midpoint in original units, there exist x in T and an **odd prime q <= 47** with x congruent to C modulo q. Thus an improvement cannot be generated by omitting the residue of such a single C simultaneously for all these primes. In contrast, the supplied record and all sixteen optimal rows are compatible with such a common omission through 53, as the previous check shows. This assertion allows arbitrary omissions for every larger prime, and has no replacement limitation.

Here is the reduction for the search parameter A = 1000000, giving midpoint radius 2A. Translate T to start at zero and reflect both T and C if necessary to put C on the left of or at the midpoint. Its entries are now 2i, where 0 <= i <= d, and d-2A <= C <= d. Put a = floor(-C/2), which belongs to [-585,A]. For even C take b=1 and s=0, and for odd C take b=2 and s=1. Then 2i-C is either twice or exactly

    b*(i+a) + s.

Consequently, avoiding C modulo every odd prime through the cutoff requires a full 343 sites among the survivors y of the sieve b*y+s nonzero modulo every one of those primes, in [a,a+d]. This covers all translations and reflections. The role of the common C is deliberate. General admissibility permits different residues, whose simultaneous Chinese remainder representative may lie much farther away.

`evidence/center.cpp` runs both progressions, scanning a in [-585,A] by considering every survivor as a possible left endpoint. It checks a+d is a survivor and that the closed subarray has at least 343 elements. It tries all pairs of surviving sites within d-1165 of their respective ends as the inward neighbors, discarding the open gaps as in the first search. Shift back by a for the remaining prime tests. Only for this second search there is no reference tuple at all.

For each prime above the cutoff through 343, ignore it if the pool already misses some class. Otherwise maintain the counts of its classes, with 1000 substituted for any class meeting a locked endpoint or neighbor. This sentinel cannot be reduced to a legal choice, as the initial pool has at most 450 sites, checked by assertion. For each prime the stored minimum is over the legal choices. Every recursion chooses a prime of largest current minimum, limiting its deletion by the same inclusion-exclusion subfamily bound on current counts described earlier. Each surviving branch removes every site of the selected class. Update counts of other primes with one decrement per removed site, updating each minimum by comparing its previous value with the new values of the changed counts. A prime attaining minimum zero can be discharged. A minimum exceeding remaining slack rejects immediately. Restore the decrements on return. Thus the algorithm branches over all feasible omissions, with allowed total loss equal to the number of remaining sites minus 343.

```
c++ -std=c++17 -O3 evidence/center.cpp -o build/center
./build/center 47 1 2 -585 1000000 120
```

Results (cumulative, with b=1 followed by b=2) are

    b 1 intervals 214565 large 256 subcases 103 lives 71 nodes 10452199
    b 2 intervals 428834 large 352 subcases 139 lives 104 nodes 10535568
    DONE

Here intervals have both endpoints, large means at least 343 sites, subcases are enumerated gap configurations, and lives counts those entering the recursive solver. DONE without a WIN certifies completion. A trial with cutoff 43 and A=50000 was stopped at a CPU guard, with no conclusion for that version.

For comparison, the narrower search with cutoff 53 at A=1000000 also completed. Run `./build/center 53 1 2 -585 1000000 120` to reproduce the following counters.

    b 1 intervals 206565 large 182 subcases 66 lives 63 nodes 2825837
    b 2 intervals 412832 large 271 subcases 99 lives 94 nodes 2863495
    DONE

I also retested the known diameter-2340 record with `./build/fast 0 83 120 1170 1170`. It was recovered with a=0 and the expected half-gaps 1 and 5. The two recursive variants agree on this positive control.

## Scope

The first exhaustion permits arbitrary omissions and bounds distance from the given tuple. The second imposes a common small-prime omission near the midpoint but permits arbitrary distance from the record. Together they require any improvement to replace at least 21 terms and leave the indicated family of common omissions. Neither excludes a whole diameter. I have no smaller admissible example and the numerical bounds I can justify on H(343) itself remain **2334 <= H(343) <= 2340**.
