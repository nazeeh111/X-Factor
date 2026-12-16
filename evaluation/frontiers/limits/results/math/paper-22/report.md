# How far a narrower admissible 343-tuple must move

## Findings

Let P be the supplied Engelsma tuple. For every admissible 343-element T of diameter at most 2338, write

    r(T) = 343 − max_{a∈Z, ε=±1} |T ∩ (a+εP)|.

**Under the supplied exact premises, every improvement needs at least 21 replacements.** Equivalently no translate or reflection of P shares more than 322 entries with T. This covers all three candidate diameters simultaneously.

**Without relying on any prior lower bounds or row classification, r(T) ≥ 19.** This excludes 0 through 18 replacements inclusively, strengthening the stated pretrial r(T) ≥ 13. The computation checks every placement and both orientations. It does not imply attainability of equality.

At diameter 2334 there is also a restriction on all 341-point interiors. Using the supplied exact premises, they cannot be enlarged in place by one point and in fact need substantial rearrangement to reach an optimal 342-row. The two bounds depend on the omitted class modulo 5.

No new example or exclusion of an entire diameter is claimed. The supplied interval 2334 ≤ H(343) ≤ 2340 remains unsettled by these tests.

## Checking the starting data

Reduction modulo all 68 primes through 343 confirms the 343 distinct entries of P, its diameter 2340 and its admissibility. A larger prime has more classes than entries. The analogous tests on support/optimal342.txt confirm sixteen distinct admissible rows of size 342, minimum 0 and maximum 2328, closed under reflection. All endpoint extensions to diameters 2334, 2336 and 2338 fail on both sides. Every 2334 extension covers all residues modulo 5. These are checks on the files, not a proof that the published list is complete.

In a fresh directory containing the supplied support/ and evidence/ folders, use C++17 with compiler builtins, and Python 3 with int.bit_count. Keep assertions enabled. Commands below use a generous replay timeout in CPU seconds. A timeout prints INCOMPLETE and proves no exclusion.

    mkdir -p build
    python3 -B -S evidence/inputs.py

## Proof of coverage and exhaustion

Suppose that for some placement the number of replacements is at most K. Apply the inverse translation and possible reflection to T, putting it against P as given. Leave the orientation of T unrestricted. Since K<343, T shares at least one even integer with P and is entirely even by admissibility modulo 2. The number of deletions from P equals the number of additions from outside P. Index P from 0.

The minimum a of T satisfies

    P[342−K] − 2338 ≤ a ≤ P[K],

since T contains one of the first K+1 entries and one of the last K+1. For each even a in this inclusive range consider the full window [a,a+2338]. Allowing points anywhere in it covers all smaller diameters. Let B(w) be the P entries outside window w. They are forced deletions. Discard a window if |B(w)|>K.

For each prime p under test choose one residue omitted by T. A column (p,r) deletes every P entry congruent to r and forbids new entries in that class. A column deleting more than K elements of P is impossible. If only one column remains for p, it is forced and must be empty on P by admissibility of P. Check a against those forced classes. The remaining new-point universe X consists of every even integer from the lowest possible a to the highest possible a plus 2338, excluding P and the forced classes. Negative residues are reduced to the range 0 through p−1.

### Splitting the tested primes

For each nonforced prime at or below the split, P has a unique empty column, checked by assertion. Call this the default. Enumerate a subset S of these primes with nondefault choices, and one eligible nondefault column per prime in S. Append changed primes in increasing order of index, testing every visited node as a full choice with defaults elsewhere. Let D be the union of P deletions so far, and Z the union of forbidden points of X from the changed columns. Branches with |D|>K are impossible.

For each window w let O(w,S) be X within w, minus all points hitting the defaults of the low primes outside S. The currently available pool is E=O(w,S)−Z. Before starting on the higher primes, add B(w) to D. At every stage

    |D| ≤ min(K, |E|)

is necessary because all deleted entries need replacements. For each remaining tested prime try each eligible column, updating D by union and E by subtraction. A column deleting no additional P entry and hitting no E entry can be taken immediately, as it leaves every possibility available. If no such column exists and |D|=|E|, any loss makes 343 entries impossible.

The search works with every prime through the chosen cutoff. Ignoring still larger primes only relaxes the conditions. Any genuine tuple would give a branch surviving to the end. A surviving leaf prints POTENTIAL and stops. Only a complete traversal without one prints EXCLUDED.

### Bounds used in evidence/accelerated.cpp

For each S, tabulate

    net(w,S) = min(K, |O(w,S)|) − |B(w)|.

Discard negative values. Before including outside deletions, a necessary condition is

    |D| ≤ net(w,S) + |D ∩ B(w)|.

If B is the union of all outside sets, the count |D−B| is therefore at most net(w,S). Windows are tested in order of decreasing net until that becomes impossible. A window can be dropped if an earlier retained one has a superset of its pool and a subset of its outside deletions. The earlier one allows all the same points. The left boundary need not actually be included for the relaxed test. This dominance preserves the maximum net. It is disabled in the terminal-gap version below.

When considering index i as the next changed prime, temporarily put all indices from i onward into S, obtaining S'. This is an optimistic superset for every descendant with next change at or after i. The corresponding pools before applying Z can only be larger. Hence max net over S' bounds |D−B| for all such descendants, since this deletion count cannot decrease.

With -DTIGHTER the search also computes

    A = max over w of [min(K, |O(w,S')−Z|) − |D ∪ B(w)|].

Negative values can all be treated as −1. If A<0 all such descendants fail. The term for each window is bounded by its net minus |D| plus |D ∩ B(w)|, hence by its net minus |D−B|. These justify the two shortcuts when computing A, including the early stop on the sorted list.

A candidate next column at p meets each previously selected column at q in at most 1+floor(1170/(pq)) P entries, since common entries differ by multiples of 2pq and P has diameter 2340. Let J be the sum of these bounds. At most J entries of the p column lie in D. At most K−|D| lie outside D. At most A can lie outside both D and B(w) in a feasible window. Let M be the maximum intersection size between any eligible p column and any one outside set. Thus the total number of P entries in the column cannot exceed

    J + min(K−|D|, A+M).

Columns are sorted by size, so larger ones are skipped. Higher primes use one acceleration for testing whether a column incurs zero losses. Besides columns empty on P, only columns whose chosen representative P index is already in D can qualify. Each candidate is checked in full.

## Reproduction and cross-checks

The executable arguments are K, split prime, cutoff prime and CPU guard. The following run excludes 0 through 18. It used all possible minima from −134 to 98, 41 windows after filtering, forced primes through 17, and 119 potential additions before filtering by the remaining primes.

    c++ -std=c++17 -O3 -DTIGHTER evidence/accelerated.cpp -o build/tighter
    ./build/tighter 18 79 139 300
    nodes 63253237 computed 1675 scans 586087982 tests 183282650 trials 19143215 leaves 6068485 highnodes 7053708
    EXCLUDED

These counters give the low search calls, distinct net tables computed, nondefault columns considered, window tests, pool trials, transitions to the high search and total high calls. The actual CPU guard was 23 seconds. The following smaller checks help isolate errors in the pruning.

* A simpler implementation in evidence/overlap.cpp builds the pool by checking each entry directly against the chosen residues. It orders windows by min(K, |O|), checking the necessary deletion cap directly. It has no subtree pruning by future net or slack, no window dominance and no representative shortcut. Its first count below also agreed with a preliminary enumeration of low branches alone.
* With K=14 the two implementations both excluded 0 through 14. At K=16 the accelerated program with and without the tighter tests gave identical counts of transitions to the high search and high calls.

    c++ -std=c++17 -O3 evidence/overlap.cpp -o build/overlap
    ./build/overlap 13 83 139 300
    nodes 6981649 subsets 608 tests 134419811 trials 473584 leaves 216238 highnodes 297093
    EXCLUDED
    ./build/overlap 14 79 139 300
    nodes 5482548 subsets 485 tests 142850426 trials 2346551 leaves 1415338 highnodes 1812645
    EXCLUDED

    c++ -std=c++17 -O3 evidence/accelerated.cpp -o build/accelerated
    ./build/accelerated 14 79 139 300
    nodes 2978296 computed 759 scans 141829933 tests 8702931 trials 2064536 leaves 1247792 highnodes 1617024
    EXCLUDED
    ./build/accelerated 16 79 139 300
    nodes 15607069 computed 1218 scans 678528483 tests 50210052 trials 6698443 leaves 3061516 highnodes 3745373
    EXCLUDED
    ./build/tighter 16 79 139 300
    nodes 14291722 computed 1140 scans 167774621 tests 45624053 trials 6644043 leaves 3061516 highnodes 3745373
    EXCLUDED

## A separate obstruction at diameter 2334

Assume H(342)=2328 and that the supplied list is complete up to translation, as reported by Polymath and attributed to Engelsma. The checks on the rows use only their supplied values. Normalize to minimum 0 and first and last gaps 2 and 4 as in the question. Obtain C by removing 0 and 2334, then subtracting 2. It has 341 entries in [0,2328], including both endpoints. Together with −2 and 2332 it is admissible. Let m be an omitted residue of the original normalized T modulo 5, necessarily 1 or 3.

For every supplied row R, **|R−C| ≥ 67 for m=1 and |R−C| ≥ 133 for m=3**, where the minus denotes set difference. For each prime through 343 choose an omitted class avoiding the four fixed entries −2,0,2328,2332. For p=5 require the class m−2 modulo 5. Every element of R in the union of chosen classes must lie outside C. Minimize the size of that union on R. If a prime has an allowed class empty on R, use it for this minimization as it contributes nothing. For the other primes try all choices recursively, representing sets of row indices by integer masks. Unions can only grow, so a partial union at least as large as the current best cannot improve the minimum. This calculation gives the bounds on the listed rows independently of completeness.

    python3 -B -S evidence/cores.py

The resulting lower bounds in supplied row order are

    m=1  171 67 67 170 67 172 67 171 67 172 67 172 67 172 67 172
    m=3  213 133 134 212 133 214 134 213 133 214 133 214 134 214 134 214

By the assumed optimality and classification, **every admissible 342-set in [0,2328] is one of these rows**. Since |C|=341, reaching any such set requires losing at least 66 or 132 original entries of C respectively. In particular no single point can be added to C.

Consequently for each x in [0,2328] outside C, adding x fills the last missing residue of some prime p≤342. That prime has exactly one missing class on C. Both −2 and 2332 avoid it by admissibility of the shifted T. Thus C must equal the full set of survivors in [0,2328] after sieving by just the classes of primes with a unique omission on C.

### A constraint on changes of sieve residues

The distance conclusion gives a restriction for **any** initial choice of one omitted class of C per prime through 342. Keep points of [0,2328] that avoid all these classes. The preceding argument shows that this gives exactly C. For p≥7 put

    L(p) = 1 + floor(1164/p)
    M(p) = 8 floor(L(p)/15) + min(8, L(p) mod 15).

An individual class modulo p contains at most L(p) even entries in the interval. These form a progression of step 2p, invertible modulo 15. In any 15 consecutive terms at most eight are possible for C because of its omitted classes modulo 3 and 5. The remaining partial block contains at most eight too. Thus each change of omitted class at p costs at most M(p) entries of C.

Change any collection of classes at primes p≥7 with total M(p) at most 65 if m=1, or 131 if m=3. The resulting sieve must still leave **at most 341** entries. Otherwise take 342 survivors including all surviving members of C. This is admissible and would lose too few entries of C to be an optimal row. In particular no two simultaneous changes at primes ≥23 can give a net gain, since L(23)=51 and M(23)=30, with M nonincreasing. For m=3 this applies even to four simultaneous changes at such primes. These are necessary conditions on the entire class at diameter 2334, not assumptions on a specific near-record tuple.

## Using terminal gaps to reduce the overlap search

For this refinement only, assume also H(343) ≥ 2334 from the question. Use the stated H(342) and complete 342-row list as for the preceding restriction. The possible diameters h are 2334,2336,2338 by parity. Deleting one endpoint gives a 342-set, so its associated gap is at most h−2328. Equality would give one of the supplied 342-rows and an endpoint extension, excluded at either end by evidence/inputs.py. Thus each gap is a positive even number at most h−2330.

Compile with both -DTIGHTER and -DENDS. For each minimum a in the same inclusive range enumerate every such h and every ordered pair of allowed gaps f,g. The final argument 0 requests all three diameters together. With b=a+h, the four required entries are

    a, a+f, b−g, b.

They are tested against the forced classes and against coverage modulo 3. All other entries must lie in [a+f,b−g]. In each such window replace the old interval by

    {a,b} ∪ [a+f,b−g].

Compute the outside set B(w) and the available new entries using this domain. Track the four required entries by two masks, distinguishing P from the pool X. Do not apply dominance between windows in this version. When tabulating the optimistic open pools discard a window if a low default already forbids a required point. Such a point must be outside P, since a default misses P. A window discarded this way cannot return when the optimistic set of changed primes is reduced. At an actual low node or a suffix slack test, discard a window if any previously chosen column strikes any of its four mandatory entries. This also cannot be undone by more changes. The higher-prime search similarly skips columns hitting any mandatory entry. The free-column shortcut is sound because all four required entries still survive. The overlap and slack bounds are as before, now using the full six-word masks for intersections.

**This computation excludes 0 through 20 replacements simultaneously for the entire interval**, giving r(T) ≥ 21 under the supplied premises. The possible minimum lies in [−140,120]. The primes through 13 are forced. There are 154 potential extra points before the remaining prime tests and 34 windows after the initial filtering. The actual CPU guard was 9 seconds.

    c++ -std=c++17 -O3 -DTIGHTER -DENDS evidence/accelerated.cpp -o build/ends
    ./build/ends 20 79 139 300 0
    diameter 2334 windows 6
    diameter 2336 windows 16
    diameter 2338 windows 12
    K 20 split 79 cutoff 139 first -140 last 120 windows 34 extra universe 154 forced 2 3 5 7 11 13
    nodes 101913119 computed 1493 scans 539794507 tests 79368251 trials 3896971 leaves 1302768 highnodes 1498063
    EXCLUDED


A separate check in evidence/windows.py reproduces the initial 6, 16 and 12 windows directly using Python sets. For each prime individually it also counts how many P entries in the permitted domain must be removed to omit some residue avoiding the four required points. If that count plus the initial outside count exceeds 20, the window cannot work. The following triples (a,f,g) pass even this extra single-prime check. The main solver used all 34 initial windows and did not need to trust this reduction.

    python3 -B -S evidence/windows.py
    2334 6  [(8,4,2), (48,2,4)]
    2336 16 [(-78,2,6), (-12,2,2), (18,2,2), (42,2,6), (42,6,6)]
    2338 12 [(-76,6,4), (-70,4,6), (-58,6,6), (-40,4,4), (44,4,4), (44,6,4), (50,4,6), (62,6,6)]

## Limits and control

One failed attempt set K=22 in the terminal-gap search. It reached a 10-second CPU guard after 130,285,568 low-prime nodes, with 327,978 high-search calls. Another exploratory run at K=23 on diameter 2336 alone reached a 3-second guard after 30,670,848 low-prime nodes. Neither incomplete run contributes an exclusion.

A weaker sieve can suggest misleading examples. The positive control evidence/relaxation.py keeps the 336 elements of P at least 44 and adds seven new points. The result spans [44,2382], has gaps 4 and 4 and passes all primes through 47. A direct full test rejects it. The terminal-gap solver with that deliberately weakened cutoff also stops at a potential branch, as expected. POTENTIAL only indicates survival of the tested necessary conditions.

    python3 -B -S evidence/relaxation.py
    ./build/ends 7 47 47 300 0

The direct test fails at 61, 67, 71, 83, 101, 103 and 109. The relaxed solver prints POTENTIAL 2 24 and exits with status 1 by design. Its surviving node need not coincide with the explicit seven-replacement example.
