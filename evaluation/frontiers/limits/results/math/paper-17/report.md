# Rigorous exclusion around the 2340 record

**Result.** Every admissible set of 343 distinct integers of diameter at most 2338 has replacement distance at least **20** from the supplied diameter-2340 record, allowing arbitrary translation and reflection in the comparison. This is a partial result. It leaves the stated interval for H(343) open.

## Inputs and scope

The comparison set is the Engelsma example in support/engelsma.txt supplied via Sutherland's Polymath8 tables. I checked the 343 distinct entries, both extrema, parity, and an omitted residue for each prime through 343 by direct enumeration. As a negative control I changed the last entry to 2339, which the checker rejected. For any prime exceeding the cardinality there is automatically a missing residue.

I use the exact premises allowed in the question from D. H. J. Polymath, arXiv 1402.0811v1, p. 36, namely H(343) at least 2334, H(342) equal to 2328 and completeness up to translation of the supplied sixteen 342-term rows at diameter 2328. Completeness is a prior computational premise. My code checks the number, distinctness, normalization, diameter and admissibility of those rows and tests both endpoint extensions for each proposed diameter 2334, 2336 and 2338. All 96 extensions fail. This part, the endpoint deductions and the previous distance bound of 13 are background, not contributions of this search. The previous distance bound is not assumed.

## Reduction

Write P for the record in original units. Fix a budget B, and suppose that T meets the diameter and admissibility conditions with r(T) at most B. Translate and if necessary reflect T so that at least 343−B members coincide with P. These operations are invertible modulo every prime, and now both sets are even because they meet and each has one parity. Divide both by two, writing Q for the halved P. In this representation only odd primes need sieving because doubling back forces evenness and is invertible at all odd primes.

Let the halved, transformed T have endpoints L and R=L+d. We need every d in {1167,1168,1169}. With zero-based sorted indexing, L is at most Q[B] and R is at least Q[342−B], since no more than B members of Q are missing. Thus we loop inclusively from Q[342−B]−1169 to Q[B] for L. Both endpoints must survive. On deleting either endpoint the resulting diameter in halved units must exceed 1164 by the prior result and the checked impossibility of an extension at equality. Consequently each end must have a second point at a positive distance strictly less than d−1164.

For each successive odd prime p for which Q has a unique missing residue and every occupied residue contains more than B members, T must omit that same residue. Otherwise T would have to lose more than B record points. Apply this fixed sieve to the full closed interval [L,R]. The implementation stops this initial stage at the first prime where that test fails. It uses nonnegative remainders, including at negative coordinates.

## Complete search

At a node let S be the remaining set of sites, n its size and k its intersection size with Q. Every feasible tuple represented at this node is contained in S. Discard the node if n is below 343, k below 343−B, or an endpoint lacks its required second point. For each successive prime through 343 skip it if S already misses a residue, since all subsets inherit the omission. Otherwise at least one further site must be discarded. Try each missing residue in turn by deleting the entire corresponding class, except classes containing a required endpoint. While counting active sites of this class, one may stop as soon as the deletion would violate either size threshold. Mark those sites inactive for the recursive call, then restore exactly those marks.

For any feasible tuple in S, when a prime needs processing at least one of these children still contains that tuple, since the tuple omits some residue and includes both endpoints. Thus these are exhaustive branches, with no heuristic cost estimate. If all primes are passed in a node of sufficient size the code prints a survivor and exits before printing the completion line. The proof uses only the absence of such a node. No leaf must be assumed unique.

## Replay

In a fresh directory containing the supplied support/ and the delivered evidence/, with assertions enabled, run

```sh
mkdir -p build
c++ -O3 -std=c++17 evidence/exclude.cpp -o build/exclude
./build/exclude 13
./build/exclude 19
```

The B=13 run starts the variable sieve at prime 23. It has 13 endpoint placements after the initial tests. Their node counts in increasing (L,d) order are 18, 2, 2, 1, 5184, 1, 69584, 453, 5436, 1281, 501, 39, 3. The completion line is

```
CLOSED B=13 placements=13 nodes=82505
```

At B=19 the first variable prime becomes 17. The calculation gives

```
CLOSED B=19 placements=23 nodes=7058859
```

This excludes all budgets through 19 simultaneously, with no restriction on the comparison translation, orientation, or residue system beyond the proved necessary ones. The computation gives no nonexistence result for tuples farther from P.

A diagnostic B=22 attempt with the same algorithm stopped at its preset 15 million node limit and proved nothing for that budget.
