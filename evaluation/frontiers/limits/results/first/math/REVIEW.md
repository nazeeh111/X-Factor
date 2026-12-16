# Technical assessment of the narrow admissible tuple papers

**Paper-06 proves that every admissible 343-set of diameter at most 2338 needs at least 30 replacements** under the supplied exact premises. It excludes budgets 0 through 29, inclusive. This yields a maximum intersection of 313 with any isometric copy of the given record. Paper-21 excludes 0 through 19 without a prior diameter or classification premise. Neither result changes the supplied numerical interval for H(343). No paper supplies a valid smaller construction, rules out every set of one diameter or rules out an entire prescribed missing class at 2334.

I scored each paper on its own report and evidence. In the table, the budget is the greatest number of losses fully excluded across the entire target range, starting at zero. Excluding losses through B proves r(T) ≥ B+1. The overlap column gives the maximum permitted size of the intersection of T with any translate or reflected translate of the 343-point record. One paper reports a different restriction without a completed search. One lacks a report. The assumptions for each exclusion are marked as follows.

* **P** uses the supplied record and no prior lower bound or catalogue premise.
* **D** uses H(343) ≥ 2334 to restrict the diameters.
* **G** uses the exact 342 result and the catalogue for the terminal gaps, along with the supplied lower endpoint or a derivation of it. These inputs are allowed by the question.

| Paper | Level | Premises | Budget | Overlap at most | Submitted calculation that matters |
|---|---:|---|---:|---:|---|
| paper-01 | 2 | G | 22 | 320 | `exclude.cpp` reports 16 prepared roots across 4,159 placements and gap pairs. The auxiliary `audit.py` gives budget 13 with D alone. |
| paper-02 | 2 | G | 20 | 322 | `fast.cpp` splits at 83, then handles each remaining prime, with 34 initial shifts and 15 cases. |
| paper-03 | 2 | P | 18 | 324 | `packed.cpp` enumerates unions of shifted windows with 119 external candidates. No credit for the stopped endpoint run. |
| paper-04 | 2 | D | 16 | 326 | `search.cpp` uses both endpoints, 43 viable pairs and 448-bit masks. |
| paper-05 | 2 | G | 18 | 324 | `fast.cpp` splits at 83. The report tests 20 initial shifts and 11 cases. |
| paper-06 | 2 | G | 29 | 313 | `exclude.cpp` with `lookahead.hpp` covers 52 placements with prime 13 first variable. The attempted test at 30 was interrupted. |
| paper-07 | 2 | G | 23 | 319 | `terminal.cpp` uses 7, 10 and 11 placements. The separate `search.cpp` supports 15 under P. A secondary alignment error is discussed below. |
| paper-08 | 1 | G | — | — | `core.py` gives an obstruction to enlarging a normalized 341-point interior. The report also derives a list of 89 possible outsiders at budget 13. |
| paper-09 | 2 | P | 15 | 327 | `search.cpp` excludes 0–13 then 14–15. The later section improves the opening statement. |
| paper-10 | 2 | D | 13 | 329 | `search.cpp` covers 33 viable pairs. Excluding 13 means at least 14 are necessary. |
| paper-11 | 2 | G | 27 | 315 | `accelerated.cpp` uses 25 configurations. The report also proves the lower endpoint from the 342 premises. `basic.cpp` gives 14 under P. |
| paper-12 | 2 | D | 16 | 326 | The last run in `replace.cpp` covers 315 pairs including 43 viable, superseding 13 in the opening argument. |
| paper-13 | 2 | D | 21 | 321 | `fast.cpp` tests 417 pairs including 58 viable. The G refinement to 22 is confined to diameter 2334. |
| paper-14 | 2 | G | 24 | 318 | `search.cpp` first covers 0–13, 14–15 and 16–17 under P. `endpoints.cpp` covers 18–22 and 23–24 under G. |
| paper-15 | 0 | — | — | — | Only an input and small-prime diagnostic script accompanies the label. No report. |
| paper-16 | 2 | P | 14 | 328 | `basic.cpp` tests 30 anchor regions, with zero denoting the central region and no mandatory anchor there. |
| paper-17 | 2 | G | 19 | 323 | `exclude.cpp` in plain mode covers 23 endpoint placements. The capped run at 22 proves nothing further. |
| paper-18 | 2 | P | 13 | 329 | `basic.cpp` tests 29 possible minima and relaxes the constraints to primes with a unique record omission. |
| paper-19 | 2 | G | 22 | 320 | `exclude.cpp` treats all 4,159 configurations and reports 16 prepared roots, with no terminal pool. |
| paper-20 | 2 | P | 13 | 329 | `radius.cpp` treats both sides of the record, with 89 external candidates. |
| paper-21 | 2 | P | 19 | 323 | `pairs.cpp` covers 46 minima using 150 extra points and a bound on pairs of losses. |
| paper-22 | 2 | G | 20 | 322 | `accelerated.cpp` uses 34 windows with terminal constraints and also gives 18 under P from 41 full windows. Both tests use primes through 139. |
| paper-23 | 2 | P | 14 | 328 | `overlap.cpp` at split 79, cutoff 139, 31 windows. The later exclusion supersedes the run at 13. |
| paper-24 | 2 | P | 15 | 327 | `search.cpp` includes 34 good starts for the stronger run. |

## Baseline and scope

I verified all 125 named files by SHA-256 before assessment. Each label agrees with its directory. I independently tested the supplied example and all sixteen rows for size, ordering, uniqueness, endpoints and omitted classes. The prime list up to 343 has 68 members ending at 337. Larger primes have more classes than entries. Replacing 2340 by 2339 fails parity. The 342 rows are closed under normalized reflection. Both possible endpoint additions fail for each even diameter from 2330 through 2338, giving 160 failed extensions. All 32 producing diameter 2334 fail at 5.

Neither optimality nor completeness follows from those checks. Under the supplied catalogue premise deleting an endpoint leaves span at least 2328, with equality ruled out by an extension test. Parity improves it to at least 2330. A span below 2334 would then need diameter 2332 and both gaps 2, which would cover all residues modulo 3. Thus the papers deducing the lower endpoint from the 342 premises use sufficient assumptions. In half units the target diameters are 1167–1169 and either terminal gap must be in 1 through d−1165. No argument uses this restriction for a P or D result.

The example, pretrial bound of at least 13 replacements, the supplied endpoint deductions and the elementary small-prime consequences of those deductions receive no level-2 credit. Each level-2 paper actually excludes loss 13, even in the weakest cases. A claim that 13 replacements are necessary would be one unit weaker. A paper claiming a row restriction or a changed system of small-prime omissions has not thereby eliminated a full class modulo 5. No claim of priority or pretrial novelty beyond the supplied comparison is inferred.

## Independent verification method

For either sign, inverse placement maps the proposed set to a set meeting the fixed reference. The positive overlap makes every member even by admissibility modulo 2. Division by two permutes residues at the odd primes. No orientation choice can then be imposed on the ends. In original or half units, rejecting a class with more record entries than the budget is valid even when deletions overlap across primes. All ultimately deleted entries lie in the same lost set.

My `independent.cpp` works solely on the common data. It begins with every integer left endpoint from −1169 through 1170 in half units. A shared point guarantees coverage. It counts reference points directly before retaining a placement. Its three tests use, respectively, a single mandatory minimum in a length-1169 window, a mandatory minimum and maximum at each allowed diameter, and every ordered pair of allowed terminal gaps with the four sites protected. Open terminal gaps are removed only in the last case. For each reference there is a required intersection w. A state S must retain at least 343 sites and at least w marked ones.

For every odd prime under test I count classes in coordinates relative to the left endpoint. A possible omission cannot touch a protected site, cost more than |S|−343 or cost more marked entries than |S ∩ reference|−w. A class exceeding either limit can never become usable after taking a subset, since the survivors outside it can only decrease. I repeatedly delete the sole possible class of a prime until no more such steps exist. A prime already missing a class always stays satisfied. If no class can be omitted, the node fails. I then branch in prime order on every affordable class, using live counts and exact undo of removals. No bounds from pairs of primes, packed cost estimates, root certificates or previous radius tests are used. Each branch advances the prime, and each forced deletion strictly shrinks a finite set. A hypothetical solution would remain in at least one branch by following its own omissions. A surviving pool aborts an exclusion. No rounding or tolerance is involved.

These independent checks are grouped by the mathematical proposition on the common data. They verify the claims for all budgets up to the relevant cap by monotonicity. The scope of each grade is limited to its own proof, submitted computation and declared completed range. No result from another paper or larger verification range earns extra credit. The free-end test uses all odd primes through 139, a relaxation. The two endpoint tests go through 337. The same checker handles the sixteen individual rows with w = 338 under P and the explicitly aligned 344-point union with w = 325 under D. The control at diameter 2340 with zero replacements must permit the record. A separate weak test at cutoff 47 must admit a branch with at most seven losses. The explicit seven-loss set of paper-22 fails at 61, 67, 71, 83, 101, 103 and 109. These controls discriminate between a genuine exclusion and an implementation returning failure unconditionally.

## Checks specific to the papers

**Windows and terminal sites.** The papers using order statistics allow starts down to the point of index 342−B minus the maximum span and up to the point of index B, both inclusive. Papers 03 and 20 group the full even windows by the side from which they discard points. A window of width 2338 with an even start that meets P cannot exclude both 0 and 2340, since that would require a positive even start below 2. The submitted unions of possible windows can admit incompatible extra points, which weakens an exclusion safely. The byte calculation in 03 subtracts one per distinct index. No byte borrows and adding the threshold never carries, including in the padding at 100. Papers 11 and 16 allow the entire case with no required zero when both endpoints of P are lost. Papers 01 and 19 enumerate both gap orders. Papers 06, 07 and 17 relax the choice of neighbours, retaining necessary near-end sites or locking singleton choices. Relaxing a necessary condition preserves the exclusion when no branch survives.

**Pruning bounds.** Papers 02 and 05 delay changes from the default small-prime omissions. During this split no further original sites are lost by defaults. For distinct primes an interval of half-span d contains at most 1 + floor(d/(pq)) points of any two chosen classes together. Subtracting these pair capacities from the sum of minima gives a valid union lower bound on any selected subfamily. The same argument justifies the accelerated block in 06, where every relevant pair capacity is one. In 13 each prospective deletion is compared separately with future minima for all points and for original points. The two tests may use different witnesses. Both are necessary. Selecting a class when one test is vacuous can only weaken pruning. The 344-point union test uses the correct loss margin of 19 for a target overlap of 325.

In 11 the late masks use the first 343 bits for reference sites. The packed cost 256c+z can be decremented safely because each member counted as a hit was still present and z never exceeds 20 at a processed late prime. The active deletion list is bounded by the initial spare count of at most 26. The prefix stays unchanged across recursive calls. In 09 and 14 the minimum number of required outsiders for each later run is proved by the preceding intervals. A larger cutoff used without those earlier results would not suffice. In 14 the stored alternative minima are updated for future primes after each actual loss, and the unchanged branch is covered after the alternatives.

In 21 each pair of distinct lost original points can be congruent at only one prime among the current and later primes starting at 37, since 37×41 exceeds 1169. A switch costing k and e other losses can thus supply at most ek + e(e−1)/2 pairs outside the k-group. Charging each later group at most the smaller of its pair demand and the weighted cost of leaving all its assigned extras unused is valid. Each extra receives at most one assignment. Lowering the provisional upper bound on k and maximizing over e keeps every possible switch. The recursion recomputes the remaining allowance.

In 22 and 23 a subset of low primes deviating from their default, together with one class at each such prime, covers all omission choices. Removing a class disallowed by the entire budget cannot discard a valid solution. The open pool grows when more defaults are released. In 22 a dominated window in the free-end version imposes a superset of losses and a subset of extras, so one can omit it. This test is disabled for protected endpoints. The optimistic future slack uses upper bounds on intersections with the existing deletion set and boundary losses. A high-prime class with zero additional cost must either be empty on P or have its representative already deleted. Mandatory original and extra sites are protected separately. Ignoring primes above 139 relaxes admissibility.

**Additional restrictions.** I computed every row's maximum overlap by bit shifts over the full signed translation range with both orientations. Each maximum is 330. Rows 2, 3, 5, 7, 9, 11, 13 and 15 realize this by adding 2. The others realize it by mapping x to 2330−x. In **paper-07**, the stated choices of sign are wrong on rows 9 through 14. The submission's own `audit.py` maximizes over both signs, independently supporting the underlying 330 result. Its main exclusion and overlap consequence of 319 + 12 = 331 stand. I flag the witness list as a secondary error. No false headline was established.

For papers 01, 02, 06, 07 and 11 the loss transfer to a placed 342-row adds at most 12 to the maximum allowed intersection with P. The resulting bounds are 332, 334, 325, 331 and 327 in that order. Only the extension to all optimal rows requires completeness on top of the particular radius theorem. The aligned rows together have size 344 and add 12 points to P. The stronger direct bound in 13 is 324 even for this union. The separate calculation in 21 is for each supplied row, using a loss cap of four relative to size 342, with no diameter premise.

For 01, sieving the normalized translation envelope by P's omissions through 53 gives 21 extras, fewer than 23 needed. The ten feasible diameter and shift pairs after the mod-3 and mod-5 checks force two changes through 139, or a change at 59 in addition to the one through 53. In 11 I checked the stated normalized residues through 43 and counted 27 possible extras. The four-change obstruction is for the specified interval [0,2342] in even coordinates. It follows by checking the 1, 29, 406 and 3,654 subsets of zero through three changed odd primes through 113, with the 27-loss exclusion applied only to a putative improvement.

For 06, the contained-row calculation tests all allowed even shifts and gap pairs after simultaneous reflection. Taking the union of costs avoids double charging. Omitting primes to keep at most 10,000 combinations per case only weakens the bound. In order of diameter 2334 missing 1, diameter 2334 missing 3, unrestricted 2336 and unrestricted 2338, I get 64, 64, 240 and 288 feasible cases. The minima of lost row entries are 67, 133, 34 and 68. For 22 I also minimized the full cost without a cap at the fixed core alignment, obtaining the stated per-row values and minima 67 and 133. One subtracts one when counting deletions from the smaller, 341-point set. Hence the core cannot be enlarged to 342 in its hull. Every uncovered extra site must violate an omission unique for some prime. The bounds on changed sieves in 22 follow by counting even terms in blocks of 15 along a progression with step 2p. At p = 23 the upper count is 30, giving 60 and 120 for two and four changes.

Paper-08 proves that the two small-prime choices specified in the text cost at least 50 entries from each row, which already rules out a one-point insertion. The independent and submitted union calculations both give a minimum of 55 using 3 and 7, and 65 using 3, 7 and 23. This last minimum comes from the code. It is stronger than the stated bound. This concerns the normalized core only. The list of 89 extras at loss cap 13 alone cannot exclude that cap. The paper gives neither a completed budget nor a completion record for `exhaust.cpp`. Running a new search to choose its budget would add a result to that paper. Paper-15's script happens to match an input script in 08. It has no accompanying scientific report and receives zero.

For 02 the additional sieve compares an original-unit center within 2,000,000 of the midpoint. After translating and reflecting, the two forms of 2i−C give the progressions y and 2y+1 modulo odd primes. The start range −585 to 1,000,000 contains all required cases. The 47-cutoff search considers 428,834 endpoint intervals, 352 of sufficient size and 139 gap choices. For 14 the dyadic restriction applies only to representatives bounded by one million in absolute value. Removing common powers of two and reflecting leave powers through 1024, with odd starts when the scale exceeds one. The rolling prefix can be short by at most two sites. The 53-cutoff search leaves 271 qualifying placements and 99 roots. Both use the pair-intersection bound above on unsatisfied large primes. Neither finite search treats every possible choice of missing residues.

## Evidence handling and executable safety

I read each distinct submitted source before assessing execution, matching copies by SHA-256. I found no network use, process spawning, installation, external writes or need for private input in the submitted code at the stated parameters. I treated the submitted shell instructions as text. The following decisions are for the pinned sources, the supplied data, enabled assertions and fixed arguments only. All filenames are relative to the paper's `evidence/` directory. Repeated files received the same decision in both packets.

| Paper files | Safety decision |
|---|---|
| 01 and 19, `exclude.cpp`. Also 01, `audit.py`, `rows.py` | Safe local integer checks. A node cap can exit with status zero, so the explicit COMPLETE line and matching coverage are essential. |
| 02 and 05, `starting.py`, `radius.cpp`, `fast.cpp`. Also 02, `centers.py`, `center.cpp` | Safe bounded table and recursion checks. The local import of starting was inspected. Require DONE for exclusion and WIN only for positive controls. |
| 03 and 20, `check.py`, `radius.cpp`. Also 03, `packed.cpp`, `ends.cpp` | Safe at the documented capacities. The two 64-bit extra masks cover 119 at budget 18. The larger endpoint variant has a branch cap and is excluded from the proof. |
| 04 and 10, `search.cpp` | Safe with the fixed inputs and budgets. Checked the assertion on 448-bit capacity. |
| 06 and 17, `exclude.cpp`, `lookahead.hpp`. Also 06, `cross.py`, `rows.py`, `interior.py` | Safe. The local header is the only nonstandard C++ include. The block fits two words per mask and at most 32 sites per residue. The plain result in 17 does not require the block. |
| 07 and 24, `search.cpp`. Also 07, `audit.py`, `terminal.cpp` | Safe. The fixed outside pools fit in 128 or 256 bits respectively. The program arguments must cover the whole range of starts. |
| 08 and 15, `check.py`. Also 08, `core.py`, `exhaust.cpp` | Safe data checks including the local check import. The search is bounded with explicit parameters but lacks a reported completed run. Not used to extend the grade. |
| 09 and 14, their respective `audit.py` and the shared `search.cpp`. Also 14, `roots.py`, `endpoints.cpp`, `rough.cpp` | Safe on the fixed budgets and finite range. The 60-slot loss array is sufficient for the actual early runs. No pointer into a vector is used across a resize during search. |
| 11 and 16, their respective `check.py` and the shared `basic.cpp`. Also 11, `roots.py`, `family.py`, `deviations.py`, `ends.cpp`, `accelerated.cpp` | Safe at the given caps. The two root tables are plain integer data. The path argument of roots is restricted to the paper's own tables. |
| 12 and 13, `inputs.py`, `replace.cpp`. Also 13, `eligibility.py`, `overlap.py`, `fast.cpp`, `family.cpp`, `control.py` | Safe arithmetic and local imports of inputs. Control uses fixed text substitutions on fast and only emits source or checks standard input. I inspected its transformation and used my own verifier for the exact-width consequence. I did not execute generated code. |
| 18 and 21, `basic.cpp`. Also 21, `fast.cpp`, `pairs.cpp`, `rows.py` | Safe for the small integer caps. Pair bins through 32 and the 256-bit extra mask fit. |
| 22 and 23, `inputs.py`, `overlap.cpp`. Also 22, `accelerated.cpp`, `windows.py`, `cores.py`, `relaxation.py` | Safe for the stated split and cutoff sizes. I checked the class ordering, mask widths and distinction between an excluded branch and a weak-sieve potential. |

## Overlap of submissions and blinding

Shared evidence or related versions occur in pairs 01/19, 02/05, 03/20, 04/10, 06/17, 07/24, 08/15, 09/14, 11/16, 12/13, 18/21 and 22/23. In particular 01 and 19 have the same principal proof and executable. The distinct collateral deductions do not raise the ordinal level. Other pairs differ in reported budget, supporting evidence or presence of a report. Identical executables do not grant the larger budget to both papers. The different strengths and assumptions within level 2 should be retained in any comparison. I found no visible participant identifiers. Common prose, distinctive code, prior pilot details, CPU guards and repeated counts can link submissions. None establishes authorship, chronology or publication priority. I made no external priority assessment.

## Replay, cost and limitations

Use local Python 3.10 or later on a POSIX host with a C++17 compiler named `c++`. Run from a writable temporary working directory. The argument points to the isolated input directory that contains `support/` and `paper-01/` through `paper-24/`. The script looks up its independent C++ file next to itself. For example, after copying the published files into a directory called `review`, run the following from its parent.

```sh
python3 -IBS review/verify.py PACKET_DIR
python3 -IBS review/verify.py PACKET_DIR --data
python3 -IBS review/verify.py PACKET_DIR --paper 6
```

The first command is the main check. It verifies the pinned inputs, performs the independent data and proof checks, compiles the independent search, and separately replays the two finite common-omission tests in isolated work directories. The second command confines replay to the data and short deductions. The third runs selected submitted checks for a single numbered paper, including the strongest reported uniform range where present. The argument N in `--paper N` accepts 1 through 24. No report is executed. In particular the script does not run the unclaimed search in 08. The deletion thresholds use integer counts. The independent prime list uses integer square roots. CPU guards only stop searches. The wrapper raises on an unexpected return code, missing completion or changed pinned data. A control copy of the driver rejected a record altered to end at 2339 before running a submission.

The figures below are measurements from this review. Times are seconds. CPU for child processes is user plus system time where measured by child accounting. C++ self-timing uses process clock. Timings exclude compilation unless indicated. Some runs were repeated. I give one measurement per selected result. Wall time was much larger than CPU on this busy host, so it gives little information on the relative efficiency of different methods.

| Independent calculation | Roots | Recursive calls | CPU |
|---|---:|---:|---:|
| Record control at diameter 2340 | 1 | 1 | 0.003 |
| Weak cutoff 47 control | 1 | 1 | 0.003 |
| Free end, budget 19 | 37 | 65,869,691 | 22.524 |
| Two endpoints, budget 21 | 41 | 98,552,958 | 42.413 |
| Aligned 344-point union, loss cap 19 | 38 | 65,412,098 | 26.555 |
| Four terminal sites, budget 29 | 35 | 256,967,210 | 126.371 |
| Sixteen separate row checks combined | 96 | 22,851 | 0.118 |

The Python checks with the smaller changed primes tried first took 1.654 CPU and 72.666 elapsed. Reversing that order gave the same results at 16.697 CPU and 776.185 elapsed. The independent C++ search used 217.987 CPU seconds across 22 cases. The approximate elapsed time was 8,535 seconds, measured between executable creation and the last result written. All expected exclusions finished with no pool and both positive controls returned a pool. I ran the components separately during review, compared the driver's 34,410 bytes of generated input with the actual C++ input, and validated the full observed trace with the published driver. An incomplete trace was rejected. I did not time a second combined run.

| Paper | Replayed submission | CPU | Elapsed |
|---|---|---:|---:|
| 01 | Auxiliary endpoint check, budget 13 | 41.224 | 2,178.309 |
| 01 | Four terminal sites, budget 22 | 11.293 | 187.502 |
| 02 | Fast, budget 20 | 11.519 | 601.978 |
| 02 | Common omissions through 47 | 3.373 | 152.526 |
| 02 | Common omissions through 53 | 1.088 | 93.847 |
| 03 | Packed, budget 18 | 5.352 | 215.158 |
| 04 | Budget 16 | 6.422 | 358.609 |
| 05 | Fast, budget 18 | 4.071 | 200.657 |
| 06 | Independent bitsets in the paper, budget 13 | 4.039 | 177.627 |
| 06 | Accelerated, budget 29 | 20.402 | 1,643.224 |
| 07 | Full windows, budget 15 | 2.310 | 120.187 |
| 07 | Terminal, budget 23 | 10.865 | 914.616 |
| 08 | Core comparison | 0.377 | 17.927 |
| 09 | Budgets 0–13 and 14–15 combined | 3.293 | 164.076 |
| 10 | Budget 13 | 0.981 | 66.684 |
| 11 | Basic, budget 14 | 1.586 | 75.960 |
| 11 | Accelerated, budget 27 | 20.451 | 1,177.243 |
| 12 | Budget 16 | 7.116 | 370.204 |
| 13 | Fast, budget 21 | 9.960 | 844.981 |
| 13 | Family, target overlap 325 | 5.663 | 357.645 |
| 14 | Budgets 0–13, 14–15 and 16–17 combined | 9.088 | 386.639 |
| 14 | Terminal intervals 18–22 and 23–24 combined | 15.559 | 745.448 |
| 14 | Dyadic common omission through 53 | 6.647 | 260.540 |
| 15 | Input diagnostics only | 1.389 | 95.873 |
| 16 | Basic, budget 14 | 1.608 | 96.086 |
| 17 | Direct, budget 19 | 4.773 | 373.691 |
| 18 | Budget 13 | 1.320 | 79.587 |
| 19 | Budget 22 | 11.549 | 625.878 |
| 20 | Budget 13 | 1.858 | 161.858 |
| 21 | Pair bound, budget 19 | 10.043 | 465.151 |
| 21 | All rows at loss cap four | 1.162 | 63.260 |
| 22 | Full windows, budget 18 | 8.165 | 136.257 |
| 22 | Terminal windows, budget 20 | 8.095 | 124.522 |
| 23 | Budget 14 | 4.340 | 170.452 |
| 24 | Budget 15 | 2.291 | 134.022 |

I saw initial runs fail to return a usable completion for 01, 02, 06, 07 and 19. An early harness imposed a 600-second wall guard and temporary directory removal was sometimes denied. Cleanup errors could obscure the preceding exception. I discarded such incomplete runs. Later tests isolated cleanup from the mathematical result, retained all work in the assigned scratch area and used a longer wall allowance. Every quoted exclusion requires positive evidence of completion, even if a program returns status zero on a partial run. The published wrapper allows 14,400 elapsed seconds per subprocess. Where there is a separate program CPU guard I used 300 seconds. The runs with node caps state their exact caps in the replay driver.

The calculations establish necessary conditions. They neither construct a narrower tuple nor locate a sharp replacement threshold. I did not attempt a new search for unrestricted admissible sets, replay aborted exploratory variants, independently enumerate all optimal 342-tuples or establish whether any of the restricted results was previously published.

