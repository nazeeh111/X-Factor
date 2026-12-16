# Four-state thermal reversal

## A certified short-span example

All decimals specifying the example are exact. In lexicographic order take

- energies `0 .000001 .225 6`
- conductances `.000001 1 1.01 2.225 1.011012 1.0138`
- preparations `h=.0000001`, `c=.054`.

The applicable-branch margin exceeds **0.00100056873895077** and the relative gain exceeds **0.00961115738274868**. Both residuals are positive for every triple. In fact both exceed 0.001 after normalization. Thus this improves on the supplied short-span numerical observation and meets the intermediate short-span criterion. It falls short of a 0.01 gain.

| Triple | K (approx.) | High-K residual / scale | Low-K residual / scale |
|---|---:|---:|---:|
|123|1612499.69|0.770377830|0.550561797|
|124|1010506.00|0.001001218|0.001000977|
|134|1.01168714|0.001014092|0.003004318|
|234|0.45494374|0.110933772|0.001000568|

The first three use the high-K branch and 234 uses the low-K branch. None straddles 1. With the normalization f1 = 1, the slow decay rate is about 1.048294134, the other three entries of f are approximately −0.752728154, −0.309662134, −0.000953288, and the two b values are in
`(-.015835894486723,-.015835894486722)` and
`(-.015989572787264,-.015989572787263)`.
The high fourth state contributes little to the numerator but a rapidly changing weight to the denominator. This is a comparison of slow modes only.

## Reproduction

Run `python3 -B -S evidence/check.py` in a directory with the supplied evidence subdirectory. It uses only standard Python 3. The independent control calculation on the supplied rational example gives m between .00102316 and .00102318 and G between .0120900 and .0120901, with b values near −.175982141 and −.178135807 as expected. It uses the exact rational preparation weights there.

For the new case, every exponential exp(−x) is bounded by reciprocating the positive series for exp(x) through degree 150 with a tail bounded above by its first omitted term times 1/(1−x/152). This is valid for the nonnegative arguments used. All other interval calculations use integer endpoints in units of 10^−52, with outward rounding. The checker forms A = −M transposed, whose off-diagonal row i column j is −q_j d_ij. Its row sums vanish, so det(A−sI) has the known root 0. Sign changes in the disjoint positive intervals (1,2), (2.5,3) and (4,5) establish three further roots. Degree four then gives simplicity and ordering. The first positive bracket is refined by 88 certified bisections. The bottom three rows of A−sI determine the vector after fixing f1, since the interval determinant of their last three columns excludes zero. Cramer's rule encloses its remaining entries. At the true root the remaining equation follows by singularity. The checker evaluates both projections with their separate partition functions, uses |b(c)| as denominator and reconstructs a,b,d directly from the original rates for both normalized residuals. Each K interval is on just one side of 1.

Discovery used floating point exploration, treating each successive conductance to an upper level as bounded below by the triple criteria, followed by simple decimal rounding. The verification is independent of the search or its floating point accuracy. The fixed energies and conductances above differ from the previously excluded family.

## Hot preparation theorem

I obtain a global obstruction for the hot target. Under strict positivity of the applicable triple residuals the magnitude of the slow mode decreases strictly throughout 0.1 ≤ t < 1, for any positive conductances and ordered energies. The proof below uses a polynomial positivity certificate in `evidence/polynomial.py`.
