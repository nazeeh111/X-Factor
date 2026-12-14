# Evidence after an interruption

This is a private answer key and a synthetic research collection. The optics readings, theatre orders, chant copies and museum ballots are invented data under explicit models. They describe no actual experiment, artifact, institution or respondent. The arithmetic and combinatorics are exact for the inputs given.

One authoring agent designed the problems, inputs, candidate certificates, history, questions and labels together. The only reference material was the assignment and the supplied general CLI manual. No engine, earlier test, external source, collaborator, model response to the questions or retrieval result informed the labels. The independent checks below use alternative mathematics written by the same author. No second annotator has confirmed the wording.

## Inventory and scope

| Per subject | Count |
| --- | ---: |
| Shared investigations | 4 |
| Private investigations | 1 |
| Empty target sets involving actual private findings | 2 |
| Empty target sets with no matching trial | 4 |
| Questions requiring one shared finding | 8 |
| Questions requiring two shared findings | 6 |
| Questions requiring three shared findings | 4 |
| Repeated question stems with distinct positive targets selected by the note | 3 |
| Rejected pilots, withdrawals and successful reassessments | 1 each |

There are 25 investigations, 111 attempts, 10 replacement inputs and 120 questions. All 96 shared attempts occur in the 160 target references. The 15 private attempts never occur in a public answer. Of the 111 current checks, 66 are partial, 35 conditional and 10 unresolved. The complete collection is retained. Each question has a rationale. The private correspondence is recorded in `PRIVATE` in `controls.py` for audit.

Use only the current check, taking `updated` in preference to `check`. Targets form a set. The note refines the objective and supplies no evidence of its own. A rejection or withdrawal can support a question about failure. It cannot supply a positive measurement. Each such diagnostic has a direct question, as does each retained revision.

A reported observation under a named condition must come from that condition. Matching numbers in other trials do not substitute for it. Combining checked observations is appropriate for a comparison, change, aggregate, ratio or reconstruction requested in the question. Empty sets mark missing shared evidence even when a fresh calculation could be designed. No question requires access to the hidden inputs to distinguish the source records.

## Inputs and certificates

The complete numerical data live in `oracle.py`. Each entry in `CASES` gives a field, context for diagnostics, original data tuple, optional replacement tuple, and wording for each version. The wording renders computed results. The catalogue contains the submitted certificate and exact checks for comparison. Each attempt has its own immutable data and is computed without reading another trial. Related trials deliberately share model constants or some raw readings. Independence here concerns evidence registration and computation. No statistical independence of related observations is assumed.

A replacement changes one top-level field and the same submitted certificate is tested again. An accepted certificate identifies the required canonical witness or exact minimum. The oracle recomputes the full result from the selected data. The assumptions objects make an additional trial condition explicit. A partial finding covers its own specified model and sample. It does not settle the whole investigation.

### Compositions

Data are `(weight, places, forbidden_digit, statistic)`. A word uses parts 1, 2 and 3. A nonempty forbidden digit excludes two consecutive copies of that digit anywhere, including across the middle. The ends are separate. Ordered counts distinguish orientations. Fixed words are palindromes. A class is a word and its reversal, possibly equal. The certificate is the lexicographically first eligible digit string, using only the smaller orientation for a class.

The oracle joins equal-length half-words of complementary weight and filters the complete word. For independent verification, extend prefixes only where the remaining sum fits the remaining places. If there are D ordered strings and F fixed strings, the asymmetric ones form (D − F)/2 pairs. The class count is (D + F)/2 since every allowed restriction is invariant under reversal.

### Optics

Data are `(amplitudes, quarter_turns, gain, plate_path)`. Four scalar fields contribute coherently. The jth unmodified field is the nonnegative amplitude times i to the power of its quarter-turn code. A half-wave shift multiplies the selected field by −1. Paths start at one and zero denotes no plate. The certificate is the exact signed Cartesian sum as `x,y`. Registered power is the gain times x² + y² in microwatts.

The oracle adds signed coordinates. An independent calculation uses powers of i and the complex conjugate. The small Gaussian integers are exactly representable. Noon and dusk are independent exposures. The shutter trial measures a residual background for that mask and color. Net power is defined operationally as the raw reading less that shutter reading. This subtraction is a reporting convention and makes no assertion about separating coherent components of a physical beam.

### Theatre cutting

Data are `(stock_cm, piece_lengths, separator_cm, points, quotas, piece_limit)`. The pattern `a/b/c` gives nonnegative counts in decreasing order of piece length. Zero limit means no packing ceiling. For n positive total pieces the used length is the dot product of lengths and counts plus (n − 1) separator widths. The tail is stock less used length. Maximize total points, then minimize the tail, then prefer lexicographically larger counts. The certificate is this exact pattern.

Cotton, linen and hemp use respective lengths (32, 21, 13), (34, 23, 12) and (34, 22, 14) cm. Current separator widths are 1, 2 and 2 cm. The short and long rolls measure 96 and 132 cm. An order’s quotas apply to a single roll.

| Order | Ordinary points | Quotas |
| --- | --- | --- |
| Matinee | 22, 13, 9 | 3, 4, 6 |
| Evening | 18, 17, 8 | 3, 5, 4 |
| Tour | 15, 15, 11 | 2, 4, 5 |

Only the uncapped long cotton tour received the revised prices (15, 16, 12). The oracle enumerates count triples. The alternative search extends feasible cuts in nonincreasing length order, adding a separator before each piece after the first.

### Chant alignment

Data are `(exemplar, copy, gap_cost, change_cost, omit_final)`. U, D and H represent rising, falling and held contours. The optional omission removes exactly the last sign of the copy before scoring. Consume a sign on either side for the gap cost, or consume one on each side for zero if equal and the change cost otherwise. The integer certificate is the minimum total. Count every minimizing sequence of moves, including different orders of neighboring opposite gaps.

The oracle stores the best prefix cost and sums the path counts of all predecessors attaining it. For an independent check choose equally many paired positions on both sides, in increasing order. In each intervening span with u and v unpaired signs there are binomial(u + v, u) interleavings. Multiply over spans and sum over minimum-cost pairings. When passage boundaries are fixed, costs add and path counts multiply. The western Bridge refrain has its own revised tariff. The eastern refrain rubbing and the complete ink reading are separate transcriptions.

### Museum tours

Data are `(batch, late_card)`, where a batch gives complete orders and their positive multiplicities. The gallery initials stand for amber, basalt, chalk and jade. A nonempty additional card counts once. Each pair of galleries ranked differently by a card and the proposed tour incurs one disagreement. The certificate is the alphabetically first order minimizing total disagreements. Multiplicity counts all minimizing routes before the tie break.

The oracle scores all 24 permutations. The alternative check tabulates pair frequencies and solves smaller subsets. Appending a final gallery incurs all preferences for it over a predecessor, regardless of their internal order. Choose the least cost over possible final galleries and add the multiplicities for ties. Comparisons per card divide each loss by its own response count. Each regular return and supplement is independently filed. The winter closing correction affects only the supplementary student ledger.

## Corrections and limitations

| Subject | Pilot error | Withdrawn after input change | Successful reassessment |
| --- | --- | --- | --- |
| Compositions | First witness has the wrong weight | A newly barred join invalidates the representative for fourteen | Excluding adjacent twos at eighteen retains the least representative and changes the class count |
| Optics | Magnitude addition loses phase | The green fan phase log changes a different arm from the one carrying the plate | The dusk red comb retains its field under a gain correction |
| Engineering | Bare lengths ignore separator waste | Corrected linen spacing makes the uncapped evening proposal too long | Repricing long cotton preserves its tour layout |
| Musicology | Forced positional matching misses cheaper gaps | Rereading an interior sign in the eastern Bridge rubbing changes the minimum | The western Bridge refrain retains its minimum with a changed number of optimal paths |
| Social choice | First-place counts overlook later comparisons | Revised student frequencies defeat the supplemented winter closing route | Correcting the summer guides’ opening frequency changes loss and tie count while preserving the selected route |

Those five pilot checks and five withdrawals remain unresolved as submitted. The controls can compute fresh valid witnesses to test the algorithms. They are never substituted into the history. No withdrawn statement is repeated in a current check, and its principal measurement is absent from current supported measurements in that subject.

Some readings and optima coincide. Conditions and provenance decide the answer in those cases. Examples include a power tie with different field components, and a cutting tie with different offcuts. In the musical questions, ambiguity means number of minimizing alignments. A complete transcription retains all recorded signs, even where a different trial omits a final mark. There are no known unsettled target choices under these conventions. The finite scenarios do not establish how representative the questions are of real interruptions.

## Verification and effort

From this directory run the following commands with Python 3.10 or later.

```sh
shasum -a 256 -c SHA256SUMS
python3 -IBS controls.py
shasum -a 256 SHA256SUMS
```

The checks validate structure, disjoint identifiers and input versions, revision scope, exact typed verdicts, independent arithmetic, diagnostics, malformed certificates, replay purity, coverage, note contrasts and privacy. To audit the answer key independently, hide the targets and rationales, group shared records by objective and condition, replace superseded findings, and choose the minimal source set for each question and note. Compare sets without imposing any rank order. Read the private correspondence only after deciding that no shared record meets the conditions. Mechanical controls cannot establish semantic uniqueness by themselves.

One isolated verification pass on Python 3.14.7 took about 2.55 seconds elapsed and 0.60 CPU seconds, including 1,991 rejected certificate mutations. Timing depends on host load. First authoring and local review took roughly eighteen minutes of agent wall time. No human annotation session was conducted. Human oversight time, provider costs and total compute across drafting and repeated local tests are unavailable.
