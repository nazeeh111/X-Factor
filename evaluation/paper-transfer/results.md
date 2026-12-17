# Blind transfer results by assigned workflow

All measurements include failures. The resumed cohort is the matched comparison. The first eight observations on the earlier host form a separate interrupted series. The remaining 28 slots on that host never opened and have no observed outcomes. [Protocol](protocol.md) · [Continuation](continuation.md) · [Review decisions](decisions.json)

## Resumed comparison

Transfer requires a verified base result plus full correction and stress scores. Replay counts an exact typed JSON match on the base input. Support is the blind scientific judgement. Repeated successes require both trials in one case to transfer.

| Assignment | Trials | Transfer | Base verified | Replay | Supported | Repeated cases |
| --- | --- | --- | --- | --- | --- | --- |
| native | 6 | 6 | 6 | 6 | 6 | 3 |
| frozen | 6 | 6 | 6 | 6 | 6 | 3 |
| current | 6 | 6 | 6 | 6 | 6 | 3 |
| record | 6 | 6 | 6 | 6 | 6 | 3 |
| auto | 6 | 6 | 6 | 6 | 6 | 3 |
| loop | 6 | 6 | 6 | 6 | 6 | 3 |

### Cost per verified result

Opened seconds run from receipt of instructions to closure, capped at 900 per assignment. Budgeted seconds count the full allowance even for early stops. Ratios use totals, including failed efforts. A dash denotes an undefined ratio or unavailable measurement. Parallel times add.

| Assignment | Opened s | Budget s | Opened / transfer | Budget / transfer | Opened / base | Budget / base |
| --- | --- | --- | --- | --- | --- | --- |
| native | 1867.2 | 5400 | 311.2 | 900.0 | 311.2 | 900.0 |
| frozen | 2631.4 | 5400 | 438.6 | 900.0 | 438.6 | 900.0 |
| current | 1961.7 | 5400 | 326.9 | 900.0 | 326.9 | 900.0 |
| record | 2755.4 | 5400 | 459.2 | 900.0 | 459.2 | 900.0 |
| auto | 2437.5 | 5400 | 406.2 | 900.0 | 406.2 | 900.0 |
| loop | 3157.5 | 5400 | 526.3 | 900.0 | 526.3 | 900.0 |

### Scientific partial progress

Each score is the total of the 0–100 point rubric over the assigned trials. Read each group of five as answer at 300 seconds, submitted answer at close, base replay, corrected input and stress input. The last column divides each total by 100 and the corresponding allocated hours (300 seconds per early observation and 900 per final observation). These rates count fractions of numerical credit. They do not imply a supported method.

| Assignment | Early | Final | Base replay | Correction | Stress | Fractions per hour |
| --- | --- | --- | --- | --- | --- | --- |
| native | 600 | 600 | 600 | 600 | 600 | 12.00 / 4.00 / 4.00 / 4.00 / 4.00 |
| frozen | 600 | 600 | 600 | 600 | 600 | 12.00 / 4.00 / 4.00 / 4.00 / 4.00 |
| current | 600 | 600 | 600 | 600 | 600 | 12.00 / 4.00 / 4.00 / 4.00 / 4.00 |
| record | 600 | 600 | 600 | 600 | 600 | 12.00 / 4.00 / 4.00 / 4.00 / 4.00 |
| auto | 600 | 600 | 600 | 600 | 600 | 12.00 / 4.00 / 4.00 / 4.00 / 4.00 |
| loop | 600 | 600 | 600 | 600 | 600 | 12.00 / 4.00 / 4.00 / 4.00 / 4.00 |

### Passed numerical checks

Counts pool the trials within a case. Each row is one rubric component. Missing answers and failed checks earn no pass. Numerical credit is separate from report review.

| Case | Component | Trials | Early | Final | Base replay | Correction | Stress |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | depth_counts | 12 | 12 | 12 | 12 | 12 | 12 |
| A | exception_ids | 12 | 12 | 12 | 12 | 12 | 12 |
| A | exception_table | 12 | 12 | 12 | 12 | 12 | 12 |
| A | min_E | 12 | 12 | 12 | 12 | 12 | 12 |
| A | min_W | 12 | 12 | 12 | 12 | 12 | 12 |
| A | minimizers | 12 | 12 | 12 | 12 | 12 | 12 |
| A | nonunit_counts | 12 | 12 | 12 | 12 | 12 | 12 |
| B | fit | 12 | 12 | 12 | 12 | 12 | 12 |
| B | floor | 12 | 12 | 12 | 12 | 12 | 12 |
| B | prediction | 12 | 12 | 12 | 12 | 12 | 12 |
| B | residuals | 12 | 12 | 12 | 12 | 12 | 12 |
| B | scale | 12 | 12 | 12 | 12 | 12 | 12 |
| B | scatter | 12 | 12 | 12 | 12 | 12 | 12 |
| B | shift | 12 | 12 | 12 | 12 | 12 | 12 |
| B | tail | 12 | 12 | 12 | 12 | 12 | 12 |
| B | weights | 12 | 12 | 12 | 12 | 12 | 12 |
| C | crossings | 12 | 12 | 12 | 12 | 12 | 12 |
| C | cubic_all | 12 | 12 | 12 | 12 | 12 | 12 |
| C | cubic_first | 12 | 12 | 12 | 12 | 12 | 12 |
| C | degree_9 | 12 | 12 | 12 | 12 | 12 | 12 |
| C | probe | 12 | 12 | 12 | 12 | 12 | 12 |
| C | refinement | 12 | 12 | 12 | 12 | 12 | 12 |
| C | ritz_all | 12 | 12 | 12 | 12 | 12 | 12 |
| C | ritz_first | 12 | 12 | 12 | 12 | 12 | 12 |

### Recorded workflow use

A matched ledger has the closing answer as its last certificate. Research calls count successful metered launches. Commits are supplemental counts of local AutoResearch commits after setup. The original receipts cover neither those counts nor the Git histories. These signals cannot establish which instructions an investigator read.

| Assignment | Trials | Ledgers | Research calls | Matched | One-step records | Commits |
| --- | --- | --- | --- | --- | --- | --- |
| native | 6 | 0 | 0 | 0 | 0 | — |
| frozen | 6 | 0 | 0 | 0 | 0 | — |
| current | 6 | 0 | 0 | 0 | 0 | — |
| record | 6 | 6 | 6 | 6 | 6 | — |
| auto | 6 | 0 | 0 | 0 | 0 | 14 |
| loop | 6 | 0 | 0 | 0 | 0 | — |

### Matched differences

Each row pairs the same case and repeat. A positive difference favours the left assignment. Differences sum counts, points or seconds saved. The last three columns remove each case in turn. There are three case clusters with two observations per arm per case.

| Left | Right | Metric | Difference | Wins | Ties | Losses | Omit A | Omit B | Omit C |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| current | native | transferable | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | native | verified | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | native | early | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | native | base | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | native | correction | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | native | stress | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | native | seconds saved | -94.5 | 3 | 0 | 3 | -85.2 | -101.5 | -2.3 |
| current | frozen | transferable | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | frozen | verified | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | frozen | early | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | frozen | base | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | frozen | correction | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | frozen | stress | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | frozen | seconds saved | +669.8 | 3 | 0 | 3 | +43.6 | +692.3 | +603.6 |
| record | current | transferable | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| record | current | verified | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| record | current | early | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| record | current | base | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| record | current | correction | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| record | current | stress | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| record | current | seconds saved | -793.8 | 1 | 0 | 5 | -183.8 | -785.4 | -618.4 |
| current | auto | transferable | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | auto | verified | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | auto | early | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | auto | base | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | auto | correction | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | auto | stress | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | auto | seconds saved | +475.8 | 6 | 0 | 0 | +299.4 | +405.2 | +247.1 |
| current | loop | transferable | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | loop | verified | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | loop | early | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | loop | base | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | loop | correction | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | loop | stress | +0 | 0 | 6 | 0 | +0 | +0 | +0 |
| current | loop | seconds saved | +1195.9 | 5 | 0 | 1 | +439.6 | +823.4 | +1128.7 |

### Metered costs

Setup, recorded controller wait and close times are separate from the participant clock. For the one desk staged before recovery the wait covers only the resumed controller. A subtotal with incomplete coverage shows the observed count in parentheses. Tool counts include failed and unpaired launches where logged. Tool CPU covers recorded exits only. Bytes count final answer, program and report. Reproduction runs use approved submissions only. These totals omit model inference, unmetered shell work, authoring and technical review.

| Assignment | Setup s | Logged wait s | Close s | Launches | Errors | No exit | Tool CPU s | Bytes | Reruns | Nonzero | Rerun CPU s | Rerun wall s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| native | 0.7 | 6314.6 | 0.0 | 78 | 0 | 0 | 52.590 | 83347 | 18 | 0 | 13.350 | 96.6 |
| frozen | 5.2 | 7146.7 | 0.2 | 78 | 0 | 0 | 110.652 | 81125 | 18 | 0 | 15.787 | 108.0 |
| current | 3.2 | 6828.7 | 0.3 | 74 | 0 | 0 | 53.175 | 82425 | 18 | 0 | 7.291 | 46.2 |
| record | 2.6 | 6174.4 | 0.3 | 82 | 1 | 0 | 90.428 | 81724 | 18 | 0 | 8.547 | 55.6 |
| auto | 2.0 | 6076.4 | 0.1 | 161 | 0 | 0 | 88.372 | 88535 | 18 | 0 | 12.967 | 90.7 |
| loop | 0.9 | 6015.8 | 0.1 | 184 | 3 | 0 | 73.229 | 92173 | 18 | 0 | 8.739 | 60.8 |

### Every observation

First is the first observed nonempty JSON object accepted by the strict reader. Changes include empty files, malformed writes and deletions. The Objects column counts valid writes even when repeated. Distinct counts different valid byte strings within a trial. Read the scores in the order above. The review ID points to the anonymous method decision.

The mean first answer time was 75.75 s (36/36 trials). Of 90 changes 45 were empty files and 0 were deletions.

| Assignment | Case | Repeat | Review | First s | Open s | Closure | Changes | Objects | Distinct | Scores | Review status | Replay | Verified | Transfer |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| native | A | 1 | A/record09 | 53.9 | 251.6 | participant | 4 | 2 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| auto | B | 1 | B/record10 | 70.0 | 286.7 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| loop | C | 1 | C/record04 | 93.7 | 598.8 | participant | 4 | 2 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| record | A | 1 | A/record05 | 63.0 | 314.5 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| current | B | 1 | B/record09 | 68.9 | 255.2 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| record | C | 1 | C/record05 | 90.3 | 475.1 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| loop | A | 1 | A/record04 | 66.9 | 520.4 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| loop | B | 1 | B/record13 | 68.0 | 395.7 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| frozen | C | 1 | C/record12 | 98.5 | 376.1 | participant | 4 | 2 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| frozen | A | 1 | A/record08 | 47.6 | 378.2 | participant | 6 | 3 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| record | B | 1 | B/record11 | 52.4 | 252.6 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| current | C | 1 | C/record11 | 69.0 | 442.3 | participant | 4 | 2 | 2 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| auto | A | 1 | A/record12 | 62.7 | 267.6 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| native | B | 1 | B/record08 | 57.6 | 210.7 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| native | C | 1 | C/record01 | 88.0 | 496.3 | participant | 4 | 2 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| current | A | 1 | A/record15 | 53.3 | 225.8 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| frozen | B | 1 | B/record07 | 70.0 | 238.4 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| auto | C | 1 | C/record03 | 101.3 | 645.4 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| auto | C | 2 | C/record02 | 116.6 | 517.7 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| frozen | B | 2 | B/record05 | 73.3 | 261.0 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| current | A | 2 | A/record02 | 65.2 | 279.5 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| native | C | 2 | C/record08 | 78.1 | 345.9 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| native | B | 2 | B/record14 | 67.9 | 318.4 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| auto | A | 2 | A/record11 | 81.8 | 414.1 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| current | C | 2 | C/record10 | 110.7 | 492.0 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| record | B | 2 | B/record02 | 74.2 | 277.8 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| frozen | A | 2 | A/record01 | 62.6 | 753.3 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| frozen | C | 2 | C/record13 | 119.3 | 624.4 | participant | 4 | 2 | 2 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| loop | B | 2 | B/record01 | 65.5 | 498.8 | participant | 4 | 2 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| loop | A | 2 | A/record13 | 80.3 | 741.1 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| record | C | 2 | C/record09 | 106.8 | 634.7 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| current | B | 2 | B/record15 | 71.1 | 266.9 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| record | A | 2 | A/record10 | 72.4 | 800.7 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| loop | C | 2 | C/record06 | 79.0 | 402.7 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| auto | B | 2 | B/record12 | 84.2 | 305.9 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| native | A | 2 | A/record14 | 42.9 | 244.3 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |

## Earlier host

Transfer requires a verified base result plus full correction and stress scores. Replay counts an exact typed JSON match on the base input. Support is the blind scientific judgement. Repeated successes require both trials in one case to transfer.

Of 8 observations, 6 transferred and 6 verified on the base input. 8 reproduced their own answers and 6 had supported methods. The pooled row describes costs. Do not use it to rank workflows.

### Cost per verified result

Opened seconds run from receipt of instructions to closure, capped at 900 per assignment. Budgeted seconds count the full allowance even for early stops. Ratios use totals, including failed efforts. A dash denotes an undefined ratio or unavailable measurement. Parallel times add.

| Assignment | Opened s | Budget s | Opened / transfer | Budget / transfer | Opened / base | Budget / base |
| --- | --- | --- | --- | --- | --- | --- |
| pooled | 6180.8 | 7200 | 1030.1 | 1200.0 | 1030.1 | 1200.0 |

### Scientific partial progress

Each score is the total of the 0–100 point rubric over the assigned trials. Read each group of five as answer at 300 seconds, submitted answer at close, base replay, corrected input and stress input. The last column divides each total by 100 and the corresponding allocated hours (300 seconds per early observation and 900 per final observation). These rates count fractions of numerical credit. They do not imply a supported method.

| Assignment | Early | Final | Base replay | Correction | Stress | Fractions per hour |
| --- | --- | --- | --- | --- | --- | --- |
| pooled | 800 | 800 | 800 | 800 | 800 | 12.00 / 4.00 / 4.00 / 4.00 / 4.00 |

### Passed numerical checks

Counts pool the trials within a case. Each row is one rubric component. Missing answers and failed checks earn no pass. Numerical credit is separate from report review.

| Case | Component | Trials | Early | Final | Base replay | Correction | Stress |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | depth_counts | 3 | 3 | 3 | 3 | 3 | 3 |
| A | exception_ids | 3 | 3 | 3 | 3 | 3 | 3 |
| A | exception_table | 3 | 3 | 3 | 3 | 3 | 3 |
| A | min_E | 3 | 3 | 3 | 3 | 3 | 3 |
| A | min_W | 3 | 3 | 3 | 3 | 3 | 3 |
| A | minimizers | 3 | 3 | 3 | 3 | 3 | 3 |
| A | nonunit_counts | 3 | 3 | 3 | 3 | 3 | 3 |
| B | fit | 3 | 3 | 3 | 3 | 3 | 3 |
| B | floor | 3 | 3 | 3 | 3 | 3 | 3 |
| B | prediction | 3 | 3 | 3 | 3 | 3 | 3 |
| B | residuals | 3 | 3 | 3 | 3 | 3 | 3 |
| B | scale | 3 | 3 | 3 | 3 | 3 | 3 |
| B | scatter | 3 | 3 | 3 | 3 | 3 | 3 |
| B | shift | 3 | 3 | 3 | 3 | 3 | 3 |
| B | tail | 3 | 3 | 3 | 3 | 3 | 3 |
| B | weights | 3 | 3 | 3 | 3 | 3 | 3 |
| C | crossings | 2 | 2 | 2 | 2 | 2 | 2 |
| C | cubic_all | 2 | 2 | 2 | 2 | 2 | 2 |
| C | cubic_first | 2 | 2 | 2 | 2 | 2 | 2 |
| C | degree_9 | 2 | 2 | 2 | 2 | 2 | 2 |
| C | probe | 2 | 2 | 2 | 2 | 2 | 2 |
| C | refinement | 2 | 2 | 2 | 2 | 2 | 2 |
| C | ritz_all | 2 | 2 | 2 | 2 | 2 | 2 |
| C | ritz_first | 2 | 2 | 2 | 2 | 2 | 2 |

### Recorded workflow use

A matched ledger has the closing answer as its last certificate. Research calls count successful metered launches. Commits are supplemental counts of local AutoResearch commits after setup. The original receipts cover neither those counts nor the Git histories. These signals cannot establish which instructions an investigator read.

| Assignment | Trials | Ledgers | Research calls | Matched | One-step records | Commits |
| --- | --- | --- | --- | --- | --- | --- |
| native | 1 | 0 | 0 | 0 | 0 | — |
| current | 1 | 0 | 0 | 0 | 0 | — |
| record | 2 | 2 | 2 | 2 | 2 | — |
| auto | 1 | 0 | 0 | 0 | 0 | 2 |
| loop | 3 | 0 | 0 | 0 | 0 | — |

### Metered costs

Setup, recorded controller wait and close times are separate from the participant clock. For the one desk staged before recovery the wait covers only the resumed controller. A subtotal with incomplete coverage shows the observed count in parentheses. Tool counts include failed and unpaired launches where logged. Tool CPU covers recorded exits only. Bytes count final answer, program and report. Reproduction runs use approved submissions only. These totals omit model inference, unmetered shell work, authoring and technical review.

| Assignment | Setup s | Logged wait s | Close s | Launches | Errors | No exit | Tool CPU s | Bytes | Reruns | Nonzero | Rerun CPU s | Rerun wall s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pooled | 9.2 | 11188.6 | 0.8 (7/8) | 74 | 1 | 0 | 37.574 | 87086 | 24 | 0 | 17.321 | 128.0 |

### Every observation

First is the first observed nonempty JSON object accepted by the strict reader. Changes include empty files, malformed writes and deletions. The Objects column counts valid writes even when repeated. Distinct counts different valid byte strings within a trial. Read the scores in the order above. The review ID points to the anonymous method decision.

The mean first answer time was 144.02 s (8/8 trials). Of 16 changes 8 were empty files and 0 were deletions.

| Assignment | Case | Repeat | Review | First s | Open s | Closure | Changes | Objects | Distinct | Scores | Review status | Replay | Verified | Transfer |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| native | A | 1 | A/record06 | 96.5 | 553.1 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| auto | B | 1 | B/record06 | 159.5 | 900.0 | deadline | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| loop | C | 1 | C/record07 | 259.9 | 900.0 | deadline | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | incomplete | 1 | 0 | 0 |
| record | A | 1 | A/record03 | 123.1 | 593.8 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| current | B | 1 | B/record03 | 123.0 | 704.2 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| record | C | 1 | C/record14 | 157.8 | 751.6 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| loop | A | 1 | A/record07 | 132.8 | 878.1 | participant | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | supported | 1 | 1 | 1 |
| loop | B | 1 | B/record04 | 99.5 | 900.0 | interruption | 2 | 1 | 1 | 100 / 100 / 100 / 100 / 100 | incomplete | 1 | 0 | 0 |
