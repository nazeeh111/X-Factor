# Benchmarks and field evidence

**Research.** The comparisons against direct research found a wider exchange exclusion on the cube with X Factor, a tighter packing bound with direct research, and ties on sorting and telemetry. The cube and sorting investigations left the unrestricted problems open. [Research protocol and archives](research-progress/README.md)

**Manuscripts.** The pinned PaperOrchestra section writer and X Factor tied on the first signed-pulse replay (12/12) and the physics case (100/100). After a data correction, X Factor scored 12/12 and PaperOrchestra 11/12 because PaperOrchestra's draft left the retirement of the earlier result implicit. This comparison covers three pairs of results sections under frozen materials. [Drafts, anonymous rubrics and replay](manuscripts/README.md)

**Practice.** In a simulated dialogue, the native host responded to a misconception about floating-point addition with a prerequisite exercise. A fresh simulated learner then solved an uncued transfer problem. The replay checks the transitions, private response handling and changed-evidence behavior. [Practice field test](learning-practice/README.md)

## 29-mark Golomb rulers

Both workflows certified **757** as the minimum span when 14 prescribed marks must be included. The unrestricted optimum stayed in **[587, 623]**. X Factor filed the restricted proof at 119 seconds and direct research at 142 seconds. Direct then excluded a larger neighborhood around the known 29-mark ruler. This was one five-minute pair with matched models and a grading rule frozen in advance. [Evidence, exact search and repeat instructions](golomb-rulers/README.md)

## Five-minute research comparisons

Each arm had one fresh GPT-6.2-Sol context, high reasoning effort, the same inputs and local tools, and a five-minute submission clock. Both workflows could write programs, keep intermediate results and change methods. There was one matched pair per public problem. The study has no per-arm token or CPU accounting. [Study record](research-progress/README.md#what-was-held-fixed)

### Public open problems

| Submitted result | Direct | X Factor |
| --- | ---: | ---: |
| Cube deletion radius | 8 | 9 |
| Sorting network size | 51 | 51 |

Both cube witnesses have 682 edges. The published computer-assisted upper bound is 683. On sorting, both 50-comparator near misses failed on six of 16,384 binary inputs. Both research reports supplied an exclusion for the same fixed 35-comparator prefix. Every suffix of 15 or fewer comparators fails for that prefix. A suffix of 16 succeeds.

For the cube, “through 9” covers **every** choice of at most nine incumbent edges to delete and **arbitrary** additions. A separately written search reproduced the nine-deletion exclusion. Any 683-edge solution must differ from the supplied construction and its cube-automorphic images by at least 21 edges. Priority remains unestablished from the public sources reviewed. [Cube proof and replay](research-progress/frontier/PUBLIC-EXCHANGE-REPORT.md) · [Sorting proof and replay](research-progress/sorting/review/REVIEW.md)

### Unfamiliar finite problems

| Submitted result | Direct | X Factor |
| --- | ---: | ---: |
| Packing | 3073–3234 | 3073–3353 |
| Telemetry, pair 1 | 109 | 109 |
| Telemetry, pair 2 | 109 | 109 |

The supplied packing interval was 2693–4088. The telemetry interval was 76–118. All five telemetry researchers supplied a 109-point installation and a separate proof excluding 110. A new exact checker reproduced both thresholds. The public certificate format alone reached 113. [Independent telemetry replay](research-progress/review/telemetry/REPORT.md)

Intervals show an achieved feasible value and a certified upper bound. Equal endpoints mean the submitted evidence establishes the optimum. Both packing arms found the same construction. The direct arm used an exhaustive split to certify 3234. X Factor's primary checker recorded only 3359 even though its research files contained a valid bound of 3353.

That failure led to a runtime change. A second trusted checker can now register a result against a saved attempt while preserving the primary verdict. Replaying the same packing evidence exposed the 3353 bound in the research record and withdrew it when an input changed. The repair surfaced an existing result from the submitted files. [Reproduce the failure and repair](research-progress/replay_claim.py)

## Investigation records and replay

The field records cover an exact Markovian Mpemba construction and a numerical reconstruction of a published figure, rational verification of a prior quantum counterexample, and restricted job-shop schedule exclusions. Each case records the remaining question and prior work. A matched actuator study found that the revised engine surfaced a repeated checked result even when diagnostic text changed. Both arms obtained the same independently checked outcome in the same number of rounds. [Field investigations](field-research/README.md) · [Reframing control](reframing/README.md)

Run `python3 evaluation/research-progress/replay.py` to verify input commitments, timed submissions, constructions and finite certificates. The [study record](research-progress/README.md) distinguishes the quick replay from full independent searches, and includes the transfer replacement, model settings, times, proof scopes and archived research. Use `--deep` for the independent search proofs; this requires a C++17 compiler. The model runs are historical observations. [Repeat the research protocol](research-progress/PARTICIPANTS.md)

Earlier matched studies reached the scoring ceiling. Their reports remain available alongside the 95-assertion reliability suite, prior-finding recovery and the learning-mode tests. [Earlier studies](earlier-studies.md) · [Workflow reliability](journeys/README.md) · [Prior finding recovery](transfer/README.md) · [Performance](performance/README.md)
