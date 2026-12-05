# A checked machine-order distance bound for Taillard ta32

A schedule shorter than the supplied 1783 incumbent must change the order on **at least 12 of its 15 machines**. At horizon 1782 the 159 checked exclusion trees cover all 1,365 eleven-release sets, 409 of 455 twelve-release sets and 38 of 105 thirteen-release sets. Every smaller release set inherits an exclusion. This leaves 129 neighborhoods outside the certificate and the unrestricted optimum in [1774, 1783]. The verification was performed after the timed trial.

## Standalone replay

Use Python 3.10 or later, a C++17 compiler available as `c++`, and one process at a time. In this project run `python3 -B evaluation/release-field/extension/replay.py` from the repository root. For redistribution, place `replay.py`, `check.cpp` and `branches.json` together and provide `ta32.txt` and `witness.json` with `--data`.

```sh
python3 -B replay.py --data /path/to/ta32-inputs
```

The independently written checker consumes only operation indices at binary splits. `L` requests a contradiction at a leaf. The certificate stores 745 splits and 904 leaves in preorder. Left branches add the first operation before the second, and right branches add the reverse. Each split is checked to involve distinct operations on the same released machine. Each internal node has exactly two parsed children. The checker can close a node earlier when its own propagation finds a contradiction. A leaf with no derived contradiction fails. There is no search budget or cutoff in the checker.

The standalone replay took 7.13 seconds on the evaluation Mac, including compilation and controls. At 1782 it visited 743 splits and closed 902 leaves across 159 trees. Two supplied splits became unnecessary. Enumeration of all 32,768 masks gave the following downward closure.

| Released | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Excluded | 1 | 15 | 105 | 455 | 1,365 | 3,003 | 5,005 | 6,435 | 6,435 | 5,005 | 3,003 | 1,365 | 409 | 38 | 0 | 0 |

## Why the refutations apply

1. Each operation has positive processing time, runs without interruption, and has a nonnegative start. Each machine has unit capacity. Job arcs express the input routing. On a retained machine, adjacent operations in incumbent order suffice to retain its whole order. On a released machine, either orientation of a pair is admissible until the checker proves one impossible. A directed cycle of mandatory arcs is impossible.
2. Write `r[i]` for a lower bound on the start and `q[i]` for a lower bound on the time from completion to the horizon. A topological forward pass respects all arcs. For any target, all its ancestors on a common machine must finish before it starts. Given their lower release times, processing those ancestors in nondecreasing release order computes a lower bound on their last finish. For each release threshold `a`, jobs released at or after `a` require their total processing after `a`. The largest such threshold plus workload is attained by that ordering. The checker takes the maximum over machines and propagates forward. Reversing arcs and time gives the tail pass. A bound `r[i] + duration[i] + q[i] > H` is a contradiction.
3. On a common machine, placing `i` before `j` implies `r[i] + duration[i] + duration[j] + q[j] <= H`. If this fails, the reverse order is forced. For a deadline `D`, let `S` contain all operations there with `H - q[i] <= D`. For every release threshold `a`, the work in `S` released at or after `a` must fit by `D`. If adding another operation `x` makes this impossible, `x` must follow **every** member of `S`. Otherwise `x` would finish before some member of `S`, hence by `D`, together with all of `S`. The same rule applies in reverse time. Every added arc is therefore necessary under that branch's assumptions.
4. The checker repeats these rules until contradiction or until it derives no additional arcs. Since every feasible schedule chooses one order for each split, a pair of contradicted children exhausts the parent. The replay independently enumerates subsets of the 159 certified release masks. A feasible subset would also satisfy its superset, since releasing a machine permits the incumbent order as well. An improvement with real start times also admits a schedule of integral makespan at most 1782 by fixing all its machine orders and left-shifting on the resulting integer-duration DAG.

## Controls and independent submissions

The interval check verifies 450 operations, 420 job precedences, all 6,525 same-machine pairs and maximum finish 1783. At 1783 the checker follows the incumbent-compatible path of **every** supplied tree. It checks derived head and tail bounds against the explicit starts and checks every newly inferred machine order against the incumbent. All 159 paths survived (199 visited splits). In a separate deliberate failure, `replay.py` replaced the entire 137-token tree for released mask 28127 (fixed machines 5, 9 and 12) by one `L`. The checker rejected it with `unproved leaf, release mask 28127` at 1782.

For a second re-derivation, `python3 -B evaluation/release-field/extension/crosscheck.py` compiles two other desks' sealed C++ sources and directly checks every eleven-release mask. N17's tightened solver excluded all 1,365, visiting at most 47 nodes per case (4.40 seconds including its C++ build and enumeration). K53's `exact.cpp` excluded all 1,365, visiting at most 139 nodes per case (3.71 seconds). The per-case cap was 150, and the comparison accepts only explicit infeasibility. Both retain the same fixed machine chains and allow all permutations on each released machine. N17 adds compulsory-interval reasoning, and K53 used `TA_STRENGTH=1`, `TA_BRANCH=1`, `TA_BAND=-1`, `TA_MIX=0`. These separate source replays supplement the portable certificate.

## Provenance

`generate.py` reconstructs `branches.json` using P86's archived `maximal.json`, `proof.cpp` and `stronger.py`. It instruments the two original executables to emit only visited binary choices and terminal claims, checks each exclusion against its recorded visit budget, and exports the trees. `python3 -B evaluation/release-field/extension/generate.py` regenerates them from the repository root. The independent verifier treats these trees as untrusted suggestions. The archive runner and the cross-check require the named desks' sealed archives. The standalone checker uses the three replay files and two data inputs listed above.

| Artifact | SHA-256 |
|---|---|
| ta32.txt | `2f51a55a21922c37c643aaa3a78fa4910782b77c46d7ff81818c2ac47d4f3732` |
| witness.json | `d054176be71e0d00f3ba4cd9d4ab3d91d0a133a8356bf446941625a2fcf37c84` |
| branches.json | `2ad30983ac91ed02f0d5a46131c863c70351d12ee9de95acb9d7a9f3155d99c3` |
| P86 phase-2 archive | `fe73c4a64e1421cd6e544b6933a43b4ab741057ae5b7a0d4f6c0e1bf25daa0b0` |
