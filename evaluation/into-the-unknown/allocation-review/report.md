# Independent check of the three-copy allocation

**Verdict.** The exact claims in [directed.md](../proposal/directed.md) and [commuting.md](../proposal/commuting.md) hold under the stated conventions. The recorded weights beat the best common contrast in all 419 bins where identity fails. Identity is optimal in the other 15,901. This is a computational review by a separate AI agent. I used the supplied row data and independently implemented the tests. I did not run a submitted solver, verifier or training program.

## What the numbers establish

Each of the 30 blocks contributes 544 retained frequency bins equally. These are dependent observations from three trajectories, including conjugate pairs. [Exact source results](exact-source.json) give these outward rounded bounds for the **mean minimum off-diagonal mass fraction**.

| Allocation | Lower | Upper |
|---|---:|---:|
| Unrestricted | 0.00236987969978 | 0.00236995772459 |
| Best common contrast | 0.00570966614058 | 0.00570966614064 |

The witnessed relative reduction is 58.49%. Over active bins alone the means are 0.09231 and 0.22239. Each active win exceeds 0.00030621. All nine weights in every active witness are positive. Smaller mass therefore gives no evidence of fewer links, lower rank, fewer bytes, cheaper training or better reconstruction.

[The certificate derivation](certificate.md) shows how to improve the interval for the same primal witness. Maximum widths from exact source products are $6.39799747\cdot10^{-6}$ or less using the original multiplier, $3.75549272\cdot10^{-6}$ after removing the block-diagonal inverse contribution, and $3.36844074\cdot10^{-6}$ after optimizing the remaining scalar. This improvement was derived during review.

- [Floating checks](checks.json) reproduce block objectives, identity and win counts, mean and maximum widths. The largest width discrepancy was below $10^{-11}$. The direct eight-dimensional inverse test leaves at least $2.13\cdot10^{-7}$ slack. Column sums differ from one by at most $8.89\cdot10^{-16}$. Exact claims use each column divided by its exact sum, $\sigma=11/5$ and $\epsilon=1/8$. The inexpensive column bound is positive in 385 bins and averages 0.00189212.
- **Rounding matters.** All 30 recaptured row hashes and the local NumPy Gram bytes match. Exact dyadic source products are PSD without correction. In contrast, [480 rounded Grams](exact-gram.json), all in block zero, are indefinite as exact numbers. A separate diagnostic added $2^{-69}I$ only to those matrices in memory. Half that shift leaves 12 indefinite. Their largest trace is below 0.000011, far below the identity threshold 0.825. The source pass independently confirms every decision.
- [Supplementary check](guard.json) uses the [guarded envelope rule](../proposal/code/envelopes.md) opened after [freezing the other checks](frozen.sha256). Choosing the larger total contrast from the row-sum and scalar bounds reproduces all 30 means and counts. Mean guard loss is 0.04334837. The directed witness wins 3,245 times. This compares a conservative guarantee with a realized design on the same coefficients.
- The semantic checks rejected 23 core and two guard alterations with file pins bypassed, including a conserved-mass, equal-trace recipient swap, false identity and a feasible inefficient allocation. Hashes also catch tiny byte changes. Numerical tests have tolerances and cannot authenticate undocumented upstream operations, iteration counts or solver timings.


## Exact claims and corrections to keep explicit

1. The loss counts mass of **squared** residuals. Weighted rows and matching targets use $\sqrt{w_{bi}}$. Columns sum to one and row sums are free. A uniform matrix gives strict feasibility because $\epsilon>0$. Positive $\sigma$ keeps the local inverses defined even with singular $X$. A globally zero column must retain its mass on its own label at optimum.
2. The scalar supporting-plane inequality has the correct sign. Only the first-to-last transfer attains the largest coefficient. Its mass is $(c-a)/(1+c-\tau)$ and its loss divides that by $g$. The common contrast ratio exceeds $2(g-1)$ and equals $13/3$ in the stated example. For equal off-diagonals within a column, averaging coefficients gives the stated factor $(g-1)/(1+(g-2)r)$. It diverges with **copy count** at fixed tolerance even with one coefficient dimension.
3. Compressing to a unit vector and applying the reciprocal inequality to the other $g-1$ responses gives $(1+\epsilon)h^2-(2+g\epsilon)h+1\le0$. The larger root yields the column cap. Orthogonal rows attain it. Commuting rank-one directions are parallel or orthogonal. Each class independently retains all possible diagonal response and routes only the surplus. The positive reciprocal multiplier makes the response vector unique when identity fails. The inner level search can have plateaus. Continuity and compactness give an outer bracket since the penalized solution tends to the uniform vector for large multiplier.
4. **Keep uniqueness local.** With powers $(8,8,0,0)$ and $\sigma=1$, the first two labels each send $7/24$ to distinct null labels. Swapping recipients preserves the optimal responses $(4/3,4/3,2/3,2/3)$. The optimum fraction is $7/48$. [Structural checks](structure.json) cover 20 rational examples and 58 real or complex constructions, using a matrix dual valid against all allocations. Maximum absolute gap was below $1.4\cdot10^{-15}$.
5. Joint permutations, row phases and right unitary changes preserve the problem. Mixing labelled residuals can send powers $(13,7,1)$ to $(7,7,7)$ while preserving total energy, making identity optimal. With unit penalty, two groups of powers $(9,9)$ and $(1,1)$ each have identity inverse mean one. Pooling their four rows gives 1.8. A local guarantee cannot be applied to a differently normalized pooled system.

## Prior work and scope

[Choudhury et al., equations 4–6](https://openaccess.thecvf.com/content_ICCV_2017/papers/Choudhury_Consensus_Convolutional_Sparse_ICCV_2017_paper.pdf#page=3) give grouped consensus. [Dereziński and Mahoney](https://papers.neurips.cc/paper_files/paper/2019/hash/b1b20d09041289e6c3fbb81850c5da54-Abstract.html) address inversion bias by reweighting local estimates. [Zhu and Ye, sections 4.1–4.2](https://arxiv.org/pdf/2208.09735#page=23) use randomly pooled observations in distributed preconditioners. Their sampling and convergence objectives differ from minimum labelled mass.

[Operator Jensen](https://arxiv.org/abs/math/0204049), [SDP duality](https://web.stanford.edu/~boyd/papers/sdp.html) and [separable allocation](https://arxiv.org/abs/1703.01484) cover the principal tools. The cap, transport argument and multiplier search are short applications of standard inequalities and convexity. I found no direct statement of the labelled one-transfer separation or this commuting reduction in those sources. Priority remains open. The defensible contribution is a narrow design result for fixed maps and duals.


## Replay

From the repository root, use Python with NumPy. The recorded run used Python 3.13.2 and NumPy 2.5.5. Each command prints the corresponding JSON. CPU seconds for the recorded checks were 1.19 for `check.py`, 1.71 for `structure.py`, 0.54 for `guard.py` and an additional 18.76 or 38.28 for the exact Gram or source pass. These are verification costs. Replays can differ in timing and roundoff.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
review=evaluation/into-the-unknown/allocation-review
rows=evaluation/into-the-unknown/proposal/logs/directed/coefficients.npz
python3 -IB "$review/check.py" --rows "$rows"
python3 -IB "$review/structure.py"
python3 -IB "$review/guard.py"
python3 -IB "$review/check.py" --exact gram
python3 -IB "$review/check.py" --rows "$rows" --exact source
```

The original Stack+ packet was `85cf9a5f8da2cff998043748af7ee5598a444785acabbf5b99a3b97ac1317784`. Supplemental packets were `d3c6b8d75f16b9f83582143404009ba9a2b4b856ac1da0a36cdc70d76c200947` for the source rows and `877bfe42eb4097b9d09f9fb2f1510be50326e8c63fab56e2254d95b5bead262c` for the guard. All three passed current-content verification.
