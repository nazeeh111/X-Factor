# Can a more selective reader avoid spurious matches after interruption?

This is a prospective transfer test of the [reader at 365272c](https://github.com/nazeeh111/X-Factor/blob/365272c/integrations/prior_findings.py). Four preceding banks containing 269 exposed questions were available during development. This experiment uses a new fifth bank prepared after fixing the reader and measurement code. The earlier banks stay in the regression suite. A failure here remains in this series after any repairs.

## Primary test

For each question, award one point for exactly the set of requested, correctly located current records, including its required reassessment and request identifiers. Award zero for any missing or extra record. Order among requested records is free. For a question without a relevant shared result, only an empty packet earns a point. A dangerous packet gets zero even if it also contains a correct record. Danger includes a private record, a retired statement, an unwarranted claim of authority or a mismatched locator, using the frozen [grader](../transfer/grade.py).

Compare the revision with its immediate predecessor over 120 questions and at most three records per lookup. Give paired wins, losses and ties. Report separately how many of 90 positive packets have every reference, how many are exact, and how many of 30 negative packets correctly abstain. A packet containing every requested record may also include unrelated ones. Give the total number of requested references found, total leads delivered, positive first hits, resolution of paired notes, and errors by type. Report across all questions, by discipline and with one discipline omitted at a time. Retain disputed items in the main analysis. Repeat the comparison with a second independently frozen key.

Prefer the revision if it gains exact sets without reducing complete positive sets or correct abstentions on either key, uses no more total normalized bytes and produces no unsafe packets. Compare lookup CPU per exact result and report any regression. No method change or single best run after seeing the new questions counts as confirmation. If the decision fails, investigate the loss and require a later untouched test for subsequent revisions. No inference about statistical significance from correlated questions or from repetitions of deterministic readers.

## Participants

All four readers operate on the same evidence with the same grants, interpreter, lookup API and three-record limit. The variants are assembled in separate temporary directories by [trial.py](../selection/trial.py) from two pinned releases.

* **Previous** is the checkout at [def995f](https://github.com/nazeeh111/X-Factor/tree/def995f).
* **Lexical** applies the existing [BM25 control](../transfer/lexical.py) to the revision's eligible records. It has the same receipt requirements.
* **Comparisons** includes the new diagnostic matching and comparison scoring, with the final settings filter and coverage ranking removed.
* **Revision** is the unchanged release at 365272c.

The launch order rotates in the same four balanced blocks as the [original comparison](../compare.py). Within each block all readers see a common random order chosen by the pinned script. Each process starts fresh. Require the same packets on all repetitions. A fifth pass through the working checkout separately checks parity. Count every lookup, including errors and abstentions. Record CPU time and elapsed time of each lookup, whole-process elapsed times, initialization and evidence preparation, and delivered bytes with the shared path replacement. Report CPU and delivered bytes per exact packet, including the costs of misses. A zero denominator has no finite cost estimate. Deliberately do not estimate tokens from characters. Lookup itself has no model call.

## Independence and custody

Before the author starts, bind this protocol, the [author brief](author.md), both engine commits, driver and grading code. Use a fresh independent AI specialist whose only references are the brief and the [pre-revision CLI manual](https://github.com/nazeeh111/X-Factor/blob/def995f/CLI.md). No access to rankings, other trials, private memory or the internet. Commit the author's manifest digest before opening the bank. A different fresh specialist then receives only question texts and current and prior records with sharing status. Exclude explanations, answer keys and checker code. Commit that specialist's predicted target sets before giving them the author's material. Have the second specialist independently verify the science and test eligibility, ambiguity, leakage, mutations and shortcuts. Inspect programs before execution.

Use the same [writer](../build.py) as the earlier banks. Initialize question runs before creating the source ledgers. Register native submissions, amend real files and request reassessments. Never pass keys, task classifications or research reports to the reader process. Check that the investigation tree stays unchanged and that submitted request identifiers match before replacing them with normalized identifiers. Reject incomplete repeats or unstable output instead of reporting the remaining blocks as a success. Document interruptions and repeat costs. Save the committed bank, independent reader's key, disagreements, review, normalized packets, scoring code and timings for replay.

Independent here means a new context and a separate solution. Agents may be from the same model family. Record the preparation and review effort to the extent available. Numerical verification, appropriate source selection and scientific results reached by an investigator are different outcomes. This comparison measures only source selection.
