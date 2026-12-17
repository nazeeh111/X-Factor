# A sharp allocation when the two rows are known

Registered 14 December 2026 05:55 UTC, before implementing or testing this rule. This follows the paired and whole-channel pilots, the 48 public sensitivity panels, the three-seed envelope study and its tie repair. It tests a new choice of the two local residual metrics in the existing dictionary iteration. It cannot earn credit in the earlier comparisons.

## Prediction

Given two rows, can one minimize sharing over **all** nonnegative allocations with column sums one? There are no symmetry or row sum constraints. The two local systems have the same positive penalty $\sigma$ and equal averaging weight. This result uses realized coefficient maps at one frequency. The earlier [envelope optimum](envelopes.md) concerned a whole uncertainty set. The [symmetric result](channel_rule.md) used a single contrast for the group.

Write $L=\sigma I+X^*X/2$ and $R=XL^{-1/2}/\sqrt{2}$. Let $P_i=r_i^*r_i$ be the Gram of each row of $R$. A contrast $t_i\in[-1,1]$ gives row $i$ mass $(1+t_i)/2$ at its own copy and $(1-t_i)/2$ at the other. Thus the two normalized Hessians are $I\pm D$ with $D=t_1P_1-t_2P_2$. The inverse mean gap is $(I-D^2)^{-1}-I$, with norm at most $\varepsilon$ iff $\|D\|\le\beta=\sqrt{\varepsilon/(1+\varepsilon)}$. Total mass shared across both rows equals $1-(t_1+t_2)/2$.

There is a **greatest feasible pair coordinate by coordinate**. It therefore uniquely minimizes total sharing and any positive weighted version. An initially negative contrast can be clamped to zero. If only one is negative, this decreases the absolute semidefinite sum. If both are negative clamp both together. Hence restrict to the nonnegative square.

Relabel rows so $p=\|r_1\|^2\ge q=\|r_2\|^2$. Let $d=1-|r_1r_2^*|^2/(pq)$, using $d=1$ for zero product. Put $x=p t_1$ and $y=q t_2$. On the row span, padding with zeros to dimension two if needed, the two eigenvalues have sum $x-y$ and product $-dxy$. The norm constraint reduces to
$$
dxy+\beta|x-y|\le\beta^2,\qquad
x\le f(y),\quad y\le f(x),\qquad
f(u)=\beta\frac{\beta+u}{\beta+du}.
$$
The first inequality is equivalent to the pair. The function $f$ is nondecreasing and $f(u)\ge u$ exactly when $du^2\le\beta^2$. If $d>0$ and $y>\beta/\sqrt d$ then $x<y$ and $y\le f(x)\le f(y)<y$, impossible. The maximal values are
$$
y_*=\min(q,\beta/\sqrt d),\qquad x_*=\min(p,f(y_*)).
$$
Use $+\infty$ for the second argument at $d=0$. These coordinates dominate every feasible pair by the preceding bound and monotonicity. They are feasible because $x_*\ge y_*$ and $f(x_*)\ge f(y_*)\ge y_*$. Divide by the respective squared norms, choosing one for any zero row. Ties $p=q$ yield equal contrasts. Complementary weights act on both the regressors and the data. The mass saving concerns the local quadratic. It makes no prediction about rank, arithmetic work, convergence or final reconstruction.

## Checks to run

1. Verify complex, real, rank-one, repeated, zero, orthogonal and nearly collinear rows, including one filter. Compare to full coefficient-space inverses, independent projection of the feasible set onto each coordinate by numerical search, and feasible perturbations over the whole square including negative contrasts. Check both row orders, a strict reduction and equal-sharing limits. Verify that further increasing a nonsaturated optimum while holding the other fixed is infeasible.
2. On two-channel MIR crops run the common scalar dictionary across channels, with one pair per image and channel-specific codes. Also use a three-channel vector dictionary with one image pair and shared maps. Use K=2, 32 by 32, M=8 filters of size 8, $\lambda=0.1$, $\rho=3$, $\sigma=2.2$, $\varepsilon=1/8$ and exactly 250 steps. Use two new seeds 3209 and 8263. Use identical inputs for singleton consensus including a SPORCO reference, the guarded symmetric pair and the asymmetric rule. Compare both allocations at the asymmetric solver's coefficients for every pair. Probe direct inverses at steps 1, 10, 50, 100 and 250, including DC and inactive bins. Check spatial conjugacy and the actual split weights. Keep every run, even if the solution stays at zero coefficients.
3. Evaluate every final dictionary on the earlier four Barbara crops with 60 fixed-code iterations and a dual gap, using the registered preprocessing. These are development data. Compare losses, last-ten variation, sharing and time, never inferring generalization from one image. Test a simultaneous exchange of the two input channels in the scalar representation and the two images in the vector representation at one seed. Equality is expected up to roundoff.
4. The derivation uses elementary rank-two linear algebra and [grouped consensus](framework_plan.md). [Casazza and Chen](https://arxiv.org/abs/1510.01653) already optimize operator norm under frame scaling. [Dereziński and Mahoney](https://arxiv.org/abs/1905.11546) already address inverse bias by reweighting the estimates. Here the scaled object is a signed difference under column conservation before inverting. The question is the greatest feasible pair of retained masses. No priority claim follows from these comparisons.
