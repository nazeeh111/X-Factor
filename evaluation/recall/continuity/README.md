# An independent fourth test of research memory

**The revised reader recovered all the requested evidence on 59 of 75 questions**, against 48 for its predecessor. There were 12 gains and one loss. It delivered 9.3% more text across the full set, with 22.31 ms of lookup CPU per complete positive result versus 26.84 ms previously. On 25 questions with no available answer, it returned irrelevant material every time. Only seven positive packets contained exactly the requested records. The main improvement is coverage. Precision and abstention are poor.

[Results by field, cost and paired outcomes](results.md) · [Registered design](protocol.md) · [Question bank](cases/README.md) · [Second reader's audit](review/audit-report.md) · [Packets](measurements/packets.json.gz)

| Reader | First /75 | Complete /75 | Only the requested records /75 | Correctly empty /25 | Delivered bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Previous | 55 | 48 | 6 | 0 | 162,745 |
| Lexical | 31 | 38 | 0 | 0 | 196,653 |
| Revision | 57 | 59 | 7 | 0 | 177,910 |
| Qualified | 56 | 58 | 9 | 1 | 159,100 |

The revision recovered all five withdrawal diagnostics, seven of eleven questions involving a successful reassessment and just one of five ordinary checker failures. No private, retired or falsely authoritative record appeared in this replay. A private query could still attract unrelated shared material. Of 288 returned leads only 92 matched a requested reference. All four readers had at most three leads available per query.

## What went wrong

* For the comparison of wave speeds at three depths, the revision missed the 20 mm observation. The previous reader recovered all three. This is the only complete set lost to that reader.
* The qualified rule dropped the correct record for a question asking whether an area exceeded five hectares. It treated a threshold like a constraint on the input. The correct historical area was 159/32 hectares. The rule gained one empty packet and saved bytes but lost a correct first and complete set. Keep it out of the runtime under the [predeclared decision](protocol.md).
* Six of the eleven net gains in coverage came from mathematics. The revision tied on total complete sets in physics and linguistics. Its net advantage remained positive when dropping any one subject. The five domains, records, edited versions and note variants are correlated. These figures describe the sample.

## Custody and independence

The four methods and scoring decisions were [committed before authoring](https://github.com/nazeeh111/X-Factor/tree/76f2cbd/evaluation/recall/continuity). A fresh AI author saw the [format brief](author.md) and a general manual. The [manifest commitment](https://github.com/nazeeh111/X-Factor/blob/6d0d500/evaluation/recall/continuity/commitment.sha256) preceded opening. Another fresh AI reader saw only [shuffled questions](review/q.json), [evidence and eligibility](review/evidence.json) and [instructions](review/instructions.md). The [second key](https://github.com/nazeeh111/X-Factor/blob/aec99ae/evaluation/recall/continuity/reader.sha256) was frozen before disclosure. All 100 sets agreed, with 15 differences of order and two ambiguity flags. Both investigators used the same model family. Repeating the test now exercises public data.

The reader then audited 75 initial calculations, ten amended inputs, all 25 multi-record questions and all 25 negatives, including ten private ones. Rechecking the revision flag with valid IDs closed a hole in the author's negative test. A mirror-axis convention changes some numerical reconstructions. The eligibility decision is unchanged. Wording and repeated prompts can suggest the type of answer. Read [the audit](review/audit-report.md) before interpreting the result.

Authoring took about 12 minutes, blind reading about three, and the reader's subsequent technical challenge about seven. The author's final controls took 1.97 CPU seconds. The reader measured roughly five CPU seconds for the technical work. Exact model usage, human effort and billing were unavailable. The independent replay script has two path changes to point at the published siblings. No reader got a key. The blind adjudicator had access to the private controls to check eligibility. Those records were marked private on disk for the actual returning-researcher runs.

A one-topic fix was made after a [different CI failure](../../lineage-cost/README.md) and before grading here. The revised reader and host parity job use [the original frozen implementation](https://github.com/nazeeh111/X-Factor/tree/f180133), without that fix. These results do not evaluate later repairs. No model was used at lookup time. A correct lead is still an unresolved lead for the receiving investigation.

## Replay

Use Python 3.10+ from the repository root in a full clone containing each pinned revision. Use a new output directory. To regrade without launching the readers, use only the first two Python commands.

```sh
S=evaluation/recall/continuity
python3 -IBS "$S/review/audit.py" --exercise-author
python3 -IBS "$S/report.py" --check
python3 -IBS "$S/trial.py" four-repeat
python3 -IBS "$S/report.py" --check --repeat four-repeat
```

The replay reconstructs the records under the original writer, checks each reader digest, runs a rotated schedule, checks all four readers against the saved packets and verifies parity with the complete host. The [times](measurements/timings.json) charge all calls, including the negative questions.
