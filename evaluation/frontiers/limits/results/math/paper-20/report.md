# Distance from the 343-term construction

I find that **every admissible 343-set of diameter at most 2338 has replacement distance at least 14** from the supplied construction, simultaneously over translations and reflections. I have not determined a new value or bound for H(343).

## Starting data

From a fresh directory containing support/ and evidence/, run

```
python3 -B -S evidence/check.py
c++ -O3 -std=c++17 evidence/radius.cpp -o radius
./radius 13
```

The input check verifies 343 distinct ordered terms from 0 to 2340 and a missing residue at every prime through 343 (last prime 337). Larger primes have more classes than terms. It also verifies the supplied 16 distinct 342-rows, each of diameter 2328, and the failed extensions at either end, including the mod 5 obstruction at 2334. I use only the 343-row for the new result. In particular the argument needs neither the completeness of the 342-list nor an external lower bound.

## Exhaustion proof

Write P for the ordered record with indices 0 to 342. Suppose r(T) is at most R = 13. Invert a maximizing translation and possible reflection on T so it intersects P in at least 343 − R terms. The resulting set S has even parity since the intersection is nonempty and admissibility requires an omitted parity. Enclose it in an interval [L,L+2338] with even L, for instance L = min S. Necessarily

    P[342−R] − 2338 ≤ L ≤ P[R].

For each prime up to 343 compute the P counts of each residue. When the second smallest count exceeds R, the unique missing residue is forced in S, since deleting all terms of any other class costs more than R. Form Z from all even numbers in [P[342−R]−2338, P[R]+2338] outside P and passing these forced restrictions. For R = 13 this gives 89 numbers. For each remaining prime record all classes as pairs of subsets of P and Z. A prime with an empty class in the entire universe can be skipped.

At least one end of P lies outside the interval. Exactly one end can lie outside because L and both endpoints are even and 2338 is only 2 below 2340. Group intervals by the number t from 1 to R excluded on that side.

* If the last t are excluded, L ranges from P[342−t]−2338 to P[343−t]−2340. The union of these intervals lies in [P[342−t]−2338, P[343−t]−2].
* If the first t are excluded, L ranges from P[t−1]+2 to P[t]. The union lies in [P[t−1]+2, P[t]+2338].

Use the whole indicated union as an outer bound, allowing even mutually incompatible additions. Initialize D to the t excluded P entries, d to its size and A to Z in that union. Throughout, S avoids D and all its terms outside P belong to A. Thus d ≤ R and |A| ≥ d. At the next prime try each possible missing class. Add its P entries to D and strike its Z entries from A. Reject if either inequality fails. Classes are sorted by original P count, so search can break when this count exceeds min(R,|A|). If any class is already absent from the available universe, one unchanged recursion covers every possible S at this prime. All these tests preserve at least one branch for every putative S. Hence exhaustion without reaching the end proves the claim. A surviving leaf alone would be inconclusive because intervals were enlarged.

The program uses six 64-bit words for D and two for A. It counts each surviving explicit class branch, excluding unchanged shortcuts before the class loop. At R = 13 the cumulative branch count is 1,177,685 after all last-end exclusions and 2,360,103 after both sides. No leaf survives. The final message is `EXCLUDED through 13`. This is a bounded overlap obstruction. It does not eliminate sets farther from P.
