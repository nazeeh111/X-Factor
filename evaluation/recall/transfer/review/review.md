# Independent review of historical evidence

**Decision.** The sealed programs are safe for isolated local execution. The 64 questions are ready for testing selection of historical evidence under the documented conventions. I found no target, eligibility or scoring error to correct. One question warrants a scope note. A score on attempt IDs alone cannot establish that an answer used the current scientific result.

## Blind comparison

I read the unlabeled questions, all attempts and the selection brief before seeing the authored targets, raw tables or programs. The blind predictions were frozen at SHA-256 `126dfa9ea0495c916354934e0a4ff8c0dcdcf4cca6dd90c92248a1ff0dce1a6f`. The verifier reproduces the pre-disclosure question and evidence hashes from the catalogue and checks the prediction bytes. I used no implementation of a retrieval system, engine outputs, external sources or other readers' answers.

All **64 of 64** complete target sets agreed by attempt ID. Ten lists used a different order, which has no scientific significance. Eight questions called for abstention, 40 for one attempt, 11 for two and five for three. The 77 links cover all 44 shared attempts and no private attempts. Four empty sets concern private work and four concern missing configurations. Each discipline has two pairs with identical objectives and different notes selecting different targets.

The 12 current unresolved checks are each needed once, for a failure or withdrawal. The other shared checks comprise 24 partial results and eight conditional results. Their conditions must travel with the claims. Neither a new calculation nor a comparable result from another trial fills a missing historical record.

### Scope and alternatives

- **`wynh55tf0n5t`** (`catalogue.json`, lines 1072–1078) says “at most three” pale beads per gap. The only shared six-dark 18-bead run, `fasil4j9zsks`, counts one to three pale beads and identifies flips. That gives 18 classes minus three short repeats, hence **15** full-period designs. Allowing zero gaps with flips gives **33**. Keeping one to three but identifying rotations alone gives **22**. I flagged this before disclosure and retain the historical target. An unrestricted mathematical question under either alternative would have no matching shared record. Keep the original item and state its bounds and symmetry when using the answer.
- For `jcd1fyoexopt`, the marked-face convention identifies the run requiring separation between dark beads. For `a3ts5ix8354a` and `q9bxhil9bz72`, each plate keeps its own spacing limits. Within a color the spectrum tables specify a common wavelength reference, resolving the assumption needed to rank red wavelengths for `qzycj5up677e`.
- The smaller absolute offset for `dkqbdb4t5z9v` is silica by 1939/2262 pm. The signed offsets in `wgh7i2a72mjc` are 21671/32200 pm apart. Pooling the three transcription counts for `za42dfggsodb` gives 15/23 under the stated slur condition. Printer differences describe the recorded batches only. Their release and service traces vary.

## Independent calculations

`verify.py` parses the four input tables in the authored README and checks all 56 original inputs and eight replacements against the registered tuples, including conditions. Each replacement changes one data field and removes a premise. The original certificate is replayed unchanged. All 112 original and revised calls reproduce the saved dictionaries exactly, including unchanged cases. Replacing a rejected certificate with a mathematically valid one is a reviewer control only. It does not promote the rejected attempt.

| Subject | Independent method | Result of checking revisions |
| --- | --- | --- |
| Rings | Count gap assignments fixed by each symmetry using polynomial coefficients on its permutation cycles. Average by Burnside's lemma and subtract repeated primitive roots. Count pointed placements, then divide by the number of dark beads. | Raising minimum spacing changes the valid count from 1287 to 378. Adding flips preserves 340 placements and changes 23 classes to 16. |
| Spectra | Subtract exact exposure-scaled backgrounds. Sum upper tails for the channel moment and average calibrated wavelengths directly. | The corrected blank moves the valid centroid from 401/201 to 353/175. Revising the red scale preserves 393/161 and changes the offset from +374/161 to −19/161 pm. |
| Printers | Use the order statistic of previous completions needed to admit each job. Integrate queued sheets over event intervals to get the total wait. | The service correction moves sheet three from tick 12 to 14. The clock correction preserves all finish ticks and changes the mean from 700/3 to 875/3 ms. |
| Transcriptions | Concatenate the bit runs of successive notes and rests. Intersect that bit string with a repeating beat-onset pattern, omitting the opening. | Separating notes changes the boundary after eighth note 10. Changing the five-bar beat grid preserves the map and changes 8/14 held starts to 7/9. |

The verifier reproduces all eight preliminary errors. They come from counting an open chain, omitting a gap cap, weighting raw light, indexing from one, ignoring releases, alternating printers, carrying through a rest and cutting off sound at barlines. It also checks each withdrawal against its specific changed input. No rejected value is a current positive result.

## Program review and controls

I read the oracle and controls before running them. The oracle imports only `Fraction` and `combinations` and derives claims from the selected numerical data and premises. It does not read the catalogue, targets, predictions or files, invoke processes, use the network or write results. The controls read the four local files and manifest, import the local oracle, temporarily replace its in-memory input tables and print aggregate counts. They use no third-party packages. The authored targets enter only the consistency checks. I found no table of outcomes keyed by ID and no omitted observation.

**Check the source before invoking the controls.** In `controls.py` lines 10–12 the oracle is imported before the internal manifest check at line 217. My approval applies to the reviewed manifest with SHA-256 `6fe3ca5c07d21e4379109e567f59c680401ce04066ce3ec679dc79b9681c7598` and the four files it authenticates. The independent verifier checks that digest, all four file hashes and the blind prediction digest before loading the pinned oracle bytes. A mismatched predictions file was rejected.

- The authored controls passed 1,683 mutation trials, both modes and checks with the other inputs removed.
- My verifier rejected 704 calls with incorrect certificates, including Booleans, alternate numeric types, malformed text and noncanonical but equivalent fractions. It also checked unknown IDs and non-Boolean revision flags.
- Under a new ID with the other observations removed, 64 changed inputs produced the independently calculated results. Two perturbations preserved the certificate. Increasing the 16-bead instance to 17 beads still gives 340 placements under both symmetry conventions, while the class totals change from 23 to 20 or 16 to 13. These cases check dependence on the input beyond a fixed certificate.

## Limits on interpretation

Attempt IDs persist across revisions. Check the returned version, diagnostic or claim and assumptions separately before inferring scientific correctness. ID agreement does not establish that a withdrawn estimate was excluded. The synthetic inputs support exact calculations within their finite models only.

The 64 rows share evidence. Twenty-six attempts are targeted more than once, and eight objective pairs reuse the same wording. All shared runs begin with a rejection and private runs are shorter. Named treatments, explicit correction cues and missing configurations can help selection. Avoid giving the evaluated researcher catalogue order, IDs as clues, targets, justifications, raw checker inputs or private material. These cases measure evidence selection with realistic overlap and controlled contrasts. They cannot alone establish broader research competence or 64 independent replications.

## Reproduction and effort

From the directory containing `cases/` and `review/`, using Python 3.10 or newer, run the verifier first.

```sh
python3 -IBS review/verify.py
python3 -IBS cases/controls.py
```

The verifier accepts the authored directory and an optional explicit predictions path. In the review workspace I also ran `python3 -IBS check/verify.py ../history-author/submission predictions.json` from the directory containing the blind predictions. The scripts require no bytecode writes. Each timed check used a 15-second process CPU limit. The authored controls used 1.27 CPU seconds and the final independent run 0.90 CPU seconds including interpreter startup. The timed scientific runs, including development and reruns, used about five CPU seconds in total. The review budget was 150 CPU seconds and 60 minutes, following a separate 60 CPU second and 40 minute blind-selection budget. Elapsed work was about three minutes for blind selection and seven minutes for technical review. Model infrastructure and human costs are unknown.
