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

## Reading the current claims

After the timing comparison, a [development test](readback-plan.md) asked how much information a researcher needs to **continue** a calculation. The impact summary locates trouble but omits the supported quantities. We tested four ways to deliver the findings, using the same three full replies in each field. A second run used the actual `--claims` option on the public parser to retest and read the final answer twice. The solver had to recover the supported quantities from this output alone before rebuilding blocked branches. All 60 corrected quantities matched. Each run kept all earlier receipts. [Measurement code](readback.py) · [Projection](projected.jsonl) · [Integrated reader](integrated.jsonl)

| Field | Full bytes | Remove whitespace | Current rows with receipts | Current claims | All correction tokens, default | All correction tokens, claims |
|---|---:|---:|---:|---:|---:|---:|
| Mathematics | 113,801 | 93,862 | 56,167 | 18,435 | 87,263 | 46,954 |
| Numerical science | 125,534 | 103,957 | 59,032 | 19,105 | 98,834 | 53,737 |
| Engineering | 107,785 | 89,348 | 62,931 | 20,641 | 74,503 | 36,805 |

The byte columns cover one retest and two final reads. The token columns include every returned repair packet, counted with o200k_base. The integrated run saved 35.3–38.7% of total returned bytes and 45.6–50.6% of tokens. This measures output size on familiar cases. It cannot establish a model performance gain. The renderer derives its answer from the same evidence checks, so a shorter reply need not be faster.

Use `--claims` to see only current claims, their status, assumptions, sources, progress metrics and prerequisite numbers. For every view, the original record remains available. Use a full trace for receipt validation, and `--impact` for missing evidence and affected premises.

## Counting costs

Each rotation changes the field and method order. One host restart left a single all-eligible slot with unknown cost. It stays a failure, with its [separate repeat](supplement.jsonl) excluded. Timings sum the recorded setup and correction regions, including child CPU time. Outer clocks in [the ledger](timing.jsonl) additionally include driver work such as temporary directory cleanup. Commands count calls to the parser in one process. Submitted bytes count proposal files and returned bytes count captured output. Storage includes the preserved original alongside a clean run. It measures logical run files, excluding the solver and inputs.

The three repeated measurements per field estimate run variability on a heavily shared host. The effective sample is three deliberately selected problems. Repeated layouts, stipulated data and a fixed calculation rule limit transfer. These timings cannot establish better model reasoning, research priority, human savings, billing or provider token usage. The o200k_base counts describe formatted diagnostics alone.

## Replay

Run these commands from a full Git checkout. The first grades the archived order, identities, failures, costs and expected digests. The second reconstructs the frozen runtime at `8047404` and executes the reviewer's independent checks. The third tests the current runtime, including the later fix.

```sh
python3 -IBS evaluation/repair/report.py
python3 -IBS evaluation/repair/frozen.py
python3 -IBS evaluation/repair/audit.py
python3 -IBS evaluation/repair/readback.py --check
python3 -IBS evaluation/repair/readback.py --native
```

The last two commands check the output measurements and reproduce the smaller read. Omit `--native` to repeat the original projections. For fresh token counts, add `--tokens` in an environment with tiktoken and the o200k_base data.

To generate new observations without overwriting the archive, use a new directory and run the original controller. The controls accept `--tokens` when run without Python isolation in an environment containing tiktoken and the o200k_base data. Fresh timing runs should have all 36 slots. The historical interruption is specific to the archived host.

```sh
work=$(mktemp -d)
python3 -IBS evaluation/repair/frozen.py --keep "$work/replay"
driver="$work/replay/bench/evaluation/repair/measure.py"
python3 -IBS "$driver" controls "$work/controls.jsonl"
python3 -IBS "$driver" timing "$work/timing.jsonl"
```
