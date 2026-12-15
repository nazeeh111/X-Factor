# Two corrections to the same conclusion

A result can stay numerically identical while its justification fails. In these [three finite investigations](cases/brief.md), correcting two inputs changed the evidence for 47 of 60 findings. Only 33 values changed. The task is to recover every supported quantity, including the ones that retain their original values. This is a test of evidence handling in X-HarnessBench.

**Selective retesting saved checks in all nine comparisons with rebuilding.** It required 159 verifier calls for the corrections, including 33 retests. A fresh calculation with the same ledger and checker needed 180. Both finished nine times. Selective retesting used less correction CPU time in six of nine pairs. The cumulative difference was 36.589 vs 43.219 CPU seconds. It also returned **more** data on every pair. In the engineering case the comparatively large unaffected branch makes reuse particularly valuable. Direct in-memory calculation by both solvers took 0.351 CPU seconds across the nine corrections. For a short calculation, the record can cost far more than the answer.

[Totals, paired differences and costs per verified result](results.md) · [Protocol](protocol.md) · [Interruption](interruption.md) · [Independent review of the experiment](assessment/review.md)

## What was blind

An [author](author.md) designed a cyclic packing problem, a pulsed thermal tile model and a mechanical display. Each has 20 quantities with explicit units and prerequisites. The [author's notes](cases/review.md) disclose selection for difficult interactions and a development failure. A [second investigator](reader.md) received the brief and raw data and wrote a [separate calculation](replication/review.md). The file lists were committed at `9c5d60c` and `0eeda9f` before comparison. The two programs agreed on every integer across four input combinations, 240 in all. A fresh reviewer checked 72 selected results with other algorithms, including the final decisions, and predicted the interruption outcomes without access to the timings. These were separate model sessions on the same service. Separation relies on recorded assignments and file commitments. The calculations do not constitute external peer review.

The [timed driver](experiment.py) calls a fixed proposer and a separate verifier. It reconstructs active claims using the public command interface. It checks the graph, exact result, preservation of the original history and stability on a second read. The [controls](controls.py) exercise 240 good and 3,584 bad verification requests. A joint edit, each edit order and a temporary outage give twelve sequences. All reached their independent final values.

## Which information mattered

Before retesting the two edits, the compact view named all 15 direct changes and 76 invalidated incoming links. The full trace showed nine direct changes inline. The reviewer recovered **all 15** by joining the file names and old digests. The advantage was the cost of reading the answer. With identical formatting the smaller view used 8,794 vs 81,680 bytes. It passed the registered 50% gate. Use [`--impact`](../../CLI.md) when checking the scope of a correction. Keep the full trace when you need the actual claims, assumptions and sources.

The timed implementation could not distinguish an unreadable file from one with new contents in its compact output. The outage control could miss an exchange of two verdicts. A [subsequent audit](audit.py) now requires the precise missing files, current set and intermediate verdicts, and checks each input digest and all 104 dependency pins after recovery. It challenges swapped verdicts and altered pins and resumes an outstanding request after a verifier exits with code 75. All three [later checks](audit.jsonl) passed. This revision adds `unavailable_inputs` to the optional summary. None of the earlier measurements is replaced.

## Counting costs

Each rotation changes the field and method order. One host restart left a single all-eligible slot with unknown cost. It stays a failure, with its [separate repeat](supplement.jsonl) excluded. Timings sum the recorded setup and correction regions, including child CPU time. Outer clocks in [the ledger](timing.jsonl) additionally include driver work such as temporary directory cleanup. Commands count calls to the parser in one process. Submitted bytes count proposal files and returned bytes count captured output. Storage includes the preserved original alongside a clean run. It measures logical run files, excluding the solver and inputs.

The three repeated measurements per field estimate run variability on a heavily shared host. The effective sample is three deliberately selected problems. Repeated layouts, stipulated data and a fixed calculation rule limit transfer. These timings cannot establish better model reasoning, research priority, human savings, billing or provider token usage. The o200k_base counts describe formatted diagnostics alone.

## Replay

Run these commands from a full Git checkout. The first grades the archived order, identities, failures, costs and expected digests. The second reconstructs the frozen runtime at `8047404` and executes the reviewer's independent checks. The third tests the current runtime, including the later fix.

```sh
python3 -IBS evaluation/repair/report.py
python3 -IBS evaluation/repair/frozen.py
python3 -IBS evaluation/repair/audit.py
```

To generate new observations without overwriting the archive, use a new directory and run the original controller. The controls accept `--tokens` when run without Python isolation in an environment containing tiktoken and the o200k_base data. Fresh timing runs should have all 36 slots. The historical interruption is specific to the archived host.

```sh
work=$(mktemp -d)
python3 -IBS evaluation/repair/frozen.py --keep "$work/replay"
driver="$work/replay/bench/evaluation/repair/measure.py"
python3 -IBS "$driver" controls "$work/controls.jsonl"
python3 -IBS "$driver" timing "$work/timing.jsonl"
```
