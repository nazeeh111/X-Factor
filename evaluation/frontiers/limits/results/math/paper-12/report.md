# Distance from the supplied record

**Claim.** Under the given lower bound of 2334, every admissible set of 343 integers with diameter at most 2338 requires at least **14 replacements** in the stated measure. This is an exclusion around all copies of the supplied record. It does not by itself change either bound on H(343).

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
