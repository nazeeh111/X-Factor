# Does it help to keep related results together?

**On previously exposed questions, yes.** The [revision](https://github.com/nazeeh111/X-Factor/blob/f1801333d14b6131206203b9fbe180c6029c36e6/integrations/prior_findings.py) recovered 53 of 56 complete evidence sets on the [third catalogue](../transfer/README.md), up from 30. The lexical control recovered 42. On the [second catalogue](../README.md), the same change recovered 38 of 44 sets, up from 35. The first 53-question regression kept all 44 positive sets and all nine empty answers in three orders. The latter fixture uses simulated histories. The two more recent catalogues use native submissions and file changes.

These are **development results**. We had already inspected misses when we chose the revised reader. The earlier blind trials and their frozen scores stay separate. Repeating a lookup on these public questions tests stability. Another fresh set is needed to assess generalization.

## Changes and costs

A useful record often sits next to several variants of the same calculation. The old reader could select only one high-scoring result from that run, even when the question needed two. The revision can retain close alternatives, subject to the same three-lead limit. It normalizes small written counts, scores numeric phrases in context, weights the run title by word frequency and uses a recent note to distinguish variants after the subject matches. A request about a failed calculation may use a shared numeric label and subject to identify a current checker diagnostic. Private runs, stale receipts and unsupported proposals stay out. Retrieved records are leads and need verification for the new question.

[All results](results.md) · [Normalized packets and timings](measurements/) · [Changes to isolate each effect](trial.py) · [Regrader](report.py)

| Development comparison | First | Complete | Found references | Correct empty | Total bytes | CPU ms / complete set |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Third, previous | 35 | 30 | 44 | 2 | 73,207 | 25.65 |
| Third, BM25 | 29 | 42 | 61 | 0 | 128,028 | 18.90 |
| Third, revision | 53 | 53 | 73 | 2 | 101,582 | 14.68 |
| Second, previous | 37 | 35 | 47 | 8 | 63,420 | 17.52 |
| Second, BM25 | 30 | 32 | 42 | 0 | 102,207 | 17.82 |
| Second, revision | 37 | 38 | 50 | 8 | 73,711 | 15.62 |

Each row counts the entire cohort including failures. The revision used 777.92 ms total lookup CPU against the previous 769.47 on the third set. It sent about 39% more bytes there and 16% more on the second set. Cost per complete set fell because more questions got the evidence they needed. No inference or model reading cost is included. The old and new readers both returned unrelated material on six of eight third-catalogue questions requiring no answer. No contamination was detected by these checks.

One first position regressed on the third catalogue. The [ring question](../transfer/cases/catalogue.json) `fb7yiz9v2mt6` asks for 12, 16 and 20 beads, a quarter dark, counting turns and flips. A 16-bead record for five dark beads with rotations only came first. A name or numeral can be a poor substitute for the mathematical conditions.

## How to interpret the component checks

* `literal` drops written-number conversion in the word and phrase score, leaving explicit hyphenated count checks. `equal_phrases` drops the extra weight for a numeric first word. `once` removes ordinary close alternatives from a single investigation while leaving comparison and premise handling intact. These three changes cost eight, two and nine complete sets respectively on the third catalogue. Dropping the alternatives also cost two on the second.
* `strict_note` restores the earlier note conditions. `strict_diagnostic` removes the extra route for numeric checker observations. `previous_intent` restores the original diagnostic cue list. Each reduces coverage on the third catalogue.
* `no_title_weight` restores the earlier flat contribution of title terms. It gained one first position on the third catalogue but lost one first position and two complete sets on the second.

These effects overlap. They cannot be added. During development we also tried extending hard count conflicts to unhyphenated phrases. This excluded useful records when a number described an outcome instead of the requested input. We retained the narrower check. A simpler rule admitting all close candidates also duplicated a supplementary check that repeated the main result. The [existing regression](../../../tests/test_prior_findings.py) still requires a single lead. The [new regressions](../../../tests/test_history_rank.py) cover the four failures reproduced before the change.

## Replay

Use Python 3.10 or later with full Git history. The program builds the two histories independently, uses the same pinned writer and invokes each reader in a fresh Python process. Every arm receives the same saved bytes and questions without targets. Except for the lexical control, only the selector file changes in the previous runtime. The order of readers reverses for the second block and the questions are shuffled again. The optional `--check-live` flag expects the checkout to reproduce that historical reader. Use the [new comparison](../selection/README.md) to check current behavior against its own pin.

```sh
S=evaluation/recall
python3 -IBS "$S/ranking/report.py" --check
python3 -BS "$S/compare.py" /tmp/xf-recall-first --project --checkout .
python3 -IBS "$S/ranking/trial.py" /tmp/xf-recall-compare
python3 -IBS "$S/ranking/report.py" --check --repeat /tmp/xf-recall-compare
```

Use new output directories. [The original question fixtures](../corpus/README.md) include a documented evidence-group adaptation. See the [third-catalogue protocol](../transfer/protocol.md) for handling request IDs, scope, withdrawals and byte counts. Timing covers lookups in both question orders on a shared machine. Interpreters, hardware and scheduling can affect times.
