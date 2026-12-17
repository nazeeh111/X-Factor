# Costs and corrections

The graph work followed the timed investigations. It adds no trial or retrospective discovery credit. All times below are seconds on a shared Mac. CPU combines user and system time for the process and its children. Timers were separate and runs could overlap. Totals here exclude authoring, several diagnostics, model inference, human review and remote machines. Exact model builds, token counts and total cost are unknown.

## What a replay costs

| Operation | CPU | Elapsed | Outcome |
|---|---:|---:|---|
| Compile the primary C++17 checker | 1.41 | 26.87 | Assertions enabled |
| [Primary scan](check.cpp), all six orders | 19.69 | 780.00 | 12 rows, 7,200,571 initial leaf tests |
| [Ordinary contacts and control graphs](audit/controls.py) | 1.67 | 30.19 | 1,296 normalized combinations and two geometries |
| [Independent label comparison](audit/compare.py) | 2.54 | 79.54 | Same sets of signatures |
| [Repeated-endpoint check](independent/certify.cpp) | 0.98 | 34.76 | No compatible four-way join |
| [Five marked edges](independent/five.cpp) | 8.91 | 413.79 | 579 candidates before the last test, none after |
| [Four marked edges](independent/four.cpp) | 41.16 | 1,765.60 | No surviving assignment |
| [Fresh registration](project-edge.json) with numerical certificate | 21.52 | 871.17 | One conditional claim |
| Detached export with replay | 21.24 | 805.86 | Same statement, assumptions and detail |

The C++ rows time the binaries alone. The Python and Z Factor rows include compilation where needed. The same proof computation occurs in more than one row. The [second approach](independent/contacts.md) was first run under the earlier four-path exclusion. Its four-mark and five-mark runs took 45.4 and 8.9 CPU seconds. Including its pilot, symmetry checks and compilation, that investigation measured about 58.3 CPU seconds. The two rows above for marked edges drop that extra premise.

The combined [independent replay](independent/replay.py) took 55.23 CPU seconds and 2,244.80 elapsed, including the three compilations, normalization and control tests, and the 41-vertex construction. It repeated the counts in the table.

## What happened on interruption and correction

An isolated [five-round investigation](edge.txt) started before the final name change. After interruption the request ID, objective, remaining budget, whole opening packet and three saved files matched. Equipping a checker deliberately issued a new request and kept all five rounds. Recording its conditional answer left four. The combined recovery, configuration, submission and inspection used 23.98 CPU seconds and 857.61 elapsed.

A reviewer noticed that a partial graph can reach all leaves yet lack enough neighbors to finish. The [last paragraph](argument.md#testing-the-last-edges) now specifies the order of those tests. The executable stayed identical. On a copy of the run we changed the registered proof and its verifier pin. The previous statement then appeared as `unregistered` with no current finding. Explicitly rechecking the original certificate under the reviewed configuration recovered the result without another model round. The original ledger and submission history stayed unchanged.

| Earlier certificate, revised proof | CPU | Elapsed |
|---|---:|---:|
| Recheck attempt 1 | 21.87 | 793.94 |
| Register the same answer in a fresh run | 22.38 | 861.60 |

The statement, status, sources and assumptions agreed. Both invocations ran the entire finite check. This small difference on a loaded machine provides little evidence of a speed advantage. These measurements cover the individual commands. Including preparation, a mistaken `recheck --claims` invocation and verification, the recovery sequence took 23.71 CPU seconds and 831.88 elapsed. Use `python3 zfactor.py recheck RUN --attempt 1`, then `./research --trace RUN --claims`.

## Failed or superseded work

- The first two pilots for an edge on five six-cycles took 2.94 and 2.98 CPU seconds. Searches at $q=3,4$ stopped after 22 million partial assignments each, costing 4.85 and 5.46 CPU seconds. A longer $q=4$ search cost 42.03 CPU seconds and 1,574.27 elapsed. Completing special vertices earlier reduced the work. The final search permits additional paths, so its counts describe different sets.
- Two partial enumerations of the $q=3$ cases used 2.15 and 3.15 CPU seconds. Two narrower searches used 3.26 and 4.62. Neither narrower search could justify the full result. A subsequent unrestricted set of three tests cost 10.95 CPU seconds. The simplified order-48 test used 15.12 CPU seconds. Separate tests on orders 49 and 50–53 used 3.11 and 1.74. All twelve final counts were compared with these runs.
- A proposed matching shortcut missed a path through a sibling. The [second search](independent/contacts.md) includes it. An additional [relaxed control](independent/repeats.md#limits-of-additional-tests) stopped at its six-second CPU cap.
- Detached export initially refused the isolated Python flags (0.23 CPU, 3.78 elapsed). Preserving the flags exposed a second problem. The verifier required the author's private claim, which the export omits. The resulting verdict failed comparison (0.47 CPU, 7.43 elapsed). Neither failure produced a ZIP. The [portable certificate](bound.json) now states the numerical upper bound directly. Negative controls reject a missing bound, 46, 48, values of the wrong type, a changed digest, a changed problem, an unsupported premise and conflicting prose.

A separate copy of the old run confirmed that a digest alone cannot acquire credit under the revised checker. The trace first marked it stale. Retesting returned unresolved, left the original submission intact and kept all four remaining rounds. That check took 0.93 CPU seconds and 16.66 elapsed. The new certificate was submitted separately.
