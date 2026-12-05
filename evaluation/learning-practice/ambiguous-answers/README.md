# Explaining a checked result

We tested three distinct behaviors: how an optional tutor handles an ambiguous reply, whether a reader can trace a certificate, and whether a proposed explanation still applies when an input changes.

**Private practice.** Two scripted learners gave the same initial answer to the same route question. The host asked one clarifying question. One reply supplied the missing lower-bound argument and continued to a transfer exercise. The other confirmed a misconception and continued to prerequisite practice. The CLI rejected stale replies, resumed the correct question, and kept both answers out of the research record. The host selected the branch. This tests the dialogue and its record keeping.

**Blinded transfer.** Four fresh model sessions each received an anonymous lesson, its network and one of two changes to that network. The model and effort matched across arms. All four completed without tools. A fifth fresh session scored the answers against a frozen rubric. The original and revised lessons each scored **6/6 for tracing the proof and 6/6 for transfer**. The revised lesson exposes the attaining route, edge inequalities and the calculation of the matching lower bound. The earlier lesson gave the model enough information to reconstruct that argument unaided. The trial showed a ceiling on these two questions. It does not measure human retention.

Independent checks on the two changed inputs rejected the old certificate. Corrected certificates verified optima of 5 and 8. The [trial archive](trial.zip) contains anonymous notes, prompts, responses, scoring, the checked counterfactuals and checksums. To verify a downloaded archive:

```sh
python3 -m zipfile -e trial.zip /tmp/xf-learning-trial
cd /tmp/xf-learning-trial
shasum -a 256 -c SHA256SUMS
```

The repository tests exercise the clarification and feedback paths through actual CLI commands. [Practice tests](../../../tests/test_practice.py) · [Use local practice](../../../docs/learning.md)
