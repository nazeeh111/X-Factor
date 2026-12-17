# Ta32 at horizon 1782

**7 newly excluded fixed pairs, 63/105 in total.** The new pairs, using zero-based machine numbers, are (1,3), (1,4), (1,6), (1,7), (3,9), (3,10), (3,11).

**Two-order question.** Unresolved. Every pair involving machine 1 or machine 3 is now excluded. If a strict improvement retains either order it must change all fourteen others. The 42 remaining pairs are (0,8), (0,12), (0,13), (0,14), (2,5), (2,7), (2,8), (2,12), (4,5), (4,8), (4,10), (4,12), (4,13), (4,14), (5,7), (5,8), (5,9), (5,10), (5,11), (5,12), (5,13), (5,14), (6,8), (7,8), (7,9), (7,12), (7,13), (7,14), (8,9), (8,12), (8,13), (8,14), (9,12), (9,13), (9,14), (10,12), (10,13), (10,14), (11,14), (12,13), (12,14), (13,14). Their feasibility is unknown.

**Scope.** The posted 1783 schedule is still the best global upper bound used here. The load on machine 9 is 1774. No lower bound improvement for the unrestricted problem is claimed. Positive durations make any feasible selection of job and machine orders acyclic. The earliest dispatch is integral by the longest-path recurrence and can only reduce completion times. Thus a strict improvement would dispatch by 1782.

**Prior coverage.** For every unordered pair P I compared its mask against *all* selected sets S in the supplied certificate. Fixing an order permits no inversions, so it satisfies each supplied restriction on that machine, including the special width -1 and all nonnegative widths. Hence S contained in P suffices for prior coverage irrespective of width. The bit test (S & P) == S gives 56 previously excluded pairs and 49 eligible pairs. Each new line uses width 0, a distinct eligible mask and no other restrictions except ordinary job shop feasibility.

**Proof and replay.** From a fresh directory containing support/ and evidence/, run

    python3 -B -S evidence/solve.py

Python 3.10+ and c++ with C++17 suffice. The script uses the supplied replay parser to check the instance and schedule hashes, routing, positive durations, nonoverlap, makespan and posted order hash. It tests the set difference above. The supplied independent check.cpp is compiled to replay evidence/new.txt at 1782 and test the posted path at 1783. Operation numbers in the proof are 30 times the machine plus the job, reindexed by the parser. At every split the two nonoverlapping operations must have one of the two orientations. The two child subtrees in preorder exhaust those choices. A dot asks the checker to derive a contradiction from the inherited restrictions. No split search score or claimed bound enters the checker. The contradiction rules and their justification are those of support/frontiers/scheduling/README.md. At 1783 the checker follows the posted branch and tests inferred precedences and time bounds against that feasible schedule.

**Search.** I adapted the supplied search.cpp to cap work independently for each root, continue after unsuccessful searches and save only completed trees. The optional four integer arguments to solve.py are beam width, ranking rule, per-pair propagation-call cutoff and CPU seconds for search. These options append new trees and run replay. A cutoff proves nothing.


A first sweep (beam 1, rule 15, cutoff 100 calls) found six new proofs. A second pass (beam 6, rule 15, cutoff 550 calls) on masks 130,260,36,132,4100,320,640,48,18432 added mask 130. A final time-limited pass prioritized roots with large increases in time bounds and many tight windows, using beam 3, rule 15 and a 1250-call cutoff. The first seven proofs alone yielded 16 splits and 23 contradiction leaves at 1782 and seven compatible paths at 1783. Both a substituted unsupported leaf and a missing child were rejected. The submitted text trees are the reproducible proof objects. The search strategy and its timing are immaterial to replay.

## Why the replay suffices

For each operation write r for a lower bound on its start, p for its duration and q for a lower bound on the time from its completion until the horizon H. Its due date D is H−q. Initially only the job chains and the two selected orders are required. The following invariants justify the independent checker's propagation.

* Required precedence is transitive. A cycle is impossible by positive durations. Propagating a completion lower bound to the next job operation is valid, and r+p+q > H is impossible. A total machine order is itself a chain.
* On a single machine all known predecessors of x released at or after a must fit between a and the start of x. Their total duration added to a therefore bounds its start. For two tasks x and y, r(x)+p(x)+p(y) > D(y) rules out x before y.
* Take any set S on the machine with due dates at most D. Its members released at or after a need their total processing in [a,D]. An overload is impossible. If adding x outside S would produce such an overload, x cannot precede even one member of S, since then x too must finish by D. Thus S must precede x. It is enough for this inference to find one overflowing threshold a at or below r(x).
* For a nonempty subset T of other tasks due by D, if r(x)+p(x)+sum of durations in T exceeds D, x cannot precede all of T. Its start is therefore at least the minimum of r(t)+p(t) over T. The descending completion prefixes used in the code are just such subsets. The second test discounts p(x) from prefix work so that even a prefix containing x is safe. When that prefix consists of x alone it cannot pass the strict inequality without an already infeasible x.

Time reversal gives the same arguments with r and q interchanged and all arcs reversed. No inference requires a no-wait schedule. An early contradiction covers all descendants of the current node. Otherwise a terminal dot with no contradiction is rejected at 1782. The two-orientation decomposition then proves infeasibility by induction over the finite tree. At 1783 only the compatible branch is required to survive, since the control is the specific posted schedule.
