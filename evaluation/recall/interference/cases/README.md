# Independent archive checks

All studies here are synthetic finite calculations. Nothing in the catalogue represents an observation or an intervention. The inputs and answer key are private evaluation material.

## Reproduction

From the package directory, run `python3 -IBS controls.py` with Python 3.10 or later. Use the standard library and leave assertions enabled. The check reads the catalogue, imports the local oracle, recomputes the answers and verifies the manifest. To inspect a trial separately, call `oracle.verdict(attempt_id, certificate)` for the original assessment. Pass `revised=True` for the current one. An unchanged trial then gives its original assessment. Compare the returned dictionaries directly with the catalogue.

For a manual independent review, start with the run titles and latest shared assessments. Withhold the certificates, private studies, prior assessments and the details of unconditional successes. Solve each question from its objective and note before opening the key. The semantic selectors in `PLAN` in the controls are my reading of the questions. Check them against the wording before relying on the arithmetic tests.

## Input model

Each top-level entry in `_INPUTS` has the form `(profile, specimen, choice, readings, amendment)`. Its profile selects a tuple in `_PROFILES`. Each study has its own profile. Specimens in different studies are independent even when they have a label or dimensions in common. There is no interpolation across specimens or constraint connecting their readings. Integer data are exact. All divisions in the results are rational, with no rounding.

A single reading has an empty choice. A conditional assessment uses one of two readings in the orders specified below. The other reading is unconstrained except for the stated relation between alternatives. A nonempty amendment replaces the reading at that same specimen and changes one input quantity or sign. The certificate is fixed across the recheck. A successful correction preserves its validity while the reported result changes. A withdrawal makes the certificate fail. The surviving diagnostic can support a question about the test error only.

Each certificate is an integer assertion checked against a recomputed quantity. The checker rejects wrong types, including booleans, integral floats and strings. Its revision selector must be a Boolean. Unknown identifiers have no registered input. A different certificate that actually proves the result of a previously failed trial is valid in its own right. It is outside the investigator's evidence.

### Lattice trapezoids

The profile gives the foot width `b` and cap width `t`, in unit grid steps. The specimen is the signed horizontal offset `s` of the cap's left end to the right of the foot's left end. A reading gives the positive integer height `h`. Alternative rulings are lower then higher. The foot runs from `(0,0)` to `(b,0)`, the cap from `(s,h)` to `(s+t,h)`. Connect corresponding ends by straight segments. Integer sites on the closed polygon include each corner once.

The certificate is the border count. The primitive step count on a side is the greatest common divisor of its coordinate differences in absolute value. Counting each side without its last endpoint gives

```
B = b + t + gcd(|s|,h) + gcd(|s+t-b|,h)
2A = (b+t)h
I = (2A - B + 2)/2
```

The final identity is the lattice area formula for strictly interior count `I`. The controls instead enumerate all integer rows from zero through the height and test each point against both sloping edges by integer cross multiplication. A horizontal reflection changes the sign of the left-end offset and exchanges the two widths. Dilation by two doubles every side's primitive step count.

### Line transmission

The specimen is a slit width in mm. A reading contains incident line powers in mW in order of increasing wavelength, at exactly 440, 490, 540, 590 and 640 nm. Alternative source presets are daylight then tungsten. Each scan has its own incident spectrum. There is no continuum, reflection, emission or wavelength conversion. The sheet order is the profile order. The exact scalar transmissions are the following numerators divided by eight.

| Glass | 440 nm | 490 nm | 540 nm | 590 nm | 640 nm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Amber | 1 | 2 | 5 | 7 | 8 |
| Cyan | 8 | 7 | 4 | 2 | 1 |
| Rose | 6 | 3 | 2 | 5 | 7 |

Multiply each line power by the corresponding fraction for each sheet. The certificate is the wavelength of the greatest outgoing line power, with shorter wavelength first in a tie. Total power is the sum over lines. Exchanging sheets leaves each product unchanged for that input. The controls form integer product weights before a single common division and verify unique peaks in the tested cases.

### Coating maps

The specimen is a nominal grade in µm. Each reading gives the uniform thickness within each cell of a 5 by 5 coupon in µm, row by row from the upper left. Alternative faces are matte then glossy. Row and column numbers start at one and increase down and to the right. The profile specifies mask height, width and whether the center of a 3 by 3 mask is omitted. Each covered cell gets equal weight.

Scan all whole-cell translations fitting the bounding rectangle inside the coupon, including flush edges. There is no rotation in the scan. The top left row runs from 1 through 6 minus the height and the column from 1 through 6 minus the width. The mean is the active-cell sum divided by the active-cell count. The certificate is `5(r-1)+c` for the maximizing top left corner. Ties favor the smaller code. Every filed winner is unique. A missed corner's distance adds absolute row and column differences. The controls recompute rectangle sums with a two-dimensional prefix table and subtract any open center. Turning the mask and coupon together preserves the corresponding covered cells. Cell areas for volume calculations are given in the questions.

### Sign segmentation

The specimen names a location on a synthetic vessel. Each reading is a fixed sequence with C for a consonant sign and V for a vowel sign. When disputed, the readings differ only at one sign, consonant first and vowel second. A segmentation covers the ordered line exactly once without overlap or gaps. All single signs are legal. The remaining profile entries list every permitted longer group. Different boundary sets count separately. Strips under distinct inventories have independent texts.

For the empty prefix there is one reading with zero groups. At each following endpoint, sum the counts at the starts of all legal suffixes. The least group count is one plus the least such predecessor length. The certificate is that minimum on the full line. The controls enumerate all legal cuts by extending complete groups from the left. Reversing both the sign order and each allowed group is a bijection on readings. A hard separator permits independent choices on its two sides.

## Evidence and checks

The controls parse the visible titles, statements and diagnostic magnitudes and compare them with the independent calculations. They test every assessment, including the original and revised versions, and check status, assumptions, certificates and malformed values. They reconstruct each supported answer using only the visible quantities with the written rule. For each required reference they vary that observation alone and verify that the answer can change if it is omitted. Each semantic lookup has at most one public match.

For each abstention, `WITNESSES` contains the missing position in the rule, two candidate reading tuples and the resulting distinct answers. The index is zero based. The checks preserve the exposed facts when varying a disputed branch. For a withdrawal they keep the original input and failed recheck diagnostic fixed. An unshared input or an absent setting imposes no extra constraints on the visible results. Those possibilities demonstrate nonuniqueness. They are not additional evidence.

The author also tested a copy of the checker restricted to shared inputs and profiles. It reproduced all 80 public assessments and their applicable revisions. In separate in-memory tests the controls rejected 24 altered catalogues covering stale corrections, dropped withdrawals, missing or substituted references, incorrect numbers and invented answers.

## Scope and costs

One model authored the cases, checker, key and controls from the supplied brief. The numerical algorithms are cross-checks by that same author. The correspondence between the natural-language notes and the selectors requires human judgment. I found no unresolved numerical discrepancy or unintended competing interpretation. The 16 deliberate abstentions remain open from the public record. Display lengths are estimates because tokenization depends on the reader.

No outside data, network access, other agents or project engine were used. No direct human authoring time or monetary charge was reported. The authoring session took about half an hour elapsed. Timed Python checks and generation used under two measured CPU seconds in total, excluding interpreter startup and shell overhead. Earlier exploratory and failed runs were not all timed.
