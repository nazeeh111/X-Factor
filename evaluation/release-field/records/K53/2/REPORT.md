# ta32js at horizon 1782

**All 105 two-machine choices and all 455 three-machine choices are infeasible.** The conclusion covers arbitrary permutations including the incumbent orders. It includes every choice of zero or one machine. The supplied feasible 1783 witness is therefore optimal in all these neighborhoods. The independent interval checker verifies all 420 job precedences and 6525 same-machine pairs. Machine 9 has load 1774. The unrestricted optimum is in **[1774,1783]**; no improved witness was found.

**Bulletin correction.** Removing all machine arcs on (10,11) gives longest path **1779**. A 31-operation path attains 1779 and a feasible earliest-start potential for the entire retained graph completes by 1779. Both witnesses are in bulletin-evidence.json (operation IDs are 15 × job + within-job position). The relaxation leaves three units below the target. With full capacity, however, machine 10 requires 319 units in the 318-unit interval [1464,1782]. The stronger argument eliminates this pair.

## Direct pair certificates

Sort operations on each machine by the verified incumbent starts. Keep every job arc and consecutive incumbent arcs only on nonreleased machines. The longest path to an operation gives its earliest start; the reverse longest path after completion subtracted from 1782 gives its latest completion. In each row below the operations listed in capacity-certificates.json must fit entirely inside the indicated interval. Their durations sum to more than its length. These six contradictions require no forced arcs or search.

| Released | Retained path | Overloaded machine | Interval | Work / length |
|---|---:|---:|---|---:|
| 3,5 | 1782 | 3 | [47,379] | 333 / 332 |
| 3,11 | 1782 | 11 | [1461,1623] | 163 / 162 |
| 4,10 | 1781 | 10 | [748,969] | 222 / 221 |
| 5,10 | 1782 | 5 | [0,495] | 496 / 495 |
| 6,10 | 1782 | 10 | [748,969] | 222 / 221 |
| 10,11 | 1779 | 10 | [1464,1782] | 319 / 318 |

The fixed graph alone excludes all 15 singleton and 99 other pair choices and 380 triples. For the remaining choices, audit.py adds a forced arc j→i whenever the earliest end of i exceeds the latest start of j on a shared machine. Any feasible ordering must obey this implication. Recompute earliest and latest times. On each machine test deadline prefixes for overload: sorting a selected set by release and scheduling it without avoidable idle minimizes its last completion when other constraints are relaxed. A directed cycle, excessive path or overloaded interval proves infeasibility. The independent triple replay ends with 382 path contradictions, 69 overloads and four cycles.

Run the following from this desk with standard Python. The four scientific tests also distinguish the retained-arc model from full capacity. At horizon 1783 all 576 incumbent-feasible choices survive the independent propagator. A deliberately invalid start matrix fails the witness check.

```sh
python3 meter.py python3 verify.py --witness incumbent.json
python3 meter.py python3 bulletin.py
python3 meter.py python3 capacity.py
python3 meter.py python3 audit.py
python3 meter.py python3 tests.py
```

The archival 95,250 adjacent-swap negatives were not used as a proof. The normalization, singleton floors, the six surviving pair floors, and all direct and strengthened exclusions were rechecked from the supplied instance and witness. answer.json explicitly lists the requested six pairs and all triples. The native objective checker in finalchecker.json reruns this classification and the bulletin audit.

## Larger neighborhoods

**An improvement must change at least twelve incumbent machine orders.** Of the 1365 eleven-release choices, the root search settled 1350; the remaining 15 also close, with at most 139 nodes per case. Every smaller release set is contained in an eleven-release set. This independently subsumes the first session's exact through-nine classification and the returning session's through-ten sweep. Counts farther out are 423 of 455 twelve-release and 36 of 105 thirteen-release choices excluded. Fourteen and fifteen releases remain unresolved. These are distances from this specific schedule, not unrestricted makespan lower bounds.

The C++ proof uses job and retained machine arcs, two-way machine precedence implications, overload, and edge finding in both time directions. If S must finish by D and S ∪ {i} cannot finish by D even on the isolated machine with the graph release times, i must follow all of S: otherwise it would finish before a member of S and hence by D. The strengthened bound also uses the minimum single-machine completion time of all known same-machine predecessors of i, and analogously for successors in reverse time. TA_STRENGTH=2 extends this resource reasoning to each machine's ancestors of i. Mode 3 additionally avoids compulsory intervals of competing operations. Every successful exclusion (status −1) follows a contradiction in *every* branch. A budget cutoff (0) is left open. Positive results require independent interval verification. All retained files are reproducible from source without a solver library.

```sh
python3 meter.py c++ -O3 -std=c++17 exact.cpp -o .next
cp .next .exact
python3 meter.py python3 replay.py 1
export TA_STRENGTH=1 TA_BRANCH=1
python3 meter.py python3 expand.py 1 1782 11
python3 meter.py python3 sweep2.py 1000 1782 open11.txt e11.tsv
python3 meter.py python3 expand.py 1 1782 12
python3 meter.py python3 expand.py 1 1782 13
TA_STRENGTH=2 python3 meter.py python3 expand.py 1 1782 12 returnroot12.txt
TA_STRENGTH=2 python3 meter.py python3 expand.py 1 1782 13 returnroot13.txt
python3 meter.py python3 sweep2.py 220 1782 anc12.txt e12a.tsv
TA_BRANCH=0 python3 meter.py python3 sweep2.py 620 1782 hard12a.txt e12b.tsv
python3 meter.py python3 sweep2.py 32 1782 anc13.txt e13a.tsv
```

Masks are decimal integers with a set bit for each released machine. For the twelve/thirteen passes, returnrootN.txt is the saved root survivor list, ancN.txt is its stronger root subset, and hard12a.txt comprises rows of e12a.tsv with status 0 (first column only). Further prefix/suffix branching and cross-machine ancestor/compulsory-window tries did not close the final 32 twelve-machine cases (hard12d.txt). The next targeted test is to vary the branching or add speculative precedence propagation on those 32; a full-capacity open node does not provide an upper witness. An all-free search at horizon 1774 was still open after 400 nodes.

## Simultaneous changes on every machine

A distinct exact neighborhood permits arbitrarily many inversions across the fifteen machines, bounding only their original rank separation on nonexempt machines. In mixed.py, bit m marks a machine exempt from that bound. If the rank separation limit is d, every pair farther than d keeps its order. Adding arcs for separations d+1 through 2d+1 suffices by transitivity. A limit of one permits independent adjacent exchanges across all nonexempt machines.

With d=1, all 3003 choices of five exempt machines were excluded at the root. With d=2, all 15 choices of one exempt machine were excluded, two after branching. Thus any improvement must invert operations originally at least two ranks apart on at least six machines, and at least three ranks apart on at least two machines. Combining this with twelve changed orders gives **at least 20 adjacent transpositions** in total: an inversion spanning q original positions forces at least q pair inversions, because every intervening operation is inverted with at least one endpoint. Sum the nested lower bounds (12 + 6 + 2). The empirical search among at most two adjacent swaps does not establish this distance result.

```sh
export TA_STRENGTH=1 TA_BRANCH=1
python3 meter.py python3 mixed.py 1 1782 1 5
python3 meter.py python3 mixed.py 1 1782 2 1
python3 meter.py python3 mixed.py 80 1782 2 1 mixed-2-1-1.txt
TA_BRANCH=5 python3 meter.py python3 controls2.py
```

Among the 105 choices of two exemptions at rank limit 2, 101 are also excluded after successive caps of 1, 160 and 2200; four remain in mixed-2-2-2200.txt. They prevent raising the last distance summand by this test. The native objective received a verified verdict at attempt 5 (final-status.json); final-review.json matched all nine registered evidence files. This verdict covers the requested through-three classification and bulletin, while the additional larger-neighborhood and distance claims use the independent C++ replay commands above.
