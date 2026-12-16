# P vs NP live research example

On December 3, 2026, the active Codex host followed the then-current X Factor skill, now [Project Z](../../.agents/skills/project-z/SKILL.md) for the bare objective `P vs NP` using the native packet interface and a five-round budget.

```sh
./research --native --run research-runs/p-vs-np --steps 5 'P vs NP'
```

The host opened the sources during the investigation and submitted each response to the actual pending request. [record.json](record.json) contains those submissions with request IDs removed and the checker results retained.

| Round | Incoming pathway | Observation and decision |
| --- | --- | --- |
| 1 | Focused | Cook's statement fixes the original goal as uniform worst-case language decision. Clay lists it as unsolved. A public Lean investigation covers related oracle results. |
| 2 | Focused | Baker, Gill and Solovay construct oracles that give opposite answers under membership-query access. This blocks a proof that would carry through for every oracle. Switch to moonshot and consider what different access models reveal. |
| 3 | Moonshot | The all-negative transcript in the separating construction suggests a finite test with two possible slice types, empty and singleton. Return to focused and request a literature and overlap check for that precise claim. |
| 4 | Focused | The fresh check found the same mechanism in Baker, Gill and Solovay and overlapping public Lean work. Qatlib's adjacent result assumes a guaranteed singleton and asks for its location. |
| 5 | Focused | Prove the exact deterministic membership-query bound under the at-most-one promise. Record the missing transfer to the original oracle-free model. |

The finite result follows from the empty-oracle transcript. Any algorithm that stops early on this transcript gives the same answer for a singleton at an unqueried address. A complete scan attains the lower bound of \(2^n\) queries. A separate computation over all possible splits of the finite input family checked the optimum for \(n=0,1,2,3,4\). In the exact-one location task the corresponding optimum is \(2^n-1\), since the algorithm can infer the final address. An explicit encoding with an empty/singleton tag already reveals whether the set is empty. These comparisons isolate the role of both the promise and the access model. [Baker, Gill and Solovay, §3, Theorem 3](https://cse.ucdenver.edu/~cscialtman/complexity/Relativizations%20of%20the%20P%3DNP%20Question%20%28Original%29.pdf#page=6) · [Qatlib's singleton location theorem](https://quantum-atlas-ai.github.io/qatlib/docs/Qatlib/Papers/GroverSearch97/MainResults/ClassicalComparison.html)

The five-round budget was exhausted with the checker status `unresolved`. The small-domain computation checks the finite model and the submitted argument gives the bound for general \(n\). The run had no independent checker for the original P vs NP objective. Clay's status remained unsolved. The literature check records its scope and access limits in the submissions. [Clay Millennium Prize Problems](https://www.claymath.org/millennium-problems/)

If a transfer to SAT is proposed, specify its access to the formula and identify the first step that depends on syntax. The two oracle slices agreeing on all queried addresses are a test of a step that claims to use only those answers.

## Replay

From the repository root on a POSIX host with Python 3.9+:

```sh
python3 examples/live-review/replay.py
python3 examples/live-review/check_query_bound.py
```

The replay starts a fresh native run, inserts the new request ID for every recorded response, and checks the pathway, research requirements, checker outcomes, and final report. The historical access dates stay fixed. The replay is a transport and state check using recorded answers. Current literature and status require a new live pass. The separate query calculation can take several seconds.
