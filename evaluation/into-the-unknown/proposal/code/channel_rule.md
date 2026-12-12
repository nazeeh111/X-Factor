# Smallest symmetric mixing for a whole color group

Follow-up prediction of 2026-12-12 21:52 UTC. This is a post-pilot extension. The projection checks, conditioning probes, compact anchors and first sensitivity panels were already visible. No solver or numerical test has yet been written for the following rule. A pair split on three channels treats one differently. Can we remove this dependence on the order of the channels and keep the derivative guarantee with the least symmetric sharing?

## Claim and boundary

At one frequency write $X\in\mathbb C^{g\times M}$ for the g coefficient rows in one image, with channel-specific maps and shared dictionary. For each residual row allocate its squared loss among g copies. Require the **realized allocation matrix** to commute with all simultaneous permutations of copy and residual labels, be nonnegative with column sums one, and put at least as much on the designated copy as on any other. The two permutation orbits of matrix entries are the diagonal and its complement. The matrix must therefore be $t I+(1-t)\mathbf1\mathbf1^\top/g$, $0\le t\le1$. This is a restriction. A covariant map from data to allocations may have many more outputs. Minimize the off-diagonal mass $(g-1)(1-t)$ at a prescribed relative inverse discrepancy $\varepsilon>0$.

Let $L=\sigma I+X^*X/g$ with $\sigma>0$. Write $Q=XL^{-1/2}$ and $J_i=Q^*(e_i e_i^\top-I/g)Q$. Each relative local system is $I+tJ_i\succ0$. Compare the arithmetic mean of its inverse to the identity. This is the fixed-code linear response before support and unit projection. There is no guarantee of smaller final reconstruction loss. The mean minus identity is positive semidefinite by convexity of inversion, or directly by

$$
g^{-1}\sum_i (I+tJ_i)^{-1}-I
=t^2 g^{-1}\sum_i J_i^2 (I+tJ_i)^{-1}.
$$

The cancellation uses $\sum_i J_i=0$ and requires no commutation across copies.

Stack the $J_i$ in a block diagonal matrix $D$. Set $E=\mathbf1\otimes I/\sqrt{g}$ and $P=EE^*$. The discrepancy stays within the operator norm budget precisely if

$$
E^*(I+tD)^{-1}E\preceq(1+\varepsilon)I
\quad\Longleftrightarrow\quad
I-P/(1+\varepsilon)+tD\succeq0.
$$

The equivalence follows by taking the two Schur complements of the same block matrix. The inverse square root of the constant term is $A=I+(\sqrt{1+1/\varepsilon}-1)P$. Therefore the largest feasible contrast, hence the least off-diagonal mass in this family, is

$$
t_*=\frac{1}{\max(1,-\lambda_{\min}(A D A))}.
$$

The chosen rule has the required symmetry across relabelings, as they conjugate the blocks and leave the common subspace invariant. Full-rank codes are unnecessary. We can reduce the computation to order $g^2$, even if the number of filters is much larger. The polar decomposition of $Q$ gives the same active operators on residual coordinates using $R=(QQ^*)^{1/2}$ and blocks $R(e_i e_i^\top-I/g)R$. Extra dimensions on either side of the partial isometry contribute only zero eigenvalues, which cannot change the threshold. Compute $R$ by diagonalizing $XX^*$ and replacing $s$ by $\sqrt{s/(\sigma+s/g)}$. At $g=2$ recover the registered pair rule $t_*=\min(1,\sqrt{\varepsilon/(1+\varepsilon)}/j)$ with the convention at zero. For $\varepsilon=1/8$ the factor $A$ is $I+2P$.

Quadratic consensus and virtual row groups follow from [Choudhury et al.](https://openaccess.thecvf.com/content_ICCV_2017/papers/Choudhury_Consensus_Convolutional_Sparse_ICCV_2017_paper.pdf). [Bauschke, Moffat and Wang](https://arxiv.org/abs/0910.3705) study resolvent averages of matrices. [Boyd and Vandenberghe](https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf) present the matrix fractional function and Schur complement. [Xu et al.](https://proceedings.mlr.press/v70/xu17c/xu17c.pdf) adapt consensus penalties. These establish ingredients. The candidate contribution here is their specific application to choosing how much of each color residual to share at each frequency, with a small exact threshold calculation. I do not claim that operator convexity, a Schur complement, permutation symmetry or these solvers are new. Priority for the combination is unknown.

## Planned checks

1. Compare to a dense high-dimensional inverse calculation and bisection under real and complex inputs, rank-deficient, repeated, zero and noncommuting rows. Test two to five rows, including more rows than filters. Verify lower and upper endpoints, active feasibility and strict violation for a larger contrast. Confirm agreement with the pair formula. Compare cost to a conservative bound based on $j=\|XX^*\|/(g\sigma+\|XX^*\|)$, which ensures $-jI\preceq J_i\preceq(g-1)jI$. By the chord bound on $(1+t x)^{-1}$ the gap is at most $(g-1)(tj)^2/[(1-tj)(1+(g-1)tj)]$. Invert that scalar inequality and verify feasibility and order.
2. Use the same shared iteration with g=3 channels per image and matched dual initialization. Check every permutation on fixed codes over several successive updates. The two-channel pairing on three-channel data is a negative control. Use extreme allocations matching singleton and pooled solves. Check the singleton against the actual SPORCO color reference.
3. Run on the two 32×32 MIR crops from the earlier split experiment, eight 8×8 filters, seed 345 and one new seed 2217. Keep the parameters, selection order, 250 steps, discrepancy 1/8, sparse penalty 0.1, coding penalty 3 and copy penalty 2.2. Compare to singleton, paired and conservative whole-channel sharing. Preserve failures, normalize per-filter as before, measure active fractions, time and final losses. Compare to a cyclic permutation of channels with the same initialization. This is development work, separate from the registered 48-panel comparison.
