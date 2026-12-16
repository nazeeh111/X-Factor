# An exclusion around the supplied 343-tuple

**Claim.** For every admissible 343-element set of diameter at most 2338, the replacement count in the question satisfies **r ≥ 17**. Thus even the best placement of the supplied record or its reflection can share at most 326 entries. This advances the supplied threshold of 13. It does not change the known bounds on H(343).

## Proof by exhaustive finite check

I use the supplied lower bound H(343) ≥ 2334. I do not use the earlier overlap result, the classification for 342, or any assumption about uniqueness of the record. My input P is the set in support/engelsma.txt. The program checks that it consists of 343 strictly increasing integers from 0 through 2340 with both endpoints present, and that the minimum residue frequency is zero at every prime through 343. Larger primes are harmless by cardinality. This checks the starting upper bound directly.

Suppose r ≤ K, here K = 16. By applying the inverse of a maximizing translation or reflected translation to the proposed tuple we can fix P in the supplied orientation and have a tuple T sharing at least 343 − K entries with P. This inverse preserves admissibility and diameter. Write P[i] in increasing order starting at index zero. The left endpoint a of T must lie between P[342 − K] − 2338 and P[K] inclusive. Indeed the greatest shared point is at least P[342 − K] and the least is at most P[K]. The diameter d is one of 2334, 2336, 2338 by the lower bound and parity. We consider every integer a in that range and each such d, with b = a + d.

If P has a unique missing class at a prime and each occupied class has size greater than K, the same missing class is forced in T. Delete such forbidden points everywhere. For each interval [a,b], both endpoints must survive. Form U from all remaining integers in the interval, marking the old points in P. Skip intervals with fewer than 343 points or fewer than 343 − K old ones.

For each remaining prime through 343, omitting a residue class amounts to deleting a subset of U. If a class is empty the condition already holds. Otherwise list every class except those containing a or b or exceeding the available number of old deletions (initially the old count minus 343 − K). Process these primes in increasing order. At a node with available points V the slack is |V| − 343 and the old budget is |V ∩ P| − (343 − K). If a listed class is already empty we can skip the prime as further deletions preserve that condition. Otherwise branch over every listed class whose intersection with V fits both allowances, delete this intersection and decrease each allowance by its respective count. If there are no choices the node fails. This procedure preserves every possible T down at least one branch since a genuinely omitted class costs only points outside T. Each node advances past a prime, so the recursion terminates. A reached leaf would print FOUND and exit before the completion message. The run reached no leaf.

## Reproduction

In a fresh directory with support/ and evidence/ run

```
mkdir -p build
c++ -std=c++17 -O3 evidence/search.cpp -o build/search
./build/search 16 120
```

The arguments are K and a CPU timeout in seconds. Use assertions enabled. The range was −118 to 90, with 19 the first prime still to process. Exactly 43 interval pairs entered the recursion. The terminal line was

```
COMPLETE 16 43 9037499
```

The final field counts recursive entries. Per-interval counts can depend on sorting of tied classes if a successful leaf or timeout interrupts the search. There was no such interruption. A timeout or assertion failure cannot certify an exclusion. The 448-bit capacity is checked when building every universe. Negative residues are normalized into [0,p). Only integers are used for the mathematics.

The remaining obstacle is tuples with many replacements. A search within this neighborhood alone cannot exclude those tuples or provide a narrower example.
