# Local exclusion for the 343-point record

**Claim.** Let P be the supplied Engelsma 343-set and let T be any admissible
343-set of diameter at most 2338. Then, under the stated endpoint premises,

    |T ∩ (a + eP)| ≤ 318      for all integers a and both signs e,
    r(T) ≥ 25.

The calculation excludes every replacement budget through 24. In particular
it goes beyond the stated pretrial lower bound of 13. The first part of the
calculation, through budget 17, uses no results about H(342), H(343) or
previous overlap exclusions. The argument leaves the interval for H(343)
itself open. The computations found no narrower tuple and do not exclude any entire
diameter.

## Input checks and premises

The file evidence/audit.py checks 343 distinct even entries of P with
minimum 0 and maximum 2340. It tests coverage directly for all 68 primes
through 343. No prime is covered, and larger primes are automatic.

For the endpoint and common-omission calculations, I use the supplied lower bound H(343) ≥ 2334,
H(342) = 2328 and the reported completeness of the sixteen optimal 342-sets
up to translation (Polymath, arXiv 1402.0811v1, p. 36, as given in the
question). I have not reproduced that prior enumeration. The same script
does check that the sixteen supplied normalized rows are distinct,
admissible and have the stated size and diameter. All sixteen fail each of
the six individual additions -10, -8, -6, 2334, 2336, 2338. Both additions
producing diameter 2334 cover every residue modulo 5 in every row.

## Geometry shared by both searches

Fix any placement with at most b mismatches, for one of the budgets below.
Apply its inverse translation and reflection to T, so the reference becomes
P. There is at least one common entry. Since P is even and the transformed
set omits a residue modulo 2, both sets now consist of even numbers. Divide
both by 2, giving the sorted reference Q and the candidate A. This preserves
the omission condition at odd primes. Define the actual loss

    h = |Q ∖ A| = |A ∖ Q| ≤ b.

Index Q from 0. The minimum s of A lies in the inclusive range

    Q[342-b] - 1169 ≤ s ≤ Q[b].

Otherwise the last b+1 or first b+1 elements of Q would be lost. This
reduction accounts for the unbounded translations and both orientations.
The first search uses the whole interval [s,s+1169], so it covers smaller
diameters too.

Consider odd primes through 343. Where Q has exactly one missing residue,
call that the reference omission. If every other residue contains more than
b elements of Q, this omission is forced in A. Sieve the interval by all
these forced omissions and skip any choice of s they eliminate. Take the
remaining primes with a unique reference omission as search levels.
Ignoring primes with several missing residues on Q is a relaxation. Any
true solution still has to pass all the levels we do use.

## The exhaustion and its invariant

A search root is an allowed region together with some required entries.
At first these are just [s,s+1169] after the forced sieve, and the required
entry s. The endpoint variant below restricts this region further. The
current survivors consist of the entries of Q still present and a set Y of
available positions outside Q, stored as a mask. Let D count the lost
entries of Q. Initially these are exactly the ones outside the region.

An interval of losses l ≤ h ≤ b requires all three inequalities below.

    D ≤ b,       |Y| ≥ D,       |Y| ≥ l.

Indeed, 343-D original positions remain and we need 343 positions in all.
Every further removal is monotone. For each prime we can skip the whole
level if any residue is already absent. Otherwise try every residue as an
omission, except residues meeting a required entry. Drop options which
together with the root losses already exceed b. For each other option,
clear the corresponding outside positions from Y and mark the corresponding
Q indices lost, counting only newly lost indices. Apply the three tests
above. Undo the marks after returning from a branch.

For completeness, suppose a valid A is contained in the current survivors
and includes the required entries. One of the residues it omits at the next
level must preserve A and pass all three tests. If an omission removes
nothing, that one branch alone preserves every such A. Thus it is sufficient
to stop trying alternatives after such a branch. Induction gives a surviving
leaf for every putative solution. A surviving leaf would require further
checks under this relaxation. No search below reached a leaf.

## First calculation, without endpoint premises

The implementation in evidence/search.cpp uses a Boolean array to mark Q
losses and a two-word mask for Y. Root options are ordered by initial Q cost.
The second and third runs use the preceding exclusions to raise l. The
forced primes for the first two runs are 3, 5, 7, 11, 13, 17, 19, omitting
2, 3, 5, 8, 2, 2, 17 respectively in the divided coordinates. The third
run moves 19 to the branching levels.

| l | b | Inclusive range of s | Minima after forced sieve | Calls observed | Leaves |
|---|---|---|---|---|---|
| 0 | 13 | -47 to 37 | 29 | 2,082,503 | 0 |
| 14 | 15 | -55 to 42 | 34 | 6,776,604 | 0 |
| 16 | 17 | -64 to 46 | 40 | 20,332,057 | 0 |

The counts of calls may vary with tie ordering by the C++ sort. The test
of completion is normal exit with the final total and no reported leaf.
These calculations already imply r(T) ≥ 18.

## Second calculation, using the supplied endpoint information

Let the first two entries of A be s,u and the last two v,t in increasing
order. The endpoint premises imply

    1167 ≤ t - s ≤ 1169
    s + 1 ≤ u ≤ t - 1165
    s + 1165 ≤ v ≤ t - 1.

Deleting an endpoint leaves diameter at least 1164 in divided coordinates.
Equality would give one of the excluded extensions after undoing division
and normalizing. These are background deductions.

For b = 22 and 24, evidence/endpoints.cpp enumerates all s in the same formula
above, all t in that width range and every corresponding u,v. All four
positions must survive the forced sieve. They are required entries.
The allowed region before sieving is now {s,t} together with [u,v].
The same search invariant applies, with l = 18 justified by the first
calculation.

This implementation also forces some omissions dynamically. For each prime
it separates out the reference omission, which costs no Q entries. For
each other eligible omission the cost is its current number of remaining
Q entries. When a newly lost Q index belongs to an eligible omission at a
later level, the search decreases that omission's cost by one. A child
inherits a private copy of the minimum alternative costs, updated by
comparison after each decrease. Restoring the costs after the child
restores the parent state. A minimum of 255 means there is no eligible
alternative.

If the minimum at a future level exceeds b-D, every alternative would
force too many total losses, regardless of whether another prime will also
remove some of those entries. Therefore the reference omission is compulsory.
If disallowed, the node is impossible. Otherwise all its outside positions
can be cleared immediately. All such deductions can be applied together.
The search handles successive reference omissions in place, so its call
counts have a different meaning from those of the first calculation.

I obtained **36** choices of the four terminal positions after the forced
sieve, **19** roots after the initial feasibility tests and **26,771,234**
calls with **zero leaves**. Hence the loss interval 18 through 22 is
excluded as well.

The final run uses l = 23, justified by the preceding exclusions, and
b = 24. There were **39** choices of the four terminal positions after
the fixed sieve and **21** feasible roots. The run completed **41,616,153**
calls with zero leaves. This excludes losses 23 and 24, giving r(T) ≥ 25.

An independent root count in evidence/roots.py builds explicit residue
sets on Q. It checks whether, for each prime separately, some permissible
omission would leave total losses within budget when united with the
losses imposed by the four positions. It gives the same 36 and 39 initial
choices and the same 19 and 21 feasible roots. The inclusive s ranges are
[-77,66] for b = 22 and [-82,72] for b = 24. The fixed odd primes are
3, 5, 7, 11, 13 in both runs. This check covers initialization only.

## Reproduction

Run from a fresh directory containing support/ and evidence/. Use Python 3
with assertions enabled and C++17 with the population-count builtin. The
last search argument is a CPU limit in seconds, which can be raised. Both
programs exit 1 on an unexcluded leaf and 2 on a time cutoff. Require
normal exit and a final summary in each case.

```
python3 -B -S evidence/audit.py
python3 -B -S evidence/roots.py
c++ -O3 -std=c++17 evidence/search.cpp -o search
./search 13 0 120
./search 15 14 120
./search 17 16 120
c++ -O3 -std=c++17 evidence/endpoints.cpp -o endpoints
./endpoints 22 18 120
./endpoints 24 23 120
```

## A second restriction on the omitted residues

There is additional structure in P. For Q = P/2, every **1328 − q**
with q in Q avoids divisibility by every odd prime through 53. This
can be checked directly on the record. A natural attempt at a narrower
set is to move the interval while keeping this common choice of omitted
residues and then to choose the omissions for larger primes freely.

Here is the scope of a separate exhaustive test. Put
X = {(x − min T)/2 : x in T}. For an improvement T it is impossible
to find an integer s and a nonnegative integer j such that, with a = 2^j,
every z = s + a x for x in X satisfies

    |z| ≤ 1,000,000
    z is divisible by none of the odd primes through 53.

For clarity, s and a are new variables in this test. Since a is invertible
modulo every odd prime, this prescribes only one omission per small
prime. The other primes are unconstrained except for admissibility.
The finite radius is essential. No claim is made about arbitrarily large
representatives of the omitted residues.

**Proof.** Let d = max X. By the same endpoint premises d is 1167, 1168
or 1169. Write N = 1,000,000. We can divide a,s by 2 together while
both are even. We can reflect X to d − X and replace s by −s − a d
so that 2s + a d ≥ 0. Neither operation disturbs the required
nondivisibility. This leaves exactly the following range to consider
before testing individual widths.

    a = 1, 2, 4, ...  with 1167a ≤ 2N
    max(−N, −floor(1169a/2)) ≤ s ≤ N − 1167a
    s odd if a > 1.

The program evidence/rough.cpp sieves the absolute values 0 through N.
It scans the starts in each residue class modulo a using a rolling count
of the survivors at indices 0 through 1167. Fewer than 341 here cannot
give 343 even with both extra positions. For each exact width d, require
both endpoints, 2s + a d ≥ 0, s + a d ≤ N, and at least 343 survivors.
This gives 271 placements. Require the first internal point
u and last internal point v as before, now with minimum 0 and maximum d.
After restricting survivors to {0,d} and [u,v] this gives 99 search
roots having at least 343 points.

At a node with survivor set S put slack = |S| − 343. For every remaining
prime p through 343, take the smallest number of survivors in any residue
not meeting the four required positions. A zero minimum means that prime
is satisfied permanently. Sort the positive minima in decreasing order
m₁,m₂,... . To satisfy the first k primes, the final set must lose at
least

    m₁ + ... + mₖ − k(k−1)/2

points of S. Indeed, the two residue classes actually omitted at any two
of these primes share at most one point. The two primes have product greater than 1169.
The inequality follows by subtracting all pair intersections from the
sum of the single class sizes. The code evaluates the largest such bound
by summing the positive increments mᵢ − (i−1), which are decreasing.

Prune if this bound exceeds slack. Otherwise choose a prime with largest
positive minimum, try every permissible residue costing at most slack,
and recurse after removing it. Counts of all affected classes decrease
for each newly removed point and are restored on return. As in the previous
proof, any valid set inside S has a preserving branch. A node without a
positive minimum would terminate the run with a surviving set.

```
c++ -O3 -std=c++17 evidence/rough.cpp -o rough
./rough 53 1000000 120
```

The run returned normally after 19,705,485 calls with no surviving set.

For example, place an improvement in the coordinates of Q after matching
any single entry and dividing by 2 as before. All its entries lie between
-1169 and 2339. They cannot all avoid the reference classes 1328 modulo
the odd primes through 53. Otherwise subtracting 1328 from each entry
would give the excluded representation with a = 1. Thus at least one
of these small-prime omissions must change, even for a placement having
very little overlap.

## Limitations

A preliminary pass with a smaller loss budget could only exclude nearby
tuples. The endpoint calculation extends that radius but gives no conclusion
for losses above the tested budget. The search using a common omitted
residue is also limited to the stated finite range. In particular, none of
these results excludes either entire residue case modulo 5 at diameter 2334.
