# Finding evidence after a correction

**A simple ranking found more complete sets.** The revised reader located all the required evidence on 30 of 56 new questions, up from 24 for the older reader. The BM25 control reached 42. The revision put a needed record first on 35 questions, compared with 29 for BM25. It also sent 43% fewer bytes. No reader handled abstentions well.

[Protocol](protocol.md) · [Author's cases](cases/README.md) · [Prior commitment](commitment.sha256) · [Independent challenge](review/review.md) · [Raw observations](measurements/) · [All 64 comparisons](results.md)

| Reader | Right first /56 | Complete /56 | Links /77 | Empty when appropriate /8 | Both notes /8 | CPU ms per complete set | Output bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Notes | 27 | 24 | 36 | 0 | 2 | 33.83 | 105,975 |
| Weighted | 29 | 25 | 36 | 2 | 2 | 33.04 | 65,715 |
| Current at registration | 35 | 30 | 44 | 2 | 4 | 28.25 | 73,207 |
| BM25 | 29 | 42 | 61 | 0 | 8 | 19.05 | 128,028 |

A complete set may appear in any order among at most three leads. Earlier readers sometimes found the right evidence without giving the current request or recheck identifier. Count those as misses in the main comparison. Forgiving just those omissions narrows the improvement over Notes to 30 against 27. On the primary measure there were nine wins, 44 ties and three losses. BM25 beat the revision on 14 complete sets and lost two. It fills more places. These counts do not establish what a model will use correctly or whether saved evidence beats a fresh investigation.

A [later development comparison](../ranking/README.md) tests how to recover more of the missed sets. It keeps the measurements in this table as originally scored.

## What was checked

An independent author created 12 runs spanning four subjects with controlled changes, private work, conditional results and withdrawn claims. A second investigator selected the same 64 target sets without the answers, checked every original and revised verdict with new calculations, and tested altered inputs. Both used fresh AI contexts. The [review](review/review.md) records a real ambiguity in the beaded ring question. Omitting it reduces each complete-set count by one. All four readers retrieved the historical record. A different spacing or symmetry assumption changes the mathematical answer.

Each reader saw the same native records. None returned a withdrawn result as current or a private record under the test's rules. Unrelated leads still consumed space. Both note-dependent questions must succeed to count a pair. Lexical selection uses the same candidate generation and eligibility protections as Current. It changes the ranking and the decision to fill spare places together. The [separate decision experiment](choice.md) registers a downstream test. No model inference entered this table.

The four repetitions measure order sensitivity and cost. CPU charges all questions, including failures. Output sizes include historical identifiers with a fixed root. Neither includes the cost of assimilating evidence. These 64 questions draw on only four subjects, with several calls per saved result. The cases are now public and cannot confirm later development on their own.

## Adding a model decision failed

A separate [precommitted comparison](https://github.com/nazeeh111/X-Factor/blob/bcd600d/evaluation/recall/transfer/choice.md) asked a local Qwen3 0.6B classifier to choose one lead or abstain. It selected **A in 284 of 288 calls**. On the registered Current reader, taking the first returned lead got 12 of 24 questions right. The model was correct in every cyclic order on **zero** questions. On individual calls it scored 22/96, compared with 20/96 for always choosing A. Do not add this inference step.

[All results and costs](decisions.md) · [Raw logits and process receipts](measurements/decisions.jsonl) · [Classifier](choice.cpp) · [Build and inference instructions](choice.md)

The 24 questions were selected without looking at retrieval success. The 288 calls are presentations of these same questions across three readers, including blanks and abstention. No calls were replaced. Summed inference cost was 1,530.469 process CPU seconds, 8,220.014 elapsed seconds on a shared machine and 86,580 input tokens. All returned a valid distribution before the deadline. The ranked reader was much cheaper. These are next-token choices on one small quantized model. They say little about a model given the opportunity to reason, consult tools or ask for different records.

Option position is a [known confounder](https://aclanthology.org/2024.findings-naacl.130/). [Prior work on label bias](https://arxiv.org/abs/2309.03882) and [contextual calibration](https://proceedings.mlr.press/v139/zhao21c.html) motivate testing a correction. As a post-run diagnostic, I averaged each option's raw logit over its four positions. No reader gained or lost any correct questions relative to taking its own first lead. This is distinct from those published algorithms. Cyclic order still gives a potential shortcut. The first-ranked option follows abstention in circular order. The experiment does not test all 24 permutations.

The classifier build used AppleClang 21, Release mode, Accelerate and BLAS enabled, and Metal and OpenMP disabled. Its source snapshot contained the CMake entry point, license and the cmake, ggml, include, src and vendor directories. I checked all 2,109 files against the [pinned commit](https://github.com/ggml-org/llama.cpp/tree/aa16847d7c49c1094d076dc8e1cdd2413b485a98) by Git blob identity. The local executable's SHA-256 was `37964f07b1c2043c7f6948b52d9ad77c38a287b766a05bc2da6496124ea1bfb0`. Fresh binaries may differ. The offline replay reconstructs the prompts and grades the recorded logits. Repeating the inference requires the separately supplied weights.

## Replay

Use a complete Git checkout with the [pinned revisions](pins.json), Python 3.10 or later and an unused output directory. The first four commands regrade the archive and challenge the inputs. The last two rebuild the histories and compare all ranking results. Timing is allowed to vary.

```sh
S=evaluation/recall/transfer
python3 -IBS "$S/decisions.py" --check
python3 -IBS "$S/grade.py"
python3 -IBS "$S/review/verify.py"
python3 -IBS "$S/report.py" --check
python3 -IBS "$S/run.py" /tmp/xf-recall-new
python3 -IBS "$S/report.py" --repeat /tmp/xf-recall-new --check
```
