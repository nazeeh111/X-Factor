# Reproducing the finite-temperature triplet counterexamples

A four-level system can show a direct Markovian Mpemba effect even when all four triplets fail Avitan, Factor and Gelbwaser-Klimovsky’s Eq. (3). This reproduces the explicit counterexample of The Omega Institute and the less extreme rational variant in Proposition 4 of Samuil Petkov’s preprint. The source paper's analytic theorem concerns a zero-temperature bath and strong violations in every triplet. [O12](https://openquantumproblems.com/p/O12), [Avitan et al., Eq. (3) and supplement](https://arxiv.org/html/2603.04567v1), [Omega Institute PR #17892](https://github.com/the-omega-institute/trureturing/pull/17892), [Petkov, Proposition 4](https://hexagonmath.org/pdf/2611.00660v1#page=6)

Run both Python 3 scripts from this directory. They use only the standard library. All acceptance checks use rational values or intervals with exact rational endpoints. Decimal displays are rounded.

```sh
python3 -B -O check_omega.py
python3 -B -O check_petkov.py
```

## Omega Institute witness

The fixture gives the published energies, bath parameter and six rates. The coefficient triples are for the affine form $c_0+c_1\mu+c_2r$, where $r=w_4$, $w_i=16^{-n_i}$, and $\mu=(g\cdot w)/\sum_iw_i$. Their order is $a_{12},a_{13},a_{14},a_{23},a_{24},a_{34}$. We use $a_{ij}$ for the rate from level $j$ to level $i$. Detailed balance gives $a_{ji}=a_{ij}w_j/w_i$. Diagonal entries make the columns sum to zero. The supplement (S10)–(S14) applies the triplet rules to these original rates. [Original supplement](https://arxiv.org/html/2603.04567v1), [Pinned Lean source](https://raw.githubusercontent.com/the-omega-institute/trureturing/0450f72cbceab45a1507e3e5be932d9b9c110988/D5/S3/StatisticalMechanics/MarkovMpembaTripletRefutation.lean)

For each triplet $i<j<k$, set $x=w_j/w_i$, $y=w_k/w_j$, and $\kappa=(a_{ik}+a_{jk})/[a_{ij}(1+x)]$. Both Eq. (3) residuals are negative in every triplet.

| Triplet | $\kappa$ | Residual for $\kappa\geq 1$ | Residual for $\kappa\leq 1$ |
| --- | ---: | ---: | ---: |
| 123 | 2.468916 | -0.480809 | -0.911973 |
| 124 | 2.086657 | -0.025203 | -0.510279 |
| 134 | 1.086005 | -0.067392 | -0.094392 |
| 234 | 0.658824 | -0.437500 | -0.062500 |

The two known eigenvalues are $0$ and $-1$, and the latter has left eigenvector $f=g-\mu\mathbf{1}$. Detailed balance makes $M$ similar to a real symmetric matrix. If $S=\operatorname{tr}M+1$ and $P=[S^2-(\operatorname{tr}(M^2)-1)]/2$, the other two eigenvalues have sum $S$ and product $P$. Adding 1 to each gives a negative sum and a positive product, which puts both below $-1$. Their discriminant is strictly positive.

The overlap $\rho(\beta)=f^T\pi(\beta)$ is proportional to $b_2$ by a fixed nonzero normalization. Let $z=16^{-\beta}$ with the bath at $z_b=1/16$. The absolute overlap is 0 at the bath, about 0.489297857 at $z=127/128$, about 0.489037087 at the hotter input $z=1023/1024$, and about 0.488949939 at the infinite-temperature boundary $z=1$. The colder side $0\le z\le z_b$ has overlap at most 0.061051 in magnitude by the elementary numerator bound in the checker. Continuity on $[0,1]$ puts a maximum strictly inside $(z_b,1)$, at a finite positive temperature above the bath.

Six deliberately changed cases fail, including a nonpositive transition rate, a qualifying triplet, a wrong eigenvector, a genuine but faster eigenmode, reversed initial temperatures, and a pair of temperatures without inversion.

## Petkov's rational variant

Proposition 4 uses a highest-level Gibbs weight of about $3.02\times10^{-7}$ relative to the ground level. The minimum applicable relative triplet failure margin is greater than 0.001023, and the cooler preparation’s slow-mode amplitude exceeds the hotter one’s by more than 1.22%. The checker brackets all three nonzero eigenvalues with exact determinant sign tests, encloses the left eigenvector using interval Cramer solves and checks the overlap difference. An incorrect eigenvalue bracket and a pair of temperatures without inversion fail. [Petkov, Proposition 4](https://hexagonmath.org/pdf/2611.00660v1#page=6)

For the Petkov variant, the ground-level escape rate $\gamma_1$ is smaller than the spectral gap. Eliminating an omitted level from the left eigenvector equation introduces terms with denominator $\gamma_1+\lambda_2$. The original triplets omit these terms, which depend on the full generator’s eigenvalue. The September follow-up’s Fig. 5 samples $\beta_b E_i\leq5$. Our two reproduced examples have dimensionless energy spans of about 177 and 15, outside that range. [Petkov, Section 6](https://hexagonmath.org/pdf/2611.00660v1#page=6), [Gelbwaser-Klimovsky, Sect. II](https://arxiv.org/html/2609.09988v1#S2)

The October 16 PR reports a successful Lean run of a refutation using a strict amplitude-inversion predicate. The pinned Lean statement and construction were inspected. These Python scripts reproduce the instances and check the registry’s maximum wording directly. Samuil Petkov’s separately posted preprint is dated September 12, 2026 and was posted on Hexagon November 19, 2026. Its posting date and the PR merge date establish those public records. Each construction retains its source attribution. [Pinned Lean source](https://raw.githubusercontent.com/the-omega-institute/trureturing/0450f72cbceab45a1507e3e5be932d9b9c110988/D5/S3/StatisticalMechanics/MarkovMpembaTripletRefutation.lean), [Petkov metadata and provenance](https://hexagonmath.org/2611.00660v1)

An independent reviewer reconstructed the spectrum, triplet inequalities and existence of the interior maximum from the raw witness and original problem. [Independent report](review/REVIEW.md) · [Exact replay](review/check.py)
