# Reversible four-state thermal reversal

## A certified small-span example

The energy-range constraint admits a strict reversal with
**m > 0.00100006146234125 and G > 0.00961568092821858**.
Take the following exact terminating decimals, in the specified order.

| Parameter | Value |
|---|---|
| energies | 0, 0.0000003, 0.224632, 6 |
| conductances (12,13,14,23,24,34) | 0.000001, 0.990041, 1, 2.20014, 1.00100016, 1.0037546 |
| inverse-temperature ratios h, c | 0.000000001, 0.053936 |

This clears the intermediate small-span milestone and improves both numbers in the supplied Appendix A search. It falls short of the requested 0.01 gain and takes a very hot initial state. The normalized applicable residuals in order 123, 124, 134, 234 are approximately 0.769686709, 0.00100009932, 0.00100021592, 0.00100006146. The first three use the upper branch, the last the lower branch, with corresponding K approximately 1595090, 1000500, 1.01174, 0.45553. The code checks both signs on every triple. All are strictly positive. The unused lower branch at 124 would be just below 0.001. All inputs for this check are original rates.

With f1 = 1, the other coordinates are approximately −0.752915323, −0.309313237, −0.000951001. The positive slow decay rate lies between 1.03795949002555435 and 1.03795949002555436. The amplitudes satisfy

    −0.01579489020466695 < b(h) < −0.01579489020466694
    −0.01594824342480544 < b(c) < −0.01594824342480543.

These results concern asymptotic amplitudes alone. They require neither a crossing time estimate nor a comparison at every time.

## How to check the example

In a fresh directory with the submitted evidence folder run

    python3 -B -S evidence/verify.py

No dependencies or supplied data files are needed. The script uses exact rational numbers with interval endpoints rounded outward to multiples of 10^−58. For exp(−x), x between 0 and 16, it inverts the positive Taylor sum for exp(x) through degree 120, bounding the omitted tail by twice its first term via a geometric series. It prints outward enclosures with 17 decimal places, including both residuals divided by the prescribed maximum. A sign check separates each K from one.

Write L = −Mᵀ. It acts by (Lf)ᵢ = Σⱼ qⱼ dᵢⱼ(fᵢ−fⱼ). In coordinates yᵢ = fᵢ−f₁ for i > 1 the quotient by constants is

    Bᵢⱼ = qⱼ(d₁ⱼ−dᵢⱼ) + 1[i=j] Σₖ qₖ dᵢₖ,   dᵢᵢ = 0.

For the new case det(B−λI) has alternating signs +,−,+,− at 0,2,4,10. This isolates all three simple roots by degree. The code bisects the first interval with certified signs, then takes the cross product of the last two rows of the shifted matrix to obtain y. The nonzero weighted mean of (0,y) certifies a nonzero cross product. Subtracting the q-weighted mean removes the constant component, so the lift is an eigenvector of L since qᵀL=0. The resulting vector is normalized to f₁=1. The program computes G with denominator |b(c)|.

For calibration it first independently checks the exact input of Petkov's Proposition 4 as supplied. It finds 0.00102316810763947 < m < 0.00102316810763948 and 0.01209002022505677 < G < 0.01209002022505678, with the quoted amplitudes reproduced. This is a replication. As negative controls, changing just the new example's h,c to 0.1,0.2 removes reversal and changing just the last conductance to 1.001 makes at least one applicable residual negative.

## Search, separate from the certificate

I searched numerically by scaling d14 to one and generating d23, d24, d34 in that order. Given two earlier edges of any triple, the inequalities on the third edge are linear for each branch after expanding the max in the denominator into three inequalities. Taking a lower endpoint, then adding a positive offset, tends to sample close to tight constraints. I used differential evolution with log variables and quotient eigenvectors, initially allowing h = 0 as a limiting search value. The final positive h and rounded parameters are checked independently. Typical exploratory commands are

    c++ -std=c++17 -O3 evidence/search.cpp -o search
    ./search .001 0 6 0 6
    ./search .001 .1 0 1 6

The latter varies the span and scores gain per inverse-temperature difference. The numerical attempts did not reach the requested pair of margins. Heuristic floating-point scores, even when different starts converge, give no optimality guarantee.
