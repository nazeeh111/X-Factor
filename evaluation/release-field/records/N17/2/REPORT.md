# Three-machine neighborhood at horizon 1782

Every one of the 105 machine pairs and every one of the 455 machine triples is infeasible at 1782. The incumbent is feasible at 1783. Hence the exact optimum under up to three releases is 1783. Smaller release sets are contained in triples because a released machine can keep its incumbent order. The additional larger-neighborhood searches below show that an improvement must change at least twelve machine permutations. The unrestricted interval supported here is [1774,1783].

## Proof and replay

Run these commands from this desk:
```sh
python3 meter.py python3 verify.py --witness incumbent.json
python3 meter.py c++ -std=c++17 -O3 solve.cpp -o engine
python3 meter.py python3 solve.py 1
```
The witness checker verifies capacity and job precedences and recomputes the maximum machine load (1774 on machine 9). solve.py derives the fixed permutations from the checked start times. cases.tsv has one line per set in lexicographic combinations order, pairs first, with columns machine bitmask, raw longest-path floor, status (-1 means proven infeasible), and search nodes. All 560 cases closed at the root. No timeout or search node cutoff is counted as a proof.

In solve.cpp a directed edge u to v means start(v) >= start(u)+duration(u). Start with all job edges plus consecutive operations on each fixed machine. For the resulting DAG, compute each operation's head (earliest start) and tail (minimum time needed after its completion). A directed cycle is impossible with positive durations. A longest path exceeding 1782 rules out the whole selection. For a released machine, u before v is impossible if head(u)+p(u)+p(v)+tail(v)>1782. Then v before u is mandatory. Add forced orders and repeat. Each window [r,1782-t] also needs to contain the total duration of machine operations with head >= r and tail >= t; excess duration proves impossibility. The solver checks these windows by scanning in decreasing tail order for each distinct head. If no conflict or new inference is available, search can branch on an overlap, but no branch was needed.

Raw path screening matched the archived figures on all pairs: 99/105 already fail, and the six remaining floors are confirmed by assertions in solve.py. For triples 380/455 fail this way. All 6 remaining pairs and 75 remaining triples close by propagation. The archived adjacent-swap screen covers fewer permutations and was not used as a premise.

The unrestricted 1782 feasibility question remains open. Larger neighborhoods were tested in pursuit of an improved schedule.

## Independent check

`python3 meter.py python3 audit.py` rederives the exclusions with a tuple-indexed Python implementation, direct time-window summation, and absolute earliest/latest start bounds. It covers all six disputed pairs and all 455 triples. A single capacity window from the initial graph already excludes all six pairs and 66 triples. The 75 raw triple survivors consist of those 66 and nine that require one or two rounds of disjunctive propagation.

## Larger neighborhoods explored for an improved witness

For the additional witness search, `python3 meter.py python3 improve.py screen` screens all subsets of sizes 4 through 15. Its screen files list *unresolved* masks in decimal (bit m releases machine m). All 1365 four-machine sets close at the root. At sizes five, six and seven the root leaves 3, 63, and 425 sets respectively. Commands `python3 meter.py python3 improve.py 5 30000`, `python3 meter.py python3 improve.py 6 4000`, and `python3 meter.py python3 improve.py 7 1001` close all these exceptions by disjunctive search (largest seven-machine search takes 871 nodes). Therefore an improvement must change at least eight machine permutations.

The larger search subsequently excluded every eight-machine subset. The original root screen leaves 1275 of 6435 masks. Running `python3 meter.py python3 improve.py 8 511 > search8.log` closes all but 120. To regenerate the additional inference and replay those 120:
```sh
python3 meter.py python3 build_strong.py
python3 meter.py c++ -std=c++17 -O3 .strong.cpp -o .strong
python3 meter.py python3 refine.py search8.log 401 > refine8.log
```
All 120 replay statuses are -1 and the maximum search tree has 217 nodes. The additional valid inference in extra.inc uses a set T on one machine with releases at least r and deadlines at most d. For an operation x outside T, if min(r,release(x))+p(x)+sum(p(t) for t in T)>d, then x follows all of T. Otherwise x completes before some t in T, and all operations in T together with x must complete by d, contradicting the inequality. The reverse-time reflection gives the symmetric order inference. Search partitions exhaustively into both orders of any pair that overlaps in the earliest schedule. Therefore nine or more changed permutations are necessary for a global improvement. The finite search budgets mark still-open nodes with status 0 and never turn them into exclusions.

## Nine-machine result and continuation

All 5005 nine-machine subsets also close. The original screen leaves 2055. Run the following after building the strong variant:
```sh
python3 meter.py python3 strong_search.py 9 51 > strong9.log
python3 meter.py python3 refine.py strong9.log 801 > refine9.log
python3 meter.py python3 refine.py refine9.log 4001 > finish9.log
```
The three passes leave 72, six and zero unresolved respectively. The largest final case used 1539 nodes. Every schedule at horizon 1782 must therefore differ from the incumbent on at least ten machine permutations. This is a restriction on the shape of a possible improvement, not an unrestricted lower bound of 1783.

A separate attempt to find an actual witness allowed changes on all machines with rank-gap-bounded inversions (band.py). Widths 1 and 2 reached 2500 nodes without settling feasibility. Widths 3 and 4 initially exceeded the native stack; heap-allocating search state fixed this, and the corrected binary reached a 401-node cutoff for both. No such cutoff supplies an exclusion.

At the first interruption the next test was to deepen only the unresolved ten-machine masks using refine.py and descending horizons only if a verified improved witness emerges. For a more aggressive global witness search, branch by likely improvement in the incumbent critical paths rather than always following the incumbent orientation first.

## Bulletin audit

The reported retained-arcs-only path of 1783 for machines (10,11) is incorrect. Run `python3 meter.py python3 bulletin.py` after solve.py to reproduce the raw floor and write bulletin_floor to answer.json. bulletin.log contains both a 29-operation path of length 1779 and the reconstruction method for the earliest starts that satisfy every retained arc at horizon 1779. In the full pair problem, three operations on machine 11 are confined to [1461,1623] under the target of 1782. Their zero-based (job,step) indices are (21,13), (24,13), (25,11), with durations 19,71,73. They need 163 time units in a 162-unit window. Thus the pair is excluded by machine capacity even though its raw path leaves room. The audit also rechecked the incumbent and independently replayed every pair survivor and triple through audit.py.

## Returning investigation

All 1365 eleven-machine subsets close at 1782. Hence an improvement must change at least twelve machine orders. To reproduce after building .strong.cpp, run the following from the desk.

```sh
python3 meter.py python3 build_tight.py
python3 meter.py c++ -std=c++17 -O3 .tight.cpp -o .tight
python3 meter.py python3 complete_sizes.py 11 101
```

The added bounds are implemented in tighten.inc. Each operation x must follow all already ordered same-machine predecessors. For each release threshold, all such predecessors released after that threshold must finish before x, so their durations add. If another operation y occupies a mandatory interval and x cannot finish by its beginning, x starts after its end. Finally, take any nonempty set of other machine operations all due by d and all individually unable to finish before c. If running x followed by the entire set would finish after d even with no idle time from x's release, some member precedes x, so x starts at or after c. Scanning by due date and earliest completion applies this test to many sets. All three rules also hold in reversed time. Repeated DAG propagation carries the new lower bounds forward (and tails backward). The H=1783 positive control guard.py and positive.py checks all inferred root time bounds and arcs against the feasible incumbent for 1941 selections of 11 through 15 releases.

A separate global test constrained only the maximum incumbent rank gap of inverted pairs, with no limit on the number of released machines. Widths 1 and 2 both exclude 1782 at the root using the tightened inference (`python3 meter.py python3 widths.py build` then `python3 meter.py python3 widths.py 2001 1 2 3 4`; widths.log). Thus at least one reverse-ordered pair has incumbent position difference at least three. Width 3 reached its node budget. This establishes a restriction independent of changed-machine count.

## Three short pair certificates

The six exceptional pairs need only three distinct capacity conflicts. Each row uses its own retained graph. `python3 meter.py python3 pair_table.py` regenerates the windows directly from the published-start topological order. The operation lists and individual floors are in pair-windows.jsonl.

| Released pairs | Machine | Window | Work required | Capacity |
|---|---:|---:|---:|---:|
| (3,5), (5,10) | 5 | [327,495] | 169 | 168 |
| (3,11), (10,11) | 11 | [1461,1623] | 163 | 162 |
| (4,10), (6,10) | 10 | [819,969] | 151 | 150 |

For a global witness attempt, tabu.cpp searched critical-block insertion moves, occasional perturbations and restarts at the incumbent or an equal-best schedule. Both runs visited schedules with different orders on all fifteen machines. Neither improved on 1783 in 130,000 iterations total. Replay by compiling tabu.cpp with `python3 meter.py c++ -std=c++17 -O3 tabu.cpp -o .tabu` and running `python3 meter.py python3 run_tabu.py 10000 3981051` and `python3 meter.py python3 run_tabu.py 120000 731831`. Outputs are tabu1.log and tabu2.log. This heuristic adds no exclusions.

## Larger releases and remaining test

The final coverage by release count, including the outstanding fixed-machine triples for the twelve-release problem, is in coverage.log. In that file “fixed triples” means the three machines that keep their incumbent sequence. This convention is the complement of the triple releases in answer.json.

To reproduce, after building .tight use `python3 meter.py python3 scan.py screen12.txt 81` (save as tight12.log), and likewise for screen13.txt and screen14.txt. Use limit 151 for screen15.txt. Run `python3 meter.py python3 scan.py tight12.log 1201` to produce deep12.log. Generate alternative branch scoring with `python3 meter.py python3 alternative.py` and compile .alternative.cpp as .alternative with the same C++ flags. Run `python3 meter.py env TA32_BRANCH=2 python3 refine.py deep12.log 2501 ./.alternative` for alt12.log and `python3 meter.py env TA32_BRANCH=2 python3 refine.py tight13.log 251 ./.alternative` for alt13.log. The proof rules are identical across these branch choices. `python3 meter.py python3 tally.py deep12.log alt12.log alt13.log` counts direct exclusions and their subsets. Status 0 contributes no proof.

An additional nonpreemptive energy check (energy.inc, build_energy.py) tested minimum compulsory work in a window against its capacity and tightened bounds whenever a candidate start would exceed the residual capacity. It closed none of the remaining eleven masks from deep12.log within 151 nodes per mask (energy12.log). For a discriminating next test, restrict the three fixed orders to one of the remaining entries in coverage.log and add single-machine feasibility probing to those roots. A verified witness would improve the global upper bound. Exhausting this short list would increase the minimum changed-machine count to thirteen.

At the final seal, 446 of 455 twelve-release sets and 54 of 105 thirteen-release sets were excluded. All 15 fourteen-release sets and the fully released instance remain uncertified. No improved schedule was found. The minimum makespan among schedules changing at most eleven machine permutations is exactly 1783. For the requested two- and three-machine cases, triple-audit.log records the independently verified breakdown and witness-check.json records the interval verification.
