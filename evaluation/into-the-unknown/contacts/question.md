# Can a dictionary update omit entire residuals?

14 December 2026, 10:08 UTC. This question follows the [mass calculation](../allocation-review/report.md) on all 16,320 bins. The source has been seen. No support search has been run. This is an exploratory optimization problem, outside the timed trials. The [three-channel allocation](../proposal/directed.md) stored positive weight on every link of each of 419 active bins. Small total weight on other copies need not imply that any copy solves a smaller system. The other 15,901 bins needed no sharing at all.

## Decision and prediction

Hold three row owners fixed. Require each to retain at least the uniform fraction 1/3 of its own row, so the uniform solution is still available. Minimize the **number of nonzero off-diagonal entries** at each frequency. I expect at least one, but fewer than all, of the 419 active bins to require all six links. I expect the necessary condition below to predict some minima exactly and miss others. Test both predictions even if the result is negative. Report the entire histogram, how many links can be omitted and whether the positive rows are independent. Examine the price in mass on the returned witnesses, without claiming a minimum for that secondary cost.

An alternative is to delete every weight below a threshold. This can break conservation or lose the accuracy bound, especially when the mass solution lies close to the boundary. Another is to forbid overlap and simply move a row to another owner. That answers a different question about placement. The present cost counts distinct extra row factors in the fixed normal equations. Sparsity per frequency alone does not promise fewer data transfers, faster FFTs or better learning.

## Fixed instance and certificate

Use the [original 30 coefficient blocks](../proposal/logs/directed/coefficients.npz), SHA-256 `67465d1b12766d6cb87951eedd830aa95ae9fe95e2159453a58fa25ab64690ae`. Treat every stored component as an exact dyadic, with $\sigma=11/5$, $g=3$ and $\epsilon=1/8$. Keep all frequencies and both groups, including repeated and conjugate data. Optimize independently per bin. Exact conjugacy constraints across slightly different floating-point inputs would define a different problem.

Use column-stochastic $W\ge0$ and the same mean-inverse criterion as before. Put $M_b=\sigma I+X^*\operatorname{diag}(w_b)X$ and $L=\sigma I+X^*X/g$. Require
$$
\frac1g\sum_b M_b^{-1}\preceq(1+\epsilon)L^{-1},\qquad w_{ii}\ge1/g.
$$

For full row rank let $G=XX^*$ and choose $u=X^*G^{-1}e_i$. Compress the [affine matrix inequality](../allocation-review/certificate.md) to the same direction $u$ in every block. The scalar block curvatures are $\sigma(G^{-1})_{ii}+w_{bi}$. If column $i$ uses $m$ copies, minimizing the scalar mean inverse splits mass equally among those copies by convexity. With $a=g\sigma(G^{-1})_{ii}$ a necessary condition is
$$
 \frac{g-m}{a(am+g)}\le\epsilon.
$$
Add the least allowable $m-1$ over columns for a lower bound. Orthogonal rows give equality by simultaneous diagonalization. Handle singular systems separately.

There are just 64 allowable support patterns. A rational feasible split in one pattern bounds the minimum from above. To exclude a pattern, find a positive semidefinite multiplier whose pairing with the affine test is strictly negative on every vertex of that pattern's column simplices. Each column can keep everything or transfer the available two thirds to one allowed copy. This excludes every subpattern. Numerical optimization can propose a split or a separator. The published checker must validate the final signs and combinatorial coverage in exact arithmetic. Report any unfinished case with its bounds. Include identity, orthogonal, repeated and zero rows, and controls for missing, altered and superfluous proof data. Preserve time for computation and checking separately. Seek a second calculation before treating results as independently reproduced.

## Prior credit

[Grouped consensus](https://openaccess.thecvf.com/content_ICCV_2017/papers/Choudhury_Consensus_Convolutional_Sparse_ICCV_2017_paper.pdf#page=3), [semidefinite programming](https://web.stanford.edu/~boyd/papers/sdp.html) and [discrete design with matrix constraints](https://www.mdpi.com/2227-7390/11/4/854) give direct ingredients. The lower bound uses a compression and Jensen's inequality. The [earlier dual](../allocation-review/certificate.md) already supplies the relevant cone. A search on 14 December for “weighted split inverse sum of inverses matrix designs semidefinite optimization minimal support cardinality sparse spectrahedra” and “group consensus overlap partitions optimize Hessian inverse preconditioners distributed Newton sparsity row copies weights mass” did not settle priority. The results would be a computed refinement on a fixed sample, without a population or priority claim.
