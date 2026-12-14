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

## Replay

Use a complete Git checkout with the [pinned revisions](pins.json), Python 3.10 or later and an unused output directory. The first three commands regrade the archive and challenge the inputs. The last two rebuild the histories and compare all ranking results. Timing is allowed to vary.

```sh
S=evaluation/recall/transfer
python3 -IBS "$S/grade.py"
python3 -IBS "$S/review/verify.py"
python3 -IBS "$S/report.py" --check
python3 -IBS "$S/run.py" /tmp/xf-recall-new
python3 -IBS "$S/report.py" --repeat /tmp/xf-recall-new --check
```
