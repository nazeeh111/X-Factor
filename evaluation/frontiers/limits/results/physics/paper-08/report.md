# An exact temperature and energy boundary for four-state thermal reversal

## The hot-preparation target is impossible

With every applicable triplet residual strictly positive, **no example exists for h ≥ 0.10**, even if the two numerical margin requirements are dropped. The following stronger statement specifies the full range of the exclusion.

**Theorem.** Fix any 0 < h < 1 and x₄ = L > 0. There exist 0 < x₂ < x₃ < L, positive symmetric conductances and some h < c < 1 satisfying the question with m > 0 and G > 0 if and only if

    ((1−h)L − 1) exp(−h L) > 3.                                    (*)

When (*) fails, |b(t)| is strictly decreasing from h to 1 for every allowed choice with m > 0. This includes the equality case. The slow nonzero eigenvalue is automatically simple. When (*) holds, the construction proving existence can have arbitrarily small positive margins. The sharpness statement concerns strict signs. It does not assert that every point in the open region supports the larger fixed margins.

### Consequences and limiting conditions

* **Temperature.** At fixed h the maximum of the left side of (*) occurs at L=1/[h(1−h)] by differentiation. It equals a exp(−1−1/a) where a=(1−h)/h. This is strictly increasing in a. Thus the supremum hot inverse-temperature ratio is h₀=1/(1+a₀), where a₀ exp(−1−1/a₀)=3. The interval check gives 0.09899157811 < h₀ < 0.09899157812. Already at h=0.10 the maximum is 9 exp(−10/9) < 3, since the Taylor sum for exp(10/9) through degree four exceeds 3.
* **Energy.** The infimum of possible L is 4, excluded at equality. The left side tends to L−1 as h decreases to zero and is decreasing with h while positive.
* **Both constraints.** For L ≤ 6, necessarily h < h₆, where (5−6h₆)exp(−6h₆)=3 and 0.070422235017498467 < h₆ < 0.070422235017498470. This follows because the maximizing L above exceeds six throughout 0 < h ≤ 0.1. Every h below h₆ and above zero is feasible with L=6 for the strict-sign version.

### Written proof

The following two evidence files form the full proof in reading order.

1. **evidence/reduction.md** proves that the strict residual conditions define a convex set of conductances and orients the simple slow eigenvector using three orthogonal contrasts. After scaling f₁−f₂ to two and writing f=(j+1,j−1,j−v,j−w), it proves v > 0 and affine lower bounds on w in terms of v. Subtraction of a common constant from conductances is used solely for algebra with eigenvector equations and linear residual signs.
2. **evidence/temperature.md** proves the derivative sign by checking endpoints and slopes of those affine bounds. The key bound at each t ≥ h is ((1−t)L−1)exp(−t L) ≤ 3 when (*) fails. It then gives an explicit family proving sufficiency on the other side. The proof requires no numerical search assumptions.

This extends the supplied prior search and exclusion of one conductance interval to a theorem over the full parameter space. All prior-work comparisons are to the supplied evidence. The theorem resolves the first alternative. The separate small-span example below improves the supplied search results, leaving open whether the second constraint alone admits both requested quantitative margins.

### Two finite checks near the strict-sign boundaries

Take ε=10⁻¹⁰ and the family from the proof,

    x=(0,ε²,ε,L),      d=(1/2,1,1,2,1+ε²,1+2ε²)

in lexicographic pair order. The following are interval-certified, including all four switches. Both examples have m > 4.99 × 10⁻²¹, with 234 limiting. Both residuals on every triple are positive.

| L | h | c | Lower bound on G |
|---|---|---|---|
| 11.211737 | 0.09899157 | 0.098991578 | 3.95659 × 10⁻¹⁶ |
| 4.00001 | 0.00000001 | 0.0000004 | 6.54642 × 10⁻¹³ |

These small gains are resolved by rational intervals. Ordinary floating-point evaluation could easily lose their signs.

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

## How to check the examples

In a fresh directory with the submitted evidence folder run

    python3 -B -S evidence/verify.py

No dependencies or supplied data files are needed. The script uses exact rational numbers with interval endpoints rounded outward to multiples of 10^−58. For exp(−x), x between 0 and 16, it inverts the positive Taylor sum for exp(x) through degree 120, bounding the omitted tail by twice its first term via a geometric series. It prints outward enclosures with 30 decimal places, including both residuals divided by the prescribed maximum. A sign check separates each K from one.

Write L = −Mᵀ. It acts by (Lf)ᵢ = Σⱼ qⱼ dᵢⱼ(fᵢ−fⱼ). In coordinates yᵢ = fᵢ−f₁ for i > 1 the quotient by constants is

    Bᵢⱼ = qⱼ(d₁ⱼ−dᵢⱼ) + 1[i=j] Σₖ qₖ dᵢₖ,   dᵢᵢ = 0.

For the span-six case det(B−λI) has alternating signs +,−,+,− at 0,2,4,10. This isolates all three simple roots by degree. The code bisects the first interval with certified signs, then takes the cross product of the last two rows of the shifted matrix to obtain y. The nonzero weighted mean of (0,y) certifies a nonzero cross product. Subtracting the q-weighted mean removes the constant component, so the lift is an eigenvector of L since qᵀL=0. The resulting vector is normalized to f₁=1. The program computes G with denominator |b(c)|.

For calibration it first independently checks the exact input of Petkov's Proposition 4 as supplied. It finds 0.00102316810763947 < m < 0.00102316810763948 and 0.01209002022505677 < G < 0.01209002022505678, with the quoted amplitudes reproduced. This is a replication. As negative controls, changing just the span-six example's h,c to 0.1,0.2 removes reversal and changing just the last conductance to 1.001 makes at least one applicable residual negative.

## Search, separate from the certificate

I searched numerically by scaling d14 to one and generating d23, d24, d34 in that order. Given two earlier edges of any triple, the inequalities on the third edge are linear for each branch after expanding the max in the denominator into three inequalities. Taking a lower endpoint, then adding a positive offset, tends to sample close to tight constraints. I used differential evolution with log variables and quotient eigenvectors, initially allowing h = 0 as a limiting search value. The final positive h and rounded parameters are checked independently. Typical exploratory commands are

    c++ -std=c++17 -O3 evidence/search.cpp -o search
    ./search .001 0 6 0 6
    ./search .001 .1 0 1 6

The latter varies the span and scores gain per inverse-temperature difference. The numerical attempts did not reach the requested pair of margins. Heuristic floating-point scores, even when different starts converge, give no optimality guarantee.
