# Independent review of residual splitting for CDL

Reviewed 2026-12-12. Review packet `61e9ab3f42515964b233850df0426668f4ad831ad9ba91121aa3dcd1e50286ec` verified against the current files. I read the review brief, task contract, relevant paper sections and supplement through the packet. I also checked the authorized SPORCO source files identified below. This is an analytic and literature review. No solver was run. No submission or leaderboard was used.

## Decision

**Retain a specific, rank-bounded, frequency-varying overlap as a candidate.** Give prior credit for consensus on grouped rows, transformed-data consensus, channel stacking, matrix preconditioning and gradient averaging. In particular, the proposed filter step follows by substituting transformed rows into [Choudhury et al., ICCV 2017, Eqs. 4–7 and Algorithm 1](https://openaccess.thecvf.com/content_ICCV_2017/papers/Choudhury_Consensus_Convolutional_Sparse_ICCV_2017_paper.pdf#page=3) and using the required projection. The contribution available to test is the choice of residual decomposition, its equivalences and its effect on the alternating trajectory. I did not locate the specific paired, spectrum-dependent complementary split with unchanged sparse coding in the sources examined. Priority is unresolved.

| Finding | Risk | Implication and check |
|---|---|---|
| R1. Grouping examples | High | [Choudhury et al.](https://openaccess.thecvf.com/content_ICCV_2017/papers/Choudhury_Consensus_Convolutional_Sparse_ICCV_2017_paper.pdf#page=3) already group examples for the filter solve. Their [supplement, §1.1](https://openaccess.thecvf.com/content_ICCV_2017/supplemental/Choudhury_Consensus_Convolutional_Sparse_ICCV_2017_supplemental.pdf#page=1) also covers spatial overlap and coefficient consistency. Compare the proposed *loss allocation* to this explicit prior. |
| R2. Changing labels | High | A frequency-dependent permutation of complete blocks, with matching dual and initial state, is invisible. Check the unordered block normal equations frequency by frequency. A permutation that changes co-membership can change the result. |
| R3. Multiplying rows | High | A common window applied to every row in each of two copies leaves both local ranks potentially full. Count actual nonzero rows and independent copies. Scalar weights inside a loss can look like inverse penalty scaling locally. Check the full averaging and dual steps. |
| R4. Normalization | High | [Garcia-Cardona and Wohlberg, Eqs. 80 and 87](https://arxiv.org/pdf/1709.02893#page=7) give a unit sphere per channel and atom. SPORCO uses a single sphere per atom over channels. For multiple channels the two constraints differ. State the chosen convention explicitly alongside the reference results. |
| R5. Scope of proof | High | A projected step that differs on a common input can separate classes of update maps. An alternating empirical curve still needs its own evidence. The equality sphere in [Eq. 21](https://arxiv.org/pdf/1709.02893#page=3) is nonconvex. Standard convex ADMM guarantees do not establish convergence of this CDL run. |

## What the split actually changes

At a frequency suppress the hats. Let \(X\) have \(R\) rows and \(M\) columns, and let \(S\) have \(R\) rows and \(q\) columns. Shared filters give \((R,q)=(KC,1)\), whereas multi-channel filters give \((K,C)\). For fixed residual transforms \(U_b\) set

\[
 W_b=U_b^*U_b,\quad \sum_b W_b=I_R,\qquad
 H_b=X^*W_bX,\quad h_b=X^*W_bS .
\]

The local quadratic has normal equations
\((H_b+\rho I)d_b=h_b+\rho(g-u_b)\),
where \(u_b\) is the scaled dual and \(g\) is the projected dictionary. With relaxation parameter \(\eta\), set \(z_b=\eta d_b+(1-\eta)g\). Average \(z_b+u_b\), project the inverse spatial transform and write \(g^+\) for its DFT. Then set \(u_b^+=u_b+z_b-g^+\). Enforce conjugate symmetry on frequency pairs, with real operators at self-conjugate bins for a real per-copy realization. The same linear solve acts on every column of the right side. The joint projection can couple those columns.

The identity on the \(W_b\) preserves the summed fidelity **on consensus**. Off consensus, each copy sees its own \(H_b,h_b\). All the local updates already have the form of [Boyd et al., §7.1.1, Eqs. 7.2–7.8](https://web.stanford.edu/~boyd/papers/pdf/admm_distr_stats.pdf) on the virtual data \((U_bX,U_bS)\). Every positive semidefinite decomposition of the identity admits this factorization by taking matrix square roots, so this is a parameterization of quadratic losses.

A full alternating ordinary-CDL reparameterization by the same transformation of code arrays would also have to preserve their spatial \(\ell_1\) penalty. For a real Euclidean isometry preserving \(\ell_1\) on all inputs, each image of a basis vector has both norms equal to one. Expanding the squared \(\ell_1\) norm forces all cross-products of absolute values to vanish. Each column therefore has one entry of magnitude one, and columns occupy different positions by orthogonality. Commutation with spatial circular shifts then gives a signed row injection with a shift per row. A genuine two-copy split lacks this property. This excludes the suggested wholesale transformation of the codes. It leaves open other algorithmic equivalences, including the copy symmetry below.

### Exact equivalences and cost

* A left isometry acting *within* block \(b\) leaves \(W_b\) unchanged. For fixed inputs, even equality of \(H_b,h_b\) alone suffices. A single copy is independent of the row factorization. The summed gradient is also independent of it. A consensus gradient formed by averaging local gradients needs the factor \(B\) in the step size to recover the step based on the sum.
* Suppose the ordered pairs \((H_b,h_b)\) are related by a fixed permutation of copies at each frequency. Relabel that frequency of every local primal and dual the same way. Local solves and common relaxation commute with this operation. The copy sum is invariant before the spatial projection, so the projected dictionary agrees even though that projection mixes frequencies. Dual updates retain the same permutation. Induction applies across outer iterations when identical sparse coding is fed the same dictionary and the relabeling remains fixed. If the relabeling changes, the stored state needs explicit transport. Copy-specific penalties or controls also need transport.
* If \(W_b=I/B\) for all copies, equal initialized duals remain equal. Multiplying a local equation by \(B\) recovers the one-copy update with penalty \(B\rho\). This is related to the replication argument in [the original supplement, SIII.C, Eqs. S10–S12](https://arxiv.org/pdf/1709.02893#page=18). A direct collapse to one copy tests both the penalty and the state. Compare at fixed penalties or transport any changing penalties consistently.
* Hard singleton assignments are unaltered by frequency-wise relabeling. With larger groups, moving rows between groups may change the unordered local Grams and cross terms. Do not infer equivalence or inequivalence solely from a changed partition. A changed projected output on identical input is a sufficient separation.
* The rank of a block is at most \(\min(M,\operatorname{rank}W_b,\operatorname{rank}X)\). A positive common mask on all \(R\) rows gives two potentially rank-\(R\) subproblems. To cap local rank at two, pair rows and use two complementary blocks per pair, or put rows on a cycle and let row \(r\) place masses \(1-a_f,a_f\) in copies \(r,r+1\). Use square roots on *both* \(X,S\). The cycle has one copy per row, and \(a_f=0\) recovers singleton consensus without altering the state shape. Only two-row groups enjoy the paired proof that follows.

## A paired split with a measurable effect

Assign one pair of rows to two copies with
\(W_1=\operatorname{diag}(a_f,1-a_f)\) and \(W_2=I-W_1\).
For several pairs extend the weights by zeros outside the pair. One can use a fixed even real function of the training spectra. For instance a bounded profile times a scalar interpolation parameter has a singleton limit. For one odd row keep its singleton, accounting separately for its penalty in any pooled comparison.

Write \(t=2a_f-1\), \(H_{1,2}=H\pm t\Delta\) and \(h_{1,2}=h\pm t\delta\), where \(H,\Delta\) are the half-sum and half-difference of the two original single-row Grams, and \(h,\delta\) are their cross-term counterparts. Let \(L=\rho I+H\), \(m,n\) be the half-sum and half-difference of local solutions, and \(v,w\) those of the duals. Sum and subtract the two equations to obtain

\[
 Lm+t\Delta n=h+\rho(g-v),\qquad
 t\Delta m+Ln=t\delta-\rho w .
\]

Eliminating \(n\) gives

\[
 (L-t^2\Delta L^{-1}\Delta)m
 =h+\rho(g-v)-t\Delta L^{-1}(t\delta-\rho w).
\]

Changing the sign of \(t\) with \(w\mapsto-w\) swaps the two copies, even if done independently at different frequencies. At \(t=0\), \(m\) follows the pooled pair solve at penalty \(2\rho\). With many repeated pairs, each pair contributes the same multiplicity to the overall mean. With matched controls this recovers grouped consensus. At \(|t|=1\) every block has one active row.

For fixed coefficients and duals, the derivative of the unrelaxed mean solve with respect to \(g\) is \(\rho(L-t^2\Delta L^{-1}\Delta)^{-1}\). Since \(L\pm\Delta\succ0\), the Hermitian \(J=L^{-1/2}\Delta L^{-1/2}\) has norm below one. Thus

\[
 \left\|L^{1/2}(L-t^2\Delta L^{-1}\Delta)^{-1}L^{1/2}-I\right\|_2
 =\frac{t^2\|J\|_2^2}{1-t^2\|J\|_2^2}.
\]

Indeed the bracket is \((I-t^2J^2)^{-1}-I\), whose largest eigenvalue gives the expression. This gap increases with \(|t|\) when \(\Delta\ne0\), and is at most \(t^2/(1-t^2)\) for \(|t|<1\). It measures the local response to the dictionary, holding the dual state fixed. It neither orders the projected losses nor predicts the best final dictionary. When the original two row Grams agree, the mean equation reduces to the pooled one for every weight, even for different cross terms. That is another important null case.

### A projected counterexample

Take two training images, two atoms, two channels, two spatial samples with full support, no mean subtraction, zero initial duals, no relaxation and \(\rho=1\). Use an unnormalized spatial DFT for convolution. The two signals inside each parenthesis below are the two channels of a single atom. Set

\[
 g_1=((2,1),(1,2))/\sqrt{10},\qquad
 g_2=((1,2),(-2,-1))/\sqrt{10}.
\]

Each filter has joint norm one. Use diagonal impulse codes \(X_f=I_2\), write \(G_f\) for the transformed dictionary, and take \(S_f=2G_f\). Then
\[
 G_0=\begin{pmatrix}3&3\\3&-3\end{pmatrix}/\sqrt{10},\qquad
 G_\pi=\begin{pmatrix}1&-1\\-1&-1\end{pmatrix}/\sqrt{10}.
\]
Both are invertible. The input energies \(E_f=\|S_f\|_F^2\) are in ratio \(9:1\). The initial residual \(S_f-X_fG_f=G_f\) has the same energy ratio. For this example use \(a_f=1/4+(E_f-\min E)/(4(\max E-\min E))\), giving \(a_0=1/2,\ a_\pi=1/4\). This profile is illustrative. If used on flat data define a fallback before running.

Before projection, each local solution is
\([I+(I+W_b)^{-1}W_b]G_f\).
The mean is \(\gamma_f G_f\) with
\[
 \gamma_f=1+\tfrac12\left(\frac{a_f}{1+a_f}
      +\frac{1-a_f}{2-a_f}\right),\quad
 \gamma_0=\frac43,\qquad \gamma_\pi=\frac{46}{35}.
\]
The gains differ and each atom contains both frequencies. Unit normalization therefore changes the direction of each atom.

For *every* square unitary row mixing followed by a hard partition in the original row dimension, \(W_b=P_b\) are orthogonal projectors summing to identity. At any common scalar penalty \(\rho'>0\), the corresponding mean is
\([1+1/(B(1+\rho'))]G_f\) since \(P_b(\rho'I+P_b)^{-1}=P_b/(\rho'+1)\). It projects back to the original dictionary. This covers frequency-dependent square rotations and permutations, the DFT split and any scalar retuning under the stated conditions.

There is a stronger trace test. A static split gives a pre-projection action \(A_fG_f\) with \(A_f\) independent of frequency for these data. Even hard frequency-varying projectors of fixed block ranks with positive frequency-independent scalar penalties and averaging weights give \(A_f=I+\sum_b c_bP_b(f)\) of constant trace. If a competing projected output agreed, the unprojected atom arrays would have to be related by a fixed positive scale per atom, so \(A_fG_f=\gamma_f D G_f\) with one positive diagonal matrix \(D\). Invert \(G_f\) and take traces. Constancy contradicts \(\gamma_0\ne\gamma_\pi\).

These are exact algebraic examples for the dictionary map. They do not require these codes to arise from the first sparse-coding step. They exclude the stated hard splits and static weights. They leave open frequency-dependent metric algorithms and, by construction, an isometric embedding in more virtual examples. The proof uses a spatial support containing the whole two-sample signal and joint normalization. It should be adapted to the tested window if that design differs. For a cycle on more than two rows, \(X_f=I\) with equal incoming and outgoing complementary weights also gives a common multiplier \(1+B^{-1}[a_f/(1+a_f)+(1-a_f)/(2-a_f)]\) per row.

### Checks that could change this decision

1. At each frequency, compare both the Hessian and cross term of the summed split to \(X^*X\) and \(X^*S\), including conjugate partner bins and real self-conjugate bins. Check total fidelity at a common feasible dictionary. Separately check each local normal equation on off-consensus states. A mask on only the signal or only the design fails.
2. Include the same-size singleton collapse, its actual SPORCO comparison and a paired sign flip with matching state. Report all inputs and mismatches at the planned tolerance. Test \(a_f\equiv1/2\) separately at pooled penalty \(2\rho\) where applicable.
3. Compare the chosen profile to the predeclared constant profile matched to the mean overlap at identical settings, and to a frequency-permuted profile preserving conjugacy and weight histogram. A constant profile tests whether overlap alone explains the result. A permuted one tests whether the particular alignment with the spectrum matters.
4. To challenge novelty, look for a preexisting solver with the same local \(X^*W_bX,X^*W_bS\) up to the symmetry above, the same scaled dual transport and common projection, plus unchanged original-coordinate codes. If found, reclassify the implementation as recovery. Equal aggregate losses alone cannot decide the question.

[Source locations and search limitations](sources.md)
