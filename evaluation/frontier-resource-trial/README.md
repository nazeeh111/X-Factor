# Bounded frontier search comparison

The task is to place 46 sites in a 96×96 lattice with eight excluded disks and maximize the minimum pairwise squared Euclidean distance. The two registered instances have 7,536 and 6,983 individually allowed sites, giving roughly 10^120 and 10^119 candidate subsets. Both workflows received the same instances, starting layouts and exact witness checker. Each independently timed session had 240 seconds and one active compute worker. [Original protocol](PROTOCOL.md) · [Clean-adapter replication protocol](replication/PROTOCOL.md)

## Registered results

Both workflows tied on the two registered final scores. Instance A improved from 170 to **256** and instance B from 149 to **244**. All four best layouts passed both feasibility checkers. No researcher established a global optimum. Direct reached 244 on B near the start, while the candidate matched it after testing collective site translations near the cutoff.

The registered optional native adapter looked for a top-level certificate where the engine supplied a nested one. The ordinary scientific verifier and seal checker worked for both workflows. On A, the candidate spent time building a forwarding adapter and recorded native verification. On B, the candidate retained the original adapter and got an unresolved native verdict even though its layout passed the exact verifier. The extra native compatibility work is a setup confound for timing and scientific comparison. The separately registered C pair uses the corrected adapter in both desks and a new independent seed. [A candidate receipt summary](records/P86/native.json) · [B candidate receipt summary](records/V41/native.json)

## Corrected-adapter replication and timing

On C, both workflows improved from 153 to **245**. The candidate's claim verifier accepted the layout through the ordinary native launcher. Both investigator checks and the independent grader agreed on feasibility. The original two-case advantage rule was unmet, and the corrected-adapter pair also tied. The three ties are checked feasible incumbents with a gap to the common global upper bound. [C native receipt summary](records/N74/native.json) · [C direct report](records/R15/source/REPORT.md)

Time and CPU are in seconds. Each analyst had 240 seconds. Final seal times include the report and retained artifacts.

| Case | Workflow | Best score | First feasible seal | First improvement | First best | Final seal | Metered CPU |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Direct | 256 | 3.032 | 34.062 | 49.295 | 234.288 | 134.928 |
| A | Candidate | 256 | 9.517 | 45.328 | 49.754 | 225.277 | 9.543 |
| B | Direct | 244 | 2.296 | 42.396 | 42.396 | 232.726 | 122.573 |
| B | Candidate | 244 | 4.923 | 43.932 | 230.798 | 230.798 | 74.848 |
| C | Direct | 245 | 2.159 | 39.564 | 41.851 | 228.666 | 133.182 |
| C | Candidate | 245 | 6.735 | 40.605 | 42.571 | 237.091 | 113.031 |

Every analyst sealed a valid baseline and improved it. No eligible witness failed the independent grade. All six final seals were on time. Direct reached each final score earlier in these paired sessions, with a substantial difference on B and differences below one second on A and C. Shared CPU, staggered starts, solver and checkpoint choices, and the original native adapter fault limit the timing conclusion. Metered CPU sums operating-system CPU from recorded commands through the final seal. Unwrapped work and child CPU lost when a shell is killed may be absent. CPU values cannot stand in for complete compute use. Model token counts were unavailable.

## Reproduce

From this directory, use Python 3.10 or later and standard library only.

```sh
shasum -a 256 -c preregistered.sha256
shasum -a 256 -c replication/preregistered.sha256
python3 -B replay.py
```

The replay checks every recorded witness and receipt. Its independent checker builds the allowable lattice by integer square-root disk row intervals and computes the closest pair by an x-sorted scan. It recomputes the scores, timings and improvement deltas from the archived receipts, and verifies every portable derivative hash. Add `--native-smoke` to feed the best clean-replication candidate witness through an ordinary native submission and compare it to the standalone calculator. This runs the current checkout. The [original runtime](https://github.com/nazeeh111/X-Factor/tree/45fef7e96c6bfeaa657dfe7e4381d8e22ce9542a/evaluation/frontier-resource-trial) remains in the historical revision. The original participant checker instead tests each site against every obstacle and visits all point pairs. Investigators' search code and reports are also retained. Their approximate optimizers ran under elapsed-time budgets, so rerunning entire timed sessions can produce different trajectories. [Results](results.json) · [Records](records)

The physical spacing is the square root of the score. Every score is a checked feasible lower bound on the global optimum. A common certified upper bound is 356. For squared spacing at least 357, the radius-$\sqrt{357}/2$ open disks around the 46 points are disjoint and lie in the rounded expansion of the coordinate square of side 95. For radius $r$, the area constraint is $45\pi r^2 \leq 9025+380r$. At the stated radius, $\pi>3.1415$ and $\sqrt{357}<18.895$ give a contradiction. Obstacle exclusions can only narrow the feasible set.
