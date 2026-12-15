# What can a researcher do with the evidence?

**Keep the ranked browser optional.** Five of six conditions answered every question correctly. Automatic suggestions missed one supported answer. Browsing cost 235.156 supplied evidence tokens per full credit against 231.669 with Automatic. The [precommitted decision rule](protocol.md) requires an improvement without a higher reading cost. The one difference arose on a question where both methods suggested the same distractor.

[All results and costs](results.md) · [One row per answer](outcomes.csv) · [Independent scoring](review/scoring/REVIEW.md) · [Limitations of the key](review/interpretations/REVIEW.md)

## What was tested

An independent author created [100 computational records](cases/README.md), 20 of them in private projects. Their claims concern permutations, statistical physics, printing schedules and music. These are invented, exact calculations. They contain no user research. Revisions change eight of the 80 shareable records. The source of each positive answer is a specific set of one to three current records. Sixteen questions in each block have insufficient shared evidence.

A fresh investigator received eight requests, an inventory, direct record access, a search requiring all query words and an optional recommendation operation. Each of the 64 requests appeared under six conditions in two orders. Different investigators handled all 96 windows. The second block changed the aliases and reversed the order. Investigators had 360 seconds, 2,048 supplied evidence tokens and 30 child CPU seconds. A correct numerical guess without its complete set of delivered sources receives zero. Every quoted count below uses this full-credit rule unless otherwise indicated.

| Recommendation source | Full / 128 | Supported / 96 | Correct abstentions / 32 | Windows asking for suggestions / 16 |
| --- | ---: | ---: | ---: | ---: |
| Direct access only | 128 | 96 | 32 | 3 |
| [Frozen X Factor](https://github.com/nazeeh111/X-Factor/tree/45fef7e96c6bfeaa657dfe7e4381d8e22ce9542a) | 128 | 96 | 32 | 7 |
| [Automatic](https://github.com/nazeeh111/X-Factor/tree/365272caa105cb46c53207769400e7ef8b4eed5d) | 127 | 95 | 32 | 6 |
| [Browse](https://github.com/nazeeh111/X-Factor/tree/df5d4a9c214d8359f007d6eeb26484d3406d11a9) | 128 | 96 | 32 | 4 |
| [SoMem, offline BM25](https://github.com/Qi202/SoMem/tree/8846a91616e55c382e91c2887ab402b4cfd5c6f6) | 128 | 96 | 32 | 7 |
| [AutoMEM, offline fallback](https://github.com/CurryTang/memory-camera-ready/tree/6829a49f628e5c12398dd364dddf4f6f2877cc6b) | 128 | 96 | 32 | 7 |

This comparison isolates optional recommendations on a common desk. The direct arm returns no suggestions when asked. All arms can find records directly. The investigator decides how to proceed. The offline indexes represent specific components. A full service can behave differently. Every investigator ran in a separate context under the host's same model selection and default reasoning settings. The host gives no independently measured model version, hidden tokens, billed cost, human attention, or guarantee against pretraining or shared-host effects. No fresh investigator received a previous answer. Isolation relies on cooperation and the separate desk interface.

## Where the difference came from

For [question 35](review/evidence.json) both rankings began with the same wrong record, R54, then the right one, R57. Both investigators asked for one suggestion. The Browse investigator later recovered R57 by searching for three words and skipping the first match. In the Automatic window only 71 evidence tokens remained. The next requested record cost 81 and R57 cost 78. Applying the other ranking to either recorded command sequence leaves the delivered records unchanged in that pair. The [independent diagnostic](review/scoring/diagnostics.py) also replays smaller budgets. Fixed commands cannot predict how an investigator would react to a different answer.

**One launch needs two readings.** The host rejected one attempt to allocate a slot at its thread limit. The [capacity note](capacity.md) records the handling before unblinding. This was the 53rd assignment, slot `1f4e1dd35d1337e8`. The original observer stayed open for its first investigator. That investigator earned 8/8. Charging the refused allocation as a full failed assignment changes Automatic to 119/128 and 251.429 evidence tokens per credit. This flips the numerical preference rule. Keep the two analyses separate. Neither establishes a better ranking or a general advantage.

## Quality and cost

* The [author](commitment.sha256) and [second reader](reader.sha256) agreed on all 64 numbers and source sets. [Another reader](review/interpretations/REVIEW.md) found five implicit timing conventions. Requiring explicit time grids gives 118/128 versus 117/128 for Browse and Automatic. All seven pretrial alternative readings are reported. The sixteen repeated-objective requests require the note to disambiguate them.
* All 18 requests carrying a note ended up supported. Always abstaining would score 32/128 with no supported credit. A title inventory can help locate an answer. It cannot supply a valid cited finding. [Title-only and word-overlap controls](results.md#access-before-any-decision) measure availability separately. This bank is saturated. [The next design](../interference/protocol.md) controls the note cue and varies the literal search option.
* All 96 windows closed with matching acknowledgments. We compared the actual request, publication, reply and acknowledgment files to each completed observer log before archiving. We retained [one digest per completed observer](measurements/closed.json), [ordered receipts](measurements/runs.jsonl.gz) and [prelaunch instrument hashes](freeze.json). The replay reconstructs all 1,766 events. It treats calculator commands and outputs as data. No wrong or private result was delivered. The frozen reader omitted two receipt fields on 25 proposals. The common renderer resolves actual records independently before delivery.
* Total open time was 8,551.792 investigator seconds across overlapping windows. Calculator use was 5.252413 CPU seconds. The independent observer used 50.492916 CPU seconds. The [accounting](review/scoring/REVIEW.md#integrity-additional-costs-and-limits) includes the pilot, two builds, an extra public-only reconstruction and repeated external indexes. The [visible text measurements](visible.json) price transmitted text separately from charged records. The 47 suggestion requests, 1,063 literal searches and 375 explicit opens are observed choices. They do not isolate the causal effect of any operation.

## Cost of literal search on disk

We replayed all 1,063 search requests (317 distinct strings) against a fresh local archive of the 100 records, with 80 eligible. [Both implementations](literal.py) returned the same 1,267 matches with the same order and references. Checking every eligible receipt on each request took 85,040 checks and 61.27 or 83.92 CPU seconds. Filtering by words before reading current inputs took 1,267 checks and 16.22 or 18.06 CPU seconds. Each implementation ran once in each query order. In a separate launcher check a changed file removed its result and restoring the bytes brought it back.

[Timings](literal.json) include registration separately. Host load was high. These measurements cover the local reader inside a running process. They exclude repeated command startup, model costs and the time to make a decision. The experiment used a public bank after grading. It cannot estimate investigator success under the optimized command. To repeat with full Git history, use a new output path.

```sh
python3 -IBS evaluation/recall/application/literal.py "$(mktemp -d)/timings.json"
```

## Replay

From the repository root, use Python 3.10 or later with assertions enabled. The first three checks use the standard library, with no model calls, network access or execution of participant code.

```sh
A=evaluation/recall/application
python3 -IBS "$A/report.py"
python3 -IBS "$A/review/scoring/independent.py" | cmp - "$A/review/scoring/independent.json"
python3 -IBS "$A/review/scoring/diagnostics.py" | cmp - "$A/review/scoring/diagnostics.json"
```

The [independent arithmetic implementation](review/scoring/independent.py) sealed its result before comparing the original grader. The [prelaunch audit](review/instrument/initial.md) identified a broken-pipe credit error and a missing command receipt. The [repair tests](review/instrument/retest/REVIEW.md) exercise both faults, changed prices, late receipts, boundary values and malformed submissions. Run them on POSIX.

```sh
python3 -IBS "$A/controls.py"
python3 -IBS "$A/review/instrument/check_scoring.py"
python3 -IBS "$A/review/instrument/check_delivery.py"
python3 -IBS "$A/review/instrument/retest/retest.py"
```

With a full local Git history, the reviewed author checker and sufficient process time, reconstruct the pinned ledger results in a fresh directory. The public block rebuilds the catalog after removing private inputs and compares it to the first run. This is separate from rerunning an investigator.

```sh
work=$(mktemp -d)
for block in first public second
do
  python3 -IBS "$A/ledger.py" "$work" --block "$block"
done
python3 -IBS "$A/supply.py" "$work"
cp "$A/measurements/prices.json" "$A/measurements/external.json" "$work/"
python3 -IBS "$A/seal.py" "$work"
```

For optional repricing use a local environment with tiktoken 0.14.0 and the o200k_base encoding. Run `python3 -B "$A/tokens.py" "$A/measurements" --check` and `python3 -B "$A/visible.py"`. To reconstruct third-party proposals use the [pinned offline setup](../browse/README.md), then `external.py` with the same three source directories and `--compare "$A/measurements/external.json"`. The [frozen evidence desk](implementation.md) has no dependency on live services.
