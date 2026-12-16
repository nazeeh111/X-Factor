# A restriction on improvements of the diameter 2340 record

**Result.** If T is an admissible set of 343 distinct integers of diameter
at most 2338, its overlap with **every** translate of either orientation of
the supplied 343-set P is at most 329. Thus at least 14 replacements are
necessary. This is a finite exclusion in the space of tuples near P. It
leaves open the existence of a more distant improvement.

## Proof by exhaustive search

Take any positioning with at least 330 common entries, and apply its inverse
translation and, if needed, reflection to T so that the reference is P
itself. The shared entries are even. Admissibility at 2 makes all entries
even. Divide by 2 to obtain the reference Q and the putative improvement A.
This scaling preserves the congruence condition for every odd prime.
Let b = 13. In the new coordinates the width is at most 1169 and
d = |Q \\ A| = |A \\ Q| is at most b. No lower bound on the width is needed.

Index the sorted Q from 0. The minimum s of A satisfies

    Q[342-b] - 1169 <= s <= Q[b].

Otherwise, either the last b+1 or the first b+1 positions of Q must be
lost. The inclusive search interval for s is [-47,37]. For each odd prime
p <= 343 with a unique empty residue on Q, if every occupied residue
contains more than b elements of Q, that empty residue must remain empty.
Thus at the start we can delete those residues and skip minima they contain.
In the order 3,5,7,11,13,17,19 their forced residues are 2,3,5,8,2,2,17
in the divided coordinates. All other odd primes with a unique empty
residue become search levels. Primes with several empty residues are
ignored entirely. This relaxation can only enlarge the search.

For every remaining s begin with all survivors of this initial sieve in
[s,s+1169]. The state consists of the following.

* A Boolean array records the elements of Q no longer present. Initially
  these are exactly those outside the interval. Their current count is D.
* A two-word mask Y records still possible elements outside Q, taken
  from this interval after the initial sieve. Initially all are possible.

For a search level p we try omitting each residue modulo p other than the
one containing s, which must belong to A. The precomputed list for a
residue consists of its Q indices initially present in the interval and
its mask of other candidates. Choices that would already force more than
b total Q losses at the root are discarded. A level with a residue absent
even at the root is automatically satisfied and dropped.

At a branch, clear its mask from Y and add its list of Q indices to the
lost set, counting only new losses. The new D must be at most b and
at most the new size of Y. Indeed, only 343-D original elements remain,
so the size 343 requires at least D other elements. Failure can be detected
while counting since D only increases. Restore the marks on return.
If a residue removes nothing, its child preserves every possible solution
at this node, so no subsequent residue needs consideration.

By induction, every hypothetical A inside the current survivors has a
continuing branch. It omits a residue at p and cannot fail either bound
on that branch. If the search stops early after a zero-removal choice,
that choice also preserves A. This proves completeness even though no
requirement to select exactly 343 survivors is applied at a leaf.
The search with b = 13 returned normally with **2,082,503** recursive
calls and no leaf. This proves the claim, independently of any earlier
replacement bound or any completeness assertion about optimal 342-sets.

## Reproduction

With the supplied support directory and submitted evidence directory
in the working directory, use a C++17 compiler with the popcount builtin.

```
python3 -B -S evidence/audit.py
c++ -O3 -std=c++17 evidence/search.cpp -o search
./search 13 0 120
```

The three search arguments are the maximum loss, an optional lower bound
on the number of outside candidates (zero disables it), and a CPU cutoff
in seconds. Exit 1 means a surviving branch, exit 2 a cutoff. Success
requires normal exit with a final total. Per-minimum output gives s,
initial losses, initial other candidates, calls, and elapsed CPU time.
The program assumes exactly the sorted, normalized reference file supplied.
The separate audit checks the 343 record for size, diameter, distinctness,
and admissibility, and tests the supplied 342 rows and their extensions.
For these checks no larger prime can be covered by a set of this size.

## Extension to fifteen losses

The same procedure also excludes **14 and 15 losses**, so the improved
replacement lower bound is **16**, or at most 327 common elements.
Use the preceding proof with b = 15, starting at Q[327]-1169 and ending
at Q[15]. The forced primes are unchanged. Since losses through 13
are already excluded, every sought set must now have at least 14
positions outside Q. Thus we may additionally discard a node whenever
fewer than 14 other candidates remain in Y. The command

```
./search 15 14 120
```

returned normally after 6,776,604 calls with no surviving leaf.
