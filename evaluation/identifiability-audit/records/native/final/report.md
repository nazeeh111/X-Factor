# Reconstruction of the keyed plate

The commissioning register permits four installations. The signed service record permits three, none of which was a commissioning solution. Site 17 was empty in all four commissioning solutions. Under the corrected record it is occupied in two solutions and empty in one. The only minimum-cost program guaranteed to identify the installation is **T**, at cost 4.

## Commissioning and completeness

The keyed endpoints are 0 and 22. Two sites from the right fixes site 20. The four commissioning arrangements, in file order, are

| ID | Occupied sites |
|---|---|
| O1 | 0, 1, 7, 9, 15, 16, 18, 20, 22 |
| O2 | 0, 5, 6, 7, 11, 13, 15, 20, 22 |
| O3 | 0, 5, 7, 9, 14, 15, 16, 20, 22 |
| O4 | 0, 7, 9, 10, 15, 16, 18, 20, 22 |

In each anchored search, the three fixed sites leave exactly six sites to choose among the other 20. Every keyed installation corresponds to exactly one of these 38,760 combinations. For a trial plate encoded by a bit mask M, bit x of the intersection of M and M shifted right by d is set exactly when sites x and x+d are both occupied. Its population count therefore counts each pair at lag d once. The program compares it with the record at every reported lag. It imposes no condition on omitted lags.

## Corrected evidence

The service record fixes site 2. It supersedes the old anchor without asserting that site 20 must be empty. Reflection about site 11 preserves each pair distance and sends site 20 to site 2. Thus the four reflected commissioning plates exhaust the possibilities before the restored channel is applied. Reflecting O4 produces the plate 0, 2, 4, 6, 7, 12, 13, 15, 22. Sites 0 and 12 violate the observed P(12) = 0. The reflections of O1, O3, O2, in that order, all have P(12) = 0 and give the following corrected solutions.

| ID | Occupied sites | Site 17 |
|---|---|---|
| A | 0, 2, 4, 6, 7, 13, 15, 21, 22 | Empty |
| B | 0, 2, 6, 7, 8, 13, 15, 17, 22 | Occupied |
| C | 0, 2, 7, 9, 11, 15, 16, 17, 22 | Occupied |

None of O1–O4 contains site 2. On its own the restored channel would keep O1–O3 and eliminate O4 because O4 contains 10 and 22. Filtering only the old set would therefore miss the correct reconstruction. A and B witness both possibilities at site 17. The record assigns no probabilities to them.

## Limit of pair measurements

Their full signatures in increasing order of lag, 1 through 22, are

| Candidate | Pair counts |
|---|---|
| A | 2,4,1,2,1,3,3,2,3,0,2,0,2,1,3,1,1,1,1,1,1,1 |
| B and C | 2,4,0,2,3,3,4,2,3,1,2,0,2,1,3,1,1,0,0,1,0,1 |

Each row sums to the 36 unordered pairs. Lag 3 separates A from B and C. The unequal keyed installations B and C have identical responses at every lag, so no function of the 22 pair counts can separate them. Even an adaptive sequence of pair measurements has identical observations at each step on B and C. Full pair counts would nevertheless settle site 17 since it has the same occupancy within each signature class.

## Follow-up programs

Each response row follows the candidate order A, B, C. For a possible integer response, the remaining candidates are exactly the entries with that value. The largest such group gives the worst case.

| Program | A | B | C | Worst case | Cost |
|---|---:|---:|---:|---:|---:|
| L3 | 1 | 0 | 0 | 2 | 1 |
| W | 1 | 2 | 2 | 2 | 1 |
| T | 2 | 1 | 0 | 1 | 4 |
| U | 2 | 1 | 0 | 1 | 6 |
| V | 1 | 1 | 1 | 3 | 2 |

Worst case 1 is the lower bound for a nonempty set of possible installations. T and U both attain it. T wins the cost comparison. For T the occupied sites in its window are {4,6} for A, {6} for B, and the empty set for C.

## Reproduction

Place solve.py, BRIEF.md and SERVICE.md together and run `python3 solve.py` with Python 3.10 or newer in that directory. The script writes initial.json and final.json. It can also run on the commissioning record alone. As an independent completeness check, enumerate all 116,280 seven-site subsets of the 21 interior sites, add the endpoints and tally each of the 36 positive differences directly. Ten plates match the nine original pair counts. Of these, four contain 20 and four contain 2. Three of the latter have zero pairs at distance 12.
