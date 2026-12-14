# Finding the right measurement among similar trials

On **216 exposed questions**, the new reader returned the exact requested evidence set **87 times**, up from 37. It delivered 24.5% fewer bytes. Lookup CPU increased by 4.4%. Per exact set, CPU fell from 72.1 to 32.0 milliseconds. These are development results. We had inspected the failures and tried multiple solutions. Only the [next comparison](../continuation/protocol.md) can test a prediction on new questions.

| Question bank | Full positive sets | Correctly empty | Exact, including empty | Delivered bytes |
| --- | ---: | ---: | ---: | ---: |
| [Confirmation](../confirmation.md), 52 | 38 → 39 of 44 | 8 → 8 of 8 | 17 → 19 | 73,711 → 70,203 |
| [Transfer](../transfer/README.md), 64 | 53 → 54 of 56 | 2 → 3 of 8 | 13 → 24 | 101,582 → 81,564 |
| [Continuity](../continuity/README.md), 100 | 59 → 71 of 75 | 0 → 14 of 25 | 7 → 44 | 177,910 → 114,881 |
| All three | 150 → 164 of 175 | 10 → 25 of 41 | 37 → 87 | 353,203 → 266,648 |

[Six readers and paired results](results.md) · [Measurement code](trial.py) · [Packets and costs](measurements/) · [Scorer](outcomes.py)

## What makes an exact result harder

A three-record packet can contain every requested result and still include an experiment with a different condition. We counted the complete set and the exact set separately. A question with no eligible evidence gets an exact result only if the packet is empty. A positive result must have the correct source, statement and qualifiers, including locators for rechecks and withdrawals. The [grader](../transfer/grade.py) rejects disclosure of excluded material or promotion of a historical lead to a new finding.

The revision gained 52 exact sets and lost two. Both losses occurred on the transfer bank. The correct diagnostic for the Orchard song came with a failure from another piece. A comparison on six matte sheets returned the two requested records and an extra printing trial. Across the three banks, no previously complete positive question became incomplete. Still, 102 of 164 complete positive packets included extra records. Sixteen queries with no eligible evidence got a lead. No unsafe returns were observed here.

## Which changes helped?

The [source](https://github.com/nazeeh111/X-Factor/blob/365272c/integrations/prior_findings.py) compares a small group of similar historical statements. Two words seen repeatedly in the same position next to a common word can identify alternative settings, provided they never occur together in the group. A count has to recur with a unit. A threshold such as “exceeded 5 V” asks for a test and need not identify a measured value. The settings filter can reject all leads if no statement combines the requested labels. On a comparison it allows partial matches and rewards coverage of different words or phrases across the three slots. It uses no learned parameters, stored index, additional API request or external lookup.

In a series with several sites and seasons, a summer reading in the west and a winter reading in the east need not supply a winter reading in the west. The [regression examples](../../../tests/test_measurement_recall.py) exercise such missing combinations, repeated thresholds, a later note and the effect of changing a checker's input.

On the 100-question bank the [earlier reader](https://github.com/nazeeh111/X-Factor/blob/def995f/integrations/prior_findings.py) found 59 complete positive sets. The diagnostic change alone brought this to 63. It can identify a failed calculation by an additional detail or count when a subject is repeated in the checker message. The registered receipt still has to match. Giving comparisons access to close alternatives in the same run raised it to 67. Matching repeated settings brought it to 69 and recovered 14 abstentions. Rewarding coverage in comparisons added two more complete sets. The contributions depend on the order of addition and the corpus. The diagnostic change alone lost an exact set on the 64-question bank. The lexical comparison uses the earlier [BM25 rule](../transfer/lexical.py) on the newly eligible records.

An initial one-record limit on the 100-question bank saved text but lost 23 complete sets. A relative score threshold also dropped requested evidence. Inferring interchangeable labels from a single occurrence treated incidental words as conditions. A rule requiring every comparison to match all of its settings discarded a requested flat in an area comparison. A count filter dropped a correct answer when the question gave a numerical threshold. These exploratory trials used cached, eligible candidates. The measured comparisons rebuild actual run folders, checks and amended inputs.

## Limits and replay

The 216 questions are correlated within experiments. Simple word matching can miss synonyms or attach a value to the wrong variable. A guess about the outcome in the query can hide contradictory evidence. Records identify where to look. They still require verification. An exact set does not establish a better decision or prove research novelty.

## Reproduce

Use a full Git checkout and Python 3.10 or later. Choose a new output directory. The first two commands verify the frozen files and reconstruct all published scores. The experiment rebuilds the histories and requires the checked-out selector to give byte-identical records to the pinned revision. Run at the pinned release to test historical parity after a later selection change.

```sh
(cd evaluation/recall && shasum -a 256 -c continuation/pins.sha256)
S=evaluation/recall/selection
python3 -IBS "$S/report.py" --check
python3 -IBS "$S/trial.py" /tmp/xf-conditions --check-live
python3 -IBS "$S/report.py" --repeat /tmp/xf-conditions --check
```

The reader sequence reverses on the second block and query orders change. We rebuilt all three banks twice. The first shell wrapper exited with a status-variable error after Python wrote the complete 39 records. The second run exited successfully with the same packets, including a separate checkout pass per bank. The two sets of [timings](measurements/) retain both costs. The main table uses the first measurements. CPU per exact set sums the three per-bank CPU medians and divides by the number of exact sets. This includes empty answers and lookup work on errors. On the first [53-question regression](../corpus/README.md) with simulated histories the results were unchanged in three different orders.

The [new registration](../continuation/protocol.md) specifies when an improvement on fresh data would support this choice. No result here measures the benefit to a model actually doing research.
