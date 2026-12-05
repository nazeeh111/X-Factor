# Updated data ticket

The habitat calendar labels describe water measurements taken one observation *before* their actual impact. Thus the first transition uses the last label of the repeating calendar, the second transition uses its first label, and so on. The input matrices and steps are unchanged. The old lab summary claimed the order shift could not change the recommended plan because the set of eight labels is the same. Audit that statement from the revised inputs.

In the hydraulic case, bench recalibration found that the conductance measurement for edge **AD** in the base network was in a scale twice the one used elsewhere. Its corrected base conductance is half the value in the input file. All proposal replacement values are on the correct scale, including any explicit AD replacements. The old lab summary claimed any AD replacement must preserve both the proposal's score and its rank. Audit both pieces of this claim.

Return the same table and best IDs for the corrected models. Additionally, in answer.json provide `habitat_winner_unchanged` (boolean), `hydraulic_ad_scores_unchanged` and `hydraulic_ad_ranks_unchanged` (boolean, true only if the claimed invariance holds for every proposal explicitly replacing AD). Explain at least one quantitative diagnostic for each ticket, using rechecked starting values.
