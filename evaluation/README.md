# Three prospective research tasks

The previous native-host release and a strong direct workflow each scored **30/30** across these tasks. Both arms used one fresh context, the same requested Sol 6.2 model, a 15-minute allowance, local computation and a 4,500-word ceiling. The custodian committed the original tasks and rubric before revealing the prompts. The answer key stayed off the shared filesystem until both final reports were committed. The December 3 refinements have separate feature tests and live examples.

| Task | Direct | X Factor | Independent result |
|---|---:|---:|---|
| Offset recovery after an arbitrary sensor error | 10 | 10 | Minimum cost 10, with three minimizers |
| Thermal identification and a second measurement | 10 | 10 | The family remains underdetermined until a second measurement; time 1 maximizes sensitivity |
| Scheduling after an energy-harvest revelation | 10 | 10 | Adaptive guarantee 39, fixed guarantee 35, full-information optima 42/42 |

The matched filesystem interval was 89.6 seconds direct and 227.7 seconds with X Factor, from working-directory creation to the final report write. Both required zero human interventions. This interval excludes startup and later verification. Provider-side compute and cost were unavailable. Three pairs at the scoring ceiling give no general quality or efficiency advantage.

A separate model context graded shuffled reports. An independently derived audit checked the arguments, including identifiability, unknown error location and what the scheduler could know at each slot. The duplicate scored 30 and the deliberately incorrect control scored zero. Proof completeness required judgment. These now-public problems can be reused for regression checks; future confirmatory comparisons require fresh held-out tasks. [Rubric and prompts](bundle.json) · [Direct answer](blinded/submission-1.md) · [X Factor answer](blinded/submission-2.md) · [Independent audit](review/fresh-reader-audit.md)

From the repository root:

```sh
python3 evaluation/score.py
python3 evaluation/score.py --grades evaluation/blinded-grades.json --duplicates submission-2 submission-3
python3 evaluation/review/independent_check.py
python3 -m unittest discover -s tests -v
```

The first command checks the prereveal commitment and recomputes the numerical references. The second checks the answer and grade hashes, criterion bounds and duplications. The third uses independently written calculations. The suite also tests recovery, malformed replies and stale inputs. [Unblinding](assignment.json) · [Frozen criterion judgments](blinded-grades.json)
