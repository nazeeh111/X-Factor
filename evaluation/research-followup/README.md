# Returning to failed work after an interruption

X Factor now uses the latest researcher note to retrieve one applicable checker diagnostic from a permitted local run. In a held-back resistor–capacitor case, the original question asked for a discharge time constant. The returning researcher's export used milliseconds. The former lookup missed a peer receipt describing a seconds-versus-milliseconds residual. The revised native packet and a direct reader both recovered its exact source, attempt, request ID and assumptions. Whether the observation applies to the new trace still needs checking. [Native and direct replay](recall.py) · [Per-case results](recall-results.json)

## A correction with a competing diagnosis

The resistor–capacitor fixture contains another trace with a reversed probe, a digital queue simulation with nearly identical timestamp vocabulary, three general same-subject findings, and a private run. A separate layout report mentions export formatting. Source runs and their registered checks are created through the normal CLI. A new process attaches each note and another opens the native packet. The original query, simple concatenation and independent direct lookup see the same permitted records. The direct reader matches the original subject against the source goal, looks up new details in the checker's wording and checks current evidence. [Replay inputs and scoring](recall.py)

| Return input | Original lookup | Question plus note | Scoped lookup | Direct lookup |
| --- | --- | --- | --- | --- |
| Full published Ta32 brief and ticket | Located | Located | Located | Located |
| Short Ta32 question and same ticket | Missed | Located | Located | Located |
| Held-back capacitor question and units correction | Missed | Missed | Located | Located |
| Capacitor question and unrelated formatting request | No new diagnostic | Unrelated layout receipt | No new diagnostic | No new diagnostic |

“Located” requires the correct candidate-specific receipt, including its assumptions and current attempt locator. Each case has a synthetic private study artifact containing the exact ticket wording. No arm returned private study material or the isolated source. Each method withheld the target diagnostic after its input changed and after a supported recheck was subsequently withdrawn, in both subjects. The held-back capacitor brief, expected finding and misleading peers came from a separate reviewer after the revised retrieval rule was written. The private inputs in this replay are synthetic. [Complete nine-scenario record](recall-results.json)

The previous field investigators already audited the Ta32 ticket correctly. The full brief supplies the disputed machines and numeric facts. The shorter question tests a return when those details first arrive in the note. The experiment stages a peer receipt for this purpose and independently reconstructs the **1779** retained-arcs path from the public instance. In the capacitor example a drop from 8 to 4 volts over 1,000 milliseconds gives a time constant of 1/ln(2) seconds. A factor-of-1,000 unit error changes a scientific result. The scored endpoint was the available current diagnostic. The investigators' ability to apply it unprompted, elapsed research time, and general rates of scientific discovery were outside this test. [Original field study](../release-field/README.md) · [Independent path calculation](../release-field/reference.py)

The packet retains its leading two original findings. The optional third lead needs a subject anchor from the original objective, at least two additional terms from the latest note that also appear in the checker's diagnostic, a submitted certificate, and a current registered check. An unrelated note therefore cannot use its own words to supply the source subject. The match is lexical and can miss paraphrases or mistake a term shared by two subjects. The investigator can inspect the original record, test its assumptions and choose another approach. [Selection and validity checks](../../integrations/prior_findings.py)

## A proof frontier we kept out of the runtime

The Ta32 release source's per-mask refinement log records outcomes, visit caps and completed roots. A deeper retry recomputes successful branches beneath an unfinished root. We compared root-only restart, an ordinary directly saved depth-first stack with memoization, a transactional proof-frontier prototype, and uninterrupted search on the same inputs. The two interrupted phases each got 32 node queries per root, with a fresh interpreter for each phase. The uninterrupted arm got 64. All used the same propagation, branching and independent checks. Local process wall times include storage, startup and node expansion. Common checker construction and post-run grading are outside these timings. [Fixed comparison protocol](PROTOCOL.md) · [Per-root outcomes and timings](results.json)

| Method | Previously certified Ta32 roots reconstructed | Previously open Ta32 roots closed | Coloring queries settled | Repeated node queries |
| --- | ---: | ---: | ---: | ---: |
| Root-only restart | 9/12 | 0/6 | 12/12 | 288 |
| Directly saved search | 11/12 | 0/6 | 12/12 | 0 |
| Proof-frontier prototype | 11/12 | 0/6 | 12/12 | 0 |
| Uninterrupted reference | 11/12 | 0/6 | 12/12 | 0 |

Saved depth-first search matched the prototype on every root and required the same 788 node queries. The comparison supports saving an unfinished partition when writing a problem-specific solver. It supplied no reason to add another production interface. Closed scheduling trees were checked at 1782 and tested against the feasible 1783 incumbent by a separate checker. A deliberately unsupported leaf failed. Coloring answers were compared with direct enumeration, and returned color assignments were checked edge by edge. The six previously open roots stayed unresolved. The original release's 409 twelve-machine exclusions and direct investigator's reported 446 stand. [Verifier and solver adaptation](build_oracle.py) · [Matched replay](replay.py)

## Reproduce

From the repository root with Python 3.10 or later, run the following commands. The proof search also requires a C++17 compiler. All three use local project fixtures. The second command checks the recorded baseline against the actual frozen retrieval implementation and requires a Git checkout with commit b8d010b.

```sh
python3 -B -S evaluation/research-followup/recall.py
python3 -B -S evaluation/research-followup/recall.py --frozen
python3 -B -S evaluation/research-followup/replay.py
```
