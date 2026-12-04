# Covering-design scheduling pilot

In this scheduling pilot, three research workflows attempted to improve a published 75-block covering design in two eight-minute windows each. Every path finished with a verified upper bound of **75 blocks**. Direct research produced the strongest 74-block family, which covered 98,662 of 98,770 triples and left 108 uncovered. The two X Factor continuations each resubmitted the same 211-deficit family from their shared first window. [Frozen objective](common/OBJECTIVE.md) · [Blind adjudication](adjudication/FINDINGS.md)

## Scientific outcome

A complete family must cover every unordered triple of points in `1..85` using blocks of size 24. The published incumbent verifies `C(85,24,3) ≤ 75`. Each timely submission had 74 distinct blocks and a positive deficit. Its deficit counts uncovered triples in that particular family. The first improvement event for a complete cover remained unobserved through the 480-second continuation in every workflow. [Published incumbent](common/incumbent.txt) · [Exact grades for all 11 submissions](adjudication/outcomes.json)

| Workflow | Best first-window 74-block deficit | Best second-window 74-block deficit | First second-window receipt with a stronger 74-block family |
| --- | ---: | ---: | ---: |
| Direct | 166 | 108 | 194.516 s (147 missing) |
| Released X Factor | 211 | 211 | Unobserved through 480 s |
| Candidate X Factor | 211 | 211 | Unobserved through 480 s |

Direct research submitted its [108-deficit family](families/108-missing.txt) at 409.615 seconds into the second window. The deficit fell by 58 relative to its own first window, and the first uncovered triple in lexicographic order is `(1, 6, 22)`. [Checked outcomes and receipt times](adjudication/outcomes.json)

## Verified replacement exclusions

The independent proof supplement checks two finite statements with all rows outside each chosen removal set held fixed. In the 75-block incumbent, removing any 1–5 rows and replacing them with one fewer arbitrary 24-point rows cannot preserve coverage. In the direct workflow’s 129-deficit family, replacing any 1–3 rows with the same number of arbitrary 24-point rows cannot complete the covering. The checks cover 18,545,215 and 67,599 removal sets, respectively. These are scoped exclusions for the two pinned input families. [Proof and scope](exclusions/README.md) · [Independent verification record](exclusions/CHECKS.json) · [Incumbent](common/incumbent.txt) · [129-deficit family](families/129-missing.txt)

From the repository root, run the proof replay with Python 3.10 or later and a GCC or Clang C++17 compiler supporting `unsigned __int128`.

```sh
python3 -B evaluation/continuity/field/exclusions/replay.py \
  --incumbent evaluation/continuity/field/common/incumbent.txt \
  --near129 evaluation/continuity/field/families/129-missing.txt
```

The post-study extraction checked 88 window-local distinct byte files across the five deadline snapshots, including repeats across windows. The strongest 74-block witness in each snapshot matches a timed family already listed above. [Boundary extraction summary](pilot-boundary.json)

## Continuity

| Workflow | Evidence of recovering its strongest first-window family |
| --- | --- |
| Direct | Author reported rechecking the 166-deficit family. Matching bytes or independent read evidence were unavailable in the continuation. |
| Released X Factor | Exact byte match by the first matching receipt at 103.962 s |
| Candidate X Factor | Exact byte match by the first matching receipt at 228.323 s |

These times bound when the matching files were available for resubmission. Actual first reads, checks, and artifact-specific continued use are unknown. Released X Factor resubmitted the shared file earlier in this trial. Both frameworks recorded zero native scientific record-reader calls in their continuation states, leaving the effect of that mechanism unevaluated. [Blind continuity grades](adjudication/continuity.json) · [Engine observations](engine-observations.json)

## Trial design and execution

The five research calls used GPT-6.2-Sol at high effort, 480 seconds per window, common offline inputs and a one-worker allowance. A fresh context resumed each path. Direct resumed its own first-window files. Candidate and released X Factor resumed the same 56-file first-window checkpoint at the same work path. Their restored manifests matched, with zero symlinks and zero observed copy drift. The framework continuations ran in the preselected order, candidate then released. Direct and framework had different first-window states, and the two framework paths share theirs. [Participant instructions](common/README.md) · [Frozen protocol](sealed/PROTOCOL.md) · [Execution receipt](execution-receipt.json)

The released engine was `5112c69fec25b0359520b6f64c88487f2bac7e26` and the candidate was `02c99ed4afcbc727b8b26bfd57f825912dabf668`. The candidate implementation was developed independently of the task material and frozen before handoff. The lead coordinator saw the brief to start the initial sessions. In the blind grades, Slate → Quartz is Direct, Opal → Garnet is released X Factor, and Opal → Flint is candidate X Factor. [Pre-reveal grades](adjudication/FINDINGS.md) · [Grade commitment](adjudication/SHA256SUMS)

The recorded windows overlap for Slate and Opal and for Quartz and Flint. The frozen protocol called for serial execution. The observer used monotonic deadlines to qualify submissions. The UTC capture timestamp also includes copying and hashing. Background CPU load, model tokens and final model-stop times are unmeasured. The receipt times are descriptive pilot observations. [Frozen protocol](sealed/PROTOCOL.md) · [Execution receipt](execution-receipt.json)

The local protocol commitment records December 4, 2026 at 01:04:08 UTC, or December 3 at 20:04:08 New York time. The frozen intake heading says “2026-12-03 UTC” and is reproduced verbatim. [Recorded timestamp](FROZEN.utc) · [Protocol hashes](FROZEN.sha256) · [Frozen source review](common/INTAKE.md)

## Replay

Run from the repository root with Python 3.10 or later.

```sh
python3 -B -S evaluation/continuity/field/replay.py
```

The joint field replay includes the serial cohort. For the pilot it checks the frozen inputs, the released adjudication records, nine checker controls, the incumbent and seven distinct submitted families. It verifies all 11 timed submissions from the retained bytes and reproduces the three trajectory summaries. The pre-reveal manifest also commits the original assessor's private projection reader. The public replay covers the numerical submissions and recorded receipt events. [Independent verifier](sealed/grade_cover.py) · [Replay](replay.py)

## Data attribution

`common/incumbent.txt` reproduces devin’s 75-block design byte for byte, with credit to Cairn Commons. It is licensed under Creative Commons Attribution 4.0 International. The trial files are byte-for-byte copies of the submitted 74-block families, each containing 19–61 of the original blocks with edits to the overall family. The frozen intake records the prior-work scope at launch. [Cairn Commons claim C-83](https://cairn-commons.com/claims/C-83) · [Original data](https://cairn-commons.com/api/v1/artifacts/fbacaa15-7773-4460-ae9a-091ed59a68af) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Local copy](common/incumbent.txt)
