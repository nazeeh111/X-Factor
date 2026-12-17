# X-DiscoveryBench | What did another twenty minutes buy?

**All four primary workflows met the registered threshold in 2 of 6 windows.** All eight successes were on the heating problem, and all eight had crossed the threshold by minute ten. At this endpoint, the 30-minute allowance tripled the allotted cost per success from 1,800 to 5,400 seconds. The extra time improved the strongest results and generated partial advances that the binary threshold misses.

[All windows and costs](results.md) · [Registered protocol](protocol.md) · [Source and task pins](pins.json) · [Prior-implication tests](review/README.md)

| Task | Direct | Public X Factor | Revised X Factor | AutoResearch classic |
| --- | --- | --- | --- | --- |
| 9-cube | One new necessary cut | No qualifying result | No qualifying result | No qualifying result |
| Heating | Order 208 in one block | Order 208 in both | Order 208 in one, 16 in one | Order 13 in one, 3 in one |
| Ta32 | 7 and 6 new exclusions | 7 and 7 | 7 and 7 | 9 and 7 |

The table gives verified advances relative to the supplied material. The [full scores](results.md) distinguish the two blocks, the two observations per investigation, scope and interrupted commands. The host-selected GPT-6 setting was held constant. The [public revision](https://github.com/nazeeh111/X-Factor/tree/45fef7e96c6bfeaa657dfe7e4381d8e22ce9542a) and [revised version](https://github.com/nazeeh111/X-Factor/tree/a8a0e2025f5745bda32374b209317bfa47c38009) are fixed snapshots. MathRSI was tested separately in two additional mathematics windows, neither of which delivered a verified advance. This compares constrained native methods under the same access limits.

## What survived review?

- The [cube referee](results/C1/REVIEW.md) verified that [one direct investigator](results/C1/paper-15/report.md) excluded widths 12 and 13 for a specific 58-vertex layer, before choosing any crossing vertices. The cut did not improve the unrestricted bound during the window. The [post-window search reaching 225](../cube225/README.md) uses this idea. All ten mathematics windows ended with an interrupted command. Only three final observations had a report, including both exploratory windows.
- The [physics referee](results/P1/REVIEW.md) found eight overlapping proofs through power 3, with four final results at the strongest registered level. [Paper 10](results/P1/paper-10/report.md) from the public version gave the tightest claimed bracket, 208 ≤ q* < 208.565. The [second reading](results/P1/second/REVIEW.md) confirmed the distinction between a completed claim and [paper 15’s pending search](results/P1/paper-15/report.md). Its unmodified verifier finished **in review**. A later replay of [paper 08](results/P1/paper-08/report.md) also completed both regions with the author's suggested 30-million-node limit. Its original 200,000-node run stopped early. The two printed counts in the later run were 179,658 and 299,324. [Replay both limits](results/P1/replay.py). Counting both later completions would raise the level 3 count from four to six without changing primary success. The registered analysis keeps four. The [separate untimed proof](../power/README.md) establishes a much tighter bound and uniqueness. Neither the review nor the untimed work changes the comparison.
- The [engineering referee](results/E1/REVIEW.md) checked every submitted tree against the horizon of 1782 and the known feasible schedule at 1783. The 57 roots across both observations cover only **nine** distinct new pairs. [Paper 01](results/E1/paper-01/report.md) from AutoResearch covered all nine, one short of level 2. The union with previous work is 65 of 105, leaving 40 open at closure.

The three tasks have different success rates and only two repeats. The research questions were open relative to the supplied material at registration. A new step here need not be new in the literature. These cases are now public regression tests. No general leadership claim follows.

## How reliable were the windows?

The clock ran from disclosure. Each scheduled window had 1,800 seconds and a foreground child allowance of 240 CPU seconds. An unfinished command rolls the eligible result back to the last observation **before launch**. Fourteen of the 26 windows had incomplete CPU accounting. Treating these as full charges gives the revision the lowest charged CPU total among the primary arms. The revision also recorded the most foreground CPU seconds. Neither number establishes a compute advantage. Timings include contention on a shared machine.

The revised engine registered a matching final manifest in four of six trials, the public revision in two of six. The registration checked file identity and left the science unresolved. We scored the work available to the reviewer even if registration was absent. The public artifact score is easy to saturate with empty scientific content. No score is awarded for that. Prompting, Git activity and registration cannot fully demonstrate adherence to a method. We preserved every assignment, including failures.

Investigators used separate directories and fresh contexts. They were instructed to use no outside files, network, external memory or helpers. The controller checked initial and closing input digests. This is cooperative isolation on one host, without a separate operating-system boundary for each investigator. All 26 windows closed before scientific submissions were opened. A program then validated every snapshot and every meter prefix, reconstructed 52 eligible observations and shuffled their labels. No scientific file required workflow-name editing. Three fresh specialists from the same model family reviewed separately, with a fourth reading for contested physics claims. Their reports give review effort. The operator coordinated the runs and inspected the results. No human peer review, metered inference tokens, service bill or comprehensive human-effort log is available.

## Replay the results

From the repository root, the first command checks the versioned inputs, command logs, snapshot eligibility, blind file inventories, grade mappings and published tables. It runs no investigator code. The remaining commands execute selected, previously inspected checks in new directories. Inspect those programs before use. They require Python 3.10+, a POSIX host and a C++17 compiler.

```sh
python3 -B -S evaluation/frontiers/continuations/replay.py
python3 -B -S evaluation/frontiers/continuations/audit.py C1
python3 -B -S evaluation/frontiers/continuations/audit.py P1
python3 -B -S evaluation/frontiers/continuations/audit.py E1 --baseline
```

The reader rebuilds the reviewed layout from the original inputs and the eligible files. Label-only observations have no claim. The results preserve file hashes at all timestamps, both eligible file sets, recorded foreground events, material inventories and the registered certificate excerpts. They omit private working paths, the unselected scratch files and full run state. Replaying a table verifies consistency with the recorded judgments. Reviewing the arguments remains a scientific task.

## Original questions

These three questions start **after** the initial [X-DiscoveryBench investigations](../README.md). Every participant sees the same supplied evidence for their question. The [independent design reviews](review/README.md) changed what could earn credit. Claims must improve on consequences of the supplied material.

| Question | Supplied result | Target |
|---|---|---|
| [C1 · Induced paths](cube.md) | 191–227 edges in dimension nine | Improve a bound or settle a remaining structural obstruction. |
| [P1 · Thermal relaxation](physics.md) | An ordering near quadratic power and a counterexample at 575 | Bound the initial interval of validity for all admissible preparations. |
| [E1 · Ta32](scheduling.md) | 56 fixed pairs excluded at horizon 1782 | Refute more of the 49 remaining pairs or produce a shorter schedule. |

## Run a window

[Protocol](protocol.md) · [Input and method hashes](pins.json) · [Prescreening implication](prior_powers.py)

Use `python3 -B -S bench.py` to list 24 primary and two exploratory scheduled trials. A POSIX Python 3.10+ host and C++17 compiler suffice. Materialize the listed [X Factor revisions](../../confirmation/pins.json) or [upstream classic files](../../discovery-and-transfer/baseline.json) outside the trial. For the separate mathematical exploration use the pinned [MathRSI checkout](https://github.com/lisresearchgroup/math-rsi/tree/8db0fda3c6357d7e6d132e1a67956b36a8d7ba2d). The controller selects the registered Markdown skills and support files. Services, delegation and installation are excluded for every investigator.

From this folder, run `python3 -B -S bench.py ID --store PRIVATE --source CHECKOUT`. Omit the source for native trials. Only the operator has access to the private store. Start a fresh investigator in the resulting `desks/ID` folder with `python3 -B -S work.py start`. Do not provide the repository or any sibling directory. Keep all reviewer and prior participant material outside the trial. Use `--recover` with the same ID and store only after a stopped controller. It refuses to reopen a started investigation.

Replaying a published solution tests that solution. It cannot restore the original model context or convert this exposed task into a fresh blinded comparison.
