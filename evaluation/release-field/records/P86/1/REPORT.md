# ta32js at horizon 1782

The minimum makespan is **1783 when up to three incumbent machine orders may change**. The incumbent attains that value. All 105 two-machine choices and all 455 three-machine choices exclude 1782. Any improving schedule must therefore reverse the relative order of some incumbent operation pair on each of at least four distinct machines. The unrestricted makespan is in [1774, 1783]. No improved schedule is claimed.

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

The native run stores the original brief, both attempts and the checked statement with hashes of its inputs. checker.json registers validate_claim.py. Its second attempt replayed the independent Python proof and interval-checked the incumbent. The unrestricted optimum is open here. The next discriminating test for a larger neighborhood is to release four machine orders, prioritizing choices that avoid both root path and one-machine interval obstructions.
