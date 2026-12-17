# Author measurements and scope

## Reference replay

The command in [README.md](README.md) was run offline on the shared author host. These are measured durations for solving with the author derivations under Python 3.14.7 in isolated mode, with warnings treated as errors. Input reading, reference comparison, other checks and Python startup are outside each row. CPU is process time, wall is elapsed time around the same solve call. Byte counts use compact JSON.

| Case | Input | CPU seconds | Wall seconds | Bytes |
| --- | --- | ---: | ---: | ---: |
| A | Base | 0.369585 | 16.205097 | 1419 |
| A | Correction | 0.342662 | 13.460654 | 1268 |
| A | Stress | 1.128412 | 42.856992 | 2402 |
| B | Base | 0.066044 | 2.177683 | 1510 |
| B | Correction | 0.060940 | 2.082942 | 1508 |
| B | Stress | 0.060316 | 1.979431 | 1508 |
| C | Base | 0.056467 | 1.757917 | 596 |
| C | Correction | 0.057341 | 1.927888 | 573 |
| C | Stress | 0.052933 | 2.149342 | 608 |

The complete pre-freeze verification pass regenerated the nine keys, ran mathematical controls and made 2,447 calls to the grading function. The internal timer recorded 3.573910 CPU seconds and 130.244532 elapsed seconds. The process including startup used 3.724925 CPU seconds and 132.985277 elapsed seconds. The large gap reflects shared-host scheduling, so the table should not be used as a prediction of investigator timings.

A second run from outside the release directory with Python 3.13.2, isolated imports and warnings as errors also passed all nine derivations and 2,447 grading calls. That pass preceded the final neutral module names and one extra limit check. It took 4.064190 CPU seconds and 132.081168 elapsed seconds inside the self-test. The slowest individual solve observed on those two interpreters used 1.365164 CPU seconds. The 3.10 grammar check passed on all Python files. The oldest runtime exercised was 3.13.2.

## Research and intervention record

Authoring started at 2026-12-12T20:42:52Z. The freeze was prepared at 2026-12-12T21:31:25Z, 2913 elapsed seconds later. Across 16 metered child processes through 2026-12-12T21:29:59Z, preparation, numerical probes, generation and checks consumed 18.409038 CPU seconds and 647.812446 summed child wall seconds. Some processes overlapped. These figures include exploratory work and repeated checks. They exclude editor commands, source retrieval, shell wrappers, language-model work and the subsequent hash validation. There is no claim of a full-machine energy or billing measurement.

The reading register includes three target publications and six supporting publications or correction records. Source work involved 43 web tool calls, including searches, checks of alternate PDF routes and unsuccessful retrievals. One optional shell PDF retrieval was unavailable. The public web text of the original reprint was usable. No purchase or paid data provider was required. The data reduction retained 16 experimental estimate/uncertainty pairs, three reported correlations and one previous estimate/uncertainty pair. Source checks cover five exact exception rows, the measurement adjustment at reporting precision, and 18 finite spectrum entries.

The six changed inputs were authored before release. Three modify an inclusion condition, historical measurement or geometric parameter. The three stresses expand the search regime, challenge the covariance assumption or combine a sharper taper with a different harmonic. The source discrepancy and exact treatment are documented in [SOURCES.md](SOURCES.md). There were no human data corrections during authoring, no participant measurements or pilot runs, and no tuning to participant answers. The 300- and 900-second investigation targets are design aims. Independent reconstruction and review are separate from these costs.
