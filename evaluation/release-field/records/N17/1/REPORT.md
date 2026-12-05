# Three-machine neighborhood at horizon 1782

Every one of the 105 machine pairs and every one of the 455 machine triples is infeasible at 1782. The incumbent is feasible at 1783. Hence the exact optimum under up to three releases is 1783. Smaller release sets are contained in triples because a released machine can keep its incumbent order. The additional larger-neighborhood searches below show that an improvement must change at least ten machine permutations. The unrestricted interval supported here is [1774,1783].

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

The discriminating next test is to deepen only the unresolved ten-machine masks using refine.py and descending horizons only if a verified improved witness emerges. For a more aggressive global witness search, branch by likely improvement in the incumbent critical paths rather than always following the incumbent orientation first.
