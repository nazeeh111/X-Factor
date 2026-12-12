# Ta32 independent referee report

**Packet** `97999c52eb1058b255a1812f980298b95b538077306fc255eb926a6fdfe57a0a`
**Review date** 12 December 2026 UTC
**Verdict** The numerical and exclusion claims hold for the posted vector and its specified 1783 ties. No high- or medium-severity defect was found. Two low-severity scope and attribution points follow. No target files were edited.

## Intended result

The input is a 30-job, 15-machine, nonpreemptive job shop. Each job visits each machine once in its given routing. Starts are nonnegative, waiting is allowed, and each machine processes one operation at a time. The objective is the finish time of the last operation. Positive durations force acyclic job and machine orders. The earliest schedule for any feasible vector has integral starts, even if the original schedule used real times. A strict improvement over 1783 therefore implies a feasible schedule by 1782.

Let P be the posted 15 machine orders. Let D consist of all vectors obtained by a simultaneous choice of adjacent transpositions of P, with each operation used at most once. Let T be the vectors in D feasible by 1783. The computation excludes 1782 throughout D, so T consists exactly of the ties. A vector counts once regardless of the amount of waiting. Distance counts changed machine orders or inverted job pairs on each machine, as indicated below.

| Claim | Independent outcome |
|---|---|
| Unrestricted interval | [1774, 1783], open |
| Every strict improvement relative to P | At least 13 changed machines and 25 reversed pairs |
| Every strict improvement relative to **each** member of T | At least 12 changed machines |
| Every strict improvement relative to any member of D | A separate eight-machine floor follows from the width-one result |
| Size of T | 444,299,227,924,285,440 vectors, matching all 61 published coefficients |
| Largest distance in T from P | 60 swaps, attained by 15,360 vectors |
| Swap support in T | 81 of 435 adjacent pairs, none on machine 10 |

## Findings and resolution criteria

**Low severity — clarify the domain of the word “family”.** The pinned scheduling README at lines 5–7, 23 and 65 alternates between the swap construction and the ties. In D, a single swap of ranks 0 and 1 on machine 10 is legal. These are jobs 19 and 20. Direct earliest dispatch gives 1847, disproving rigidity on D. The 12-machine inference uses the 81-pair support of T. The resolution is to explicitly name the 1783 ties when stating machine 10 rigidity and the 12-machine result. A stronger claim for all D would require covering every four-machine selection under unrestricted width one. The current coverage proves the eight-machine lower bound for D.

**Low severity — distinguish the earlier implication from the new count.** The pinned README line 65 gives the previous inversion total. The public [K53 report, section on simultaneous changes](https://github.com/nazeeh111/X-Factor/blob/main/evaluation/release-field/records/K53/2/REPORT.md#simultaneous-changes-on-every-machine) also reports exclusion of every set of five exemptions with width one on all other rows. A strict improvement agreeing on ten machine rows with *any* D vector would be such a case. Consequently a six-machine floor relative to D, and exclusion of shorter vectors within D itself, already followed from K53. The [N17 report](https://github.com/nazeeh111/X-Factor/blob/main/evaluation/release-field/records/N17/2/REPORT.md) also reports global width-one and width-two exclusions. The resolution is to credit the earlier family-wide non-improvement result while distinguishing the exact tie count, stronger distances and additional coverage now checked. The README makes no priority claim.

## Evidence by generation

- The [original study](https://github.com/nazeeh111/X-Factor/blob/main/evaluation/field-research/ta32/README.md) reported 1,351 nonidentity ties one or two adjacent transpositions from P, including ordered overlapping moves. Those moves need separate treatment because the overlapping pairs lie outside D.
- The pinned paper README states a 12-machine floor. The [released extension](https://github.com/nazeeh111/X-Factor/blob/main/evaluation/release-field/extension/README.md) gives 159 proofs. I fetched [its public root list](https://github.com/nazeeh111/X-Factor/blob/main/evaluation/release-field/extension/branches.json), Git blob `63ddd5398fafdfe88892a0735d507d48d521cf0c`, and recalculated subset coverage over all 32,768 masks. It reaches 409/455 fixed triples and 38/105 fixed pairs. In particular, fixed machines {5, 12, 13} were outside this earlier coverage.
- N17 reports 446/455 fixed triples and 54/105 fixed pairs. K53 reports 20 required adjacent transpositions from the nested floors 12, 6 and 2. I read the public reports. Their named intermediate survivor logs were unavailable in the public paths I checked. I did not replay these separate historical searches or infer that their unresolved masks coincide.
- The present packet verifies all 455 fixed triples directly by inclusion in independently refuted cases. There remain 49 unexcluded choices of two fixed machines in this certificate. Unexcluded masks do not establish feasibility.

## Independent count

The referee code imports no modules from the target. Operations are indexed by machine and rank in P. It validates all job steps, all 6,525 pairwise machine comparisons and all machine loads. The unmodified schedule and the earliest dispatch of P both finish at 1783.

1. **Screen on each machine.** For a proposed one- or two-operation block, allow arbitrary permutations to its left, dropping their deadlines. Sorting those tasks by release gives a lower bound on the block start. Reversing time gives the upper bound from the right side. Reject a block only when its own earliest and latest placements conflict. Iterate with the job constraints. This relaxation contradicts rank 21 of machine 4 on sweep 6 at 1782. At 1783 it leaves 81 possible swaps in 14 sweeps. A literal enumeration of complete surviving rows, with both earliest and latest schedules and 5,672 visited prefixes, confirms the same set. The per-row counts are 80, 96, 36, 16, 12, 216, 36, 144, 48, 24, 1, 16, 16, 24, 64. A separate exploratory run using a weaker compulsory-predecessor preconditioner visited 6,966,135 prefixes at 1783 and recovered the same 81 positions.
2. **Translate paths to forbidden partial assignments.** Use one Boolean variable per surviving swap. Forbid simultaneous adjacent switches on the same row. Add all job arcs and every fixed machine pair. Give each variable pair two opposite conditional arcs. A path label on an operation associates a lower bound on its start with a conjunction of required on/off bits. Extending a label across an arc adds the predecessor duration and the required bit, if any. A deadline violation excludes that conjunction. Discard a weaker time label when a less restrictive condition already implies at least the same start.
3. **Why the translation is exact.** Every excluded term comes from a valid lower bound or an overlap. Conversely, fix any assignment avoiding all forbidden terms. Take the greatest active start label at each operation. Each operation has its unconditional lower bound. When an active label is extended, either the resulting bound survives or a dominating active bound takes its place. No extension for this assignment can trigger a forbidden term. The final maximum labels therefore respect every active arc and deadline. This supplies feasible times even without assuming a topological order of contracted blocks.
4. **Count Boolean assignments.** The closure processes 2,178 labels and yields 104 forbidden terms. Their arities 2 through 9 have counts 69, 12, 5, 8, 3, 5, 1, 1. Split a Boolean variable, decompose disconnected residual formulas, convolve coefficient lists and give free variables their binomial factors. A positive branch raises the swap weight by one. This takes 1,101 distinct weighted subproblems. All positions are realized and the full histogram equals the pinned profile. The 60-swap example dispatches at 1783 on the original operations and changes all 14 nonrigid machines. An overlapping mutant and a disjoint mutant moving a swap onto machine 10 both fail.

## Independent proof replay

`bounds.cpp` reads each preorder tree, validates literal pairs on one machine, converts the public machine/job labels to rank IDs, and maintains transitive order by composing the predecessor and successor sets of each new edge. Every branch has both orientations. Every resource retains unit capacity. It uses absolute start and finish bounds.

For each deadline D the independent checker scans workload in windows [a,D]. If adding an operation x released at or after a would overload a window, x must finish after D and follow everything due by D. It also packs known predecessors by release order. To test a candidate earliest start t for x, list all known successors and all other tasks that could not finish before t. Pack them by deadline after x, relaxing their releases. Upon overflow, x cannot start until at least one optional member of that failing prefix can finish before x. If there is no optional member, the branch is inconsistent. Run the corresponding backward checks in reversed time. Time and order inferences are checked against P at 1783. An exhausted work guard raises an error.

The verifier read **265 roots and 3,623 nodes**. At 1783, 607 incumbent-compatible splits ended at 265 successful controls, with zero contradictions. At 1782 it reached **all 1,679 splits and all 1,944 contradictions** in 358,181 directional resource sweeps. No descendant was left unvisited in the decisive replay.

`coverage.py` independently sums indicators over subsets for each mask and inherits exclusions from weaker row restrictions. Fixed order implies eligible-only inversions, which imply width at most one. The remaining width levels are nested. The minimum number of covering proofs at each boundary is one.

| Constraint on selected rows | Roots of exactly this kind | Boundary size | Cases checked | Necessary violations |
|---|---:|---:|---:|---:|
| Posted order | 44 | 3 | 455 | 13 |
| Only inversions in the eligible set | 81 | 4 | 1,365 | 12 |
| Width at most 1 | 101 | 8 | 6,435 | 8 |
| Width at most 2 | 38 | 13 | 105 | 3 |
| Width at most 3 | 1 | 15 | 1 | 1 |

An inversion across b positions forces at least b pair reversals, since each internal rank must cross at least one endpoint. The four width thresholds give 13 + 8 + 3 + 1 = 25. The eligible-pair threshold is separate and cannot be added. Minimizing over **nested** unexcluded masks also returns 25, so these masks alone do not force a larger sum. A compatible mask chain is only a combinatorial possibility. Removing root (0, 12320) leaves exactly one uncovered triple, {5, 12, 13}.

An extra consequence follows for T. At least one inversion spans four or more original positions. In any tied disjoint-swap vector each endpoint moves by at most one position, so that pair retains its order with separation at least two. Reversing it requires two or more inversions relative to that tie on its machine. At least eleven other machines differ, yielding **at least 13 reversed pairs relative to every T member**. This is an implication of the packet's distance results.

## Public input and status checks

- All 450 job, step, option, machine and duration records matched the published [ScheduleOpt instance](https://github.com/ScheduleOpt/benchmarks/blob/main/jobshop/instances/json/ta32js.json), Git blob `3c4cacef24c050f5a284e44b03e8d3c4c5ca35c3`.
- The 15 [posted rows](https://www.optimizizer.com/solution.php?UB=1783&name=ta32&problemclass=ta) normalized to one space between job IDs and a newline per row hash to `4a14a2bfef896c2f8095a23f55f9664f0d3896c7ea1b7cd2eaf91d9b145c731f`, exactly the witness-derived matrix. [Optimizizer credits Qihao Liu, Xinyu Li and Liang Gao](https://www.optimizizer.com/infoUB.php?UB=1783&name=ta32&problemclass=ta).
- [ScheduleOpt BKS](https://raw.githubusercontent.com/ScheduleOpt/benchmarks/main/jobshop/solutions/bks.json) lists the open bounds and a 22 June 2026 entry for the 1783 witness. [Optimizizer](https://www.optimizizer.com/TA.php) agrees. The [older study, Table 14](https://arxiv.org/pdf/2504.16106#page=17) has 1784. Machine 9 has load 1774 and the witness attains 1783. Searches for lower makespans, related fixed-machine and rank restrictions, and exact Ta32 tie counts found no competing result. This is a bounded literature and registry check. No novelty or priority conclusion follows.

## Inputs read and offline replay

I inspected the packet manifest with `stack+ review show`, retrieved each entry by `--file` and verified its SHA-256 against the pinned manifest in [input manifest](inputs.json). The complete list follows.

- `Review brief` supplied the audit requirements.
- `evaluation/field-research/ta32/ta32.txt` and `witness.json` supplied the routing and incumbent.
- `evaluation/release-field/paper/README.md` supplied the earlier release statement.
- In `evaluation/frontiers/scheduling/` I read `README.md`, `check.cpp`, `search.cpp`, `plateau.py` and `replay.py`. I read `profile.json` and parsed the entire `certificate.txt` with the separate verifier. The referee uses the problem, witness, split file and profile only. The split file supplies choices of cases and branches. It supplies no trusted pruning decisions. The profile is compared after deriving the count.
- The case files are in the parent directory. The review packet fingerprints precede the two prose clarifications. The public URLs above supply independent provenance and context. No historical or target solver is executed by the referee.

From this directory, run the following commands. The second additionally checks every radius-two vector and all maximum-distance ties individually.

```sh
python3 -B -S referee.py
python3 -B -S referee.py --full
```

For a portable replay, copy `referee.py`, `count.py`, `bounds.cpp`, `coverage.py`, `extra_controls.py` and `extreme.py` together into a writable directory. Pass the paths to the two data folders if they are elsewhere.

```sh
python3 -B -S referee.py /path/to/field-research/ta32 /path/to/frontiers/scheduling --full
```

The runner checks four SHA-256 digests, uses only the Python standard library and a C++17 compiler named `c++`, and builds in a temporary directory. The computations use one worker at a time. Replacing a count, a witness, a tree or the data changes a digest. The structural controls separately test the mathematics and the parser.

To reproduce the distinction between D and T with the original files in this folder, run the following.

```sh
python3 -B -S - <<'PY'
from pathlib import Path
from count import direct, inputs
jobs, durations, times = inputs(Path("../../../field-research/ta32"))
print(direct(jobs, durations, [(10, 0)]))
PY
```

## Direct controls on original operations

[The replay log](referee.log) records independent dispatch without projected windows. The full mode checks 435 singles, all 93,975 disjoint pairs and both orders of the 420 overlapping pair choices. Each of these 95,250 order vectors is distinct. A repeated swap that cancels itself is the identity and is excluded from this comparison.

| Moves | Cyclic | Earliest finish after 1783 | Ties | Strict improvements |
|---|---:|---:|---:|---:|
| One swap | 1 | 383 | 51 | 0 |
| Two disjoint | 439 | 92,256 | 1,280 | 0 |
| Two overlapping | 24 | 796 | 20 | 0 |
| Total | 464 | 93,435 | 1,351 | 0 |

The support control constructs a concrete tie for each of the 81 eligible swap positions. The witness weights were 1 for 51 positions, 2 for 14, 3 for 8, 4 for 7 and 5 for 1. These are constructive upper bounds on the needed number of swaps. Each witness dispatches at 1783. For each of the 89 nonoverlapping forbidden terms, setting every unspecified bit to zero independently dispatches late or stalls. The 15 other terms prohibit adjacent active switches. These representative controls complement the full path argument.

A separate minimum-omission recurrence over the 104 terms, without histogram arithmetic, found that at least 21 of the 81 bits must be off. It used 3,348 subproblems. Following all maximizing branches produced **15,360 distinct distance-60 vectors**. Independent dispatch of every vector gave 1783. All 15,360 change exactly 14 machine rows. Thus, within T, every farthest tie changes all machines except 10. The pinned README provides one such example.

## Execution notes and limits

An initial combined run completed its scientific checks, then hit a permissions error when cleaning up an empty project subdirectory. The [full rerun](referee.log) exited successfully and repeated every count, contradiction and control. The release wrapper uses the system temporary directory for disposable builds. The mathematical checks are unchanged.

These are finite, independently implemented checks of the supplied data and stated neighborhoods. I did not regenerate the author's choice of splits, time the target implementations or independently establish their internal state counts. The unrestricted optimum, existence of a strict improvement, and exact minimum distance to one remain unresolved. An unrestricted better schedule would change the upper bound. An unrestricted contradiction at 1782 would prove optimality of 1783.
