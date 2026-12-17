# Distance from the supplied record

**Claim.** Under the given lower bound of 2334, every admissible set of 343 integers with diameter at most 2338 requires at least **22 replacements** in the stated measure. At diameter 2334, with the supplied exact 342 classification, the bound rises to **23**. A separate calculation bounds overlap with any placed one of the sixteen supplied 342-tuples by **324**. These exclusions leave both bounds on H(343) unchanged.

## Inputs

The input check recomputes every prime up to cardinality by trial division, checks distinctness, ordering, endpoints and a missing residue for each such prime. Larger primes are automatic. This confirms the supplied Engelsma record of diameter 2340 and all sixteen supplied rows of diameter 2328. It also checks each listed right endpoint extension at 2334, 2336 and 2338 and the obstruction at 5 for 2334. I do not assume completeness of the rows in the replacement calculation or use a prior replacement computation. I use the lower bound 2334 from the question only to restrict diameters.

## Exhaustion argument

Write P for the record divided by 2, indexed from 0 through 342. Fix a replacement budget B. Suppose a counterexample had intersection of size at least 343−B with a translation or reflection of the original record. Apply the inverse isometry to the counterexample. Its parity must be even because it intersects the record and omits a class modulo 2. Divide by 2. The resulting T still omits a residue modulo every odd prime and has intersection of size at least 343−B with P. There is no extra test at 2 after division. Its endpoints L,R satisfy
```
P[342−B] − 1169 ≤ L ≤ P[B],    1167 ≤ R−L ≤ 1169.
```
Indeed otherwise one of the two excluded tails of P is already too big. The program loops over all these signed integer pairs inclusive. All modular operations on negative inputs return nonnegative residues.

For an odd prime p, if each occupied class in P contains more than B entries, T must use them all. Thus where there is exactly one missing class for P that class is forced for T. The code checks uniqueness for the initial segment of primes treated this way. For B=13 these are 3 through 19. Remove their forced classes from [L,R], rejecting if either endpoint is removed. Denote the remaining set by U. Reject if either slack is negative,
```
s = |U| − 343,    b = |U ∩ P| − (343−B).
```
At each further odd prime p through 343 in increasing order (last prime 337), enumerate all residue classes except those containing L or R. A missing class for T must appear here. For each class C the new slacks are s−|U ∩ C| and b−|U ∩ C ∩ P|. Branch by removing C iff both new slacks are nonnegative. If C is already empty in U, just move on with U unchanged. This shortcut suffices because any suitable subset of U automatically has a missing class at this prime. In all cases any putative counterexample in the parent survives in at least one child. A lack of leaves is therefore an exclusion, independently of any discretionary deletion at the end.

The implementation stores classes as lists of offsets from L and tracks current membership by a byte per offset. On return it restores exactly the active members deleted by that call. The preferred ordering of a hole of P changes no branch coverage. Results at B=13 were 255 endpoint pairs, 33 eligible after initial filtering, 1,289,636 recursive calls including single-child steps, and zero leaves. Two calls reached 139, neither went further.

## Reproduction

With the supplied support directory and evidence directory at the same level, run from their parent, keeping assertions enabled.
```
python3 -B -S evidence/inputs.py
c++ -O3 -std=c++17 evidence/replace.cpp -o replace
./replace 13 120
```
The second argument is a CPU time cap in seconds, which may be increased for replay. Require the explicit COMPLETE line and zero leaves. An interrupted run does not count.

## Stronger run

The same computation at **B=16** proves **r(T) ≥ 17**. The forced segment is now 3 through 17. I obtained 315 endpoint pairs, 43 eligible, 9,062,865 calls, zero leaves. The last reached prime was 139 in two calls. Replay with `./replace 16 120`.

## Faster replay

The separate implementation in `evidence/fast.cpp` uses the same endpoint reduction and slacks. It adds the following safe lookahead. For a current prime p ≥ 37 and any later q up to 89, one p-class and one q-class have at most one common integer in the interval because pq > 1169. If the current branch would delete c points, including d members of P, it is necessary that some endpoint-avoiding q-class **prior to the current deletion** have sizes at most s−c+1 in U and b in U ∩ P. It is also necessary that some such class have sizes at most s in U and b−d+1 in U ∩ P. Otherwise, deleting the union cannot fit in the available slacks. These two necessary tests are applied separately, so different q-classes may pass the two tests. The bounds are monotone in c and d. For each bound the code reduces the running maximum, testing successive values until the inequality passes or the maximum reaches zero. Zero on the c bound rules out a nonempty deletion, and empty deletions were already handled. Zero on the d bound still allows d=0.

For each indexed prime through 89, the masks represent allowed classes, classes with current cardinality ≤ t, and classes with current old-point cardinality ≤ t. Intersect these masks to test for some allowed class meeting two caps, or iterate all set bits to branch. The masks use two words per threshold. On deleting one live member of a class of size h the only threshold crossed is h−1. The bit there is toggled and toggled back on restoration, similarly for the old cardinality if applicable. Only thresholds up through the initial slacks are ever read by a search test, since it only tests lookahead at positive trial bounds. Above 89, the code counts directly, stopping early in each class only after violating an available slack.

A cross-check at B=16 returned the same 315 pairs and 43 eligible as the simple code. Lookahead reduced the tree to 5,530,041 calls. Again exactly two visits to 139 and none beyond.

## Main numerical result

At **B=21**, the faster implementation excluded all **417** pairs (58 eligible), for a total of **43,819,628** recursive calls, **11,582,516** cuts after lookahead and zero surviving leaves. This proves **r(T) ≥ 22** for the whole stated interval. The first branching prime is 17, with forced classes for 3, 5, 7, 11, 13. Terminal counts of calls by prime are 2,178 at 103, 97 at 107, 97 at 109, 17 at 113, two each at 127, 131, 137, 139, and zero beyond.

```
c++ -O3 -std=c++17 evidence/fast.cpp -o fast
./fast 16 120
./fast 21 120
```

The endpoint counts were checked separately with `python3 -B -S evidence/eligibility.py 21`. This scans original coordinates, with candidate lower endpoints ranging over all even integers between −2338 and 2340 (necessarily sufficient because there must be a common point). The respective minimum nonzero class populations at the first six odd primes were 170, 85, 55, 30, 26 and 19. The 58 eligible pairs split into 26 of diameter 2334, 14 of 2336 and 18 of 2338. Full lists of eligible starts are printed by the script.

## Relation to the supplied 342-rows

For every supplied row, `python3 -B -S evidence/overlap.py` finds maximum overlap **330** with the record. For each orientation it counts all pair differences, since a shift's multiplicity equals its intersection size. Thus the main exclusion already implies overlap at most 321+12=333 with any placed row. Indeed after placing the row, place its matching record in the same coordinates. At most twelve row entries are outside the record. This consequence needs no assumption about completeness for the listed rows, and applies to all optimal 342-tuples if the supplied classification is assumed complete.

### Direct exclusion around the whole family

A separate run strengthens this to **at most 324** points shared with any placed row. Equivalently an improvement must omit at least 18 entries from each such 342-tuple and include at least 19 new ones.

Indeed align the rows in original coordinates, replacing each x by 2330−x for rows with third entry 8 and by x+2 for the rest. Take their union, divide by two and call the result Q. The code checks that Q has 344 members with endpoints 1,1165. I excluded intersection at least 325 with **Q itself** under arbitrary placement. Since Q contains every aligned row, this proves the claim in every orientation, even for arbitrary combinations of points from those aligned rows.

Here is how the search changes. After undoing the placement in original coordinates the parity argument applies as before. A putative T at the stated overlap loses at most 344−325=19 members of Q. Thus
```
Q[324]−1169 ≤ L ≤ Q[19],   1167 ≤ R−L ≤ 1169.
```
The second slack is now |U ∩ Q|−325. Use the same forced-class test with threshold 19 and stop forcing at the first prime where there is no unique hole or some nonempty class has size at most 19. Q need not be admissible. The search only requires that T is. The executable's parameter 18 is 343−325, so its threshold for losses from Q is the parameter plus one. All pruning and the proof of coverage carry over with Q replacing P.

```
c++ -O3 -std=c++17 evidence/family.cpp -o family
./family 18 120
```

I obtained first branching prime 17, 393 pairs, 55 eligible, 27,514,345 calls, 7,590,906 cuts after lookahead and no survivors. Two calls reached 139, none went further.

## Positive control and exact diameter 2334

To check against a spurious empty search I also expanded the diameter to include the known witness. The small generator `evidence/control.py` makes an exact-diameter version from the fast source, with room for one extra offset. The positive control uses diameter 2340 and budget zero, so the only admissible answer at this overlap is the whole supplied record in its original position. The program returned it exactly. The comparison doubles the surviving entries and checks the full list. At budget zero the indexed stages are bypassed, so the B=16 cross-check above is complementary.

```
python3 -B -S evidence/control.py > control.cpp
c++ -O3 -std=c++17 control.cpp -o control
./control 0 120 1170 > positive.txt
python3 -B -S evidence/control.py check < positive.txt
```

At diameter 2334 the variant can also use the supplied terminal-gap argument. For this extra calculation I assume H(342)=2328 and completeness of the sixteen rows as reported in the question (D. H. J. Polymath, arXiv 1402.0811v1, p. 36). Deleting an endpoint bounds the gap by 6. Equality would extend a listed 342-tuple at 2334, impossible by the input check after reflection if necessary. Thus both gaps are 2 or 4. Equal gaps would cover all three classes modulo 3 since 2334 is divisible by 3, so in halved coordinates there is one gap 1 and one gap 2. At budget 22 the halved record forces missing residue 2 modulo 3. If L ≡ 0 modulo 3 then L+1 and R−2 must occur. If L ≡ 1 then L+2 and R−1 must occur. L ≡ 2 is impossible. The variant protects these interior points just as it protects the endpoints, including during initial filtering. Its exact-diameter envelope uses L ≥ P[342−B]−1167. The lookahead remains valid.

With `./control 22 120 1167` I obtained 142 pairs, 6 eligible, 10,246,926 recursive calls, 2,642,526 cuts after lookahead and zero survivors. The eligible halved starts were 4, 24, 25, 34, 45 and 55. Two calls reached 109 and none went further. Thus at **diameter 2334** the bound improves to **r(T) ≥ 23** under those extra premises.

## Limits

The supplied preliminary replacement bound of 13 was not used for pruning. The basic run exceeds it without lookahead and the stronger runs above extend the exclusion. The search for an improved tuple failed within these neighborhoods. No search result here rules out a more distant tuple. In particular neither entire residue class modulo 5 is excluded at 2334, and I have no improvement of the numerical interval 2334 ≤ H(343) ≤ 2340.
