# Which posted Ta32 machine orders must change?

**No improvement on the posted Ta32 schedule can keep two of its 15 machine orders. A strict improvement must change at least 14 orders and reverse at least 26 pairs of operations on their machines.** For each of the 105 choices of two posted orders, the optimum is exactly 1783 even when the other thirteen machines can be freely reordered. The posted schedule supplies the upper bound in every case.

The pinned data bound the unrestricted optimum to **[1774, 1783]**. Machine 9 has load 1774. No shorter schedule was found here. Machine, job and rank IDs start at zero.

## Individual machines

Every strict improvement must change the order on each of machines **1, 3, and 6**. Each of the three proofs leaves the other fourteen machine orders unrestricted. The proof leaves open whether a strict improvement can retain any one of the other twelve orders.

On machines 3 and 6 the order must also differ from the corresponding row of every 1783 tie obtained by simultaneous disjoint adjacent swaps on the posted schedule. In this family each operation can be swapped with at most one neighbor. A time-window test in the frozen study limits the possible reversals to the positions below. Even if the other fourteen machines change arbitrarily, all these local orders are excluded at 1782.

| Machine | Possible adjacent reversals by left rank | Local orders excluded |
|---:|:---|---:|
| 3 | 19, 24, 26, 28 | 16 |
| 6 | 3, 4, 8, 22, 26, 27 | 36 |

For example, machine 6 has two runs of two adjacent positions and two isolated positions. In each run one can choose its first reversal, the second, or neither. Each isolated reversal can occur or be omitted, giving 3 × 2 × 2 × 3 = 36 local orders. This count does not assume that every local order extends to a joint tied schedule.

## Pair coverage

The frozen proof covered 56 pairs. The best timed continuation, paper-01, added nine. **This separate follow-up adds 40 more, for 105 of 105.** It was conducted outside the timed comparison. The supplemental trees cover 80 pairs, of which 31 overlap the frozen proof. They establish all 49 remaining cases, including the nine timed additions. The table partitions those 49 pairs by first machine.

| First machine | Also covered by paper-01 | Further second machines |
|---:|:---|:---|
| 0 | — | 8, 12, 13, 14 |
| 1 | 3, 4, 6, 7 | — |
| 2 | 7, 8 | 5, 12 |
| 3 | 9, 10, 11 | — |
| 4 | — | 5, 8, 10, 12, 13, 14 |
| 5 | — | 7, 8, 9, 10, 11, 12, 13, 14 |
| 6 | — | 8 |
| 7 | — | 8, 9, 12, 13, 14 |
| 8 | — | 9, 12, 13, 14 |
| 9 | — | 12, 13, 14 |
| 10 | — | 12, 13, 14 |
| 11 | — | 14 |
| 12 | — | 13, 14 |
| 13 | — | 14 |

Every one of the 44 supplemental roots covers at least one pair that no other supplemental or frozen root covers. Omitting the last proof, for the two lightest machines, leaves exactly (5, 13) open.

Together with the frozen exclusions by rank difference, this gives a lower bound of **26 inversions**. For a given machine, let b be the largest original rank difference in an inverted pair, or zero for an unchanged order. A pair at distance b forces at least b inversions, since every intermediate operation reverses at least one relation with an endpoint. At least 14 machines have b > 0.

A width w ≥ 1 restricts the selected machines to b ≤ w. For widths 1, 2 and 3, every set of respectively 8, 13 and 15 machines contains the selected machines of a frozen root of at least that width. The driver tests all 6,435 eight-machine sets, 105 thirteen-machine sets and the full set directly. Thus at most 7 machines have b ≤ 1, at most 12 have b ≤ 2 and at most 14 have b ≤ 3. This gives at least eight with b > 1, three with b > 2 and one with b > 3. Summing these four counts gives 14 + 8 + 3 + 1 = 26, also a lower bound on the total number of adjacent transpositions. Neither bound asserts the existence of an improvement.

## Offline replay

From the X-Factor repository root, use Python 3.10 or newer and a C++17 compiler named `c++` on macOS or Linux. The first command runs both checkers on all 265 frozen roots, nine timed roots and 44 supplemental roots. The second also regenerates the supplemental proof and compares it byte for byte. Both use only files in this checkout and build the programs in the system temporary directory.

```sh
python3 -IBS evaluation/frontiers/ta32/verify.py --prior --secondary
python3 -IBS evaluation/frontiers/ta32/verify.py --prior --secondary --regenerate
```

Without flags the [driver](verify.py) always checks the frozen and supplemental roots with the original checker. These alone prove the pair and inversion bounds. The `--prior` flag adds a replay of the timed proof for comparison. The `--secondary` flag enables the second checker on every selected group.

The driver checks the hashes of the instance, incumbent, frozen files, timed proof, [supplemental proof](certificate.txt), generator and recipes. It verifies the 450 operations, job routes, machine feasibility, finish, loads and posted-order digest. It reruns the window filter for disjoint adjacent swaps and checks its support masks before testing the additional proofs at both horizons. The data, attribution to Éric Taillard, ScheduleOpt JSPLib and the 1783 incumbent credited to Qihao Liu, Xinyu Li and Liang Gao are documented in [the repository's input record](../../field-research/ta32/README.md). See [the frozen study](../scheduling/README.md) and [the timed continuation review](../continuations/results/E1/REVIEW.md) for the earlier claims.

## A short check on the first operations

Machine 4 gives another lower bound of 1774. It has 1692 units of work, and the earliest any job can reach it is time 82. At horizon 1782 it must start by time 90. Only job 27 can reach it that soon, after 82 units on machine 14. Job 27 must therefore start on machine 14 by time 8. No other operation on that machine can finish before time 28, so job 27 must go first on both machines.

Its operation on machine 4 takes 54 units. The second operation there must start by 1782 − (1692 − 54) = 144, leaving only jobs 5 and 9 as candidates. Machine 9 must start by time 8, leaving only jobs 14, 17 and 28. These statements follow from the job routes and loads alone. The replay checks the candidate sets. The time limits refer to the integral earliest schedule after fixing the orders.

## What an exclusion proves

A width 0 root fixes just the selected posted machine orders. A width −1 restriction permits the indicated adjacent reversals, keeping all other pairs there in posted order. Two overlapping reversals would also invert the outer pair by transitivity, which is forbidden. Thus the allowed orders are precisely the disjoint subsets of the indicated swaps. All 30 jobs retain their nonpreemptive operations in the given routing, with arbitrary waiting. Every other machine is free to choose any order compatible with capacity. A shorter feasible schedule gives an acyclic graph of job arcs and machine orders since processing times are positive. Taking earliest starts on this graph preserves its orders and gives integers no later than the original starts. Hence the target horizon is 1782, even if arbitrary real starts were initially allowed.

A root selecting machines in a set S rules out every fixed pair containing S. The same implication holds for all widths in the frozen proof. A posted order has no inversions, so it obeys each positive width and the exceptional rule allowing specified adjacent reversals. The replay enumerates the 105 unordered pairs and checks this inclusion against the frozen, timed and supplemental proofs separately. In particular a one-machine root can cover many pairs already counted.

## Search

The [generator](generate.cpp) adapts the [frozen search](../scheduling/search.cpp). Search heuristics, partial trials and simplification decisions play no part in the proof checker.

For a task x, write r for its earliest start bound, p for its duration and q for required time after completion. Its latest start is H − q − p. The search propagates these bounds in both time directions along jobs and through each machine. On a machine the predecessor sets are transitively closed. Among the implied predecessors of a task, packing in release order gives a bound on their collective finish. Deadline prefixes give overload tests. For a release threshold a and a deadline D, all work released at or after a and due by D must fit in [a, D]. If adding x, also released at or after a, would overload that interval, x must follow every task due by D. Otherwise x would finish by D too. At a tentative start for x, every other task whose earliest finish is later would have to run after x. If a deadline prefix of those tasks does not fit, x has to wait for at least one of their earliest completions. Empty sets give no such deduction.

### Choosing a split

Two tasks sharing a machine can have overlapping windows even when delaying either one has very different consequences for its job. For each unresolved pair x and y, orienting x before y immediately raises y's release by at least max(0, rₓ + pₓ − rᵧ), and raises x's required tail by at least max(0, qᵧ + pᵧ − qₓ). The search estimates how far each increase will travel. A 100-unit trial delay is passed down the job, deducting slack at every step and adding up the residual delays. The analogous pass backward gives the weight for the tail. One variant follows the strongest known machine successor too. This weighting is a heuristic.

Let g₁ and g₂ be the estimated total changes for the two orientations. Their residual time margins are a = H − rₓ − pₓ − pᵧ − qᵧ and b with x and y exchanged. The basic rankings favour a large (g₁ + 15)(g₂ + 15) divided by either 100 + a + b or (50 + a)(50 + b). The second expression is sensitive to a narrow margin on just one side. Selected variants boost previously useful splits. Probe both orientations of the highest-ranked candidates with full propagation. Give preference to a split whose two children together remove much of the remaining time flexibility, treating a contradiction as a strong outcome. Recurse on every surviving side. A limit stops the search for that request and produces no root.

### Reusing earlier search choices

Each request names a set of scoring options. The sum and product variants use the two formulas above. A path score accounts for the strongest known machine successor as well as the job successor. The reuse score increases when a split has already helped in the same root. The task score gives more weight to operations from recent conflicts. The early option gives extra weight to early positions in the posted schedule. The compatible option rewards tightening the posted orientation. When both children survive propagation, the larger option visits the child with the larger measured sum of bound changes first. The reverse option visits the inversion of the posted order first.

For archive-based scores the generator reads the frozen split file and counts the number of roots using each unordered pair of operations. Repetition within the same root counts once. The archive option multiplies the score by 1 + count/10, whereas the strong option uses 1 + count. No contradiction, time bound or machine order transfers through these scores. Every selected split retains both orientations. The timed proof enters the historical comparison and the optional replay only.

### Shortening a tree

A split can recur in several parts of a proof because one orientation always fails after unrelated decisions. The generator counts those occurrences and tries the failing orientation again higher in the tree. It can move that split up only when propagation under the weaker assumptions independently contradicts the orientation there. The other orientation still needs a proof. Any descendant test already settled by the current assumptions then needs only its compatible continuation.

The generator also tries replaying a child subtree without the decision that led to it. A successful replay can replace the whole parent. A failed attempt changes nothing. Each pass accepts only strictly smaller trees. After the first pass, trees with at least 1,000 splits get another pass. A third pass applies to any tree still containing 5,000 or more. The final certificate contains only ordinary splits and contradiction requests, so replay requires no trust in either simplification.

### The last fixed pair

Machines 5 and 13 have the two lowest loads, 1222 and 1391 units. At horizon 1782 that leaves 560 and 391 units for idle time on their respective rows. Fixing those rows still leaves wide start windows for many operations.

The search can test an ordering and keep the whole subtree contradicting that decision. The other ordering then remains to be proved. The generator records the order in which it tests these choices. In a short trial that reaches its limit, it keeps only the leading decisions for which one complete child can be reconstructed. The search then continues on the one open child with a new scoring rule. This allows a branch already proved under one rule to survive a change of rule. No stopping limit itself justifies a leaf.

A row of `requests.txt` records width, selected mask, probe count, scoring rule and propagation limit. The `segments` row uses zero for the last field because each request in `continuation.txt` has its own limit. Limits are checked at node entry, so the last group of probes may extend past a limit.

The 166 lines of [continuation.txt](continuation.txt) contain four kinds of instructions. The 64 `direct` lines test orientations that must fail by propagation. Each of the 88 `close` lines supplies a pair and a search recipe for the rejected child, ending in the expected split count. The 13 `peel` lines retain complete children from the start of a bounded search. The one `finish` line must close the entire remaining case. Both of these last two formats give the score, probe count, call limit and expected number of added tree tokens. For every move the surviving child inherits only the assumptions specific to that child. The complete tree goes through the same independent replay as each simpler case.

### Independent check

The [certificate](certificate.txt) uses the original preorder syntax. Each row starts with width, machine mask, candidate count and the compatibility code 15. The code is a format marker to satisfy the original parser. The actual scoring and limits are in [requests.txt](requests.txt) and the continuation file. A token `x,y` splits on two distinct tasks of one machine, numbered by 30 times machine plus job. The first child takes x before y and the second y before x. A dot asks the checker to derive a contradiction from the accumulated decisions. The proof supplies no calculated times or solver statuses.

The [original checker](../scheduling/check.cpp) renumbers the tasks by job and position. It may stop at an internal node if its own rules already contradict that prefix. The Python driver independently checks binary tree shape even for such subtrees. At 1783 the checker follows the posted schedule through each tree and validates every inferred bound and precedence on that path. The driver also checks rejection of an unsupported single leaf, a cross-machine split and a missing final child. The [second checker](../scheduling/review/bounds.cpp) numbers operations by machine and posted rank, reconstructs job arcs and uses its own time-bound calculations. The driver checks one tree per process to respect its existing sweep limit. Neither the delay estimates nor the search limits enter the validity argument.

## Search limits and certificate size

The raw 44 trees contained 25,724 splits. Simplification reduced this to 13,943 after one pass and **12,854 splits in 121,101 bytes** after a second pass on the three largest trees. The last pair went from 7,917 to 5,053 to 4,462 splits. Its final depth is 201.

In 19 exploratory batches, 600 of 661 bounded searches stopped before proving their root. The other 61 returned candidate trees, sometimes for the same case. In particular, forcing individual orientations and merging time bounds shared by both branches left 2,530 undecided pairs on the last case. The successful strategy kept completed child proofs while changing the search rule on their open siblings. Partial efforts provide no exclusions by themselves.


## Historical replay and resource use

The [original transcript](verification.txt) records the completed follow-up. It predates the additional rank-based checks on the frozen and timed roots. The [measurements](measurements.json) give the input hashes, discovery batches, tree sizes and pairs lost by omitting each root. The [manifest](SHA256SUMS) covers this packaged version.

| Checker and proofs | Roots | Splits at 1782 | Contradictions at 1782 | Splits at 1783 | Incumbent paths at 1783 |
|:---|---:|---:|---:|---:|---:|
| Original, frozen | 265 | 1,679 | 1,944 | 607 | 265 |
| Original, paper-01 | 9 | 70 | 79 | 15 | 9 |
| Original, supplemental | 44 | 12,854 | 12,898 | 880 | 44 |
| Rank-based, supplemental | 44 | 12,854 | 12,898 | 880 | 44 |

Both checkers rejected an unsupported leaf, a cross-machine split and a missing child. Regeneration reproduced the compact file byte for byte using 189,644 search and 171,075 simplification calls to propagation. The generator used 70.69 child CPU seconds. Including compilation, regeneration and verification, the recorded run took 217.44 child CPU seconds and 4,468.58 elapsed seconds on a shared Darwin arm64 host running Python 3.14.7 and Apple Clang 21.0.0 with C++17 and `-O3`.

Across 81 metered commands, including this replay and part of discovery, cumulative child CPU time was 699.297 seconds and cumulative elapsed time was 15,622.316 seconds. These totals include one unsuccessful exploratory audit of two intermediate files. The same command later exited successfully. The cause of the first failure is unrecorded. Discovery used several generator versions and the meter omitted some work, so these figures give only partial costs. The separate follow-up leaves the timed comparison unchanged. No literature priority or unrestricted optimality is claimed.
