# Testing the two smallest inversion totals for Ta32

The first tests below establish a floor of 28. A [later certificate](splits/README.md) strengthens it to **36**. The later proof uses the same four width counts, independently of the 26 and 27 calculation below. A [direct search](profiles/README.md) reproduces an earlier failure at 32 and shows how the extra order splits closed it.

**Every schedule shorter than the posted 1783 must reverse at least 28 pairs of operations on their respective machines.** This is a computer-assisted restriction on the form of an improvement. The [Taillard results register](https://optimizizer.com/TA.php) also lists the unrestricted interval of 1774–1783. A makespan bound alone does not imply this distance from the particular witness. We have not established publication priority.

The [pair and width proofs](../ta32/README.md) imply a lower bound of 26 inversions for any schedule strictly improving on the posted 1783. This follow-up tests the possibility of 26 or 27. An inversion is a pair of operations on one machine whose relative order differs from the posted schedule.

## Why there are only 16 cases

For each machine let b be the largest original rank difference of an inverted pair, zero if its order is unchanged. Let k be the number of inversions on that machine. An inversion spanning b ranks forces at least b inversions, counting its endpoints and at least one inversion for every intervening rank. Thus k ≥ b.

The earlier results require at least 14, 8, 3 and 1 machines with b at least 1, 2, 3 and 4 respectively. Sort the machines by b. Their widths dominate, entry by entry, the list

```text
0  1 1 1 1 1 1  2 2 2 2 2  3 3  4
```

Assign each machine its corresponding number r in this list. Their sum is 26. If the total cost is at most 27, every machine has k = r except for at most one machine with k = r + 1. It suffices to consider no exception and each of the 15 possible exceptions, allowing all assignments with r ≤ b. The exception may have b = r. Requiring b = k would be an unjustified exclusion.

## Checking a machine

The [first program](check.cpp) builds a directed acyclic graph for each excess cost, zero or one. A node keeps the set of original ranks already scheduled, inversions charged, and maximum span so far capped at four. Choosing a remaining operation charges one inversion for each smaller remaining rank. The smallest such rank determines the largest new span. This charges every inversion exactly once. Prefixes with cost greater than four plus the chosen excess cannot contribute. A complete path accepts the slot given by its cost minus the excess if the slot lies between zero and the capped span.

For fixed release times and completion deadlines, a forward pass finds earliest prefix finishes. A backward pass finds latest starts of completing suffixes for allowed slots. A transition may contribute only if its operation can fit between a reachable prefix, its own time limits and a viable suffix. Take the minimum start and maximum completion over all such transitions for each operation. Any feasible schedule survives these bounds. Job precedences propagate the bounds between machines. Use horizon 1782 since durations are integers and the earliest schedule for fixed feasible orders has integral starts.

Each machine retains a set of possible slots. For every subset of slot values, count the machines confined to that subset. Excess demand is impossible. When demand fills capacity, all other machines must use slots outside it. Repeat this filtering and the time bounds to stability. Branch by including or excluding one possible slot. The program stops without an exclusion if it ever reaches a surviving full assignment.

## Second implementation

A separate reviewer [enumerated full permutations](review/checker.cpp) by inserting each new largest rank into all possible positions within the inversion allowance. Since k ≤ 5 and k − b ≤ 1, only 7,258 patterns per machine need consideration. Direct pair counts checked the costs and spans. The reviewer computed time bounds by scanning whole orders and took the minimum required release time and tail across surviving orders. The implementation used the same slot reduction and machine priority after an initial slow search. It used a different branching order and only singleton capacity checks. This gives a second implementation with a shared mathematical premise.

All 16 cases closed in [685 calls and 5,894 propagation sweeps](review/run.txt). [Reviewer findings](review/findings.md) · [Horizon controls](review/control.txt)

## Evidence and limits

The [recorded run](first.txt) visited 614 branch nodes and closed 315 leaves across the 16 cases. With zero cost allowed on every row, the time propagator rejects horizon 1782 and retains every posted start at 1783. Earlier exploratory searches included a timeout with two excess inversions. No conclusion about that case follows. These computations are outside the timed comparison. They do not improve the unrestricted makespan bound.

From the repository root, first verify the earlier premises, then run the extension.

```sh
python3 -IBS evaluation/frontiers/ta32/verify.py --prior --secondary
python3 -IBS evaluation/frontiers/inversions/replay.py --sanitize
```
