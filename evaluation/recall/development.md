# Ranking a statement inside a matched investigation

These are **development measurements** after opening the [second set](README.md). The original four-reader comparison stays fixed. We used the new cases to diagnose matches based on a site's name, retrieval of the wrong quantity and failure to compare several results in one experiment. We tried several densities, overlap weights and count filters. The displayed candidate is selected. It needs a new, separately authored test.

## Remove one component at a time

Each variant receives the same original CLI ledgers in one project with no cross-project access. It still treats every historical finding as unresolved. [The replay](ablate.py) changes the named calculation in a temporary copy of [4bcf314](https://github.com/nazeeh111/X-Factor/tree/4bcf314d7c5535d35acba550a093986843f04422) and checks for version or edit drift. It runs in two opposite orders with different query permutations. The Notes reader must recover exactly its archived rankings before the experiment can count. An unsafe packet receives no retrieval credit. All variants had zero detected unsafe packets. For limitations of this test see the [independent review](confirmation-review/review.md).

| Selection | First /44 | Complete /44 | Requested references /57 | Groups /11 | Abstentions /8 | Bytes | CPU ms | Elapsed ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Notes from the original comparison | 25 | 24 | 30 | 5 | 0 | 88,964 | 10.43 | 19.77 |
| Candidate | 37 | 35 | 47 | 8 | 8 | 63,265 | 9.21 | 44.87 |
| Ignore the latest research note | 19 | 18 | 30 | 0 | 8 | 55,741 | 10.18 | 21.17 |
| Ignore the comparison cue | 36 | 32 | 39 | 8 | 8 | 52,461 | 11.26 | 19.05 |
| Ignore explicit count conflicts | 36 | 35 | 47 | 8 | 7 | 68,262 | 8.69 | 16.00 |
| Skip the long-query coverage check | 37 | 35 | 47 | 8 | 1 | 78,183 | 12.35 | 28.83 |
| Ignore diagnostic intent | 35 | 33 | 45 | 8 | 8 | 62,904 | 9.86 | 29.26 |
| No length normalization | 34 | 31 | 38 | 7 | 8 | 66,792 | 12.02 | 25.12 |
| No phrase scores | 37 | 35 | 46 | 8 | 8 | 63,130 | 11.21 | 19.95 |
| Uniform word weights | 33 | 33 | 44 | 7 | 8 | 62,904 | 9.12 | 15.70 |

Across this sample the candidate won 12 first positions, tied 32 and lost none relative to Notes. Relative to no phrase scores it won two and lost two. The user note contrast has 19 wins, 24 ties and one loss. A three-lead limit hurts comparisons requiring several quantities. An answer can contain a requested record and a misleading one. Use the [observed order](development/outcomes.json) to check individual failures. Normalized bytes count responses to all 52 questions. Median times are per lookup across both rounds. Project creation and version preparation took 590.72 seconds separately. The candidate had the **highest median wall time** on this shared host. [Raw times and source hashes](development/cost.json)

An early weighted prototype put the range of panel zero ahead of its withdrawn histogram count. Restoring the warning then left a new storage calculation behind the old warning. The production regression [recreates all three stages](../retest/recall.py) and requires the current answer and a warning about the invalidated premise. After the ablation, a different [instrument transfer](../transfer/withdrawal.py) exposed the cost of rejecting sparse matches. The new question names lead resistance, while the old project title identifies only the acquisition station. Both words occur together in the correcting check. A first exception for any novel pair returned another site's water record for an absent isotope measurement. The [follow-up](https://github.com/nazeeh111/X-Factor/commit/cac95fbb55eb386bb0bf2b385c41cb7c3d5e7efe) requires both words to be separate from the project title. A repeat on the same saved cases gave 37 first, 35 complete, 47 references, eight groups, eight abstentions and 63,420 bytes. No held-out improvement follows from any of these changes.

## Reproduce

```sh
python3 -B -S evaluation/recall/ablate.py
python3 -B -S evaluation/recall/ablate.py --measure ablation-run --check
python3 -B -S evaluation/retest/recall.py
python3 -B -S evaluation/transfer/withdrawal.py --check
```

To repeat the follow-up separately, use `confirm.py NEW_PATH --checkout PATH_TO_CAC95FB` followed by `native_scores.py --development NEW_PATH`. [Search a project without modifying the run](../../CLI.md#effort-direction-and-prior-work).
