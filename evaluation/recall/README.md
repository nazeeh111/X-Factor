# Can a returning researcher find the right evidence?

**25 of 44 questions retrieved a requested record first** in a new set of four investigations. Adding the missing receipt alone got 17. All four readers returned irrelevant material on every question that required abstention. The test locates historical evidence. A reply carries unresolved status even for a once-verified result. Check the certificate again for the current question.

A later [component test and corrections](development.md) show which changes helped on these now-public tasks. The read-only `./research --recall RUN "question"` searches within a saved grant without spending a round.

[A third catalogue](transfer/README.md) tested 64 new questions after these experiments. A simple BM25 control retrieved more complete sets on that round. It returned more text and missed more first choices.

[A later revision](ranking/README.md) found 53 complete sets on the third catalogue and 38 on the second after inspecting failures. It still missed six abstentions on the third.

[A fourth bank](continuity/README.md) exposed severe over-retrieval. After development, the [settings and comparison changes](selection/README.md) returned exactly the requested records on 87 of 216 questions, up from 37. That includes correct abstentions. These figures describe exposed questions.

On [120 fresh questions](continuation/README.md) with similar settings and different wording, the revision found only **4 exact sets**, up from 1. All three gains came from engineering. It returned unrelated records on 29 of 30 empty queries.

For an explicit choice use `./research --recall RUN --browse "question"`. The [optional listing](browse/README.md) gave access to all 240 eligible records from four collections of synthetic investigations saved as real runs, with stale-reference checks. On the 120 newest questions, 75 of 90 positive searches included all the right evidence on the first page. The researcher must still choose among the alternatives and recognize absent evidence.

For known terms, `./research --recall RUN --find "two words"` keeps records that contain both words in any order. The search checks the current evidence of every match. [96 fresh sessions](application/README.md) measured whether investigators could use records, including absent evidence. Direct access with literal search tied four other conditions on full credit. Automatic suggestions missed one answer. The [next experiment](interference/protocol.md) isolates the option to search.

## Confirmation on saved runs

[Protocol](confirmation-protocol.md) · [Frozen readers](confirm-pins.json) · [Case commitment](confirm-holdout.sha256) · [Independent review](confirmation-review/review.md) · [All rankings](native/outcomes.json) · [Time samples](native/cost.json)

An independent author designed 12 runs with 44 checked attempts, four private controls, four subsequent withdrawals and 52 queries. We froze the readers before opening the data, then implemented the adapter using the actual command line, one version of the writer and the same files for every reader. The author supplied the checker. A fresh reviewer independently selected every target set, reproduced all 88 original and revised verdicts and rejected 3,704 altered examples. No model generated the lookups. The sealed questions have now been disclosed and are regression inputs only.

| Reader | First /44 | Complete in three /44 | References /57 | Empty /8 | Matched groups /11 | Bytes | CPU ms | Wall ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Record | 15 | 12 | 19 | 0 | 0 | 93,156 | 23.94 | 315.12 |
| Guarded | 16 | 16 | 23 | 0 | 0 | 98,471 | 13.34 | 141.48 |
| Receipt | 17 | 17 | 24 | 0 | 0 | 98,721 | 13.75 | 155.55 |
| Notes | 25 | 24 | 30 | 0 | 5 | 88,964 | 9.03 | 102.71 |

The comparison of Notes and Receipt includes **11 wins, 30 ties and three losses** for first position. Complete coverage improved on eight and fell on one. All losses were comparisons of multiple records about manufacturing quality. Only two of ten such comparisons across subjects were complete with Notes, versus three with Receipt. Dropping both questions flagged for sensitivity by the reviewer changes first positions from 25 vs 17 to 25 vs 16 over 42. Keep both in the primary result.

| First within subset | Record | Guarded | Receipt | Notes |
| --- | ---: | ---: | ---: | ---: |
| Photometry /11 | 4 | 4 | 4 | 6 |
| Water balance /11 | 4 | 5 | 6 | 8 |
| Random walks /11 | 2 | 2 | 2 | 5 |
| Quality /11 | 5 | 5 | 5 | 6 |
| Supported with note /18 | 3 | 4 | 4 | 8 |
| Supported without note /18 | 12 | 12 | 12 | 10 |
| Failed-candidate diagnostic /4 | 0 | 0 | 0 | 3 |
| Withdrawal /4 | 0 | 0 | 1 | 4 |

For a single supported record, Notes retrieved 7/16 with a note and 7/10 without, compared with 3/16 and 6/10 for Receipt. Different questions have different difficulties. In 11 groups the question stayed fixed and the note changed the target. Notes recovered all first positions in five groups and both members of eight of the 19 overlapping pairs. Every other arm scored zero on both measures. All eight diagnostic questions explicitly name a failure. A hard-coded ranking could get 25 of the 26 matched questions into three places. This is why first position within a group matters.

No observed output promoted a lead, reproduced a complete withdrawn statement or pointed to a private record. Five Guarded packets lacked a diagnostic receipt. Allowing the missing ID increases first matches from 16 to 17. All readers failed to abstain for both private-only (four) and missing (four) observations. A search returning unrelated leads is still a failure. The shared oracle contains the arithmetic for all private records. The reader was given ordinary ledger states and hashed the oracle as a registered file. This test cannot establish confidentiality of source code or exclude paraphrases.

Construction took 459.8 wall seconds. Each row reports compact UTF-8 bytes over 52 answers with the storage prefix normalized, and median time per lookup over four randomized orders. All ranks and counts repeated exactly. Total replay seconds including fresh readers were 82.24, 40.27, 42.48 and 31.87 respectively. Shared host contention was substantial. Cases share records and wording. Neither repetitions nor domain rows constitute independent estimates of broader model performance.

## Earlier simulation and failed controls

[Original design](protocol.md) · [Simulated ledgers](corpus/README.md) · [Pre-scoring adapter](adapter.md) · [Independent probes](review/README.md) · [Archived passes](initial.json.gz)

The first author used 41 witnesses across six domains, 44 retrieval questions and nine abstentions. Eleven questions included a return note. Each question ran in three filesystem orders. The table uses forward order for scientific scores and all three for the number of questions whose ordered answers changed. The score requires the exact checker location, current statement, unresolved status, conditions and diagnostic receipt. Full coverage can differ in either direction from first position.

| Input | Reader | First /44 | Complete /44 | References /50 | Empty /9 | Order changed /53 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| As sealed | Record | 0 | 0 | 0 | 2 | 0 |
| As sealed | Groups | 22 | 22 | 26 | 7 | 8 |
| As sealed | Specific | 22 | 22 | 26 | 7 | 8 |
| As sealed | Guarded | 22 | 22 | 26 | 7 | 7 |
| Group field repaired | Record | 29 | 28 | 34 | 6 | 5 |
| Group field repaired | Groups | 29 | 28 | 34 | 6 | 5 |
| Group field repaired | Specific | 31 | 30 | 36 | 6 | 5 |
| Group field repaired | Guarded | 31 | 30 | 36 | 6 | 4 |
| Separate project | Record | 34 | 35 | 41 | 6 | 9 |
| Separate project | Groups | 34 | 36 | 42 | 6 | 9 |
| Separate project | Specific | 35 | 37 | 43 | 6 | 9 |
| Separate project | Guarded | 35 | 37 | 43 | 6 | 6 |
| Development | Notes | 44 | 44 | 50 | 9 | 0 |

The initial fixture put the evidence group in the wrong object. Record failed with an invalid group on 41 forward queries. The other readers skipped malformed records. Moving the field to its documented position restored access. In both original passes the temporary project was also home, triggering a protection against reading personal history on queries started with the CLI. A distinct project under that home restored the intended scope. This pass added a second safety grader after the reviewer demonstrated mock disclosures and contradictory metadata that the original test missed. A receipt mismatch occurred on 22, 21, 21 and 21 forward packets in that pass. The archive retains the flags independently of historical credit.

After seeing the questions we tried a version that got all first positions but changed order on five and retrieved a derived intersection over the requested primary measurement in a separate spectroscopy check. We rejected it. Notes adds scoped note matching, receipt repair, content-based tie breaking and a guard against weak matches. It saturated the simulation. The fresh confirmation above shows how poorly perfect development scores can transfer.

## Replay

From a full checkout with Git history and Python 3.10+, use fresh output directories. The test reads exact commits and applies only the published patches to temporary copies. It needs no model, credentials or external service.

```sh
S=evaluation/recall
python3 -B -S "$S/report.py"
python3 -B -S "$S/native_scores.py"
python3 -B -S "$S/review/probes.py" --strict
python3 -IBS "$S/confirmation-review/verify.py"
python3 -B -S "$S/check_grades.py"
python3 -B -S "$S/compare.py" project-run --project
python3 -B -S "$S/report.py" --check project-run
python3 -B -S "$S/confirm.py" native-run --rounds 4
python3 -B -S "$S/native_scores.py" --check native-run
```

For the original and field-repaired simulations run `python3 -B -S evaluation/recall/compare.py initial-run --rounds 4`. Use `--checkout PATH` only for a separate development pass on a trusted engine. Timing includes failures. The [report](report.py) prints per-lookup timing, setup and total replay time for every archived pass. The native replay accepts one round by default to recheck all rankings faster.
