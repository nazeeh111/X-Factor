# A neighborhood exclusion for the 343-term admissible tuple

**Claim.** For the supplied Engelsma record P and every admissible set T of 343 distinct integers with diameter at most 2338,

\[
 \max_{a\in\mathbb Z,\;e=\pm1}|T\cap(a+eP)|\le313.
\]

Equivalently, **r(T) ≥ 30**. This includes every placement of each possible shorter interval and both orientations. The computation improves on the stated prior replacement bound of 13. It does **not** tighten \(2334\le H(343)\le2340\) itself. It neither exhibits a shorter tuple nor excludes every tuple at diameter 2334.

## Evidence and assumptions

The comparison set P is the Engelsma example supplied via Sutherland's Polymath8 tables. I checked its 343 distinct entries, endpoints 0 and 2340, parity and an omitted residue for every prime through 343. For larger primes an omission is automatic. As a negative control I replaced 2340 by 2339 and the check rejected the result.

I use two prior computations allowed in the question, attributed there to D. H. J. Polymath, arXiv 1402.0811v1, p. 36, and Engelsma.

* An admissible set of size 343 has diameter at least 2334.
* The minimum diameter at size 342 is 2328 and the sixteen supplied rows exhaust the optima up to translation.

I checked the number, distinctness, normalization, diameter and admissibility of those rows. For each row Y and each D in {2334, 2336, 2338}, I tested both Y ∪ {D} and Y ∪ {2328−D}. All 96 extensions fail. These checks corroborate the starting observations. They do not independently establish the completeness of the table. No prior replacement exclusion is assumed.

The first premise also follows from the second with a small additional check. The script evidence/interior.py extends the same test to D=2330 and 2332, rejecting all 160 extensions across the five diameters. Every endpoint gap is at least 2, hence D ≥ 2330 by deletion. D=2330 requires a deleted span of 2328, now excluded. At D=2332 each endpoint gap must then be 2. After translation the four points 0, 2, 2330, 2332 cover all classes modulo 3. This independently recovers the stated lower endpoint given the exact 342-point premise.

## Exhaustion

Fix a replacement budget B. Suppose r(T) ≤ B. For an alignment realizing this, apply the inverse isometry to T, leaving P fixed. They share at least 343−B points. Since each admissible tuple has one parity and P is even, T is now even too. Divide both by two, writing Q for the halved P. From here through the search we use halved units. We need only the odd primes, since doubling back enforces parity and is invertible at every odd prime.

Write L and R=L+d for the transformed endpoints. With zero-based sorted indexing,

\[
 d\in\{1167,1168,1169\},\qquad Q[342-B]-1169\le L\le Q[B].
\]

Indeed at most B points of Q are absent, so L ≤ Q[B] and R ≥ Q[342−B]. The loop uses both limits inclusively, with nonnegative remainders also for negative sites. Neither the orientation nor the displacement is prescribed. On deleting either endpoint the new span must exceed 1164 by the 342-point premise and the excluded equality extensions above. Thus each endpoint needs a second site at positive distance strictly less than d−1164.

For each successive odd prime p for which Q has a unique missing class and every occupied class contains more than B points, T must omit that same class. Choosing another would cost more than B deletions. Apply this fixed sieve to the entire closed interval [L,R], stopping at the first prime failing this test. Discard any placement without both endpoints.

Let S be the surviving sites at a node, n its size and k its overlap with Q. Every feasible tuple represented at the node is contained in S. Reject if n < 343, if k < 343−B, or if either endpoint lacks the required second site. For each remaining prime through 343 proceed as follows.

1. If S already misses a residue, all subsets inherit this omission, so continue.
2. Otherwise try every class avoiding both required endpoints. Delete all its active sites, recurse at the next prime, then restore exactly these sites. While counting the class one can stop as soon as either size threshold would be violated.

At least one child retains any feasible tuple because it omits some class and contains both endpoints. Thus this test is exhaustive. If a node of sufficient size passes all primes, the program prints its survivors and stops before printing a completion line. We use only the absence of any such node.

### Faster pruning for primes 37 through 83

Two classes at different primes in this block share at most one site because the product of the primes exceeds 1169. This permits a lower bound on deletions following any proposed class of size s at the current prime p.

Start with h=0 and a bound of zero. Scan later primes in the block in increasing order. For each q let m be the smallest current size among classes that avoid the endpoints. If m > h+1, select q, add m−(h+1) to the bound, and increment h. Otherwise ignore q. Indeed the omitted class at q must have at least m sites now, of which at most h+1 can be charged to p and the h other previously selected classes. Hence s plus the bound cannot exceed n−343. This pruning holds for every choice of omitted residues.

The accelerated code stores the allowed residues of each current size in a pair of 64-bit masks per prime. Each deletion moves the corresponding class of every later prime down one size unless it contains a required endpoint. Restoration reverses the move. The minimum size is tracked by these unit changes. A class has at most 32 sites in the block, and the selected size is checked against the actual active list. The search continues as before beyond 83.

## Replay and checks

Use a fresh directory with the supplied support/ and the delivered evidence/. Compile with assertions enabled using a C++17 compiler with the count-trailing-zeros builtin, and use Python with integer bit counts.

```sh
mkdir -p build
c++ -O3 -std=c++17 evidence/exclude.cpp -o build/exclude
./build/exclude 13
./build/exclude 19
c++ -O3 -std=c++17 -DFAST evidence/exclude.cpp -o build/fast
./build/fast 19
./build/fast 22
./build/fast 25
./build/fast 29
python3 evidence/cross.py
python3 evidence/rows.py
python3 evidence/interior.py
```

The largest completed budget suffices for the claim. The smaller runs provide cross-checks and can be omitted for a shorter replay. Successful C++ runs end with `CLOSED` and the matching B, placements and nodes. Placements are counted after the initial sieve, size and endpoint tests. Counts of recursive calls depend on implementation, including its treatment of skips and entry into the accelerated block.

| Search | B | First variable prime | Placements | Nodes |
|---|---:|---:|---:|---:|
| Direct | 13 | 23 | 13 | 82,505 |
| Direct | 19 | 17 | 23 | 7,058,859 |
| Accelerated | 19 | 17 | 23 | 4,261,633 |
| Accelerated | 22 | 17 | 27 | 15,693,798 |
| Accelerated | 25 | 17 | 31 | 38,694,317 |
| Accelerated | 29 | 13 | 52 | 77,552,934 |

For B=13 the direct node counts in increasing (L,d) order are 18, 2, 2, 1, 5184, 1, 69584, 453, 5436, 1281, 501, 39, 3. A diagnostic direct B=22 attempt reached its preset 15 million node limit and established nothing for that budget. The accelerated run later completed it. I also tried varying the prime order, with little change in runtime at B=22. The proof uses the fixed-order results tabulated above. I tried extending to exactly 30 outsiders by additionally requiring n−k ≥ 30 and using the separate remaining allowances for record sites and outsiders. That run hit its wall limit during the placement loop. It is excluded from the proof. The full budget excluded here is 29.

The independent implementation in evidence/cross.py checks B=13 using the original units, the loose inclusive start range −2338 to 2340 from nonempty overlap, and immutable integer bit sets. It applies every prime with only one possible omission under the budget. It then considers each remaining full residue system with no class-intersection pruning. It reports `windows 13 calls 83078 budget 13 complete`. Here skipped tables can contribute separate calls.

## Consequence for the 342-point optima

For every supplied row Y, evidence/rows.py finds an alignment with P sharing 330 points. In file order the map is x ↦ 2330−x for rows 1, 4, 6, 8, 10, 12, 14, 16, and x ↦ x+2 for the others. This is a witness calculation. Optimality of the alignments is unnecessary.

For any placement of Y, place P correspondingly. At most 12 points of that Y lie outside the placed P. By the main result T meets the placed P in at most 313 points, hence Y in at most 325. Even with arbitrary translations and reflections, any improvement must therefore lose at least 17 entries of each 342-point optimum.

### Stronger restriction when the 342-point optimum fits inside T's span

Take T in original units with minimum 0 and maximum D. Let Y be any admissible set of 342 terms of diameter 2328 contained in [0,D]. The following separate bounds come from testing the published rows against necessary endpoint conditions. They do not assume the neighborhood exclusion.

| D | Normalized missing class mod 5 | Cases tested | At least this many points of Y are absent from T | Upper bound on intersection |
|---|---|---:|---:|---:|
| 2334 | 1 | 64 | 67 | 275 |
| 2334 | 3 | 64 | 133 | 209 |
| 2336 | unrestricted | 240 | 34 | 308 |
| 2338 | unrestricted | 288 | 68 | 274 |

Reflect both sets together so the first gap g of T is at most the last gap h. Both are positive even numbers less than D−2328. At D=2334 they are 2 and 4 by the stated modulo 3 argument. The four mandatory sites then occupy classes 0, 2 and 4 modulo 5, giving the two rows of the table. If both classes are missed both bounds apply.

Run `python3 evidence/interior.py`. An odd shift of a normalized Y has zero overlap. Thus take each of the sixteen normalized rows and each even shift a from 0 through D−2328. Reflection closure of the rows is also checked. For each possible gap pair, work in the coordinates of that row. The mandatory sites of T then become −a, g−a, D−h−a and D−a. At an odd prime p the omitted residue cannot contain a mandatory site. Each allowed choice costs all row entries in that class. When prescribing a missing residue modulo 5 subtract a from it too.

The script discards impossible cases, ignores primes that can be satisfied at zero cost, and bounds the number of simultaneous choices by 10,000 by omitting entire further prime constraints when necessary. For every retained prime all allowed choices are considered. For each combination the cost is the size of the **union** of lost row entries, using one bit per entry. A partial union at least as large as the current best cannot lower the minimum. This minimum is a lower bound for all admissible T in the case, since ignoring primes relaxes the conditions. The table uses the least of those lower bounds across the listed cases. The examples in the output locate weak bounds and need not be attainable.

For instance, at D=2334 the 341-point core of T after both endpoints are removed spans [2,2330]. Reaching 342 admissible points anywhere in this same interval would require deleting at least 66 of the core points in the class 1 case, or at least 132 in the class 3 case. This follows by subtracting the intersection bounds from 341. In particular this core would admit no single insertion within that span.
