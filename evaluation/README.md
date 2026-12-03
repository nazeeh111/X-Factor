# Research progress

The primary question is how far a model gets on a problem that remains open. Each arm had one fresh GPT-6.2-Sol context, high reasoning effort, the same inputs and local tools, and a five-minute submission clock. Both workflows could write programs, keep intermediate results and change methods.

## Public open problems

| Five-minute research result | Direct | Revised X Factor |
|---|---:|---:|
| Cube · excluded deletion radius | 8 | **9** |
| Sorting · smallest valid network | 51 | 51 |

Both cube witnesses have 682 edges. A published computer-assisted bound permits 683. On sorting, both 50-comparator near misses failed on six of 16,384 binary inputs. Both research reports supplied an exclusion for the same fixed 35-comparator prefix. Every suffix of 15 or fewer comparators fails for that prefix; 16 suffice. The unrestricted 50-versus-51 question stayed open.

For the cube, “through 9” covers **every** choice of at most nine incumbent edges to delete and **arbitrary** additions. A separately written search reproduced the nine-deletion exclusion. Any 683-edge solution must differ from the supplied construction and its cube-automorphic images by at least 21 edges. The public sources checked did not establish priority for this scoped result. Each public case had one pair of researchers. [Cube proof and replay](research-progress/frontier/PUBLIC-EXCHANGE-REPORT.md) · [Sorting proof and replay](research-progress/sorting/review/REVIEW.md)

## Unfamiliar finite problems

| Five-minute research result | Direct | X Factor |
|---|---:|---:|
| Packing · development | 3073–3234 | 3073–3353 |
| Telemetry · transfer pair 1 | 109 | 109 |
| Telemetry · transfer pair 2 | 109 | 109 |

The supplied packing interval was 2693–4088. The telemetry interval was 76–118. All five telemetry researchers supplied a 109-point installation and a separate proof excluding 110. A new exact checker reproduced both thresholds. The public certificate format alone reached 113. [Independent telemetry replay](research-progress/review/telemetry/REPORT.md)

Intervals show an achieved feasible value and a certified upper bound. Equal endpoints mean the submitted evidence establishes the optimum. The packing result favored direct research. Both arms found the same construction, but the direct arm used an exhaustive split to obtain a tighter bound. X Factor's primary checker recorded only 3359 even though its research files contained a valid bound of 3353.

That failure led to a runtime change. A second trusted checker can now register a result against a saved attempt while preserving the primary verdict. Replaying the same packing evidence exposed the 3353 bound in the research record and withdrew it when an input changed. This repair preserved an existing finding. It did not discover the direct arm's stronger bound. [Reproduce the failure and repair](research-progress/replay_claim.py)

## Reproduce or inspect a run

Run `python3 evaluation/research-progress/replay.py` to verify input commitments, timed submissions, constructions and finite certificates. The [study record](research-progress/README.md) distinguishes the quick replay from full independent searches, and includes the transfer replacement, model settings, times, proof scopes and archived research. Use `--deep` for the independent search proofs; this requires a C++17 compiler. The model runs are historical observations. [Repeat the research protocol](research-progress/PARTICIPANTS.md)

Earlier matched studies reached the scoring ceiling. Their reports remain available alongside the 95-assertion reliability suite, prior-finding recovery and the learning-mode tests. [Earlier studies](earlier-studies.md) · [Workflow reliability](journeys/README.md) · [Prior finding recovery](transfer/README.md) · [Performance](performance/README.md)
