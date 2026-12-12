# How far must a shorter Ta32 schedule move?

The published Ta32 schedule finishes at 1783. **Any strict improvement must change at least 13 of its 15 machine orders and reverse at least 25 same-machine pairs in total.** Thus 1783 is optimal if up to twelve machines may be freely reordered. The unrestricted interval remains **[1774, 1783]**.

There are exactly **444,299,227,924,285,440** different order vectors finishing at 1783 among those obtained by any simultaneous set of disjoint adjacent swaps. Here disjoint means an operation participates in at most one swap. A vector records one permutation per machine. Different waiting times for the same vector count once. The furthest ties in this family use 60 swaps, and 15,360 vectors attain that distance. Machine 10 keeps its original order in all 1783 ties of this form. Swapping its first two jobs alone gives a legal vector with makespan 1847. The [example at distance 60](profile.json) changes all other machines. Machine and rank numbers begin at zero.

**Every strict improvement differs from every one of these 1783 ties on at least 12 machines.** Consequently, even a search starting at a different member and freely reordering eleven of its machines cannot improve on 1783. The bound of 13 above refers to the posted order vector. Neither result asserts the existence of a shorter schedule.

The [independent review](review/review.md) checked the bound trees with a separate program and reproduced the count by extracting conflicts and counting Boolean assignments. It also dispatched every one of the 15,360 distance-60 ties. **All 15,360 change exactly 14 machine orders.** This last observation was made during review. The unrestricted disjoint-swap neighborhood includes slower orders, for which the established distance floor is eight changed machines.

## Replay offline

From the repository root run the first command. Python 3.10 or newer and a C++17 compiler named `c++` suffice. The second command uses Python alone for the count and its controls. The third also regenerates the proof byte for byte. The fourth runs the independent verifier and the full distance controls.

```sh
python3 -B evaluation/frontiers/scheduling/replay.py
python3 -B evaluation/frontiers/scheduling/replay.py --count-only
python3 -B evaluation/frontiers/scheduling/replay.py --regenerate
python3 -B -S evaluation/frontiers/scheduling/review/referee.py --full
```

[Replay](replay.py) verifies the hashes of [Ta32](../../field-research/ta32/ta32.txt) and the [incumbent](../../field-research/ta32/witness.json) and checks all routings, job precedences, 6,525 machine pairs, the finish and machine loads. These are the only two input files outside this directory. The original Taillard data come via ScheduleOpt JSPLib, with [CC BY-SA 4.0 license and provenance](../../field-research/ta32/README.md). Use an exact integer reader for the counts.

## Counting the ties

1. Each machine row has 30 positions. A disjoint-swap row consists of consecutive blocks of length one, kept as is, or two, taken in reverse. This is equivalent to preserving every pair whose original ranks differ by more than one. Indeed, the first remaining operation either comes first or can only be overtaken by its immediate neighbour. In the latter case it must come second. Recurse on the rest.
2. Start with release times zero and deadlines 1783. Propagate along each job. On an isolated machine, compute the earliest completion of each prefix and the latest possible start of each suffix by trying both block lengths at every cut. An intervening block is viable precisely when it fits between these bounds and respects its individual windows. Waiting is allowed. For each operation take the minimum start and maximum finish over viable placements. These are safe bounds for every joint schedule. Repeat until unchanged. The same computation at 1782 reaches a contradiction.
3. At 1783, 13 passes leave 81 candidate adjacent pairs among 435. Some pairs can reverse only in combination with other swaps. Joining consecutive positions linked by a possible swap yields 51 two-operation and 15 three-operation blocks plus singletons. Their job and interblock machine arcs form an acyclic graph, checked before counting. A triple admits its original order or either single swap. This leaves $2^{51}3^{15}$ combinations to test jointly.
4. [The counting program](plateau.py) visits blocks in topological order. For each permissible order, run its operations as early as possible, respecting the derived lower bounds and all incoming completions. Discard deadline misses. Keep only the extra release times imposed on future operations. Two partial orders with identical such times have exactly the same remaining possibilities. Merge their counts by swap distance. Coefficients are packed as integer digits with base strictly larger than the total combinations. A retained maximum-distance example is rechecked by a fresh longest-path calculation on all 450 operations.
5. This computation visits 66,280 intermediate states, at most 1,504 in one layer. Separate forward and reverse decision diagrams independently recompute the block choices using the same filtered windows. They count choices even when branches share a time function. All 61 nonzero coefficients agree. Every one of the 81 pairs occurs in an accepted order. The 51 single-swap and 1,280 disjoint two-swap ties, plus 20 ties from directly evaluating the 840 ordered overlapping pairs, recover the [earlier total of 1,351](../../field-research/ta32/README.md).

## Excluding shorter schedules

All 450 operations are nonpreemptive with positive integer durations. Any feasible schedule fixes a directed acyclic graph of job and machine orders. Starting each operation as early as possible on this graph gives integral times and cannot increase makespan. It therefore suffices to exclude horizon 1782.

For each machine let $b$ be the largest original rank difference of an inverted pair, zero if unchanged. Each proof restricts a set of machines and permits arbitrary permutations on every other machine. All machines retain capacity. The [split file](certificate.txt) and [independent verifier](check.cpp) establish these exclusions.

| Constraint on each selected machine | Selected sets all excluded | Necessary violations |
|---|---:|---:|
| Keep the posted order | 455 triples | 13 |
| Reverse only pairs among the 81 possible swaps | 1,365 sets of four | 12 |
| $b\le1$ | 6,435 sets of eight | 8 |
| $b\le2$ | 105 sets of thirteen | 3 |
| $b\le3$ | One set of fifteen | 1 |

For example, changing at most twelve machine orders leaves three posted orders intact. All 455 choices of these three orders are excluded. The second row permits each machine to draw its possible reversals from different ties, so the bound holds for the entire family. An inversion spanning $b$ positions forces at least $b$ inversions, since every intermediate operation reverses order with at least one endpoint. Summing the nested thresholds over machines gives at least $13+8+3+1=25$ inversions. Each adjacent transposition changes only one pair. Thus the sum of the machine Kendall distances is at least 25.

### What the checker proves at a leaf

Write $r_x,p_x,q_x$ for an earliest start bound, duration and required time after completion. The deadline is $H-q_x$. Apply the following rules forward and backward.

- A required cycle on one machine, or $r_x+p_x+q_x>H$, is impossible. Propagate times through job chains. For each release threshold $a$, any nonempty set of predecessors on the same machine released at or after $a$ must finish before $x$, so add its total processing to $a$ to bound its start.
- If $r_x+p_x+p_y>H-q_y$, then $y$ must precede $x$ on their shared machine. For a same-machine set $S$ due by $D$, any nonempty subset released at or after $a$ needs its processing time within $[a,D]$. If adding another operation $x$ to $S$ would violate that test, all of $S$ precedes $x$. Otherwise $x$ would also finish by $D$.
- For a nonempty set $T$ of other operations due by $D$, if $r_x+p_x+\sum_{y\in T}p_y>D$, then $x$ cannot go before all of $T$. Raise its start to at least $\min_{y\in T}(r_y+p_y)$. The checker scans prefixes in decreasing earliest completion, using a second conservative test that deducts $p_x$ when the prefix may contain $x$.

A leaf must derive a contradiction. Otherwise both orientations of a same-machine pair must be covered. The [search program](search.cpp) ranks candidate pairs and probes their effects on release and deadline bounds. The certificate contains no inferred times or solver verdicts. Each line starts with the width, selected-machine bit mask, limit on probed pairs per node and search rule. Width `-1` denotes the special 81-pair case. Subsequent tokens describe a preorder binary tree. `x,y` selects the pair with IDs $30\times\text{machine}+\text{job}$, left child first operation before second, right child reversed. A dot requests a contradiction. The checker reindexes by job, closes machine precedences by transitive closure, and can close an entire subtree early. The replay checks containment by enumerating supersets and separately by testing all boundary sets directly.

## Controls and scope

The [profile](profile.json) lists counts indexed by swap distance, the possible swap positions per machine and one 60-swap example. In each machine row, position $i$ exchanges the operations at $i$ and $i+1$. The test rejects a mutation introducing an overlap. The refutation checker follows the incumbent-compatible branch at 1783 and checks each inferred bound and order against the posted schedule. Separate controls replace the longest tree with one unsupported leaf, supply a split across machines and truncate a child. Removing the proof for fixed machines $\{5,12,13\}$ leaves a gap in the triples.

The exclusions cover 56 of 105 sets of thirteen freely reordered machines. The other 49, all 15 choices of fourteen and the unrestricted choice remain outside this coverage. The count is confined to the specified swap family. Different tied vectors can require mutually incompatible reversals. The results establish necessary distances, with no claim that those distances suffice. The unrestricted optimum and the minimum distance to a strict improvement remain open.

## Sources and comparison

As checked on 12 December 2026 UTC, [ScheduleOpt's Ta32 record](https://raw.githubusercontent.com/ScheduleOpt/benchmarks/main/jobshop/solutions/bks.json) and [Optimizizer](https://www.optimizizer.com/TA.php) list 1774–1783. Machine 9 has load 1774. All 15 [posted orders](https://www.optimizizer.com/solution.php?UB=1783&name=ta32&problemclass=ta) matched the archived witness. [Qihao Liu, Xinyu Li and Liang Gao](https://www.optimizizer.com/infoUB.php?UB=1783&name=ta32&problemclass=ta) are credited with 1783. The [2025 bounds study](https://arxiv.org/pdf/2504.16106) lists the older 1784 in Table 14.

The [previous certificate](../../release-field/extension/README.md) required 12 changed orders and excluded 409 of 455 fixed triples. [N17](../../release-field/records/N17/2/REPORT.md) reported 446 of 455. [K53](../../release-field/records/K53/2/REPORT.md) reported 20 adjacent transpositions. Its five-exemption result already ruled out a strict improvement in the disjoint-swap neighborhood. An improvement agreeing with any such vector on ten machines would contradict K53. This already required at least six changed machines relative to each such vector. N17 also reported global exclusions for widths one and two. This computation settles all 455 triples, strengthens the distance bounds and counts the 1783 ties throughout the disjoint-swap neighborhood. The benchmark, interval, propagation principles and local search questions are established work. See [Taillard](https://doi.org/10.1016/0377-2217(93)90182-M), [Carlier and Pinson](https://www.dcs.gla.ac.uk/~pat/cpM/choco4/jsspResearch/papers/ejor78.pdf) and [Streeter and Smith](https://cdn.aaai.org/ICAPS/2005/ICAPS05-007.pdf). Searches for Ta32, ta32js, lower makespans, fixed orders and adjacent-swap counts found no prior matching result. Coverage is limited and priority is unclaimed.

## Measured work and failed tests

The checker and generator each ran single-threaded. Timings are for Darwin arm64, Python 3.14 and Apple Clang 21 with optimization level 3. The 19,731-byte certificate has 265 roots and 3,623 preorder tokens. Regeneration took 40,025 propagation calls and produced identical bytes (SHA-256 `78876c4af5e94cc321d6b04629505e49319d3c6d21ede065731475071a864a04`). The generator alone took 20.75 user CPU seconds and 419.29 wall seconds. Building both C++ programs and running that generation took 24.82 user CPU seconds, 1.49 system CPU seconds and 480.57 wall seconds, with maximum reported child RSS 100,007,936 bytes. Wall times include substantial contention.

The default replay took 25.67 user CPU seconds, 0.84 system CPU seconds and 417.11 wall seconds including compilation. The maximum reported child RSS was 111,706,112 bytes. At 1782 the verifier visited 1,679 splits and proved 1,944 contradiction leaves. At 1783 all 265 compatible paths survived, visiting 607 splits. [Replay output](verification.txt) gives the individual checks.

An early propagation prototype incorrectly rejected the 1783 incumbent because it used an empty deadline set. Discarding empty sets repaired the test. A separate exploratory one-worker OR-Tools 9.15 CP-SAT check with three seconds per case settled just one of nine hard fixed triples at 1782. Two unhinted 1783 controls also timed out, then both passed with the actual starts supplied as hints. No timeout or external solver status enters the proof. Exploratory work, including alternate branching scores and failed searches, was not metered end to end. The timed builds and replay are reproducibility costs only. An earlier run also hit a sandbox error removing an empty build directory. The final replay used the system temporary directory and exited cleanly.
