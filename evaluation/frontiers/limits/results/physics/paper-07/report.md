# Four-state thermal reversal at span six

Take the model and the two residual branches as in the question. My small-span example uses these exact decimal data, with conductances in lexicographic pair order.

    x = (0, 0.00000226, 0.224855, 6)
    d = (0.000001, 0.990028, 1, 2.2012, 1.0010031, 1.0037624)
    h = 0.000001, c = 0.0539174

This certifies m > 0.00100107903828 and G > 0.00960825167130. It exceeds the supplied small-span search report on both margins and attains the intermediate target. G is below 0.01 and h is below 0.10.

## Proof by rational enclosures

From the submission directory run

    python3 -B -S evidence/check.py

Use ordinary Python 3 with assertions enabled. This standalone script contains all numeric inputs. It uses exact fractions for the initial bounds, then fixed-point intervals on a grid of step 10^-65 with outward rounding. For positive r at most 20 the Taylor sum through degree 100 for exp(r) underestimates it by at most twice the next term since successive terms have ratio below 1/2 thereafter. Inversion bounds exp(-r). All display endpoints round outward too.

Write H = -M^T. Its off-diagonal entries are -q_j d_ij in row i, and its row sums vanish. Multiplication of H on the left by diag(q) gives a connected symmetric weighted graph Laplacian with weights q_i q_j d_ij. Thus H is self-adjoint for the q-weighted inner product, has kernel the constants, and has three positive eigenvalues. On the quotient by constants use coordinates f_i-f_1 for i=2,3,4. The resulting matrix A has entries H_ij-H_1j for i,j=2,3,4. These three positive eigenvalues are the roots of det(A-tI).

The code verifies signs +,-,+,- at 0,2,3.3,15 for the new example and 0,2,10,100 for the supplied control. These disjoint sign changes account for the full degree, proving simplicity and isolating the least eigenvalue. It bisects the first bracket 150 times, checking signs at every step. The first two rows of A-tI at that root have a cross product forming a kernel vector, shown nonzero by its nonvanishing lifted mean below. Lift by inserting initial component zero to give g. Since Hg-tg is constant and the q-weighted mean of Hg is zero, subtracting the mean of g yields an eigenvector. The normalization used is f = 1 - g/mean_q(g), with all divisors checked away from zero. This is a left eigenvector of M for eigenvalue -t. The two normalized weighted means of f give b(h), b(c), and the code computes 1-|b(h)|/|b(c)|.

For the new example t is between 1.03783013127989 and 1.03783013127990. The noninitial components of f are about -0.752855612, -0.309458828, -0.000953463. The bounds give

    -0.01581698134342 <= b(h) <= -0.01581698134341
    -0.01597042924692 <= b(c) <= -0.01597042924691
     0.00960825167130 <= G    <=  0.00960825167131

The residuals use a=-H_ji, b=-H_ki and d=-H_kj directly. Both branch expressions have positive signs for each triple, and each switch is strict. The following are rounded summaries. The script prints full enclosures for K and both expressions divided by S=max(a,b,d).

| triple | K | selected branch | R/S |
|---|---:|---|---:|
|123|1595613.316|high|0.76994876485|
|124|1000501.549|high|0.00100107904|
|134|1.01175986|high|0.00100139453|
|234|0.45530996|low|0.00100112225|

The limiting triple is 124. The check on the supplied Petkov data uses exact rational powers and gives b(h) near -0.175982141013, b(c) near -0.178135806517, m in [0.00102316810763, 0.00102316810764] and G in [0.01209002022505, 0.01209002022506]. That is a control only.

## Search and limitations

I fixed d14=1 by time scaling and searched in double precision using differential evolution. I set d24 and d34 near their lower residual bounds from 124 and 134 on the high branch and 234 on the low branch, then tested the actual switches. Small positive x2 and d12 improved the span-six result. A similar restricted search with h=0.1 and variable span did not find a reversal. This heuristic does not exclude other examples. All conclusions concern the slow-mode amplitude, without a claim about earlier times.
