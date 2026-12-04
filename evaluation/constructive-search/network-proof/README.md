# The anchored network has robust cost at least 7,695

The instance has SHA-256 `b18f45888b85fe3106b4603b389ef0ce0cbbf32636137bcd77ba5b0fb239e6ad`. For every admissible arrangement, the three scenario costs sum to at least 23,085. Their maximum is therefore at least 7,695. Together with the separately checked feasible upper bound of 9,091, the certified interval has width 1,396. This is a post-study calculation on this particular instance.

## Proof

Add the three scenario graphs, preserving edge weights, and let L be the aggregate graph Laplacian. Each edge at positions i and j crosses exactly |i−j| prefix cuts. Hence the sum of all three arrangement costs equals the sum of the aggregate cut weights for prefix sizes k from 1 to 53.

For a k-vertex prefix, let s be +1 on the prefix and −1 elsewhere. Its cut weight is sᵀLs/4. Its spin sum is 2k−54, and an anchored vertex at position p has spin +1 exactly when p<k.

The certificate gives an integer lower bound b and a vector d of 54 integers for each prefix size. Write D=1000. Consider the quadratic polynomial

    D sᵀLs − ∑ᵢ dᵢ sᵢ² + ∑ᵢ dᵢ − 4D(b−1).

Every spin in an actual prefix has square one, so the middle terms cancel. The verifier substitutes the three anchored spins and eliminates one free spin using the spin sum. It homogenizes the polynomial by appending a final coordinate equal to one. For each k, the resulting symmetric, integral 51×51 matrix has all 51 leading principal minors strictly positive, as checked with fraction-free elimination and exact division. Sylvester’s criterion then makes the quadratic form strictly positive on the substituted vectors. Thus the cut weight exceeds b−1. Its integrality gives the claimed bound b.

Summing the 53 certified bounds gives 23,085. Each prefix has been relaxed separately, so the proof need not assume that the 53 individual lower bounds can be attained together.

## Replay

Run `python3 verify.py ../holdout/case-b/instance.json diagonal-certificate.json` from this directory. The verifier uses only the Python standard library. Its integer arithmetic and matrix assembly are independent of the NumPy certificate generator in `refine.py`. The checker uses a different eliminated vertex and checks the strict inequality directly, without rerunning the optimizer.

The certificate SHA-256 is `d470c9d956278bde6626aa2f436ebc30a3032635d309c25e6da448ad80fb936c`. The benchmark replay also raises the claimed bound for prefix size 21 by one while retaining the same multipliers. The integer verifier rejects that altered claim at leading minor 51.

From the repository root, run `python3 -B evaluation/constructive-search/replay.py`. The replay supplies the frozen instance, checks the feasible witness and verifies the lower bound. To regenerate the proposed multipliers, run `python3 refine.py CASE_B_INSTANCE.json` in a writable copy of this directory with NumPy available. The exact verifier uses only the Python standard library.
