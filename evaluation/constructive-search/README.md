# X Factor Constructive Research Benchmark

How much does a research framework add when a strong model can already write a solver? Two investigators receive the same problem, feasible starting point, exact checker and three minutes. The score comes from the construction they deliver before time expires. Each case is a new finite instance.

| Workflow | Design ↑ (billions) | Network cost ↓ |
| --- | ---: | ---: |
| Starting point | 23.216 | 13,948 |
| Direct research | **111.804** | **9,091** |
| X Factor | **111.804** | 9,094 |

**Direct and X Factor both reached the unique optimum on experimental design.** They submitted byte-identical witnesses with an exact objective of **111,804,471,471**. An exact census after the trial established optimality over 551,029,849,700,625 feasible selections. On the network, both reduced the initial cost by about 35%. Direct finished three units ahead. The preregistered success criterion required two strict X Factor wins. The observed result was one tie and one direct win. [Exact grades and timing](results.json) · [Investigator code and sealed records](methods.zip) · [Design optimality proof](design-proof.md)

## What the tasks ask

**Experimental design.** Pick four of twenty runs from each of four groups. The two candidate response models assign different information matrices to the same selection. Maximize the smaller determinant. Both researchers used exchanges to improve designs and floating-point screens to search more widely. The exact integer checker verifies the submitted selections. [Direct certificate](certificates/case-a-direct.json) · [X Factor certificate](certificates/case-a-xfactor.json)

**Network arrangement.** Place 54 vertices on a line with three fixed positions. Each of three weighted edge sets assigns its own total length. Minimize the largest of the three totals. Direct's totals were 9,090, 9,088 and 9,091. X Factor's were 9,094, 9,094 and 9,086. Its final file met the deadline. The last native research round had recorded 9,102 before a further computation used the remaining time. The independent graders accepted the on-time final file under the same rule for both arms. [Direct certificate](certificates/case-b-direct.json) · [X Factor certificate](certificates/case-b-xfactor.json)

## After the clock stopped

A fresh X Factor investigator received both network orders and four further minutes. It retained **9,091**. That run had access to the existing witnesses and had no matched direct arm. The original scores stand as recorded. [Follow-up certificate](certificates/case-b-open.json)

A separate bound calculation established that **every** feasible arrangement costs at least **7,695**, improving the previous lower bound of 1,852. The proof bounds the edge weight crossing each of the 53 cuts between consecutive positions. Summed over all three scenarios, the certified cut bounds give at least 23,085, so one scenario must cost at least 7,695. The fixed network optimum lies in **[7,695, 9,091]**. The remaining gap is 1,396. [Proof and integer verifier](network-proof/README.md)

## What the framework kept

A finished investigation now exposes the strongest comparable witness in its terminal response, status and report. In a regression with feasible costs 7, 3 and 8, the old summary showed the latest cost of 8. The new summary locates attempt 2 at cost 3, and changing a registered input withdraws the comparison. The native skill asks the investigator to submit an improved witness before starting another expensive search.

The frozen kit also included an optional late-acceptance local search. At the tested default it lost to both multistart greedy search and simulated annealing on all 16 development runs with matched evaluation counts. Both timed X Factor investigators wrote domain-specific solvers. The release drops the optional optimizer. [Development comparison](development.md) · [Frozen kit](https://github.com/nazeeh111/X-Factor/commit/2137c55cce7134769b327d4bb99066509917ab8c)

## Reproduce or extend

To compare your own model or harness, create two new instances. `prepare` prints a commitment that identifies the exact scientific inputs, scoring rules and concealed controls.

```sh
python3 evaluation/constructive-search/benchmark.py prepare my-study
python3 evaluation/constructive-search/benchmark.py grade my-study case-a certificate.json --commitment SHA256_FROM_PREPARE
```

Give each investigator a separate copy of **only** the assigned `case-a` or `case-b` directory. Keep the complete suite and commitment with the grader. Supply the same baseline, clock and local tools to both workflows. The default uses a random private seed. To reproduce your own suite, use its saved seed with `prepare NEW_DIRECTORY --seed N`. Each grade checks the frozen files and recomputes the objective in two ways. A fresh instance tests the same problem family; performance on other domains is a separate question.

Run the historical score replay from the repository root.

```sh
python3 -B evaluation/constructive-search/replay.py
```

It verifies the source commitment, timing, certificate bytes, strong starting points and the paired conclusion. Three independent scoring routes checked the final submissions. For design these included fraction-free elimination and direct determinant expansion. For arrangement the independent checker computed weighted cut sums across successive positions.

To repeat with new inference, unpack the [frozen packets and checker controls](inputs.zip). Give each fresh investigator only the seven files in its assigned case directory. The sealed referee directory includes stronger controls and must be kept outside the investigators' workspaces. The [original protocol](protocol.json) and the custodian's protocol inside the archive specify the scoring rule. Use the [common clock](../search-decisions/harness/window.py) with `--seconds 180` and the [one-worker helper](../search-decisions/harness/budget.py). Give the direct arm free choice of methods. Give the X Factor arm its frozen kit and use `KIT/research --config config.json --run run --steps 10 --goal-file objective.txt` through the same helper. Capture `certificate.json` at each deadline.

The cases were withheld from the framework developer until its candidate revision was frozen. Four fresh GPT-6.2 Sol sessions at high reasoning effort ran serially on one host. Both arms had the same local toolchain and dated offline sources. Each received zero human scientific interventions. Exact CPU consumption, token budgets and variance across repeated sessions were unmeasured. These published cases are now available for development. A new held-out comparison requires new concealed instances.
