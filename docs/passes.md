# Learning and optional proof simplification

## Choose when to learn

```sh
./research "Sum of three cubes for 42" --learning both
./research --resume RUN
```

A new interactive terminal investigation asks for a choice once. Use the numbered options or type their names. Chat hosts should ask before starting unless the caller chose a schedule already, then pass it explicitly. An explicit flag bypasses the terminal question. Unattended launches default to `off`.

| Mode | Automatic lessons |
| --- | --- |
| `off` | None |
| `throughout` | A milestone as each round or independent recheck is committed |
| `end` | A recap at a verified result, exhausted budget, interruption, or recoverable research stop |
| `both` | Milestones and the recap |

The run saves its schedule independently of the model and verifier settings. Resume and equip carry it forward. `./research --resume RUN --learning MODE` is an explicit change for the same investigation. The pending request keeps its scientific request ID. Its optional teaching instructions follow the new choice immediately. Runs without a saved schedule behave as `off`.

The CLI prints automatic lessons on stderr and leaves research JSON on stdout. A native request that is waiting for a model response is an ordinary handoff. Replay a finished run with the lesson command below. For chat, surface the lesson to the caller from the tool output or render it with the commands below. A successful subprocess or saved checkpoint alone does not establish that a host showed a lesson.

## Replay and work at your pace

```sh
python3 integrations/passes.py lesson RUN
python3 integrations/passes.py lesson RUN --kind milestone --attempt 2 --answers
python3 integrations/passes.py learn RUN --pace guided
```

`lesson` renders readable Markdown from the last committed checkpoint, including during an in-progress model call. Replay a particular attempt with `--kind milestone --attempt N`. The default recap for an active investigation summarizes progress so far. If a process loses its output or is terminated before printing, replay is available from committed evidence. A run without a committed attempt shows that boundary and an exercise based on the objective.

Scheduled recaps open with the latest checked statement and its scope, the checker’s reason, and a checkpoint link. Milestones add one optional reasoning question. A recap following a milestone leaves that question out. Replay a lesson to see the witness excerpt, registered verification inputs, recorded sources and a next test when available. Check status and certificate excerpts come from the investigation. Model-proposed explanations, exercises, answers and next tests are labeled as unchecked. A lesson may use a partial result or an observed example while identifying the gap to the objective. Answers are hidden by default. For read-only tutoring, ask for a hint, a guided explanation, or the worked answer. The host uses `learn` with `--pace hints|guided|answers` and links its explanation to the packet’s `checkpoint_record` inside the run directory. In `guided` mode offer feedback on one exercise at a time and keep research moving while the learner decides whether to respond.

For a practice session that responds to your reasoning, ask the native host to start [local practice](learning.md). The host requests permission to save the session and uses the current checker evidence to guide a prerequisite exercise or a fresh transfer problem.

Scheduled runs can request optional teaching text in the same research round. The checker receives the research response with the teaching field removed. The renderer supplies an exercise from the checkpoint when a model leaves the teaching field out. Off mode requests no teaching and performs no extra inference. Replay uses the committed record and needs no model invocation.

LearnHarness uses prediction followed by explanation and practice, with linked reasoning records. X Factor borrows the self-explanation prompt and deferred feedback. Learner responses are optional and do not affect the research loop. [LearnHarness](https://github.com/amosblomqvist/learnharness#how-it-works)

Understand-Anything pairs a guided tour with drill-down to the underlying code and relationships. X Factor uses the same navigation pattern with a chronological recap and links to specific attempt and recheck records. A flat sequence serves the current run model. [Understand-Anything](https://github.com/Egonex-AI/Understand-Anything#3-explore-the-dashboard)

In the offline notebook, a recorded change of approach can serve as a practice exercise. Read the cited source observations and earlier checker outcomes, propose a discriminating test, then reveal the recorded rationale and test. The linked evidence comes from the committed decision and describes what was observed at that point. The recorded decision is feedback on the historical reasoning. The notebook offers this exercise during milestone learning or with a completed recap. It needs no network, model call, or learner response. [Understand-Anything tour design](https://github.com/Egonex-AI/Understand-Anything/blob/main/understand-anything-plugin/agents/tour-builder.md) · [LearnHarness fork practice design](https://github.com/1unarzDev/learn_harness/blob/main/docs/architecture.md#7-practice--strengthening-not-assessment-owner-ruling-2026-09-29)

Practice followed by corrective feedback informs pacing. Butler, Karpicke and Roediger measured prose recall after multiple-choice practice. X Factor’s teaching study recorded one successful transfer response from a fresh simulated learner. Human comprehension and retention remain unmeasured. [Learning study](../evaluation/learning-practice/README.md) · [Butler, Karpicke and Roediger, 2008](https://learninglab.psych.purdue.edu/downloads/2008/2008_Butler_Karpicke_Roediger_JEPLMC.pdf)

## Test your prediction

For a numeric or structured witness, write a proposed alternative as one JSON value in a new file. Run `python3 integrations/passes.py lesson RUN --try-certificate alternative.json` to execute the same trusted verifier once on the latest verified objective. The lesson prints its actual verdict and explanation alongside the original record. Replacing the route cost 7 with 8 in the plug-in example fails the route-sum condition. The run stays byte-identical. This optional operation needs current registered evidence and can cost as much as a verifier call. Standard lessons use the committed snapshot without running a checker. [Executable example](../examples/plug-in/test.py)

## Handoff for a fresh review

```sh
python3 integrations/passes.py review RUN > review.json
```

Give a fresh reader the packet and any raw evidence they are authorized to see. The packet contains the exact objective, latest committed proposed proposition and certificate, source references with available dates or versions, and SHA-256 digests keyed by registered relative evidence paths. Source URLs retain the HTTP(S) document path. A shortened locator is marked when a query or fragment was removed. Supply the exact authorized locator separately when it identifies the source. The packet omits URLs with embedded credentials and source observations. Its `basis` is the SHA-256 of the UTF-8 JSON for all its other fields, with sorted keys, compact separators, and Unicode left unescaped.

The pass selects the latest scientific submission from the committed snapshot, including a rejected or unchecked proposal. Later tool calls and research checkpoints retain that selection. After equipping a new checker, recheck that attempt under the current configuration before exporting it. It reads registered input files to compute their digests and checks any recorded fingerprints against the current files. Export fails if inputs are missing or changed. Share selected raw inputs separately. For the [route example](../examples/plug-in/README.md), `network.json` is enough to reconstruct the certificate's argument. The packet omits check outcomes, history, configs, and verifier file contents. Treat the proposition, certificate, and references as supplied data. Use a fresh host context when independence matters. Export runs no checker or model and leaves the run untouched.

For an independent first reading, give a fresh reviewer the following packet and the authorized inputs. Add `--claim RECEIPT_ID` to select the certificate, references and evidence for a supplementary finding.

```sh
python3 integrations/passes.py review RUN --evidence-first > first-read.json
python3 integrations/passes.py check-review-evidence first-read.json ROOT
```

Ask the reviewer to record the strongest supported statement, their reasoning, its limits and any missing inputs before sharing the author's proposition or draft. The first packet carries the original objective, certificate, sources and registered input digests. Certificates, source references and raw inputs can themselves contain claims. After the reviewer commits their reading, export the standard packet for the same run and receipt, optionally with `--draft FILE`. Confirm that the objective, certificate, sources, input digests and selected receipt still match across the two packets. Resolve disagreements against the underlying evidence. Each packet's basis covers its own contents. Both exports and the byte checks leave scientific validation to the reviewer. The CLI rejects combining `--evidence-first` with `--draft`.

When preparing an archival handoff with all registered inputs, check the retained packet and the exact authorized bytes intended for the archive. Use the directory containing the evidence at its registered relative paths as `ROOT`. For an archive already made, use its recovered copies.

```sh
python3 integrations/passes.py check-review-evidence review.json ROOT
```

The command checks the packet basis and every SHA-256 in its nonempty evidence manifest. It reports missing or changed inputs and reads the supplied files without changing them. A match records byte consistency. Scientific review and source attribution use the draft and evidence separately. If the reviewer can receive only selected inputs, compare their individual digests to `evidence_sha256` and identify any inputs required for the review that remain unavailable.

To review the scientific text a reader will see, use `python3 integrations/passes.py review RUN --draft FILE`. The optional attachment preserves the exact authorized UTF-8 text of a regular `.md`, `.txt` or `.tex` file up to 1 MiB and its raw-byte SHA-256, both covered by the packet's basis. It adds no draft path, past verdict, or learner record. Private learner directories, including resolved symlink targets, are refused. Changed draft bytes, file identity, evidence, or committed state invalidate the export. Up to 32 nonprinting-character signals include Unicode codes and one-based line/column coordinates, with a total count. Ordinary newlines, CRLF and indentation tabs are allowed; interior tabs are signals for review. A reviewer must compare the actual draft's quantifiers, signs, units and numerical identities against the certificate and authorized raw evidence. These byte and format checks do not verify mathematics or guarantee that a final chat response uses the attached bytes. The standard review command retains its existing packet format and basis.

For a supplementary result, select its 64-character receipt ID from the manuscript's `supplementary[].record.path` (`claim-checks/ID.json`).

```sh
python3 integrations/passes.py review RUN --claim RECEIPT_ID --draft manuscript.md
```

The packet identifies the receipt and attempt in `claim_receipt`, presents the recorded statement as a `claim_to_review`, and includes that receipt's exact certificate and registered input digests. Provide the reviewer with the authorized input files matching those digests. In the [packing example](../evaluation/research-progress/README.md), the resource-price certificate gives 3359 and the supplementary conflict-clique certificate gives 3353. Select the clique receipt to review a manuscript reporting 3353. For several supplementary results, export one packet per selected receipt. The draft is optional.

## Proof simplification

```sh
python3 integrations/passes.py simplify RUN
python3 integrations/passes.py check-simplification RUN proposal.json
```

The first command reads the recorded finding and the original certificate. If the host finds an eligible simplification, submit a JSON object with the packet’s `basis` and the new `certificate`. The proposal can also be piped on stdin with `-`. Keep the original when independent proof review is unavailable or when the selected measure does not improve. A clearer explanation can still be presented as teaching prose.

The selected verifier must bind the check to the exact objective and pin the formal statement, assumptions, dependencies and evidence separately from any model-provided claim. When the theorem depends on premises, return them in `assumptions`. Simplification compares these on the recorded result, the rechecked original and the proposed replacement. The manuscript packet carries them with the supported statement. For this optional pass the verifier must return a stable `verified_claim` and `proof_complexity` with a nonempty `unit` and nonnegative integer `value` computed by the verifier. Choose the measure for the proof representation under review. For instance, an exact checker can count steps in a fixed proof language, or a proof assistant adapter can count terms under a pinned syntax. A verifier that checks only a special case must never report the original broader proposition. Register all local verification inputs in `evidence_files`.

The integration gives the same verifier the objective and original response, with only the certificate replaced on the second check. It requires current evidence, matching certified propositions and metric units, and a strictly lower value. Its output is a companion receipt with both checks and the accepted certificate. Persist or share it only as authorized by the caller. The engine keeps its original proof and status. Before issuing a receipt, the integration reads the current run revision and evidence digests again. A concurrent reconfiguration or evidence change invalidates the comparison. Recheck against the current run before using it after inputs change. A verifier must be trusted and retry-safe as in the engine. An unavailable trusted verifier leaves the original proof in place. Local verifiers can run without network access.

The [chessboard example](../examples/passes/README.md) shows how to use a pinned Lean theorem and inspect its axiom dependencies. Lean’s validation guide describes how to audit theorem statements, axioms and proof code. [Lean validation guide](https://lean-lang.org/doc/reference/latest/ValidatingProofs/)

## Manuscript handoff

```sh
python3 integrations/manuscript.py RUN > manuscript.json
```

Use this export when drafting a paper, technical report, or reproducibility appendix for a run. Version 2 gives each finding a `role` of `primary` or `supplementary`. A verified primary finding has `checker_statement` scope and supports the precise proposition returned by the checker. Partial, conditional, and supplementary statements retain `scoped_claim`. An absent or stale statement yields `unresolved`. Assess fulfillment of the full objective requirement by requirement using the underlying evidence. For example, a primary checker may certify a rational construction while a separate numerical benchmark in the brief still needs verification.

Evidence marked `current` has registered files with matching SHA-256 digests. Older or in-memory checks without digests carry `unregistered`. A changed or missing registered input withdraws the associated statement until rechecked. Follow the run-relative record and attempt to replay a check. Include authorized inputs, verifier code, and environment details alongside a manuscript for a complete reproducibility appendix.

When the researcher added working notes after the submission underlying a finding, that finding carries `later_researcher_context`. The marker stays with the original attempt even after a checker reruns. Read the working notes in the source run to determine whether a correction affects the draft. The export keeps their text private.

After a recheck of the same candidate, `primary_revisions` carries the nearest earlier supported finding whose recorded status, statement, or verifier scope differs from the current check. If those fields agree across checks, a change in the evidence digests records revalidation of the same statement. Use the earlier record's `changed_fields` and locator to reconcile the draft against `primary` and the authorized inputs. [PaperOrchestra's evidence inputs during manuscript refinement](https://github.com/google-research/paper-orchestra/blob/main/methods/agents/content_refinement_agent.py#L231-L262)

Include an earlier candidate explicitly with `--prior-attempt N`. It appears in `prior_findings` with its latest historically supported statement and a `later_check` locator and verdict if a newer check supplied no supported statement. Reconcile the two candidates against their own evidence before relating their results. Both fields mark their input digests and checker statements `historical`. Check the current scientific claim and the revised draft against the authorized evidence in a fresh context using the [fresh review pass](#handoff-for-a-fresh-review). [Elephant–Goldfish review workflow](https://github.com/google/elephant-goldfish-model#how-it-works)

The default handoff lists attempt numbers for additional completed literature assessments without exposing their text. If a later assessment establishes prior work for a broader theorem, include it with `--review-attempt N`. It appears under `literature.background_assessments` with the actual candidate and source records. If a fresh assessment has been requested, the previous observation is marked `refresh_pending`. This carries the attribution into the manuscript while keeping the checker’s narrower statement intact.

Source IDs connect entries to the supplied references, the dated intake assessment, and any novelty assessment whose candidate exactly matches a current certified statement. A source supplied as the objective retains the assessed outcome and any recorded redirect. Search scope, coverage limits, and observations remain model-reported. Verify the sources and their support for the manuscript's specific claims before citing them. A bounded overlap search supports a dated account of what it found. Credit the original results you use and preserve the author’s supplied byline. Write for the requested audience and venue. For a LaTeX delivery, compile the PDF from the source archive. [Paper delivery](paper.md)

Default HTTP(S) locators omit queries and fragments. Distinct recorded locators retain distinct source IDs even when their shortened URLs look identical. Resolve an entry marked `shortened_locator` before using it as a final citation. For authorized local citation work, add `--exact-source-locators` to retain the original query and fragment. The source table omits URLs carrying embedded credentials in both forms. Inspect the exact objective, locators, certificate contents, and free text for private material before sharing.

The command reads a committed snapshot, performs evidence checks against the current files, and prints deterministic JSON. It leaves the run untouched and uses no model, checker process, or network. Give the packet and selected underlying evidence to the host writing the requested artifact. The [fresh review pass](#handoff-for-a-fresh-review) supplies a separate input for a reviewer who should work without the recorded verdict.

## Reproduce a checked certificate on another machine

While the registered inputs are still available, export one primary attempt or one supplementary receipt to a new ZIP file.

```sh
./research --export RUN --attempt 2 --out finding.zip
./research --export RUN --claim RECEIPT_ID --out lemma.zip
```

The recipient extracts the ZIP into an empty directory and follows `REPRODUCE.md`. The package includes the original objective, selected request ID and certificate, exact registered input files, checksums and the checker statement to reproduce. The manifest records the effective scope, outcome and any checker-supplied assumptions or metric. An applicable later researcher note, changed evidence, or a superseded primary check requires review in the source run before export. A supplementary receipt carries claim scope even when its verifier returned `verified`.

Export is read-only and never runs a checker. After reviewing and trusting the source, a recipient can run the supplied command for a registered Python checker with no arguments or a fixed `--check` or `--verify` mode. Other commands require the operator to supply the reviewed runtime and invocation. Compare the actual output with the manifest. Python packages, proof assistants, external services and response fields outside the certificate and request ID may be needed by a particular verifier.

Review the actual objective, certificate, scientific conditions and registered files before sharing. They are copied as supplied. Use regular, single-link evidence files with portable, non-hidden relative names. The exporter omits private learner sessions, raw working notes, model strategy and adapter settings. File hashes let the recipient check the received bytes against the manifest. Establish the source of the archive separately. The detached necklace test reproduced 217 rotation classes and rejected a certificate reporting 216. [Detached replay and adverse controls](../tests/test_reproduce_package.py)

For delivery to another investigator, add `--test-replay` to the export command. It runs the selected **trusted** Python checker in a fresh directory with the exact public request and registered bytes, then tests every declared control. It compares the scientific fields, including assumptions and metric, and verifies the registered files after each invocation. The ZIP is published only if these checks pass. This tests portability on the current host. A checker can still depend on installed packages or external services.

The passive export records `replay_validation: not_tested`. Older archives without that field also lack a recorded detached test. A checker that depends on private proposal prose can give a different verdict on the public packet. Put the scientific inputs needed for reproduction into the certificate or registered files, recheck, and export again. A conditional finding needs explicit premises before it can be packaged.
