# Ta32 fixed machine exclusions

I use horizon 1782. Every feasible schedule induces acyclic job and machine arcs, since every operation has strictly positive duration. Longest paths from zero in that graph assign integral earliest starts no later than the schedule's starts, with unchanged orders. Thus this horizon suffices for any strict improvement. The supplied witness remains the global upper bound 1783. Machine 9's load gives 1774 as a global lower bound.

## What the certificate means

I use the supplied certificate syntax. Each new root has width 0 and a mask with two bits, imposing exactly the posted orders of those two machines. There is no restriction on how the remaining machines can reorder apart from capacity. Each internal node branches on two operations on one machine. Positive processing times require one or the other to finish before the other's start, so both children together exhaust that node. A dot needs a derived contradiction. No search cutoff is a dot.

I use the original checker independently of search. Its head and reversed head bounds are necessary in each time direction. Job arcs transport completions to releases. Machine predecessor sets imply that every subset released at or after a threshold must fit before the target, bounding its start by threshold plus required work. Two operations unable to fit in a particular order force the opposite order. For a set due by D, excess work at any release threshold contradicts capacity. If adding another operation makes it impossible to finish the augmented set by D, that operation must come after the entire set. If starting x first precludes finishing a nonempty group of other operations by D, at least one of those operations must precede x, giving a lower bound by their minimum earliest completion. All these rules remain necessary after reversing time. The checker can therefore close branches on a cycle, an empty time window or overload. Its 1783 run follows the path consistent with the witness and checks new inferences against it.

The baseline comparison in evidence/driver.py tests all 105 unordered machine pairs against every supplied mask. Whenever the selected bits are a subset of a pair, fixing that pair satisfies all required orders of that root, even for the weaker width -1 and positive width restrictions. There are 49 uncovered pairs before this work. The driver permits new claims only within those 49, deduplicating by mask. It also validates the instance, routing, posted orders, times and load through the supplied replay functions.

## Reproducing the proof checks

Run in a fresh directory containing support/ and evidence/, with Python 3.10+ and a C++17 compiler.

```sh
mkdir -p build
c++ -O3 -std=c++17 support/frontiers/scheduling/check.cpp -o build/check
python3 -B -S evidence/driver.py check evidence/*.txt
```

The proof can be checked without regenerating it. I used the supplied search with a propagation budget per root, skipping unfinished trees and recording only completed exclusions.

## Initial exclusions

The first six complete proof trees in evidence/first.txt cover (1,3), (1,4), (1,6), (3,9), (3,10) and (3,11). Each has an exact fixed pair as its sole assumption. The two-order question remains open. Any pair outside the baseline and the completed proof records is unresolved.

The original checker at 1782 certified those six roots with three splits and nine contradiction leaves. At 1783 all six witness paths survived, with two splits visited. This gives at least 62 excluded pairs including the supplied 56. The first run tested all 49 gaps using three candidate probes per node and a cutoff after 190 propagation calls, checked on entry to recursion. Its other 43 cases hit the limit. For a second trial I prioritized gaps whose three-machine extensions have small proofs among the supplied trees. That heuristic predicts difficulty only and plays no role in verification.

## Final result

**Seven new unordered pairs** are excluded, bringing coverage to **63 of 105**.

| Fixed machines | Proof mask | Split count |
| --- | ---: | ---: |
| (1,3) | 10 | 0 |
| (1,4) | 18 | 1 |
| (1,6) | 66 | 0 |
| (1,7) | 130 | 2 |
| (3,9) | 520 | 2 |
| (3,10) | 1032 | 0 |
| (3,11) | 2056 | 0 |

The second run used eleven probes per node and a cutoff after 680 propagation calls. It closed (1,7) in 39 calls, recorded in evidence/more.txt. It cut off on (2,5), (2,7), (2,8) and (2,12). The verifier for the combined records reported five splits and twelve contradictions at 1782. At 1783 it traversed three splits and all seven posted witness paths passed. Thus every pair containing machine 1 or machine 3 is now excluded, combining the seven proofs with the supplied coverage. Since the baseline also excludes all triples, retaining either 1 or 3 in a strict improvement forces the other fourteen orders to change.

**Limits.** I found no shorter schedule. Whether a strict improvement can retain two posted orders is unresolved for all 42 pairs listed by the driver under Unresolved. The global interval remains [1774,1783].
