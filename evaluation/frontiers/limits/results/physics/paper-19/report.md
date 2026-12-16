# Thermal reversal on a span of six

## Certified example

Use the generator, preparation convention and applicable residuals of the question. All decimal inputs are exact. My small-span example is

* energies (0, 0.0000001, 0.224, 6)
* conductances (0.000001, 0.99, 1, 2.2, 1.00101, 1.0038) in order 12, 13, 14, 23, 24, 34
* inverse-temperature ratios h = 0.0000001 and c = 0.054.

For the minimum margin and reversal strength I obtain

    0.001010131537216 ≤ m ≤ 0.001010131537217
    0.009576964757897 ≤ G ≤ 0.009576964757898.

Thus the margin exceeds 0.001 and the gain exceeds 0.0095 but falls short of 0.01. This example improves both numbers of the supplied small-span observation. It does not meet the hotter-preparation constraint h ≥ 0.1. It concerns the asymptotic slow projection alone.

| Triple | K (rounded) | Applicable | R/max(a,b,d), lower bound |
|---|---:|:---:|---:|
|123|1594999.97|+|0.769811638932785|
|124|1000505.00|+|0.001010131537216|
|134|1.011806|+|0.001035258483432|
|234|0.455568|−|0.001013677021772|

Here + means K > 1. The limiting triple is 124. Both raw residuals are strictly positive in every triple, as the verification output records. There is no ambiguous branch.

## Verification

Run `python3 -B -S evidence/certify.py` in a fresh directory containing the evidence folder. It uses only Python integers and rational input parsing. An interval is a pair of integers in units of 10^(-48). Operations round outwards, including the reciprocal of an interval of definite sign. For exp(−x) on [0,6], consecutive Taylor truncations at degrees 89 and 90 give lower and upper bounds by the alternating tail estimate. The input checks, branch decisions and all subsequent signs use interval endpoints. Printed bounds round outwards to 15 decimal places.

In more detail, let L = −M^T, so (Lf)_i = Σ_j q_j d_ij (f_i − f_j). Positivity and symmetry of the conductances make L positive semidefinite in the q-weighted inner product with kernel the constants, by its sum of squared differences. In the three coordinates g_i = f_i − f_1 indexed by i = 2,3,4, the induced operator is

    A_ij = δ_ij Σ_k q_k d_ik + q_j(d_1j − d_ij),   d_ii = 0.

Indeed, these are the differences (Lf)_i − (Lf)_1. The weighted mean-zero space is invariant, and the difference map gives an isomorphism on this space. The three roots of det(A − t I) are therefore the positive decay rates. Three disjoint sign-changing brackets exhaust this cubic and ensure simplicity. Bisection gives the enclosures

    [1.038536055628642, 1.038536055628643]
    [2.805844763869631, 2.805844763869632]
    [4.706246850246853, 4.706246850246854].

Taking the cross product of the last two rows at the first root gives a null vector. Append a leading zero, subtract its q-weighted mean, and normalize the first component to 1. The mean is certified nonzero before dividing, so the cross product is nonzero as well. The resulting f is approximately (1, −0.75279447549, −0.30926877928, −0.00096174370). Direct interval evaluation of the normalized expectations gives

    −0.015756250191459 ≤ b(h) ≤ −0.015756250191458
    −0.015908606353857 ≤ b(c) ≤ −0.015908606353856.

Both are negative, so the prescribed gain is 1 − b(h)/b(c).

## Discovery and limits

The search in `evidence/search.cpp` uses floating point, including a cubic solver. It is only a heuristic. To repeat the approximate scan, run `c++ -std=c++17 -O3 evidence/search.cpp -o search` and then `./search`. The exact check above only needs the chosen input. I fixed d14 = 1 and reduced x2 and d12 almost to zero. The high-energy state then has slow eigenvector entry near zero when its three conductances are nearly equal. Between h and c this state's Gibbs weight falls rapidly, increasing the magnitude of the normalized projection despite a declining magnitude of its numerator. Making d23 large can improve mixing of states 2 and 3, but forces d34 − d24 to grow for the 234 margin. I varied d23 and x3, solving approximately for three conductances at the margin constraints and then rounding with slack. There is no global optimality claim.
