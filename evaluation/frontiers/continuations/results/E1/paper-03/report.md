# Ta32 with two posted machine orders fixed

**7 additional unordered machine pairs excluded.** Combined with the supplied exclusions this covers 63 of 105. The new pairs are

(1,3), (1,4), (1,6), (1,7), (3,9), (3,10), (3,11).

The best global upper bound here remains **1783**, with lower bound 1774 from the machine 9 load. The posted schedule attains 1783 on every restricted problem, so that value is optimal for each excluded pair. The unrestricted optimum and the existence of an improvement preserving two orders remain open. In particular, any improvement preserving two orders would have to change each of the orders in [1, 3].

## Scope

IDs start at zero. For each unordered pair P I tested all 265 supplied certificate roots, regardless of width. Each root only requires a subset of the posted precedences on its selected machines. Even the special width −1 omits some adjacent constraints and adds none. Thus fixing both orders in P implies the restriction whenever the selected mask S has `S & ~P == 0`. Applying this test to the supplied refutations gives 56 previously covered pairs. The remaining 49 are the only candidates for new coverage. Each new root fixes exactly its two complete posted orders (width zero). On all other machines there are no initial ordering restrictions. Job routes, positive durations, nonnegative starts, machine capacity one and nonpreemption apply throughout. Waiting is unrestricted.

These 42 pairs remain unresolved here

(0,8), (0,12), (0,13), (0,14), (2,5), (2,7), (2,8), (2,12), (4,5), (4,8), (4,10), (4,12), (4,13), (4,14), (5,7), (5,8), (5,9), (5,10), (5,11), (5,12), (5,13), (5,14), (6,8), (7,8), (7,9), (7,12), (7,13), (7,14), (8,9), (8,12), (8,13), (8,14), (9,12), (9,13), (9,14), (10,12), (10,13), (10,14), (11,14), (12,13), (12,14), (13,14).

## Proof and checks

Any feasible improvement induces an acyclic job and machine precedence graph since every duration is positive. Earliest dispatch on that graph assigns integral starts no later than the feasible starts. It therefore suffices to refute horizon 1782.

Each line of `evidence/trees.txt` uses the supplied format. After width, mask and two heuristic parameters comes a preorder binary proof. Operation IDs are 30 times the machine ID plus the job ID. Each split takes distinct operations on the same machine. The left proof places the first before the second and the right proof reverses them. These cases are exhaustive. A dot requests an independently derived contradiction. The supplied verifier reindexes operations by job and step, checks the entire tree structure and can close a subtree early if its assumptions already contradict the horizon.

The verification uses necessary bounds in both time directions, as in the supplied scheduling README. A precedence cycle, an empty start window or more processing than fits in a release-deadline interval suffices for contradiction. For example, all predecessors released no earlier than a time must fit after it and before the target starts. If adding an operation to a set due by D overloads an interval ending at D, that operation must finish after D. Therefore every member of the set must precede it. If placing an operation before an entire set would force work beyond its deadline threshold, at least one member precedes it, giving a start bound from the minimum earliest completion in that set. Transitive closure and job propagation preserve necessity. None of the search estimates is used as a proof.

I ran the separate supplied checker at 1782 on both branches and at 1783 along the posted path, where it tests all inferred orders and timing bounds against the feasible witness. The input hashes, posted orders, job constraints, overlap checks, makespan and machine load were checked by the supplied replay functions. The independent checker returned

```
H=1782 roots=7 splits=51 contradictions=58 witness_paths=0
H=1783 roots=7 splits=10 contradictions=0 witness_paths=7
Deliberately missing branches rejected
```

The negative controls replace the largest tree by a bare unsupported leaf and separately remove its last token.

## Reproduction

From a fresh directory containing support/ and evidence/ run

```sh
python3 -B -S evidence/prepare.py
c++ -O3 -std=c++17 support/frontiers/scheduling/check.cpp -o build/check
python3 -B -S evidence/verify.py
```

The supplied baseline refutations are taken as given. Their coverage is freshly computed. Verification of the new proofs requires no search. To reproduce the initial search, the preparation script adapts `search.cpp` to continue after a cutoff, checking the 480-call threshold on each recursive entry. Some nodes finish probing after that threshold. It emits only completed refutations.

```sh
c++ -O3 -std=c++17 build/pilot.cpp -o build/pilot
./build/pilot 480 < build/data > build/pilot.txt
```

Unfinished trees are discarded. No time limit, failed search or lack of a better witness on its own proves exclusion.

For the additional search I selected (4,14), (4,10) and (4,13) because their initial propagation tightened the time bounds substantially. This attempt used beam 12, rule 15 and a recursive call threshold of 1380 in the same adapted solver. No case is counted on this basis alone.
