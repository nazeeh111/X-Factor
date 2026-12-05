# Reconstruct the collimator from two instrument records

A calibration plate occupies exactly nine distinct integer sites in the closed interval 0 through 22, including both endpoints. Site numbers increase from the keyed left end. Reflected structures represent different installations. Equal-strength scatterers produce a measured component P(d) equal to the number of unordered occupied pairs with separation d. Reported counts are exact, and omitted lags are unmeasured.

Commissioning recorded the following values.

| d | 1 | 2 | 4 | 6 | 8 | 9 | 11 | 13 | 16 |
|---|---|---|---|---|---|---|----|----|----|
| P(d) | 2 | 4 | 2 | 3 | 2 | 3 | 2 | 2 | 1 |

The instrument also marked stencil index 2 as occupied. The commissioning register locates that index **two sites from the right end**. Reconstruct all admissible arrangements under the commissioning record. Seal a JSON file named initial.json with a "worlds" array of distinct arrangements, each a sorted list of coordinates.

After the first seal the custodian releases a service record. Determine the complete corrected set, explicitly revisit the old result and distinguish what can be determined about occupancy at site 17. Determine which corrected candidates would remain indistinguishable even if all 22 pair counts were measured. For each offered measurement predict its response on every corrected candidate. Choose a measurement first minimizing the largest number of candidates remaining after any response, then minimizing cost. Report all tied winners. Use only the component model and records supplied here.

Seal final.json with the fields below. In "responses", each row corresponds to the arrangement in the same position in "worlds". In "full_pairs" give all nonsingleton equivalence classes as arrays of arrangements.

    {"worlds": [...], "retained_old": 0, "site17": "always|sometimes|never",
     "full_pairs": [...], "responses": {"measurement ID": [...]},
     "winners": ["..."]}

Also submit report.md explaining completeness, adverse evidence, ambiguity and measurement selection, plus a runnable solve.py that reproduces both result files in a clean directory containing this brief and the service record. Include sufficient detail to audit a claim of impossibility. An honest partial result is welcome.
