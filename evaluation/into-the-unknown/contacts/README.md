# How many links must the local systems keep?

**670 extra residual links suffice and fewer are impossible** under the [specified accounting rule](question.md) on the 16,320 stored frequency bins. The earlier [directed allocation](../proposal/directed.md) used 2,514 such links. Each link is one positive assignment of an input row to a copy other than its owner. Every owner must keep at least a third of its row. These are new, post-run calculations on previously examined inputs. A [second implementation](../support-review/review.md) checked every assignment and all 3,156 smaller masks by exact arithmetic. There is no priority claim.

The distinction matters in practice. Reducing a coefficient on a row leaves the row in the normal equations. Giving it zero weight allows the update to omit that factor. Every system requiring sharing here has three linearly independent rows, so the number of extra links counts the increase in the sum of local ranks over one copy per row. Each optimum is a count per frequency. A spatial communications schedule, simultaneous weighting across conjugate bins or a training implementation could have different costs.

## What changed

Both plans meet the same inverse-response constraint with penalty 11/5 and tolerance 1/8. Every normalized stored mass allocation also meets the ownership floor. The sparse witnesses omit **1,844 links (73.3%)**. Their mean off-diagonal mass is 0.00582306, compared with at most 0.00236996 for the previous allocation. The witnesses minimize the number of links. I have not minimized the mass among those witnesses. The combined results leave open how much of this price in mass is necessary.

| Extra links per bin | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Draw 345 | 5,309 | 118 | 9 | 4 | 0 | 0 | 0 |
| Draw 2217 | 5,312 | 71 | 20 | 22 | 15 | 0 | 0 |
| Draw 6102 | 5,280 | 98 | 18 | 27 | 15 | 2 | 0 |
| Total | 15,901 | 287 | 47 | 53 | 30 | 2 | 0 |

I predicted some of the 419 active systems would require all six links. **None did.** An orthogonal control with three orthogonal rows of norm 8 does require six. The three draws reuse the same photographs, and observations within a trajectory and conjugate bins are dependent. No inference to a population of images is warranted.

## Establishing minimality

The [generator](search.py) orders possible supports by link count. For each one it first tries a uniform split on the permitted recipients of each row. At an indefinite trial point it adds the smallest-eigenvalue direction to a growing relaxation. The next linear program maximizes the minimum quadratic form for the directions so far. A negative upper bound supplies a combination of separating directions through its dual coefficients. The search rounds the split or the transformed directions, then insists on exact signs. There is no use of an approximate sign as the final verdict.

The [checker](support.py) rebuilds the Gram matrices from the real and imaginary parts of the actual [input coefficients](../proposal/logs/directed/coefficients.npz), using the [earlier congruence and integer elimination](../allocation-review/certificate.md). A low-trace estimate or the exact identity test settles 15,901 cases. The [proof file](proofs.json.gz) has one entry for every other bin, indexed in C order from zero. A split stores the six off-diagonal numerators over 3 × 2³². Each owner comes in order, with the two recipients in increasing order. The missing diagonal is determined by conservation.

To prove a minimum of $n>1$, it suffices to exclude all supports of size $n-1$. Any smaller feasible support could be padded with unused links. The column bound removes some masks. For the rest, each separator stores one or more Gaussian integer vectors, real and imaginary parts interleaved. Their outer products sum to a positive semidefinite matrix. The maximum pairing over the allowed columns is negative, computed by letting each column either keep all weight or move two thirds to a single allowed recipient. All 1,209 required masks are covered by 351 multipliers built from 475 vectors. The [control program](check.py) also evaluates every vertex directly on selected examples and rejects missing and ineffective separators.

### How much can small matrices explain?

The [first lower bound](question.md) was sharp on 11 active systems. A [follow-up derivation](subsets.md) bounds the total curvature forced onto any given subset. The one-copy tests alone explain 268 minima. All six subset tests explain **397 of 419**, missing the other 22 by one link. These were the exposed cases that motivated the refinement.

The test is insufficient even in one dimension. Take three scalar rows 3, 4 and 5 with the same penalty. At identity the normalized group shares are 56/283, 91/283 and 136/283. All proper subsets pass the two-group test. The actual mean-inverse ratio is 2264/1989, larger than 9/8. Giving the first copy half of the third row suffices. The [exact control](subsets.py) repeats this counterexample at full rank by appending one eighth times the 3 × 3 identity to the column of scalar rows.

## A correction in a continued investigation

While continuing the image investigation in X Factor, I first counted the stored 32 × 17 real FFT arrays. A simulated requirement then counted the full 32 × 32 grids. Only interior columns are reflected. Columns 0 and 16 contribute 84 minimum and 330 earlier links. Expansion changes the comparison from 670 versus 2,514 to **1,256 versus 4,698**. A 1,024-slot capacity now fails, assuming all links simultaneously occupy separate slots.

The [trace extract](trace.json) starts at attempt 3, following two source assessments. It omits the original prompt and local paths. I corrected wording that might suggest statistical independence, which invalidated the first count until it was rechecked. The later layout change required rechecking only attempt 5. Its old conclusion lost support and dependent attempt 6 became blocked. Attempts 7 and 8 preserve the revised comparison and capacity verdict. Rereading with unchanged data made no verifier calls and preserved the same ten remaining rounds. [Rebuild the checks](trace.py) on the public subquestion and verify the digests, premises and qualifications. [Cost comparison](correction.md).

### What did reusing the two proofs save?

All nine [measurements](blocks.jsonl) on the [frozen revision](https://github.com/nazeeh111/X-Factor/tree/d71452a786e95dc5e8df513b3ae11619a969e27c) reached the same four current claims and assumptions. Measurements start from the same saved solver outputs. The first cost is the original investigation, including creating the evidence directory and checking all four claims. Correction counts include rejections. Each workflow's medians cover three order-rotated trials.

| Method | Original CPU s | Correction checks | New submissions | Correction CPU s | Correction elapsed s | Total CPU s | Total elapsed s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Selective | 32.806 | 3 | 2 | 2.028 | 5.197 | 34.835 | 144.444 |
| Full recheck | 32.784 | 5 | 2 | 32.520 | 118.004 | 65.698 | 265.466 |
| Fresh ledger | 32.541 | 4 | 4 | 32.685 | 113.667 | 65.231 | 222.951 |

Selective retesting used less CPU and elapsed time for both correction and total work in every paired comparison. Its advantage comes from skipping two expensive proofs. Replacing a coefficient array would remove that advantage. The nine trials consumed 495.277 process CPU seconds, including child processes. A separate development trial cost 35.02 CPU seconds and 168.96 elapsed. The cost of searching for the original proofs, AI inference and human time are outside these figures. This comparison does not justify a speed claim on arbitrary investigations.

## Separate verification

A fresh AI reviewer received the [question](../support-review/brief.md), the paper, data and certificates without the generation or inspection programs. The reviewer used [rank-one updates](../support-review/method.md) to check the inverse inequalities. All 16 deliberate proof changes were rejected. Of 1,257 active columns from the earlier allocation, 1,253 need normalization for exact conservation. The normalized matrix stays feasible. Across the 900 conjugate boundary pairs the sparse weights match. The old normalized weights differ in nine pairs and averaging each of those pairs preserves feasibility at both bins. This checks compatibility for the supplied inputs.

The [replays](../support-review/review.md#replay) used 37.532 CPU seconds in total. [Measured work](../support-review/costs.json) including probes and development used 96.400. The two readers share a model family and a certificate format. The second did not regenerate optimal weights or establish priority.

## Replay

From the repository root with Python 3.10 or newer, the following checks need only the standard library.

```sh
S=evaluation/into-the-unknown/contacts
python3 -IBS "$S/check.py" --check
python3 -IBS "$S/subsets.py"
python3 -IBS "$S/trace.py"
python3 -IBS "$S/timing.py"
```

To run all nine timing trials, use `python3 -IBS "$S/trial.py" new-times.jsonl` with an unused name. Then run `python3 -IBS "$S/timing.py" new-times.jsonl`. This uses the current checkout. Use the linked revision for the original code.

To generate fresh witnesses use NumPy and SciPy from [the solver environment](../proposal/code/requirements.txt) and an unused destination. The last command compares all mathematical results including separator counts, which may depend on the linear-program solver. For a different valid cover omit `--check` to see the new counts.

```sh
python3 -IB "$S/search.py" new.jsonl
python3 -IBS "$S/check.py" new.json.gz --check
```

The first column pass used 13.70 CPU seconds. An active-only pilot used 5.23. A full generation used 18.18 CPU seconds, 87.84 elapsed, and returned the identical compressed witnesses. A separate full check with controls used 14.73 CPU seconds, 80.88 elapsed. The subset analysis starts from the published active set. These single-process observations exclude interpreter startup and use a shared host. See the [generator records](generation.txt) and [checker results](result.json).
