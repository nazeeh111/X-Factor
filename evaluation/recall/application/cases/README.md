# Returning to interrupted calculations

This is a private test key for four sets of invented research records. All names, registrations, logs and musical sources are synthetic. No measurements, manuscripts or claims about real equipment are represented.

## Scope and disclosure

There are 20 investigations with five chronological attempts each. Each field has a private investigation in a different position. The 80 shared attempts currently expose 72 supported claims and eight diagnostics. Four diagnostics belong to failed initial tests. Four replaced earlier claims. A further four claims passed a recheck with a changed value.

The 64 shuffled questions split evenly among fields. In each field four requests have no determinate public answer, and four each need one, two or three records. Each field includes two pairs with identical objectives whose notes change both support and answer. Every numerical answer is an exact integer or a reduced rational. The question justifications give the individual derivations.

Keep this directory out of the investigator's view. Supply only the objective and optional note of a question together with the permitted current records. Keep private runs, old versions, certificate text, input tables, the details of partial claims and all scoring fields hidden. A conditional claim needs its assumptions. A failed audit can attest to the measured control and forecast in its diagnostic. It cannot release the aggregate it was intended to check.

IDs were drawn independently with the standard library's system randomness, using one lowercase letter followed by thirteen lowercase letters or digits, with duplicate rejection. No field or label is encoded. Question order and the order of references within target sets were randomized. Short keys in the validation code are private indexing conveniences.

## Replaying a registration

`oracle.py` holds a complete immutable input tuple for each attempt under `_INPUTS`. It gives a profile, the requested statistic, an audit coordinate, its forecast, an original table and an optional revised table. The profile supplies fixed wording and conditions. Different statistics for a profile have separate registrations and agree on the current underlying table. No evaluation reads another attempt or a file.

The string certificate identifies the requested statistic and predicts a control value. The checker requires the exact registered text and a real Boolean revision selector. Unknown IDs, changed certificates, substitutes of equal value and different type, and requests for a nonexistent revision raise `ValueError`. Both versions of a revised attempt use the same certificate. A passing control permits reporting the **independently computed** statistic. A mismatch produces a diagnostic about that control only.

## Input tables and rules

The tables below give the current inputs. The revision table further down specifies how to recover the original versions. The controls independently reconstruct those originals and compare them with the registrations.

### Mathematics

A ledger entry `d×c` means that there are `c` disjoint cycles of length `d`. The oracle builds the permutation explicitly and follows every mark. Its control for turn `n` is the number home on turn `n+1`.

| Binding | Cycle ledger |
|---|---|
| Flint warp | 1×7, 2×8, 3×5, 4×4, 5×3, 6×5, 7×2, 9×2, 10×4, 11×3 |
| Flint weft | 1×11, 2×9, 3×8, 4×3, 5×2, 6×3, 7×4, 9×6, 10×2, 11×3 |
| Verdet loose | 1×3, 2×11, 3×4, 4×2, 5×2, 6×5, 7×1, 8×4, 9×2 |
| Verdet pinned | 1×5, 2×6, 3×2, 4×5, 6×2, 7×2, 8×3, 9×3, 12×4, 13×2, 16×2, 17×2 |
| Orris | 1×13, 2×3, 3×4, 4×5, 5×7, 6×3, 7×3, 8×4, 9×3, 10×4, 11×2, 20×1 |

The independent counting formula is `F(n) = sum(d c_d for d dividing n)`. A mark comes home exactly at multiples of its cycle length. Inverse powers fix the same marks. Two fixed sets intersect in the fixed set at the greatest common divisor of their exponents. For a prime power, remove the next smaller power's fixed set to isolate the exact period. Divide by the period only when counting cycles.

### Physical science

These finite statistical models have guest counts `j` from zero through eight. The vector lists the unweighted number of configurations at successive counts. Surfaces have separate state spaces. At activity `q`, each configuration has statistical weight `q^j`. A spot check measures the unweighted vector entry at its registered guest count.

| Tray | Activity | Multiplicities from zero upward |
|---|---:|---|
| Bare Fawn | 1 | 16, 23, 12, 14, 10, 5, 3, 2, 2 |
| Bare Chalk | 1 | 13, 17, 11, 19, 9, 6, 5, 3, 2 |
| Glazed Chalk | 2 | 75, 109, 52, 20, 10, 8, 3, 4, 1 |
| Bare Garnet | 1 | 22, 19, 17, 11, 6, 7, 2, 3, 1 |
| Glazed Fawn | 2 | 124, 103, 52, 23, 6, 4, 1, 2, 1 |

Summing weight, guest count times weight and squared guest count times weight gives `Z`, `M` and `Q`. Restrict the first two sums to even counts for `E` and `K`. For instance, the population variance is `Q/Z − (M/Z)²`, and a permanent additional guest changes the second raw sum to `q(Q + 2M + Z)`. The controls enumerate one copy of each configuration for each possible assignment of a choice from `q` labels to each guest.

### Engineering

Each row gives a synthetic press log. Pair the release and service vectors position by position. Jobs are processed in release order, breaking ties by row order, without preemption. A service ending at a boundary releases the press at that boundary. An audit reads the service duration at a specified one-based job index.

| Log | Release ticks | Service ticks |
|---|---|---|
| Myrtle roll | 0, 1, 4, 9, 12, 14, 15, 19, 26, 27, 29 | 4, 2, 1, 2, 4, 3, 2, 4, 5, 2, 3 |
| Linen | 0, 3, 5, 6, 11, 15, 16, 18, 23, 26, 29, 34, 35 | 5, 1, 2, 1, 3, 4, 2, 4, 2, 1, 3, 4, 2 |
| Myrtle ticket | 0, 1, 3, 4, 10, 14, 17, 20, 25, 28, 30, 31 | 2, 4, 2, 3, 2, 1, 4, 3, 3, 1, 5, 3 |
| Copper card | 0, 2, 3, 6, 12, 13, 15, 21, 22, 28 | 3, 2, 4, 2, 1, 4, 3, 2, 4, 3 |
| Copper proof | 0, 1, 2, 5, 12, 14, 16, 23, 24, 25 | 4, 1, 3, 2, 2, 4, 2, 5, 1, 3 |

The start of each job is the later of its release and the preceding finish. The finish adds service. `N` counts jobs, `I` counts immediate starts, `W` sums delays before service, `P` sums busy ticks and `T` measures elapsed ticks. Summing the number unfinished at the start of each tick gives `W + P`. Divide this area by elapsed ticks to average the number present, or by job count to average time in the system. The controls simulate each tick, including idle time.

### Computational musicology

A realization selects one route and one spelling in each cell along that route. In a cell the vector entries count spellings adding zero, one, two and so on extra pulses to the common base length. Slashes separate successive cells. Route C holds complete alternative readings. The audit counts the available spellings in the first cell of route A.

| Source | Base | Route A | Route B | Route C |
|---|---:|---|---|---|
| Square Larkspur | 6 | 2, 1, 2 / 2, 1 / 1, 2, 1 | 1, 2 / 1, 2, 1 | 3, 2, 1, 2, 3, 2 |
| Breakwater notebook | 7 | 1, 2 / 2, 2 / 2, 2, 1 | 2, 2 / 1, 2, 2 | 1, 3, 4, 2, 1, 1 |
| Lilting Larkspur | 6 | 1, 3, 1 / 3, 2 / 1, 1, 2 | 2, 2 / 3, 1, 1 | 1, 3, 5, 2, 1, 3 |
| Breakwater folio | 7 | 2, 3 / 1, 4 / 2, 2, 1 | 1, 2 / 2, 2, 3 | 3, 1, 4, 5, 2, 3 |
| Dapple | 8 | 1, 2, 1 / 2, 1, 1 / 1, 3 | 1, 1 / 3, 1, 2 | 2, 1, 3, 2, 1, 3 |

For a route, multiply the cell polynomials whose coefficients are the listed vectors. Add the route polynomials and read the coefficient at the target length minus the base. The oracle uses weighted choices, and the controls expand the individual spellings. Independent performances at a fixed total length use the sum of products over all ordered length splits. An exact repeat of a chosen realization adds no further choice.

## Changes to underlying inputs

| Registration | Input change | Result of retesting |
|---|---|---|
| Orris, turn ten | Split one twenty-cycle into two ten-cycles | The eleven-turn control still gives 35. The count changes from 74 to 94. |
| Pinned Verdet, turn twelve | Split one thirteen-cycle into a six-cycle and a seven-cycle | The control falls from 44 to 31. The tally is withdrawn. |
| Bare Garnet, total weight | Restore four missing empty configurations | The six-guest count remains two. The total changes from 84 to 88. |
| Glazed Fawn, even weight | Reduce the eight-guest multiplicity from three to one | The control fails and the even weight is withdrawn. |
| Linen, total wait | Change the ninth release from tick 24 to tick 23 | The first service still takes five ticks. Waiting changes from 16 to 17 job-ticks. |
| Copper card, total wait | Change the first service from four ticks to three | The first-job control fails and the wait sum is withdrawn. |
| Breakwater folio, nine pulses | Restore three whole readings at extra length two in route C | The lead cell still allows five spellings. The count changes from 56 to 59. |
| Dapple, ten pulses | Reduce the zero-extra entry of the first cell in route A from two to one | The lead width falls from five to four and the count is withdrawn. |

## How to verify

Run from the submission directory using Python 3.10 or later with assertions enabled. The first command checks the manifest against the raw bytes of exactly the four named files and prints the seal. Compare that seal with the commitment received separately. The second command uses isolated Python with no site initialization or bytecode writes.

```sh
python3 -IBS - <<'PY'
from hashlib import sha256
from pathlib import Path
names = sorted(["catalogue.json", "controls.py", "oracle.py", "README.md"])
lines = [sha256(Path(name).read_bytes()).hexdigest() + "  " + name + "\n" for name in names]
manifest = Path("SHA256SUMS").read_bytes()
assert manifest == "".join(lines).encode("ascii")
print(sha256(manifest).hexdigest())
PY
python3 -IBS controls.py
```

The controls compare every check with the serialized record and an independently calculated measurement. They replay all 108 checks with unrelated registrations and profile metadata removed. They reject 3,004 bad calls, including altered, swapped and type-confused certificates, foreign IDs and invalid revision selectors. They then parse the current released numbers, solve all 48 answerable questions from those facts and compare the exact set read for each derivation with the stored targets. They also reject 128 altered answer and target fields in memory. A second calculation evaluates the questions against the full finite models for verification only.

### Why the minimum evidence is unique

The test constructs 97 alternative tables. For every one of the 96 required reference occurrences there is a compatible table that changes the answer while fixing **all other public measurements**. A valid derivation without that reference would have to give the same result in those two situations. Since the listed references also suffice, no different minimum set works.

The alternatives retain the profile, visible conditions, audit status, recheck history and all other visible text. A passing control's forecast is hidden and can match the alternative input. The same forecast must work on both sides of a successful revision. The forecasts of failed controls stay fixed. For a question about a failure, only the measured value in that diagnostic needs to change. No alternative uses a private or superseded statement as evidence.

### Why the other requests remain open

Each unsupported request has two finite realizations with identical public facts and different answers. Examples of changes from the supplied tables follow. Coordinates of occupancy vectors start at zero. Job numbers here start at one.

| Field | Private setting | Withdrawal | Other gaps |
|---|---|---|---|
| Mathematics | Add a four-cycle to loose Verdet. | Add a twelve-cycle to pinned Verdet. | Add a nine-cycle to the Flint warp. For Orris change cycle multiplicities at lengths 1, 2, 5 and 10 by −10, +5, +2 and −1. |
| Physical science | Add an empty bare Fawn state. | Change the first five glazed Fawn entries by (80, −96, 24, 8, −3). | For bare Chalk add (−1, 2, 0, −2, 1) to the leading entries. For bare Garnet add (−1, 1, 2, −2, −1, 1). |
| Engineering | Extend the last proof-sheet service by a tick. | Move the third card release one tick earlier. | In Linen move release two earlier and release three later by a tick each. For the ticket peak change releases 3, 4, 5 and 12 by +1, +1, −5 and +3 ticks. |
| Musicology | Add a nine-pulse notebook reading. | Add a ten-pulse Dapple reading. | Add an eleven-pulse whole reading to the folio or the square text, as applicable. |

## Authorship and limits

One isolated model author created the cases, checker and controls from the brief alone. The independent arithmetic paths are implementations by the same author. There has been no separate human or model review within this assignment. No earlier experiment, engine, private history, network source or external dataset was consulted. End-to-end system integration is outside this submission.

The counterexamples address identifiability under the stipulated public view. The tests cannot prove that every reader will interpret natural-language prompts identically. No additional unresolved case or competing minimum support is known.

Authoring and initial validation took about 23 minutes of elapsed time. A timed generation pass used 0.037 process CPU seconds and a complete isolated controls pass used 0.440 process CPU seconds. These measurements cover those passes only. No human time, model inference costs or billing totals were available.
