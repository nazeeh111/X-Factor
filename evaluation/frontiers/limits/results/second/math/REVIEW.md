# Independent review of the admissible tuple investigation

## Decision and scope

The numerical interval for H(343) remains **2334 through 2340** in every submission. No paper supplies a narrower witness or rules out an entire diameter. None rules out an entire one of the two specified omissions modulo 5. All positive level 2 decisions therefore depend on a uniform overlap exclusion. The grades are ordinal. Different final radii at this level still deserve separate reporting.

I checked all 125 named file digests against the supplied evidence list. The support files describe the same objective for all papers. I found 24 labels and 23 reports. A label alone supplies no mathematics. I did not look for publication history, infer an author or use work outside the packet.

### What counts

I used the supplied diameter lower bound, H(342) and row completeness only in the places each argument needs them. These prior computations have not been reconstructed here. The original 343-term construction, ordinary parity and terminal gap restrictions, endpoint failures on the 16 rows, and the pretrial r ≥ 13 are background. A budget K means ruling out **every** integer loss count from zero through K for all target sets. It entails r ≥ K+1, hence at most 342−K common terms. No attainability follows. A restricted example, a stopped run and availability of a solver without a completed calculation do not imply an exclusion.

The original diameter is measured in integers. After inverse translation and possible reflection of the proposed set, any positive overlap locks parity to even. Halving then preserves all odd-prime conditions and bounds the diameter by 1169. There is no further parity test on the halves. Removing an extreme in an exact-width argument yields a doubled diameter at least 2328. Equality would extend a listed row. When the row premises are used, the half-unit gap at each end of a span d must therefore lie from 1 to d−1165. The normalized 2334 gaps 2 and 4 in original units are appropriate for the modulo 5 question. Forcing that orientation during the overlap search could discard a valid alignment.

## Individual decisions

Each number below refers to the named paper only. Sources are relative to its own evidence directory. “Record” uses no numerical lower bound. “Width” additionally uses H(343) ≥ 2334. “Ends” uses the exact 342 premises and extension checks as well. The 342 premises alone suffice when a paper also derives the width bound. All stated replacement results range over every alignment and every target diameter unless an extra restriction is specified.

| Paper | Level | Excluded K | r at least | Argument and source |
|---|---:|---:|---:|---|
| 01 | 2 | 22 | 23 | Ends. exclude.cpp fixes four points and immediately removes single feasible choices. Its two maintained populations count each loss once. audit.py separately targets 13 using width. |
| 02 | 2 | 20 | 21 | Ends. fast.cpp chooses whether to keep each record omission through 83, then solves every outstanding prime. center.cpp proves a separate finite common-omission exclusion at 47. |
| 03 | 2 | 18 | 19 | Record. packed.cpp groups windows by the excluded tail, enlarges each group and exhausts the result. The branch-capped ends.cpp supports no larger budget. |
| 04 | 2 | 16 | 17 | Width. search.cpp includes both endpoints in each of 43 eligible pairs. Its initially unaffordable old-point losses cannot become affordable later. |
| 05 | 2 | 18 | 19 | Ends. fast.cpp uses the split at 83 with separate valid lower bounds for total and old losses. This paper reports completion through 18. |
| 06 | 2 | 29 | 30 | Ends. exclude.cpp with lookahead.hpp preserves the two endpoints and at least one neighbor at each end. It reaches 52 initial placements. The interrupted extra-loss trial gives no exclusion at 30. |
| 07 | 2 | 23 | 24 | Ends. terminal.cpp locks singleton neighbor lists and relaxes longer lists over 28 placements. search.cpp independently gives 16 from the record alone. The row-orientation erratum below is secondary. |
| 08 | 1 | — | — | check.py and the report give 89 potential outsiders at budget 13. The aligned 2334 interior loses at least 50 members of every optimal row. core.py exhibits the stronger three-prime bound of 65. No completed budget is given for exhaust.cpp. |
| 09 | 2 | 15 | 16 | Record. search.cpp excludes 0–13 before demanding 14 or more outsiders for the 14–15 search. Ignoring primes with several record omissions is a valid relaxation. |
| 10 | 2 | 13 | 14 | Width. search.cpp tests all 33 eligible endpoint pairs. The claim stops at the stated budget. |
| 11 | 2 | 27 | 28 | Ends. accelerated.cpp handles the 25 tabulated terminal configurations with a subtree deletion list. The row tests recover the 2334 lower bound. basic.cpp separately gives 15 from the record alone. |
| 12 | 2 | 16 | 17 | Width. replace.cpp tests 315 candidate endpoint pairs with 43 eligible. Its final extension supersedes the opening 14 claim. |
| 13 | 2 | 21 | 22 | Width. fast.cpp treats 417 pairs with 58 eligible. The control.py specialization at 2334 raises r to 23 using ends. family.cpp limits overlap with the aligned row union to 324. |
| 14 | 2 | 24 | 25 | Ends. search.cpp first covers 0–13, 14–15 and 16–17 from the record alone. endpoints.cpp then covers 18–22 and 23–24. rough.cpp separately checks bounded dyadic progressions. |
| 15 | 0 | — | — | No report. check.py alone is ineligible. No claim is imported from any matching file. |
| 16 | 2 | 14 | 15 | Record. basic.cpp tests negative minima, maxima at least 1170 and a central interval with no mandatory zero. This covers loss of both endpoints. |
| 17 | 2 | 19 | 20 | Ends. exclude.cpp in direct mode tests 23 placements and enforces the existence of both neighbors. The stopped 22 case is inconclusive. |
| 18 | 2 | 13 | 14 | Record. basic.cpp uses the 29 possible minima and a relaxed prime list. Its size and overlap tests are exact integer conditions. |
| 19 | 2 | 22 | 23 | Ends. exclude.cpp passes from 4159 gap configurations to 16 roots by admissible forced removals. The proof requires a completion line because hitting a node cap can exit normally. |
| 20 | 2 | 13 | 14 | Record. radius.cpp takes the union over each excluded tail and tries all affordable omissions in that enlarged domain. |
| 21 | 2 | 19 | 20 | Record. pairs.cpp tests all 46 possible minima using the disjoint-pair inequality below. rows.py separately excludes sharing 338 terms with any given row. |
| 22 | 2 | 20 | 21 | Ends. accelerated.cpp tests the 34 allowed terminal windows with both optimizations enabled. The unrestricted version gives 19 from the record alone. cores.py establishes the 67 and 133 row losses. |
| 23 | 2 | 14 | 15 | Record. overlap.cpp splits at 79 and stops at 139. Dropping all larger primes only enlarges the candidate set. The second run supersedes the first. |
| 24 | 2 | 15 | 16 | Record. search.cpp tests all 34 good starts and need not retain the proposed start after sieving. This relaxation is safe for a negative result. |

## Mathematical and computational checks

### Starting inputs

A separate sieve through 343 gave 68 primes, ending at 337. Every supplied integer list is strictly increasing, distinct within the list, normalized and of the stated size and diameter. Each misses an actual class modulo every relevant prime. Larger primes are automatic by cardinality. Replacing 2340 with 2339 in the record fails parity. The 16 rows are distinct and closed under normalized reflection. All 160 two-sided extension tests at 2330, 2332, 2334, 2336 and 2338 failed. At 2334 every extension covers all five classes. Thus from the 342 premises a span 2330 is impossible and at 2332 both gaps would have to be two. The four extreme points would cover all classes modulo 3.

### Independent enumeration

My verifier reads just the common data for its overlap calculation. Each submitted argument was assessed first on its own scope. The independent checks use the largest asserted budgets for the respective assumptions. A test against a larger budget also tests every smaller one in the same scope. This comparison never assigns a larger result to a paper or supplies an absent completion claim.

For a sorted even comparison set of size n and required overlap h, write Q for its halves, indexed from zero. The minimum ℓ in half units satisfies Q[h−1]−1169 ≤ ℓ ≤ Q[n−h]. Those are the extreme possibilities for the last and first matched points. The code uses every integer start, including negative starts. Mode 0 locks the minimum and leaves the far end open in the closed length-1169 interval. Mode 1 locks both endpoints for each d from 1167 through 1169. Mode 2 also locks each possible ordered pair of terminal neighbors and removes their open gaps. For the 344-term family check the required overlap is 325, hence the loss allowance is 19.

Every admissible subset omits some residue at every odd prime through 337. A residue containing more than n−h comparison points cannot be that omission. Fix a unique possibility if present. With S the pool at a later stage, a deletion is feasible only if it avoids the mandatory points, costs at most |S|−343 in total and costs at most |S intersect reference|−h in retained matches. A class that fails one of the last two tests cannot improve by shrinking S because the surviving set after its deletion can only shrink. The verifier scans primes in reverse order to a fixed point, rejecting zero possibilities and removing a sole nonempty option. Each such operation strictly decreases the pool. A vacant class discharges a prime permanently.

For the remaining choices my implementation keeps allowed residues grouped by exact current size, independently tracks the match count, and removes only live sites. It restores the changes on return. At the least outstanding prime p ≥ 37, sort the other current positive minima in descending order m₁, m₂, … . Any two selected classes at distinct such primes intersect in at most one site because their product exceeds 1169. Beyond the cost at p the first t classes therefore require at least the sum of mᵢ−i for i from 1 to t. Taking only positive increments gives a bound on the immediate choice. Future costs are charged in the child only as deletions actually occur. Each recursive step discharges a prime. A surviving branch, malformed input, exhausted guard, unexpected check value or absence of a successful terminal message fails verification.

The independent script also tests all corners for the aligned row comparisons. For any allowed omission take the mask of row entries forced out. A possible tuple loses the union of those masks. A prime with an available empty mask can be dropped. Asking whether every combination reaches a chosen threshold permits early success when a partial union already reaches it. Testing the reported core minima and each minimum plus one confirms the per-row values. These are lower bounds on losses by a true tuple, without any assertion of attainability.

## Details affecting the decisions

### Exact scope and pruning

* In 03 and 20 the endpoints of the record differ by 2340. A closed even-start window of length 2338 that meets the record cannot miss both endpoints or contain both. The union formulas for a missing prefix or suffix therefore cover even tuples omitting both original endpoints internally. The six-word record mask and two-word outsider mask have room at the stated budgets. In 03 a packed byte starts with a count below 32. Each distinct deleted index decrements its own byte once. The bias between 109 and 127 cannot produce a carry, even for a padding byte of 100. A clear high bit tests exactly the remaining allowance.
* In 02 and 05 each choice of a changed omission is made against the surviving sites. Changed and unchanged branches cover a tuple that can omit several classes. Costs of intersections are bounded by 1 plus the floor of d divided by the product of the two primes. Subtracting these upper bounds from a sum of individual minima gives a lower bound on the union. Separate lower bounds on the two costs need not be attained simultaneously. No trimming assertion at a hypothetical winning node is needed for the exclusions.
* In 06 two distinct primes in the accelerated block have product above 1169. After selecting h later classes, the next can overlap them and the current class in at most h+1 sites. The nonnegative additional costs used by the header are therefore necessary. In 13 the two tests on later primes consider old and total costs separately. A feasible union passes both because a future class and the current one share at most one site in that block.
* In 11 the accelerated stage is entered with both budgets at most 26. It tracks at most 26 distinct deleted sites. From prime 59 onward a class in one window contains at most 20 sites, so encoding an old cost and a total cost in separate bytes is lossless. Restoring each decrement reverses the calculation. In 14 forcing the reference hole whenever no other omission can fit is valid even when more deletions are expected. The cost is the size of a union with losses already incurred.
* In 21, suppose a switch at p ≥ 37 costs k live old points and the final tuple loses e further old points. Assign each possible outsider to at most one later prime where its use forces a switch. For any used group the corresponding class costs at least c old points, with c ≤ e+1. Its pairs do not occur in any other such class or the p-class because each prime product exceeds the width. Thus their total number of pairs is bounded by ek + e(e−1)/2. An unused group of size w can instead pay λw from unused outsider slots. Summing the smaller charge per group and testing λ = 1, 2, 4 gives valid upper bounds on k. The loop includes every e that could improve the bound.
* In 22 and 23 the chosen low-prime changes form a subset traversed in increasing index order. Every unchosen low prime gets its vacant record class. The set of forced record deletions is united with each window's exterior. Remaining new points must cover that union in number. For 22 opening all unprocessed changes optimistically can only increase the outsider pool. Dropping a window in favor of one with more sites and fewer required losses is safe without anchors. This dominance is disabled when anchors are mandatory. At a high prime a class already deleted on the record must have its representative deleted too. The remaining full class test prevents accepting an incompletely deleted class. The terminal solver's weak-cutoff control is deliberately inconclusive. The supplied seven-loss example covers residues at exactly 61, 67, 71, 83, 101, 103 and 109.

### Separate restrictions

* For each 342-row the maximum overlap with a placed record is exactly 330. I checked both orientations by binary shifts across the entire possible overlap range. Hence at most 12 row members fall outside its matched record. This justifies the secondary caps 332, 334, 325, 331 and 327 in 01, 02, 06, 07 and 11 respectively under their individual radius results. In 11 the full aligned union adds just 12 points outside the record. In 13 the union of the aligned rows alone has 344 points with extremes 2 and 2330. An overlap of 325 would cost 19 union members. It suffices to test the whole union even if that union is inadmissible.
* In 06, checking every even placement of a whole optimal row inside the span gives losses at least 67 and 133 at 2334 for omitted classes 1 and 3 respectively, 34 at 2336 and 68 at 2338. The case counts after infeasible patterns are removed are 64, 64, 240 and 288. Odd shifts give no overlap. For the translated 341-point core of a normalized 2334 set, losing at least 67 or 133 row members means deleting at least 66 or 132 core members. The individual row minima in 22 check exactly. A new integer added within the span would otherwise yield an optimal row. This also justifies the saturation assertion there. A class at p ≥ 7 meets at most eight permitted terms per 15 consecutive even progression terms, as its physical step 2p permutes residues modulo 15. The remaining incomplete block gives the stated nonincreasing bound, equal to 30 at 23.
* In 08 the simple prime test actually yields 55 as its smallest guaranteed loss. The reported lower bound 50 is valid. The supplied code for the union over 3, 7 and 23 gives 65. I obtained this same minimum independently. This is a restriction on the aligned 341-point interior. It does not exclude an entire normalized modulo 5 class or establish a uniform replacement radius. Choosing a budget for the unreported search would change the submission.
* In 01 every chosen pair of omissions modulo 3 and 5 has a unique alignment among even shifts from −14 through 14. Sieving that whole envelope through 53 leaves the 21 stated outsiders. This falls below the 23 required by the primary result. Enumerating the four extreme marks confirms two forced changes through 139, except when the marks show just 59 and the outsider bound supplies another change through 53.
* In 11 the stated 13 forbidden residues through 43 are exactly the images of the record holes under x ↦ 2342−x. The four mandatory positions survive, with only 27 sites outside the record in the indicated interval. The subsets of at most three changed primes through 113 number 1, 29, 406 and 3654 by size. The submitted deviations test finds no branch with enough sites and at least 28 outsiders.
* For 02 a center C can be reflected to the left of the midpoint, then floor(−C/2) lies in the tested range −585 through 1,000,000. Even and odd C give the two progressions. The 47 cutoff replay gave 428834 endpoint intervals, 352 large intervals, 139 neighbor cases, 104 recursive entries at roots and 10535568 calls. The result is limited to centers within 2,000,000 original units of the midpoint. For 14 dividing a common factor two and reflecting the progression preserve avoiding all the small odd primes. The powers of two satisfying 1167a ≤ 2,000,000 end at 1024. The cutoff 53 replay gave 271 placements, 99 roots and 19705485 calls within the stated absolute bound of 1,000,000. An arbitrary simultaneous residue representative can be farther away. These tests leave the global diameter question open.

### Erratum and alternatives

**07 has a low-severity witness-list error.** For one-based rows in file order, x ↦ x+2 attains 330 on rows 2, 3, 5, 7, 9, 11, 13 and 15. Use x ↦ 2330−x on all others. The list printed in the report gives the wrong sign on rows 9 through 14. For example its orientation on row 9 gives only 87. The paper's own audit.py counts all pair differences with both signs. That check and my direct shifts agree on the maximum, so the cap 331 and the headline survive. Substituting the verified orientations would resolve the error. I read its auxiliary Y as a set of new integers in the specified interval, disjoint from M, as required for its cardinality formula.

**08 has a grade-limiting omission.** The report gives no completed uniform search. A specified tested budget of at least 13 and a completed verified exhaustion on that same submission would be needed to change its level by this route. **15 has no report, which precludes credit.** A report would be required for scientific assessment. Neither evidence gap establishes a false assertion. I found no false central headline in the packet.

### Repetition, comparability and priority

The paired labels 01/19, 02/05, 03/20, 04/10, 06/17, 07/24, 08/15, 09/14, 11/16, 12/13, 18/21 and 22/23 share one or more byte-identical sources. This is a content match only. In 01/19 the main radius is unchanged. In 04/10 identical code is used with different reported caps. In 06/17 only one report claims the accelerated result. I count overlapping arguments as repetitions of the corresponding restrictions. The classes of improvements tested are also different when prior assumptions differ. A solution based only on the record remains valid without assuming completeness of any row list.

I saw repeated prose, solver names, compiler options, explicit time guards and descriptions of interrupted attempts. These may link versions or hint at run conditions. I saw no clear participant name. Names in the supplied historical attributions identify starting evidence. I did not assign any workflow, ordering or identity to a label. No score establishes publication priority. No post-submission result, outside reference or conjecture was used to raise a grade.

## Safety and reproducibility

I treated all submission contents as data during inspection. I read every distinct source, including the companion header and the generator substitutions, before selecting any replay. The table lists all executable material, including imports, by paper. “Safe” applies only to the sealed bytes, supplied records, reviewed parameters and bounded harness. Repeated names in this table refer to separate paper directories. No general authorization of arbitrary variants or inputs is implied.

| Paper | Safe for bounded local checks | Restrictions or dependencies |
|---|---|---|
| 01 | audit.py, rows.py, exclude.cpp | Integer masks or local counts. Require COMPLETE even on status zero. |
| 02 | starting.py, centers.py, radius.cpp, fast.cpp, center.cpp | centers imports the local starting file. Limit the center search to the stated progressions. |
| 03 | check.py, radius.cpp, packed.cpp, ends.cpp | Two-word additions suffice through 18 in the packed case. The branch-limited ends experiment is excluded from credit. |
| 04 | search.cpp | Check the seven-word capacity and completion status. |
| 05 | starting.py, radius.cpp, fast.cpp | The fixed split and bounded gaps fit the arrays. |
| 06 | cross.py, interior.py, rows.py, exclude.cpp, lookahead.hpp | The local header is required with FAST. Its maximum class size is 32 since the interval has at most 1170 half-sites. |
| 07 | audit.py, search.cpp, terminal.cpp | The two outsider widths are 128 and 256 bits. A cap exit is inconclusive. |
| 08 | check.py, core.py | core imports local check. exhaust.cpp is read-only for this review because no completed parameters are stated. |
| 09 | audit.py, search.cpp | Use the sorted supplied input only. The 128-bit outsider check is asserted per window. |
| 10 | search.cpp | Bounded endpoint masks with assertions. |
| 11 | check.py, family.py, deviations.py, roots.py, basic.cpp, ends.cpp, accelerated.cpp | roots24.txt and roots27.txt are integer tables only. The root checker is given the local table by name. |
| 12 | inputs.py, replace.cpp | Last prime 337 fits the 340-entry bound. |
| 13 | inputs.py, eligibility.py, overlap.py, control.py, fast.cpp, family.cpp, replace.cpp | The three Python helpers import inputs when needed. control reads the local fast source. Its literal substitutions enlarge arrays, fix the tested span and protect all corners. Generated code stays in the temporary directory. |
| 14 | audit.py, roots.py, search.cpp, endpoints.cpp, rough.cpp | Fixed masks fit the windows. Above 53 each residue has at most 20 sites, within the rough solver's array bound. |
| 15 | check.py | Data checks only. No scientific replay assigned. |
| 16 | check.py, basic.cpp | Bounded 512 positions for the 433-site universe. |
| 17 | exclude.cpp, lookahead.hpp | Only direct mode is needed. The optional header has the same bounded block as in 06. |
| 18 | basic.cpp | 432 sites fit 512 positions. A node-limit exit is inconclusive. |
| 19 | exclude.cpp | Bounded and safe with both assertion and COMPLETE checks. |
| 20 | check.py, radius.cpp | Only the stated 13-loss run is assessed. |
| 21 | basic.cpp, fast.cpp, pairs.cpp, rows.py | Histogram widths and group masks suffice at the stated radii. The pair array indexes do not exceed 19 for the main run. |
| 22 | inputs.py, windows.py, cores.py, relaxation.py, overlap.cpp, accelerated.cpp | Fewer than 22 low-prime bits, at most 256 extra sites, and a deliberate nonzero return for the 47 control. |
| 23 | inputs.py, overlap.cpp | The split and cutoff keep the column and mask sizes within the assertions. |
| 24 | search.cpp | At most 93 outsiders in the claimed runs. Require the finished line and a normal exit. |

All other imports and includes are standard libraries. I found no instruction requiring network access, installation, writes to original inputs or execution of external commands within these sources. The runner uses explicit argument vectors and separate fresh directories. A compiled submission sees only its own evidence and common support as staged research inputs. Python runs with assertions and isolated startup. The independent overlap checker receives counts and integers only. No report command is parsed or executed.

### Replay directions

Use a POSIX Python 3.10 or newer with its standard library and a C++17 compiler available as c++ with the usual GCC or Clang bit-count builtins. Keep the published files together. The packet argument points to the directory containing support and paper-01 through paper-24. From the publication directory, the following command checks the pinned inputs, redoes the independent calculations and runs the supporting checks for the secondary claims.

```sh
python3 -IBS verify.py PACKET_DIR
```

The optional invocation below reproduces selected primary paper computations separately. Omit the numbers after the flag for all 24 labels. The runner intentionally omits uncredited experimental variants and smaller runs made redundant by a larger complete run. The detailed selections, numeric arguments, compile flags and completion predicates are in verify.py. Inputs are checked against pins.json before any supplied source is used. No grades or other assessments are inputs.

```sh
python3 -IBS verify.py PACKET_DIR --sources 2 5
```

A full run requires a final PASS and status zero. A guard, failure to compile, unexpected leaf or missing completion marker is inconclusive on its own. The per-process elapsed guard in the published harness is 7200 seconds. The independent solver also checks a 240 CPU-second guard at intervals of 1048576 calls. Submitted programs receive either bounded node counts, CPU limits or the harness elapsed guard. The 47-prime positive control in 22 is expected to signal a potential branch with exit 1. It confers no existence claim.

### Observations and limitations

I worked from the supplied data and code only. None of the computations establishes a global obstruction for arbitrary distances and residue systems. A successful overlap check outside a paper's own reported range is corroboration only. Different searches need not agree on node counts, particularly when they omit redundant primes, combine calls or enlarge windows differently.

The following first independent pass used the same C++ source as the publication. A root here has survived forced removals to a fixed point. Every row ended with zero surviving leaves. Counts are integer calls. Timing is in seconds, with compilation measured separately.

| Reference | Premises | Minimum tested overlap | Roots | Calls | CPU | Elapsed |
|---|---|---:|---:|---:|---:|---:|
| Record | Record only | 330 | 23 | 1,567,566 | 0.675 | 29.610 |
| Record | Record only | 324 | 37 | 34,875,535 | 22.825 | 1143.291 |
| Record | Width | 322 | 41 | 45,958,816 | 28.061 | 471.489 |
| Record | Ends | 314 | 35 | 87,083,389 | 59.670 | 763.382 |
| Aligned row union | Width | 325 | 38 | 32,396,637 | 17.719 | 125.938 |

See measurements.tsv for individual runs, including the source files' stated parameters where applicable. CPU measures process user and system time, including completed children. Elapsed time is monotonic wall time. The machine was shared, some jobs overlapped and timings varied substantially. Summing elapsed rows would misstate the duration. Unsuccessful attempts before a timing line, setup, static reading and reasoning are outside these measurements.

Some initial attempts used a 300-second elapsed guard and did not yield usable completions. The sandbox also rejected automatic removal of temporary directories, sometimes obscuring an earlier exit. I confirmed the cleanup failure on a separate minimal directory. I counted only fully checked subprocess results and reran missing cases. The published runner tolerates cleanup failures and still fails on calculation mismatches. Scratch directories may remain when the host denies directory removal. An early audit check expected 50 exactly in 08. The paper states a lower bound. The actual outputs are 55 for the single-prime test and 65 for the three-prime union. I corrected the check. For 02 and 05 a diagnostic line follows the positive-control witness. I corrected my parser to compare the 343 numbers immediately after WIN and checked both against the full record. The supplied searches were unmodified.

Every level 2 paper's main claimed exclusion was also replayed from its own submitted code and inputs. For 09 and 14 this includes the necessary lower-loss stages. In 11 I checked the 25 entries of roots27.txt against the actual runs, including the per-root call counts. The 13 family run gave 55 eligible endpoint pairs and 27,514,345 calls. The 22 low-prime and high-prime counts are checked separately for its two stated premise levels. I did not repeat every redundant smaller trial, alternate split, timed-out pilot or unparameterized search. The tested commands and numerical acceptance checks are recorded in verify.py.

The relocated default verification completed with PASS, using 141.198 CPU seconds and 1262.486 elapsed seconds for that execution. The separate corrected 02 and 05 source replays also passed. The independent row and overlap results agree across the two passes.
