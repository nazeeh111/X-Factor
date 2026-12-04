# Manuscript writing comparison

The [newer writer-choice comparison](writer-choice/README.md) holds the prior draft fixed and separates the evidence handoff from the section-writing prompt.

Each row compares one frozen results section per arm.

| Case | X Factor | PaperOrchestra |
| --- | ---: | ---: |
| Signed-pulse A | [12/12](drafts/xf-a.tex) | [12/12](drafts/po-a.tex) |
| Signed-pulse B | [12/12](drafts/xf-b.tex) | [11/12](drafts/po-b.tex) |
| Mpemba relaxation | [100/100](drafts/xf-physics.tex) | [100/100](drafts/po-physics.tex) |

- Release A. Both explain the observed rounding mechanism. X Factor summarizes the error metrics in one table. PaperOrchestra tabulates every trace total.
- Release B. Both give the corrected 6/8 versus 4/8 exact-match counts and explain the S01/S02 order restoration. PaperOrchestra leaves the retirement of A’s 8/8 result implicit, losing criterion 7.
- Three-state Mpemba relaxation. Both reach the ceiling on all 12 criteria. X Factor reports the Euler convergence check and gives specific literature locators. PaperOrchestra uses shorter prose and clearer transitions between the exact construction, historical reconstruction and scope.

The reviewers found zero material unsupported claims in the signed-pulse drafts and zero substantive scientific overclaims in the physics drafts. On physics, both present the exact Pearson crossing at $t=\tfrac12\log(3197/7)$, the separate numerical Lu–Raz KL crossing at $\Gamma t\simeq8.43172$, and the unresolved $0.400952$ versus $0.418$ turning-temperature discrepancy. The uniqueness argument uses the two decay modes and the quadratic distance. The numerical KL replay establishes the observed reversal for the printed parameters. The two rubrics use different scales, and the handful of drafts supports a case-level comparison. [Signed-pulse review](reviews/signed-pulse.md) · [Physics review](reviews/physics.md) · [Physics research replay](../field-research/three-state-relaxation/README.md)

## Protocol and evidence

Both arms began with the same frozen materials for each case. The seven text and metadata files covered the idea, outline, template, experiment log, citation map, author guidelines and an empty figure list. The eighth file supplied the build bibliography. The corrected case appended each arm’s own preceding draft after the same common log. The X Factor requests also included the manuscript handoff. The signed-pulse handoffs carried checker status, the verified statement and release-specific certificates whose numerical facts were in the common log. The physics request used the same seven material fields and added the scope, evidence status and statement from the X Factor export with its drafting instructions. Both physics drafts use the supplied article scaffold with its inline bibliography.

The historical X Factor requests used the original `original_objective` label, which could overstate coverage of a multipart brief. The current exporter labels a verified primary result by its checker statement. The six drafts here come from the original runs.

Each arm used one fresh GPT-6.2-Sol high author context per draft with a 180-second allowance. Native sessions received a single task relay of the ordered prompt components. Actual model token use and CPU time were unmeasured. The PaperOrchestra comparator executes the pinned upstream section writer, GPT request assembly and LaTeX extraction. A transport adapter relays its request and answer at the OpenAI SDK boundary. The comparison covers one section-writing stage given an outline and sources. PaperOrchestra’s literature, outline, figures and refinement stages are outside the experiment. [Pinned upstream section writer](https://github.com/google-research/paper-orchestra/blob/290527df7be696e772d2adff1ee257cfe2224bc5/methods/agents/section_writing_agent.py)

The reviewers scored anonymous LaTeX manuscripts before receiving the arm mapping. PaperOrchestra’s parsed drafts gained a final newline during normalization. For signed-pulse X Factor drafts, standalone provenance comments were blanked in their original line positions. The signed-pulse reviewer flagged exact overlap between the X Factor lead sentences and the verified checker statements as a possible indirect arm cue. The frozen grading records link each scored document to item-level decisions and the corresponding rubric. [Signed-pulse grades](reviews/signed-pulse.json) · [Physics grades](reviews/physics.json) · [Run and draft checksum receipts](receipts.json)

## Build and publication checks

**Standard TeX Live built all six original drafts.** Each PDF was two pages with all citations and references resolved. Three drafts had overfull lines. X Factor’s release A had one at 1.86 pt. In physics, X Factor had one at 13.72 pt and PaperOrchestra had one at 5.31 pt. [Hosted build log](https://github.com/nazeeh111/X-Factor/actions/runs/47231144296/job/144698247245) · [Build receipt and diagnostics](compile.json)

A separate offline Tectonic 0.17.0 check used cached resources. Its missing `plain.bst` left the Kahan citation unresolved in all four signed-pulse PDFs, and its missing `cmss10` font metric halted both physics builds. All six local previews resolved citations and references after temporary copies used the supplied Kahan entry inline or substituted a cached font for the transpose symbol.

The benchmark scaffolds leave author fields blank. The raw signed-pulse X Factor files also carry checker and disclosure notes in LaTeX comments. X Factor’s physics reference to the supplied checker needs a durable code and data citation. PaperOrchestra’s account can state more directly that the source of the turning-temperature discrepancy remains unresolved from the printed inputs. [Frozen publication notes](reviews/physics.md)

## Public replay

The public files contain the six normalized scientific manuscripts, the frozen rubrics and scores, the Kahan bibliography, and source and build fingerprints. The replay recreates both eight-trace pulse releases, verifies their frozen input hashes, recomputes the error metrics and checks that each release rejects the other release’s certificate. The physics derivation and numerical checks have a separate research replay. [Signed-pulse rubric](rubrics/signed-pulse.md) · [Physics rubric](rubrics/physics.json) · [Physics research replay](../field-research/three-state-relaxation/README.md)

Run from the repository root with Python 3.9 or newer.

```sh
python3 evaluation/manuscripts/replay.py
```

The command verifies all scored drafts, rubric totals and hosted outcomes. The three PaperOrchestra original build hashes are reproducible by removing one trailing newline from each normalized manuscript. X Factor’s physics manuscript matches its original hash directly. The two signed-pulse originals from X Factor carried provenance comments, so their original hashes are linked across the historical and hosted receipts.

The private historical replay reproduced the three PaperOrchestra SDK requests and parsed the saved responses through the pinned upstream stage. The public package records those fingerprints along with the original author input, request and response hashes. Checking the complete historical inputs, original transport bytes or model execution requires the private run evidence.

Use `--compile` with cached Tectonic resources to test the six public manuscripts. Supply a fresh path to `--render-dir` to retain the PDFs and logs for inspection.

```sh
python3 evaluation/manuscripts/replay.py --render-dir writing-preview
```

## New upstream writer input

The opt-in example creates a new four-trace synthetic writing packet and captures its request from the pinned PaperOrchestra section writer at the SDK boundary. The capture mode generates the request locally. It writes the new inputs and request to a fresh directory of your choice.

```sh
git clone https://github.com/google-research/paper-orchestra.git paper-orchestra
git -C paper-orchestra checkout --detach 290527df7be696e772d2adff1ee257cfe2224bc5
python3 evaluation/manuscripts/replay.py --upstream paper-orchestra \
  --new-case /tmp/x-factor-new-writer
```

To capture a request from your own figure-free inputs, run `run_section.py capture` with your input directory and a fresh output directory. The adapter accepts the same seven file names produced by the example, plus an optional `references.bib` for document builds. [Section writer adapter](run_section.py)
