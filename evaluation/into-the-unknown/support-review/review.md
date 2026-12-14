# Independent review of the three-row support certificates

**Verdict.** The minimum is 670 extra assignments on the 16,320 stored systems. The exactly normalized earlier allocation uses 2,514. A 1,024-slot budget has 354 slots left under storage accounting and falls short by 232 when the 15 interior columns are reflected. These are sums over the original 30 blocks, with independent decisions by stored coordinate, fixed owners, retained share at least 1/3, penalty 11/5 and allowance 1/8.

| Extra links in a stored system | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exact number of systems | 15,901 | 287 | 47 | 53 | 30 | 2 | 0 |

All 419 systems requiring sharing have three independent rows. The rank histogram over all inputs, from rank 0 through 3, is 1,088 / 1,632 / 1,088 / 12,512. The ownership floor means the baseline rank of each copy cannot drop, even on the inactive systems with zero or dependent rows. On the active systems the added rank equals the added link count. The two edge columns contribute 35 and 49 sparse links, versus 150 and 180 earlier. Reflection gives 1,256 and 4,698 links respectively. The sparse witnesses move mean fraction 0.00582305502268636 versus 0.00236995772458149, a factor of 2.4570. The sparse mass is a witness value. The certificates optimize cardinality alone.

## Evidence

An independent exact rank-one inverse calculation checked identity on every input and both allocations on every active input. All 351 cut certificates were evaluated at 27 vertices each. I checked all 3,156 smaller masks directly, including levels below the one needed for monotonicity. Identity failure excludes 419 masks, column counts exclude 1,004 more, and cuts exclude 1,733. At the level immediately below each optimum, cuts exclude the paper's reported 1,209 masks.

A separate sweep covered all 160,896 active subset tests. Projecting one column at a time explains 11 minima, singleton subsets 268, pairs 169 and all subsets together 397. The 22 misses are one link each. Their 24 passing smaller masks include 12 identity assignments and 12 masks ruled out by cuts. [The receipt](check.json) lists each index and mask. Mask bits in increasing order denote owner-to-recipient links 0→1, 0→2, 1→0, 1→2, 2→0 and 2→1.

The [mass replay](mass.json) confirms mean optimal loss within [0.00236987969978305, 0.00236995772458149] and common-contrast loss within [0.00570966614060603, 0.00570966614061383]. The largest per-bin gap is below 0.00000336845. Each active directed witness beats every common contrast. Deleting individual links from the older allocation and returning their shares to the owner breaks the inverse bound in 1,082 of 2,514 trials.

## Numerical and interpretation checks

* Exact column normalization matters. Of 1,257 active columns in the old allocation, 1,253 have exact sums different from one. The largest discrepancy is below $9.30\,10^{-16}$. The minimum normalized owner share is about 0.54243. All original matrices pass both inverse inequalities before normalization, so the correction specifically restores conservation.
* Four independent fused binary64 dot products per Gram entry reproduce **all 30 archived digests**. Exact principal minors of these rounded matrices identify 480 indefinite cases, all inactive. A serial calculation gives the same count and matches only four digests. Rounding the exact products at the end gives 472. The optimization checks use the exact coefficient components throughout.
* Of 900 distinct edge pairs, 729 differ from exact conjugacy, including nine active pairs. The sparse splits agree across every pair. The normalized old weights differ in nine pairs. Their pairwise averages pass at both frequencies. These checks cover weight compatibility on the supplied rows. Enforcing exact conjugacy of the input rows would change the data.

## Manuscript qualifications

The following comments concern the [version under review](https://github.com/nazeeh111/X-Factor/blob/b3aebe8/evaluation/into-the-unknown/proposal/report.tex). The [current manuscript](../proposal/report.pdf) incorporates all three corrections.

The two-row solution, endpoint argument, directed construction, envelope compression, subset proof and cut method are consistent with the stated positive-allowance problem. Three qualifications improve precision.

* The strict dual improvement assumes a positive working dimension and at least two copies. On an empty row span both bounds agree.
* The diagonal-envelope packing problem allows zero inverse envelope entries. Such optima may be limiting values for finite envelopes. For $g=2$, $\epsilon=1/8$ and $R=(1,2)^T$, maximizing $z_1+z_2$ subject to $z_1+4z_2\le1$ with $0\le z_i\le2$ forces $(1,0)$.
* The fixed-allowance unbounded ratio concerns a common contrast or equal sharing among nonowners. The abstract's “symmetric” can also mean $W=W^T$. In Proposition 2, swapping the fraction $(c-a)/(2c)$ between the two extremes alone is symmetric and achieves ratio $(1+c-\tau)/c$, approaching 2 in the displayed family.

These are computer-assisted checks on fixed data. The packet supports the calculations, without establishing priority, training performance, measured memory or runtime savings. The subset and column bounds follow from standard convexity and compression arguments. A formal proof, an external literature review and a fresh optimization search were outside this review.

## Replay

Run these commands sequentially from the X-Factor root with Python 3.9 or later. Each reads the packet files in place, writes JSON to standard output and reports timings on standard error. No installation is needed.

```sh
cd evaluation/into-the-unknown/support-review
python3 -B check.py
python3 -B mass.py
python3 -B rounding.py
```

[Verification details](method.md) give the derivations, controls and certificate conventions. On Python 3.14.7 the support check used 10.001 CPU seconds. The three replays together used 37.532 CPU seconds. [Total measured CPU](costs.json) was 96.400 seconds including development probes, reruns and the byte-identical alternative replay with `python3 -B rounding.py --portable`. The packet still passed Stack+ verification at completion.
