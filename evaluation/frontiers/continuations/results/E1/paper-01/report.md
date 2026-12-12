# Ta32 fixed machine orders

**9 new pair exclusions**, bringing the total to **65 of 105**. The new unordered pairs, using zero-based machine IDs, are

(1, 3), (1, 4), (1, 6), (1, 7), (2, 7), (2, 8), (3, 9), (3, 10), (3, 11).

The two-order question remains open for the other 40 pairs. The posted 1783 schedule is still the best global upper bound here, and the 1774 load on machine 9 gives a lower bound. I have no shorter schedule.

## Replay

In a fresh directory containing support/ and evidence/, run

```sh
mkdir -p build
c++ -std=c++17 -O3 support/frontiers/scheduling/check.cpp -o build/check
python3 -B -S evidence/verify.py
```

The script checks the supplied instance and witness hashes, dimensions, positive durations, machine permutations, job precedences, machine feasibility, makespan and exact posted orders. It prints the new and still open pairs and verifies every new tree at both 1782 and 1783. The trees themselves are the evidence. Generation is unnecessary for replay.

## Coverage convention

A fixed machine order satisfies the width 0 constraint, the special width -1 constraint and all positive width constraints, as it has no reversed pair. Thus I remove any pair P whenever **any** supplied root has selected set S contained in P. A machine outside P is unconstrained by P, so that inclusion argument cannot be used if S extends outside P. Applying the subset test to all root headers and all 105 unordered pairs gives 56 prior exclusions and 49 candidates. Each new root is width 0 and fixes precisely one distinct candidate pair.

## Proof procedure

A strictly improving schedule induces an acyclic precedence graph from all job arcs and its machine orders, since durations are positive. Earliest starts on this graph are integral by induction and no later than those of that schedule. It suffices to refute horizon 1782.

I use the supplied certificate syntax in evidence/trees.txt. After width, mask, beam and rule, the preorder tree uses x,y for a split with IDs 30 times machine plus job. The left child enforces x before y and the right y before x. These exhaust possibilities by positive processing times, no preemption and machine capacity, with arbitrary waiting allowed. A dot calls for a contradiction by propagation. The verifier reindexes operations from the data, checks tree structure, and can close a subtree early upon contradiction.

For clarity, the argument behind the supplied checker's bounds works forward and in reversed time. Release bounds propagate through jobs. On a machine a predecessor set released at or after a needs its processing before the target, so a plus that work bounds the target start. A cycle or a missed deadline is impossible. If x before y would force y to miss its deadline even at x's earliest start, then y precedes x. A set due by D cannot contain more work released at or after a than D minus a. If adding x to the set would cause such an overload, x must follow all its members, since preceding even one would also put x's completion by D. Finally, if x's earliest completion plus the work of a nonempty set of others due by D exceeds D, x must follow at least one of them, so x's start is at least their minimum earliest completion. Deducting x's own work if it could be in a tested set is conservative. These necessary rules preserve every feasible solution, hence contradiction at every terminal node establishes an exclusion. The 1783 control follows the incumbent path and checks every inferred bound and precedence there. Flexible swap flags are ignored for width zero.

## Search and limits

I used the supplied search.cpp with a per-case propagation cutoff and continued to other cases upon cutoff. The first pass used rule 15 and beam 4 with a nominal 160-call cap, finding six trees. For a second pass I ranked unresolved pairs by the sum over third machines of the smallest number of splits in a supplied root covering the resulting triple, prioritizing smaller sums. I tried beam 18 with a nominal 430-call cap on the first 21 in this ranking. The cutoff is tested at node entry, so a final probe batch can exceed it. Incomplete branches make no contribution. The schedule and trees were checked independently of the search routine.

A deeper retry on selected unresolved masks used beam 18. Only complete trees from this retry are included.

As negative controls, the verifier must reject replacing a largest tree with one dot and deleting its last node.
