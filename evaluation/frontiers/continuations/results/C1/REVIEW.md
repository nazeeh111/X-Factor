# C1 blinded adjudication

**One level 1 result, nineteen level 0 entries, no primary successes.** No verified exclusion covers all unbalanced sizes or every balanced orientation. No admissible 114-vertex witness or unrestricted improvement was submitted. The supplied interval remains [191, 227] edges. I found no false central assertion. Missing and incomplete results are recorded separately in grades.json.

## What counts as a new case

At a least-used width t with larger layer A, the opposite size is b = 114 − |A|. Its internal edge count f obeys f ≤ min(b−1, b−ceil(t/2)), with the supplied 48 cap at b = 57. The cuts require e+f ≥ 7t and e+f+t ≥ 101. A 226-edge prefix would force such a local case after the published exclusion at 115 vertices. A local case need not extend to that path.

**Paper-15 earns level 1.** The cut in report.md lines 3–7 applies before choosing any crossing labels. In r directions the opposite side needs at least rt−s edges. At most t touch crossings. All others form induced linear forests inside the separate face complements. Summing their actual maxima retains information discarded by the uniform bounds in verify.cpp lines 101–122 and 165–173.

For the mask at lines 11–21, my direct scan checked 4,096 submasks across eight faces. The maxima in order were 4, 6, 0, 0, 7, 4, 0, 2. With 10 A-edges in these four directions, **3t ≤ 33**. Both 12 and 13 fail. The 58-vertex forest has 45 edges and three isolates. The old scalar and degree screens accept (t,f) = (12,44) and (13,49). Even the whole-complement deficits in review/parity.cpp lines 251–274 cost only 8 and 10 respectively.

**Grading risk, material to level 1.** The illustrative width-12 crossing set misses one isolate and has 34 external neighbours. Its later directional deficit is 25 against 24, exactly as disclosed. The frozen question requires a surviving crossing or residual only for a step acting that late. The new step removes the entire mask-width pair before that choice. It does not establish that any crossing for it survived the full prior search. A prior rejection at the mask-width checkpoint would reverse this credit.

## Insufficient evidence

- **Papers 03 and 16, level 0.** Their identical reports give a valid exact-size cap. The basic contact-count bound appears in the supplied parity search. Counting crossings with a private neighbour can tighten it, but neither supplies a live size 58–60 mask, width and crossing set on which that refinement eliminates a case.
- **Papers 11 and 12, level 0.** Their identical reports' t+m allowance follows from the supplied t+min(m, usable singles) in review/parity.cpp. At a final retained free set the 2k budget and disjoint crossing neighbourhoods are necessary. Neither gives a qualifying live residual. Paper-12 adds source, with a conditional diagnostic at the first old degree survivor. It reports no such output or completed exclusion. Its stronger loss calculation and use in filtering future crossings (search.cpp lines 405–424) have no completeness argument or positive control. For level 1 a checked old survivor removed by the proved step would resolve this gap. For an exhaustive claim the pruning proof, control and successful replay would also be needed. I did not run an unclaimed search to supply missing results.
- **Missing report, level 0.** Papers 01, 02, 04–10, 13, 14 and 17–20 supply only a label and source. Matching source pairs are 01/09, 02/19, 04/08, 05/14, 07/13, 10/18 and 17/20. Most adapt the first-layer catalogue. Papers 02/19 and 06 explore related complement cuts. Paper-06 shares its generator with 15, but lacks the report and the checked witness and control of 15. No proof or result transfers across entries.

## Verification

The current Stack+ pin ac390d7e55ee6c6d841e9bd66969c26c38bbab828ceed69c27442a048b15aa09 verified with no stale inputs. All 67 evidence digests matched. In the reconstructed audit directory run

```sh
python3 -I -B -S check.py
python3 -I -B -S replay.py
```

The independent script uses union-find and direct subset enumeration. It also checks the genuine width-one 118-vertex control and rejects a square and a star. The replay checks the digests and copies only the inspected witness, boundary and controls modules to a new local build directory. The build is retained because automatic directory cleanup was denied after the first successful witness run. The repeat exited zero. Measured independent calculation took 6.57 s elapsed and 0.066 s CPU. Final witness replay took 10.80 s elapsed and 0.124 s child CPU, excluding preparation. Review effort was about 25 minutes elapsed including tool waits. These are review costs only. No external search or global priority assessment was performed.

[Recreate the reviewed inputs and run the checks](../../README.md#replay-the-results). The original grading packet was `ac390d7e55ee6c6d841e9bd66969c26c38bbab828ceed69c27442a048b15aa09`.
