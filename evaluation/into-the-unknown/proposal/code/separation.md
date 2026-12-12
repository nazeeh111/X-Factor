# Can the adaptive split be reproduced by fixed local spectra?

Follow-up prediction, 2026-12-12 21:05 UTC. This was derived after inspecting initial solver behavior, before running the following five-frequency test. It extends the [independent referee's two-bin argument](../../review/review.md) to the adaptive setting of the [registered design](framework_plan.md). The earlier argument used a prescribed frequency-dependent schedule. A constant row Gram need not activate an adaptive split.

Consider one dictionary step on a length-eight circle with full support. There are two images, two atoms and two channels. Use a real spatial unit impulse for atom 1 on channel 1 and for atom 2 on channel 2. Set the remaining entries to zero. Thus $G_f=I_2$. Set $X_f=x_f I_2$, $S_f=2X_fG_f$. At Fourier bins 0 to 4 use

$$
x_f \in (0,\ 1/2,\ 3/4,\ 1,\ 2)
$$

in that order. Reflect for conjugate pairs. Use unnormalized forward transforms, common penalty one, initial duals zero, exact local solves and no relaxation. These are real fixed codes. They need not occur on the first sparse coding step of a natural image.

Write $u=x_f^2$. With two complementary shares $a,1-a$, solving the two normal equations and averaging yields $\gamma(u)I$ before unit projection, where

$$
\gamma(u)=1+\tfrac12\left(\frac{a u}{1+a u}+
                              \frac{(1-a)u}{1+(1-a)u}\right).
$$

The adaptive rule has $j=u/(2+u)$. For $u\le1$ the minimum share is zero, so $(\gamma-1)/u=1/(2+2u)$ when $u>0$. At $u=4$ the rule selects $a=1/4$ and gives $\gamma=13/8$. The zero-share continuation would give $7/5$.

**Competing family.** Allow any finite number of local residual metrics $W_b(f)\succeq0$ with spectra independent of frequency. Their eigenvectors may vary arbitrarily. Use the same zero duals, positive fixed scalar penalties $\rho_b$, nonnegative fixed averaging weights summing to one, and the same projection. This includes hard partitions of fixed ranks after unitary row mixing, fixed scalar retuning, and static overlap. In bin $f$ the input to the projection is

$$
A_f=I+\sum_b w_b(\rho_b I+u W_b(f))^{-1}u W_b(f).
$$

At $u=0$ this equals the proposed map. Agreement after joint unit normalization requires the two pre-projection dictionaries to be proportional, separately for each atom across all pixels and channels. The zero bin fixes both constants to one. Thus agreement forces $A_f=\gamma(u)I$ at every bin. For $u>0$ the normalized trace gives

$$
m(u)=\frac{\operatorname{tr}(A_f-I)}{2u}
=\sum_i\frac{c_i}{u+\beta_i},\qquad
c_i>0,\quad \beta_i>0.
$$

Each positive eigenvalue $\lambda$ contributes weight $w_b/2$ with $\beta_i=\rho_b/\lambda$. Omit zero weights and eigenvalues. At least one term is necessary for agreement. Now $1/m$ is concave, strictly so unless all $\beta_i$ agree. Indeed $m m''\ge2(m')^2$ by Cauchy–Schwarz on the positive summands, with equality only when $1/(u+\beta_i)$ is constant over $i$. Agreement at the three distinct positive bins below or at unit power implies three collinear values of $1/m$ on the line $2+2u$. Strict concavity is impossible. With all $\beta_i$ equal the line therefore holds everywhere, contradicting the fourth positive bin.

This separates the projected map on one input from the stated class. It does not exclude frequency-dependent spectra, variable penalties, nonzero initial duals, non-scalar preconditioners or alternative couplings. In particular the new step is grouped consensus on a suitably chosen isometric embedding with changing spectra. It does not prove convergence, efficiency or publication priority. Test the actual implementation against the exact shares and projected impulse response. Test a permutation of whole copies with transported duals as a null case, and a direct full-space normal equation for each local solve.
