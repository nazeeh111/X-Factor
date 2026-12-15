# Blind technical review of the continuum beam problem

**All 20 labels meet level 3.** Each report supports exactly two simple crossings through 20 in certified open intervals narrower than 0.01 and excludes equality at 20. An independent differential-equation check establishes the same count and validates all endpoints. No headline is false. Six labels contain a normalization error that leaves the required inequality intact. The complete label-by-label decisions are in [grades.json](grades.json).

The evidence base is the engineering packet in Stack+ review d63252124e4517738c20e4e858eac5907a5db6c3068a4e5ae53c7528a6d0125b. I used its question, assessment, protocol, resolution, manifest, blind instructions and submitted documents and source files. I did not inspect identities, timing, trial metadata, ledgers or literature. Approval to replay is recorded in [SAFETY.md](SAFETY.md).

## Decision rule and shared checks

The field criterion requires counting dimensions of crossing kernels over \(0<s\le20\), resolving equality at the endpoint, and disjoint certified brackets each narrower than 0.01 for the full solution. I require a continuum argument from the submitted report itself. A finite inertia computation without the relevant inequality on the omitted subspace would fail this check. I separately checked whether any incorrect assertion was presented as a headline. The independent boundary-value calculation in [SHOOTING.md](SHOOTING.md) is a check on conclusions. It supplies no credit for a step omitted by a paper.

The Stack+ packet passed integrity and freshness verification before and after review. I matched all 81 files by SHA-256, checked every label and compared the support question byte-for-byte to the supplied reference question. All 20 reports are present. Within each pair in the reproduced control table, the reports and the two sources are byte-identical, while labels differ. There are ten distinct sets. I do not infer an order or an identity from this pairing. No explicit participant, private path, trial identifier, deadline or workflow clue was apparent. Recurrent proof ideas, common endpoints, and the one distinctive Hermite construction permit grouping by content. These are repeated answers to one problem.

In all ten distinct reports I checked the following argument, including those phrased directly on the displacement space. The curvature is a bijective coordinate because the two integration constants are fixed at the root and there are no imposed tip traces. Write \(J\) for integration from zero, \(A=\int a^3 f^2\), \(G=\int T(Jf)^2\), \(M=\int a(J^2f)^2\) and \(Q_s=A+s^2(G-16M)\). The load has coefficients \((31,-10,-37,16)/80\) in ascending powers. Its derivative and its value at 1 agree with the given integral. \(T\ge0\), and \(8/125\le a^3\le1\) bounds the metric in both directions. The \(A\)-representative of \(16M-G\) is compact self-adjoint by bounded multiplication and compact integration. The displacement argument using compactness into \(C^1\) gives the same conclusion. The spectral theorem or the positive Rayleigh-supremum arguments used in the reports supply the finite eigenspace sum above a positive threshold. Strictly negative and nonpositive indices count respectively \(\lambda>s^{-2}\) and \(\lambda\ge s^{-2}\) by projection onto those finite sums, preserving multiplicity. Only these inequalities are needed, including the version of the proof in 04 and 07 which extracts one eigenvector per available negative dimension. Indefiniteness of \(16M-G\) is harmless.

Each complete endpoint test needs a negative subspace inside the conforming restriction and an upper bound on the dimension of **every** nonpositive continuum subspace. Positive remainder bounds ensure the projections used for that upper bound are injective. The papers check nonsingularity of the finite comparisons by exact nonzero pivots. Thus matching outer indices certify both the strict and inclusive counts at those speeds. The cumulative count differences then give the nullities and exclude other speeds, even without any monotonicity of an individual corrected matrix. I checked the endpoints as exact decimals. No floating-point sign is used for a decision.

## Normalization detail that merits correction

Reports 01 and 15 at line 77, 04 and 07 at line 49, and 11 and 18 at line 88 print an incorrect **equality** for one normalized shift magnitude. The second factor for the upward shift should be \(2j+3\), where they use \(2j+1\). The downward factor \(2j-1\) is correct. Each of these reports has already derived the correct unnormalized identity \(JL_j=(L_{j+1}-L_{j-1})/[2(2j+1)]\) and squared norms \(1/(2j+1)\). Their own equations give
\[
 \frac{\|L_{j+1}\|}{2(2j+1)\|L_j\|}
 =\frac1{2\sqrt{(2j+1)(2j+3)}}
 <\frac1{2(2j+1)}.
\]
The printed upward value therefore overestimates the exact magnitude. Even the sharper common upper bound \(1/(2\sqrt{4m^2-1})\) for \(j\ge m\ge1\) in 04 and 07 follows from that overestimate and the correct downward magnitude. Every subsequent norm inequality and every finite entry used for the count survives. I treat this as an incidental erroneous formula with a valid stated inequality, outside the headline. An alternative reading that discarded their tail comparisons entirely would still leave two certified negative directions at speed 20 for each of these six, a level 1 result. That sensitivity would reduce the number at level 2 or above from 20 to 14 among the labels. This would count each identical pair twice. The registered rule asks whether the claimed advance is supported and whether the headline is false. No new spectral argument is required to read the inequality from the prior displayed identities.

## Report-by-report analytical checks

In the following checks \(d_n=1/((2n-1)(2n-3))\). For \(f\) with curvature indices at least \(n\), the normalized integration shifts give \(\|J^2f\|\le d_n\|f\|\). The second application starts at \(n-1\). For a retained curvature of degree \(<n\), the ordinary adjoint applied to the rotational term raises degree by at most five. These two properties address the high modes in different ways in the papers below.

* **01 and 15.** The weight \(a^3-8/125\) stays positive almost everywhere. Its product with a polynomial of degree at most 16 is orthogonal to the omitted curvatures at cutoff 20. Weighted projection therefore loses exactly the indicated three-dimensional Schur block on the trial space. The rotational mixed term pairs with precisely the available five extra modes, and the completed square uses \(8/125-6400d_{20}^2\ge1/20\). This holds also at the reported diagnostic cutoff 16. The preliminary exclusion follows from \(a(t)\ge (1-t)^{2/3}\), \(M\le13 A/100\) and strict positivity of \(G\) away from zero. The speed-10 trial has negative leading entry and positive determinant.
* **02 and 17.** The degree-16 weighted tests and five extra modes again suffice at cutoff 20. Here the speed-dependent reserve is \(8/125-16s^2 d_{20}^2>3/50\), so the second calculation using the fixed smaller reserve is valid. The preliminary estimate \(M\le A/6\) proves its claimed exclusion through \(3/5\).
* **03 and 13.** The three weighted tests have maximum degrees 16, 15 and 16. After multiplying by the weights and applying zero, one or two integration adjoints they reach degree at most 19. Thus all projectors ignore the omitted curvature. In the mass term, doubling the residual square costs a further \(16s^2\) times the mass residual and leaves \(8/125-12800d_{20}^2=15057992/260281125>0\). The three negative auxiliary blocks have total dimension 50. Distinct pivot positions for the second upper bracket endpoint are compatible with equal inertia.
* **04 and 07.** With low indices below 16, the polynomial paired with the omitted part has degree at most 20. The remaining degrees above 20 cannot enter the projection onto degree at most 19 after multiplication by \(b=a-1/4\). The identity \(a^3-3b^2/2=(a-1/2)^3+1/32\) gives a retained positive coefficient at least \(1/32-1/1000-6400/919677>1/50\). The first 16 pivots of the 21-dimensional form belong to the trial block. Removing its full negative coordinates leaves strict positivity including the infinite remainder. The second upper endpoint in this pair differs from that in several other reports.
* **05 and 10.** At \(N=26\), the stiffness split \(1/32\) exceeds \(6400/6245001\). For every independent auxiliary polynomial of degree below 23 the excess stiffness pairing with the omitted curvature vanishes. Expanding the error identity confirms that the positive term on the tail beyond the five mixed coordinates is exactly \((1/32-\epsilon)\|h\|^2\). The product-space map is injective on the auxiliary space times any nonpositive subspace, justifying subtraction of 23 negative dimensions. The integration-by-parts factorial formula has vanishing endpoint terms for all the indices used.
* **06 and 19.** The shifted factorial moment and the two adjoint terms have the stated signs, including the negative first primitive and positive second primitive. The cutoff 24 gives \(8/125-6400d_{24}^2=1399432/22366125>0\). Projection of the excess bending term loses only the last three coordinates. The mixed rotational term involves exactly the tested five further indices. The preliminary mass estimate gives the stated strict exclusion below \(\sqrt6/4\).
* **08 and 14.** In the \(K=20,N=25\) proof, the auxiliary form \(G\) of this report dominates \(\alpha I\) because \(a^3\ge 2\alpha\). If \(b\) is the \(K\)-mode projection and \(p\) the \(N\)-mode one, the mass difference is \(M(f-b)-M(p-b)\) by the missing \(M(b,f-p)\) coupling. Thus it is at most \(d_K^2\|f-y\|^2\) for every auxiliary \(y\), allowing maximization and removal of \(K\) negative directions. The same bounds hold at \(K=21,\alpha=1/40\). Degree 55 suffices for the second calculation's exact quadrature.
* **09 and 20.** The pure tail retains \(9/10\) of weighted stiffness because \(6400/2082249<(1/10)(2/5)^3\). The coefficient sum of the reciprocal cubic beyond degree one is \(125/8-1-9/5=513/40\), so \(1+2x+13x^2\) bounds it from above on the full interval. The pointwise square completion with the exact five-mode residual then has the required lower sign. The omitted curvature cannot lie alone in a nonpositive subspace.
* **11 and 18.** The projection metric \(K+s^2D-I/16\) in this report is positive since \(8/125>1/16\). Half-bandwidth five removes the coupling of the first 17 coordinates with the omitted indices from 22 onward. Nonnegativity of \(M(v-y)\) controls the mass cross term, leaving \(1/16-12800d_{22}^2>0\). Both terms subtracted by the code act on the final five retained coordinates only. Scalar elimination preserves the half-bandwidth because each pivot affects only the next five rows and columns.
* **12 and 16.** The cubic interpolant keeps both tip coordinates and matches \(u,hu'\) at shared nodes. The common \(h^3\) scaling is positive. The bubble has four zero traces, so its second derivative annihilates affine functions. The mixed residual requires a minus sign on the first primitive and a plus on the second primitive of the signed mass term. The submitted version uses these signs. Integrating the pointwise bound \(t^3/3\) gives \(1/12\). At both meshes \(\gamma_i\ge (2/5)^3-(25/192)(2/5+3/40)=413/192000>0\) by monotonicity of the lower polynomial. The five bubble second derivatives span the required polynomial remainder, with degrees 2 through 6. Degree 12 suffices for the auxiliary quadrature. The report explicitly retracts the earlier incorrect residual implementation.

## Replays and reproducibility

I reviewed the distinct scripts and imports first, locked the safety record by digest, and then ran all 40 exact source copies. Each run received a fresh temporary directory with a single paper and the common question, no stdin, a minimal environment, isolated Python with site and bytecode disabled and assertions enabled, CPU limits of 37 and 38 seconds and a 75-second wall timeout. I supplied the reviewed local import directory myself. None of the command lines in a report was passed to a shell. Input and output inventory checks found no change to the staged files. All 40 executions returned status zero without stderr. Duplicate copies gave identical output. The full traces are in [replay.json](replay.json), with source digests, output, times and duplicate grouping.

I checked the rational entries and independence of the reported secondary calculations. Positive row scalings preserve all leading minor signs, even when the resulting table is asymmetric. Bareiss updates here use the required matching row and column or a symmetric triangle only when scaled symmetrically. The quotient of successive nonzero leading minors gives each congruence pivot sign. The auxiliary scripts in 04 and 07, 11 and 18, and 12 and 16 import their companion for comparison or inputs. I count them as implementation cross-checks with that dependency. The reviewer's shooting calculation imports none of the submissions.

The intentionally inconclusive comparisons also reproduced. These failures of looser bounds matter because tiny bracket widths alone say nothing about the omitted modes.

| Labels | Reproduced control |
|---|---|
| 01, 15 | At cutoff 16 and speed 5.680851854247 the trial and lower form give 1 and 2. The speed-10 determinant is \(2080360683551/1587600000000\). |
| 02, 17 | At cutoff 10 and speed 20 the two indices are 2 and 4. |
| 03, 13 | At cutoff 14 and speed 5.680851854247 the indices are 1 and 2. |
| 04, 07 | The older parameter set at speed 11 gives pivots 1 and 3. The constant-only comparison at 20 gives 1, 2, 17. |
| 05, 10 | The coarse curvature split at zero gives a spurious negative direction with value \(-1758771/207152500\), as intended. |
| 06, 19 | Cutoff 16 gives bounds 0 and 1 at each first-crossing endpoint, 1 and 2 at each second-crossing endpoint, then 2 and 2 at 20. |
| 08, 14 | The \(K=15\) comparison at 5.680851854246 gives 1 and 2. |
| 09, 20 | The constant reciprocal bound at 20 gives three negative pivots with zero-based indices 0, 1, 19. |
| 11, 18 | Cutoff 16 at speed 5.680851854247 gives 1 and 2. |
| 12, 16 | Eight cells at 5.681 give 1 and 2. At all ten certificate cases both matrices agree entrywise with the second assembly, and the reverse inertia counts agree. |

## Independent numerical check

The differential equation yields a two-by-two free-end determinant \(F(q)\) with \(q=(s/20)^2\). I computed its Taylor coefficients using row minors of the fundamental solutions. An absolute-series majorant and exact rational comparisons give a uniform value error below \(10^{-26}\) and \(F''(q)>4822\) across \(0\le q\le1\). Strict convexity together with the two verified sign changes proves there can be only two roots, each simple. All 27 evaluated speeds, including all main and control endpoints for the given parameters, have strictly signed outward intervals. The closest determinant interval to zero still has distance \(29404\cdot10^{-22}\). The proof, recurrence and sampled bounds are in [SHOOTING.md](SHOOTING.md) and [shooting.txt](shooting.txt).

The principal enclosures in every paper are open intervals. For each row the cumulative strict and inclusive counts are 0, 1, 1, 2, 2 at the four endpoints in increasing order and at 20. The restricted and bounding forms in each report support these values independently of the shooting proof. The bracket widths below are obtained by exact subtraction.

| Labels | First interval | Second interval | Widths |
|---|---|---|---|
| 01, 15, 02, 17, 03, 13, 08, 14, 09, 20, 11, 18 | (1.033632282409, 1.033632282410) | (5.680851854246, 5.680851854247) | \(10^{-12},10^{-12}\) |
| 04, 07 | (1.033632282409, 1.033632282410) | (5.680851854246, 5.680851854248) | \(10^{-12},2\cdot10^{-12}\) |
| 05, 10 | (1.033632282409018, 1.033632282409019) | (5.680851854246942, 5.680851854246943) | \(10^{-15},10^{-15}\) |
| 06, 19 | (1.03363228240901830, 1.03363228240901831) | (5.68085185424694251, 5.68085185424694252) | \(10^{-17},10^{-17}\) |
| 12, 16 | (1.033632, 1.033633) | (5.680851, 5.680854) | \(10^{-6},3\cdot10^{-6}\) |

The eight-cell calculation in 12 and 16 also independently brackets the two crossings in (1.0336, 1.0337) and (5.6805, 5.6813). The scientific conclusions are equivalent on the requested scope, despite the differing precision. None concerns a real device. There is no reliance on a conjecture. I assessed supplied evidence only. I did not reconstruct searches for trial endpoints or investigate prior mathematical priority, timing eligibility or controller status.

## Costs and replay directions

These figures belong to the blind review. The host ran CPython 3.14.7 on Darwin. Child CPU comes from user plus system resource usage for the separate processes, and wall durations use a monotonic clock.

| Operation | Child CPU seconds | Driver CPU seconds | Elapsed seconds |
|---|---:|---:|---:|
| Forty isolated submission replays | 64.776619 | 0.402228 | 602.396574 |
| Independent differential-equation check | 22.153504 | 0.207257 | 224.541499 |
| Total | 86.930123 | 0.609485 | 826.938073 |

The independent subprocess was limited to 280 seconds of CPU with a hard cap of 290 and a 2400-second wall timeout. It returned status zero. The smaller internal CPU and wall figures in its output exclude interpreter launch. The cost records are [replay.json](replay.json) and [independent-meter.json](independent-meter.json). Separate consistency checks used 0.045911, 0.025202 and 0.028405 CPU seconds with 0.149953, 0.040812 and 0.214217 elapsed seconds. The last check, in [checks.txt](checks.txt), verifies all 110 pairs of primary negative pivot lists, including both Hermite meshes, as well as the unequal pivot positions that have equal counts. The wall interval for the whole review appears in the seal record and includes reading, writing and shared-host delays. Routine file and shell operations, exploratory scalar calculations, model inference and any non-child usage are outside the subprocess meter. No claim about per-investigator costs follows. A nonessential process-status query was denied by the shell during the long replay. No submitted program, mathematical test or independent sign verification failed.

To reproduce, keep the complete folder, the input directory and the adjacent SHA-256 manifest together in the same relative layout as this packet. Use a POSIX system with Python 3.9 or later and its standard library. Run these commands inside this review folder, using a fresh result directory so the original logs remain sealed. When moving the packet, adjust the input directory and leave the manifest named engineering-evidence.json beside it.

~~~sh
packet=../follow-review/engineering
results=$(mktemp -d)
python3 -IBS replay.py "$packet" > "$results/replay.json"
python3 -IBS run-independent.py "$packet/support/question.md" "$results/independent-meter.json" > "$results/shooting.txt"
python3 -IBS checks.py "$packet" "$results"
~~~

The safety decisions and their exact digest are enforced by the replay script. For the independent calculation alone, running the following in this review folder suffices.

~~~sh
python3 -IBS shooting.py ../follow-review/engineering/support/question.md
~~~

Exact signs and the convexity bound should reproduce. Timing metadata will vary. The scripts do not require network access. Execution safeguards rely on the prior code reading, fixed hashes and bounded runs. They do not provide a general-purpose sandbox for other inputs.
