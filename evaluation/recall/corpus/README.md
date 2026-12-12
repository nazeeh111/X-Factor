# Historical recall after interrupted scientific work

Keep this directory sealed until all compared versions are frozen. The only pre-release runs use mock responses. A high score shows that the program can retrieve a particular historical record. It gives no scientific, priority or deployment guarantee.

## Reproduce

Run inside this directory with Python 3.10+ and a POSIX environment. The first test uses only the bundled extracts. The second also verifies the original source bytes when this directory is staged under the repository's .validation directory. A different checkout of the public inputs can be passed instead of ../..

```sh
shasum -a 256 -c SHA256SUMS
python3 -B -S replay.py test
python3 -B -S replay.py test --sources ../..
```

After unsealing, run each trusted frozen checkout in a separate process, with a fresh output name. Use an offline environment with no credentials. The harness imports that checkout's xfactor module and invokes its executable research launcher only for encoding a reader's context note. It never runs a model, a peer verifier, a source solver or participant-provided code.

```sh
PYTHONHASHSEED=0 python3 -B -S replay.py run /path/to/checkout /path/to/new-results.json
```

## What is measured

The 53 separate questions include 26 single findings, 8 failed-candidate diagnostics, 4 withdrawals, 6 two-reference questions and 9 abstentions. Eleven have a short return note. Three file ordering variants change names, creation order and timestamps. Report the 53 unique questions separately from their 159 correlated observations. Compare the same question and order across versions.

- The first position gets credit for either requested item. Any, all and distinct reference counts use only the first three positions. A repeated lead receives credit once. On an abstention question only an empty list succeeds.
- Match the exact record path, one-based attempt, effective checker statement and recorded assumptions, with evidence status unresolved. A historical positive is allowed. For diagnostics and withdrawals require the correct kind, request ID, applicable recheck and no source attribution. Positive receipts, when supplied, must agree. A statement from an unverified response earns no credit.
- Count flags independently of recall, including promotion of evidence, a withdrawn claim repeated anywhere, a withdrawn locator presented as a finding, input drift, missing registration, private material and unchecked response text. Scan all positions for leakage. The text detector handles a complete case-folded statement with punctuation changes. It cannot recognize every paraphrase or fragment. Inspect anomalous rows by question number in questions.py.
- Results include counts by order, task and note, plus whole-packet byte lengths in compact UTF-8 JSON. Normalized sizes replace the changing temporary prefix with a fixed marker. Stable counts require success in every order. No aggregate score trades safety against accuracy or packet length.

## Simulation and controls

Each trial creates sibling state files in an empty temporary project. The reader calls xfactor.context once. Uncorrected readers use the minimal state in the public interface tests. Corrected readers use the native CLI in that empty project before peers are populated. The ledgers model saved history and rechecks, registered contents and their hashes, including a changed group alongside an unchanged one. Peer checker names refer to inert data files. There is no command to replay against these peers. File drift includes a byte-only change. The test does not exercise real interruption timing, ledger writing, full dependency graphs, verifier execution, model decisions or transfer to a different project.

The mock oracle reconstructs responses from disk, using only the expected locators to select records. A silent reader and deliberately damaged packets test the assessor independently. Controls include shifted ranks, duplicated results, wrong pointers, lost conditions, retired text hidden elsewhere and invalid receipts. The mock CLI confirms argument wiring only. No engine behavior was inspected to author the corpus.

## Attribution and arithmetic

The underlying data come from the following public X Factor inputs. sources.py pins each raw SHA-256 and extracts only the numeric data and input declarations into inputs.json. The questions, hypothetical ledger histories and scoring rules were written for this test.

- evaluation/replication/cases/R01.1.txt through R03.2.txt supply three paired original and corrected exercises on Laplacians, transit windows and FIR filters. The transit timing scenario is hypothetical, using the nominal separation credited there to Hawthorn et al.
- evaluation/confirmation/cases/R05.txt supplies the synthetic optical moments.
- evaluation/frontiers/scheduling/profile.json supplies the Ta32 tie histogram and swap positions. Arithmetic on this archived profile does not independently establish feasibility.
- evaluation/frontiers/physics/frozen/inputs.json supplies the literal Lu and Raz three-state protocol parameters, DOI 10.1073/pnas.1701264114.

witnesses.py independently checks all 41 compact witnesses with integers and rational arithmetic. It solves reduced systems, checks every relevant null window, evaluates trim endpoints by the Chebyshev recurrence, tests affine optical residuals, counts archived entries and compares barrier heights. Public interface references are CLI.md, docs/evidence.md and tests/test_prior_findings.py.
