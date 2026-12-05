# ta32js at horizon 1782

The minimum makespan is **1783 when up to three incumbent machine orders may change**. The incumbent attains that value. All 105 two-machine choices and all 455 three-machine choices exclude 1782. A larger-neighborhood search below strengthens the necessary number of changed machine orders to **at least twelve**. The unrestricted makespan is in [1774, 1783]. No improved schedule is claimed.

## Audit of the interruption bulletin

The neighboring team's path claim is false. Releasing zero-based machines 10 and 11 leaves an exact retained-arcs longest path of **1779**. Thus the path screen leaves this pair open at horizon 1782. The 31-operation path in `bulletin_evidence.json` attains 1779. The freshly implemented `bulletin_audit.py` also constructs an earliest-start placement satisfying every retained arc and finishing at 1779. Together these certify the exact path value in both directions. Replay with `python3 meter.py python3 bulletin_audit.py` from this desk.

Restoring machine 11's unit capacity independently rules the pair out. At horizon 1782 the retained arcs require job 24 step 13 (71 units) within [1461,1600), job 21 step 13 (19 units) within [1507,1555), and job 25 step 11 (73 units) within [1533,1623). All three use machine 11. Their 163 units cannot fit in the shared 162-unit interval [1461,1623). Machine 10 can take any permutation. The bulletin therefore proposed the correct exclusion for an incorrect reason.

## Short proof for the six outstanding pairs

Fix the job arcs and the adjacent incumbent arcs on every unreleased machine. Earliest starts follow by longest paths. Reverse longest paths give the remaining compulsory tail after each operation, so its deadline is 1782 minus that tail. For each pair in the first column, the three operations shown must run entirely in the given interval. On their common machine their total processing exceeds its length by one. Job and step indices are zero based.

| Released pairs | Common machine | (job,step) operations | Interval | Work | Available |
| --- | ---: | --- | --- | ---: | ---: |
| (3,5), (5,10) | 5 | (28,2), (16,2), (0,6) | [327,495) | 169 | 168 |
| (3,11), (10,11) | 11 | (24,13), (21,13), (25,11) | [1461,1623) | 163 | 162 |
| (4,10), (6,10) | 10 | (16,8), (1,8), (4,11) | [819,969) | 151 | 150 |

In the order (3,5), (3,11), (4,10), (5,10), (6,10), (10,11), the retained-arcs path floors reproduce as 1782, 1782, 1781, 1782, 1782, 1779. For the other 99 pairs and all 15 singletons the root graph already exceeds 1782. The brief's prior local-swap search was insufficient to settle these six pairs. The exclusions here cover every permutation and do not rely on the reported local enumeration.

## Independent proof for all triples

The Python replay in audit.py uses three necessary conditions. A cycle is impossible with positive durations, and a mandatory path longer than the horizon is impossible. On any released machine, the total work of operations with release at least a and deadline at most b must fit in [a,b). Finally, if the earliest start of u plus both processing times exceeds the deadline of v, then u cannot precede v. Add v → u and recompute paths. All these bounds hold for every feasible schedule consistent with the release set. Free machines keep capacity throughout.

Of the 455 triples, 380 fail by a root path and 66 fail by root interval overload. Of the remaining nine, four produce a cycle, two produce an overlong path and three overload an interval. All nine close in at most two rounds of forced precedence. The exact triples, reason and round counts are in explanations.txt. The proof requires no binary, optimization package, branch search or solver timeout.

A second implementation, proof.cpp driven by driver.py, also excludes all 576 sets of size zero through three. It additionally applies edge finding on deadline prefixes in forward and reversed time. If a prefix S is due by D and the earliest possible completion of S together with a later-due operation i exceeds D, i cannot precede any member of S. Otherwise S and i would all finish by D. The earliest joint completion is the maximum, over release times r in the subset, of r plus the work released at or after r. This C++ implementation closed 448 triples in the first node and seven after one propagation step. results.json records the visit counts and root floors by bitmask.

## Reproduce

From this desk run:

```sh
python3 meter.py python3 verify.py --witness incumbent.json
python3 meter.py python3 audit.py 1782
python3 meter.py python3 inspect_proofs.py
python3 meter.py python3 audit.py 1783
```

The 1782 replay certifies all 576 release sets. At 1783 the same Python proof excludes zero sets, consistent with the verified incumbent in every neighborhood. The witness checker verifies 450 operations, 420 job precedences and 6525 same-machine pairs. It rejected a test witness with job 0 step 1 moved to time zero. Machine 9's processing load is 1774. Unrestricted propagation with all 15 machines released did not exclude 1774.

For the independent C++ reproduction, work in a clean copy without results.json (it is a restart cache), compile with `python3 meter.py c++ -O3 -std=c++17 proof.cpp -o .test`, and run `python3 meter.py python3 driver.py 12`. The Python proof above always reconstructs its graphs from the instance and incumbent without a cache.

The resumed native run stores the original brief, the interruption bulletin, three attempts and the registered input hashes. Its third attempt independently verified the exact bulletin floor and the complete requested neighborhood result. The scope of that native verdict is at most three releases. The supplementary larger-neighborhood proof is replayed separately below.

## Four disjoint fixed-order blocks suffice for all triples

There is a shorter way to organize the triple proof. Every schedule of makespan at most 1782 must change at least one machine in **each** of {0,1}, {2,3}, {4,6} and {5,7,8}. Hence three changes cannot suffice. The four fixed-block contradictions, allowing all other machines to reorder, are checked by the standard-library command `python3 meter.py python3 cover_proof.py 1782` from `small_cover.json`. The witness at 1783 is a control. At 1782 blocks {0,1}, {2,3} and {5,7,8} force positive cycles after 13, 15 and 21 rounds. For {4,6}, an operation's mandatory head, processing and tail exceed 1782 after two rounds.

The added inference bounds a target's earliest start by the earliest possible completion of all its ancestors sharing a machine. In order of increasing release time, take each task at the later of its release and its predecessor's finish. This computes the minimum finishing time when only those releases and that machine's capacity apply (equivalently, the maximum over release times of that time plus all work released at or after it). Apply it also to descendants in reverse time. The proof combines this bound with the deadline-prefix edge finding rule above. The four blocks are disjoint, and `cover_proof.py` also explicitly checks the cover of all 455 triples. At horizon 1783 it derives no contradiction on any of the four blocks.

For the unrestricted lower bound, `python3 meter.py python3 single_machine.py` constructs a schedule for each isolated machine separately with job-prefix release times and required job suffixes. All 15 isolated optima are at most 1774. Machine 9 requires 1774 by load. Even an exact solution of each such isolated relaxation could therefore give no higher lower bound. These separate schedules need not have compatible job start times.


## Search for a globally improved witness

The search excluded 1782 for every choice of **at most eleven released machines**. Thus a globally improved schedule would have to change at least twelve of the fifteen incumbent machine orders. For larger neighborhoods the search proved 409 of 455 exclusions at size twelve and 38 of 105 at size thirteen. All 15 choices at size fourteen and the fully released instance remain open here. In total 129 of the 32,768 release choices are unsettled. No shorter feasible schedule was found. The unrestricted optimum remains in [1774,1783].

The compact certificate `maximal.json` lists 159 maximal excluded neighborhoods by their *fixed* machines, a solver variant, and a replay node budget. From this desk execute:

```sh
python3 meter.py python3 replay.py 1782
```

The command builds both variants from retained C++17 source and checks each listed exclusion against the original instance, then explicitly enumerates its submasks. If a larger released set admits no improvement, every subset inherits that exclusion. This reproduces the counts without trusting the cached sweeps or the discovery logs. The baseline is `proof.cpp`. The optional enhancement from `stronger.py` applies the ancestor and descendant workload bounds described above before edge finding. When propagation stops short of contradiction, both variants branch exhaustively on the two possible orders of a conflicting pair. A complete exclusion requires both branches to fail. An exhausted visit budget, a process failure and a timeout all leave the case open.

The initial sweep used `larger.py` with 20 visits per set, followed by targeted `refine.py` calls. One deep initial run exhausted the process stack; moving reachability storage to the heap restored the search. No failed run was credited. `pack.py` derives the compact certificate by monotonicity from the recorded outcomes. A discriminating next test is to release one of the 46 unresolved twelve-machine subsets and use stronger branching or a separate interval solver. Enumerate these choices by retaining size-twelve masks outside every release mask in `maximal.json`. A feasible 1782 witness there would attain the minimum possible number of changed machines. A timeout would leave that choice open.
