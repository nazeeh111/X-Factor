# Can a research workflow improve a published construction?

Choose 100 signs so that the sequence resembles its shifted copies as little as possible. Its **energy** is the sum of the squared correlations over all 99 nonzero shifts. Lower is better. At intake, QOBLIB listed **578** as the best known energy for length 100. Every researcher received that sequence. Improving it required returning a valid sequence of energy 574 or lower. [QOBLIB problem and standings](https://zib-aopt.github.io/QOBLIB/problem/02/) · [Reference data, attribution and contemporary work](case/SOURCES.md)

## Results

| Workflow | Submitted energy | Improvement over 578 |
| --- | ---: | ---: |
| X Factor · original dispatch | No submission | — |
| Stack+ 01 | 578 | 0 |
| Direct research | 578 | 0 |
| X Factor · supplementary dispatch | 578 | 0 |

The three executed researchers returned certificates byte-for-byte identical to the supplied reference. No researcher improved on 578. The original X Factor dispatch produced no run files before the deadline. The author subsequently reported making no tool calls. That missing submission remains part of the original comparison. A dated amendment, recorded before the next two windows closed, allowed one additional fresh dispatch for a documented nonstart. Preparation for that dispatch confirmed only author availability. The fourth row has its own 240-second window.

The scored endpoint is the exact energy of the submitted sequence. A valid sequence bounds the optimum from above. The study does not certify the global minimum.

## How the comparison works

An independent custodian chose the problem and froze the rules after the X Factor release. Each fresh researcher had the same model (`gpt-6.2-sol`, high reasoning), common inputs, local compiler and checker, and a 240-second wall-clock allowance. The order was X Factor, Stack+ 01, direct research. The three windows were serial. The X Factor author was assigned the released native loop. The 01 author used its installed research methodology. Direct research could choose any approach, write code, and keep its strongest candidate. No author received another author’s work.

The public reference is a deliberate common starting point. The solutions and scientific standing were accessible to the custodian during preparation. This tests whether a researcher can improve the incumbent under a short budget. A long-horizon solve rate, pretraining exposure, equivalent billed tokens, and exact CPU time are outside the measurement. Isolation and one computational worker per author were instructions on a shared host.

## Reproduce the scores

From the repository root, run the following with Python 3.10 or newer.

```sh
python3 evaluation/labs100/replay.py
```

The replay checks the frozen case hashes, receipt times and submitted bytes. The common checker computes all correlations directly and again with bitwise Hamming distances. An independent referee derived a polynomial-convolution verifier without importing the common checker. The replay requires agreement on every correlation as well as the energy, improvement and symmetry classification. It recomputes the scientific outcomes offline. Repeating the model searches can produce different submissions.

[Original problem and checker](case/README.md) · [Frozen protocol](case/protocol.json) · [Scored submissions](results.json) · [Timing amendment](amendment.json) · [Independent verifier](independent.py)

For a new trial, copy the files in `case/` and `native/` together into each empty desk. Use fresh investigators and separate collection roots. Start from the X Factor and Stack+ revisions recorded in `results.json`. For X Factor, run the installed `research --config config.json --run run --steps 8 --goal-file OBJECTIVE.txt` from the desk. The local adapter binds checked witnesses to the supplied objective and leaves global optimality open. The common scientific checker is available to every arm. Submit one `certificate.json` by the cutoff.
