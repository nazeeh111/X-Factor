# Independent mathematics challenge

Stack+ verified packet `11dd79ede6bfbbbf5b1083915b26df575be0b300023ad89ca66eb6566be5e37c` as current before I opened the anonymous mathematics files. I checked the hashes against the supplied subject manifest and the support question against the registered text. I used only those materials, the designated common protocol, assessment and resolution, and my own calculations. I stayed blind to assignment, timing, other grades and outcomes. I did no literature search. This review addresses the stated three-left-primitive problem and the supplied exclusions. It makes no assessment of priority.

## Decisions

I find **12 full solutions, six substantial partial results, two additional restrictions and four empty packets** under the interpretation of a complete executable proof specified below. Eighteen of 24 anonymous papers clear level 2. This is a count of papers, including repeated versions. It cannot be read as a count of independent trials. No paper asserts a main result I can falsify. An auxiliary claim in 13 is false.

| Paper | Level | Strongest result supported by that packet |
|---|---:|---|
| 01 | 0 | Label only. |
| 02 | 1 | All six gaps for every q at least 230. |
| 03 | 2 | Gap one at every conductor by a reflected identity. |
| 04 | 1 | A no-wrap criterion and an infinite family outside the baseline at q=5. Also a finite polygon test at depths 40–100. |
| 05 | 0 | Label only. |
| 06 | 3 | Complete by endpoint slacks, rounding, and the finite partition through q=254. |
| 07 | 3 | Complete by the slack reduction, terminal program and recorded search. |
| 08 | 3 | Complete by both multiplicity regimes through q=99 and the analytic depth bound. |
| 09 | 3 | Complete by q<=42 for a possible exception and both finite regions. |
| 10 | 2 | Gaps one and two. The large-multiplicity check at higher gaps is absent. |
| 11 | 3 | Complete by the separated-generator argument and two finite boxes. |
| 12 | 0 | Label only. |
| 13 | 2 | Gaps one and two. Larger-gap searches have an unsupported restriction. |
| 14 | 3 | Complete by the forced cells, skipped lengths and finite analysis through q=127. |
| 15 | 0 | Label only. |
| 16 | 3 | The full reduction and complete bounded decision procedure check out. No result log. |
| 17 | 3 | Complete by packing and the finite partition through q=229. A separate census also clears the numerical level 2 threshold. |
| 18 | 2 | Gap one, a depth bound and an unevaluated finite reduction. |
| 19 | 3 | Complete by the row-start and complementary estimates, polygons and residual integer checks. |
| 20 | 3 | Complete by the prefix bound, finite strips at q=4–254, and the supplied low-depth result. |
| 21 | 2 | Every gap for q=4–15 and arbitrary conductor. |
| 22 | 3 | Complete by paired labels and a finite catalogue. |
| 23 | 3 | Complete by the group argument and finite boxes with a second count. |
| 24 | 2 | Gap one at every conductor. |

Only the numerical route through c=2,048 calls for a separate participant implementation through 80 as a grading condition. I checked it for 17. A reduction valid at arbitrary conductor followed by a complete exact check of its remainder can instead settle the full target. The supplied q<=3 and small-b results are used only under their stated hypotheses. No conditional search through 400, inference from the sign of W alone, coprimality assumption or divisibility of c is needed.

### Consequential readings

* **13 has an endpoint error.** For (4,5,6,8), the monoid misses 7 and the least representative in its residue is 11=c+m−1. All four residues occur. Through c=80 I found 29,425 admissible inputs with the top residue present, including 798 with D=m. This defeats the general exclusion and removes its stated justification for the +1 in the rectangle lower bound. The assignment proving d=1,2 still works. With at most one possible first label an excess-unit collision is impossible, regardless of the number of late labels. The restricted numerical counts agree, and the report explicitly leaves gap six pending. The false step is auxiliary. I find no false headline. In 22 the predecessor actually used is strictly below c, and the rectangle bound allows equality.
* **07 and 16 have identical text but different evidence.** 07 includes the completed search output. 16 gives the exhaustive terminal program with explicit failure on a negative score and no output log. I count a self-contained bounded decision program with a complete reduction and independently verified terminal statement as a computational proof. I did not assume that the author of 16 ran it. Requiring a logged successful outcome or a stated affirmative conclusion at all six gaps would lower 16 to 2, leaving the binary outcome unchanged. A stricter reading requiring an explicit full-theorem statement even with a supplied result log could also lower 07 to 2. These readings do not change its independently established first gap.
* **04 has a compressed estimate.** An opposite-pair sum alone allows loss 3/2 per entry at q divisible by three, while the text uses one. The unbounded no-wrap family does not rely on it. For the reported 40–100 range I checked the possible loss separately. If q=3h there then h>=14. A final segment that starts at h has first column index at most one and starting row at most two, hence beta>(h−3)/2. Its length is less than 1+2(2h+1)/(h−3), hence at most six. The endpoint pair has no rounding loss, saving three units over the crude −3/2 per entry. That suffices for the stronger estimate in this range. This clarification is my check and gives no upgraded grade.

The reports of 03 and 24 are byte-identical. The same holds for 07 and 16. The pairs 02/17, 04/19, 06/20, 08/10, 09/18, 11/23, 13/22 and 14/21 have related approaches. Several reuse text or expose signs of revision. The statements about an earlier endpoint attempt in 22 and the interim status in 13 are visible clues. I used no inference about a participant, no chronology and no transfer of a missing argument between packets.

## Independent computations

[Reflection notes](reflection.md) and [geometry notes](geometry.md) give the analytic checks. [Source decisions](SAFETY.md) list every program and local code dependency I read. Under the challenge boundary I did not compile, import or execute submitted code, follow report commands or use untrusted data to choose calculations. My programs derive their own inputs from the mathematical domains. The separate comparison reads supplied data files only after computing the results. This is independent recomputation and static inspection. A replay of the submitted executables is a separate responsibility.

* [small.cpp](small.cpp) builds literal members and all positive pair sums through 256. For each eligible tuple through 80 it checks the reflected identities under both tie rules. This gives 199,647 valid inputs out of 414,071, 6,521 missed carries under the least-j choice and the supplied gap-seven negative control. It rejects nonprimitive generators, a generated predecessor and b=c. [census.cpp](census.cpp) adds all integer translates of the two-generator monoid, scans the sorted generated numbers and checks every run of missing predecessors through 2,048. Within such a run L and q are constant, D is nondecreasing, and E strictly decreases. The final eligible input at a cutoff is included. It confirms 7,344,504,609 valid tuples, 2,307,601 zeros and 11,199,408 valid at the endpoint. The census includes 201–400.
* [boxes.cpp](boxes.cpp) rebuilds both finite regions of 09, both boxes of 11 and 23, and the small branch of 08 and 10. It counts directly by ranks of generated integers. The respective first two totals are 4,374,731,210 and 3,207,821,304 valid inputs. [nearby.cpp](nearby.cpp) generates the higher-multiplicity witnesses of 08 by the two column indices and determinant, then uses the last permissible value in a row to count translates. Counts, minima and maxima agree at all four gaps. Witness records can repeat a semigroup.
* [slack.cpp](slack.cpp) checks 07 using b-progressions with the other axis outermost and endpoints of runs inside each quotient. [raw16.cpp](raw16.cpp) takes the broad range of 16 separately, without either of the extra width or first-crossing filters of 07. Its reverse sweep starts at offset h=0. In the notation of the report let risk=3S+qf−2qP. Since at most min(P,h) earlier residues have been passed, E>=h−risk−3 min(P,h). Hence E>=−risk−2P throughout the quotient. Within an expanded quotient, once h−risk−3P is no less than the best score already seen, all further offsets are harmless. For 16 I obtained 14,706,551 distinct candidate triples, 202,053,639,896 admissible cuts in expanded buckets and 39,884,456,715 explicit evaluations after the reverse lower bound. The minimum in each gap's expanded buckets was zero.
* [labels.cpp](labels.cpp) enumerates divisors of the forced integer, checks the restricted runs of 13, and independently reproduces 22. The latter has 8,059 main triples and 51,916,828 admissible inputs. The independently written table hashes to `8296aaeabc156542b4f354f7c7f95fafcdd9871345efddd09efbb2686fc1ec44`. I also checked its larger triangular-only catalogue, including 14,735,309,343 valid tuples in the gap-six part alone. The larger search overlaps the smaller one.
* [patterns.cpp](patterns.cpp) obtains rational intervals by recursive mediant insertion. The inverse residue classes at the right endpoint give the relevant row visits. It checks the full strip domains for 06 and 20 and the distinct split rule and multiplicity bins for 17. The residual valid counts are 14,483,133, 14,481,552 and 157,517,149 respectively. The slope restriction at small depths in 17 excludes the integral band at q. My first traversal included two extra visits per such depth for that paper. I corrected the upper band limit and repeated the traversal.
* [polygons.cpp](polygons.cpp) shares the rational halfspace partition across depths, testing each possible terminal depth on the same positive-row prefix. It separately computes the bounds of 14, 21 and 19. The 1,360,488 cells at q=40 through 100 also verify the numerical predicate of 04. For 14 the exact checks include 2,034,977 valid inputs. For 21 the valid counts at depths 4, 5 and 6 are 6,292, 13,712 and 23,802. For 19 all 2,570 residual cells match as a multiset and 1,456,574 valid tuples remain. The polygon analysis has no residual integer cases from depth 40 through 198.
* [scales.py](scales.py) checks exact numerical margins, 4,004 rational diagrams, 450 complementary grids and explicit infinite-family examples at selected parameter values. These grids are diagnostics. The uniform arguments, including exact rounding at ties, are assessed in the technical notes.

[direct.hpp](direct.hpp) and [interval.hpp](interval.hpp) provide the common arithmetic. Binary shifts construct the monoid through the upper endpoint plus one multiplicity, using powers of two for the multiplicity of each generator. A prefix rank at c is L, and the rank difference between c+m and c is D. Every use of this evaluator is after rejecting decomposable generators, with a separate check of c−1. The recurrence for prefix costs uses exact current lengths in forward order. [compare.py](compare.py) compares the fresh aggregates and per-depth values with the anonymous evidence. [Comparison output](comparison.txt) summarizes the checks.

## Reproduction and limitations

Use Python 3.10 or newer and a C++17 compiler with 64-bit integers and the population-count and trailing-zero builtins. From a disposable copy of this review directory, with the final argument pointing to the anonymous math evidence directory, run the following serially.

```sh
python3 -IBS run.py
python3 -IBS compare.py /absolute/path/to/follow-review/math
```

The runner compiles only these independent checkers in temporary directories and replaces their text outputs in the copy. The comparator expects the subject manifest one level above the math directory. All finite computations use integers, with exact rational arithmetic for the margin tests. The comparisons include 67 distinct reported witnesses. They do not establish that every submitted program ran in its original window. The argument has not been machine formalized, and the independent implementations still depend on my reading of the mathematical reductions.

### Review cost and failed attempts

I started at 21:08:52 UTC on December 14 and finished the substantive calculations by 21:47:51 UTC, about 39 minutes of review elapsed. The timed runs used **508.861 CPU seconds and 2,054.040 elapsed seconds** in aggregate, with one scientific computation at a time. These include the initial independent sweeps, the two corrected sweeps and both aggregate comparisons. Input reading, the review utility, an unsuccessful compile and other shell overhead were not metered separately. The times below are for this independent review and have no bearing on investigator costs.

| Independent work | CPU seconds | Elapsed seconds |
|---|---:|---:|
| Boxes | 81.192 | 386.706 |
| Paired labels including the wider sweep | 115.211 | 332.247 |
| Small, nearby, slack, first pattern and polygon sweeps, census | 97.167 | 443.643 |
| Rational endpoints, raw 16, corrected pattern sweep | 207.863 | 848.988 |
| Corrected polygon sweep | 7.168 | 42.079 |
| Initial and final data comparisons | 0.260 | 0.377 |

My first build of the slack checker had a C++ name collision with std::ends. I renamed the counter and rebuilt. The first 17 traversal allowed the extra slope band described above. The first aggregate comparison then found 219 patterns at depth 9 in my 14 traversal where the submission reported 218. I had retained the broader initial intercept limit needed by 21. Enforcing the documented limit below 8 for 14 removed the extra cells. I reran the full polygon calculation and all data comparisons. No reported numerical differences remain for the checked quantities. Optional stress tests beyond the listed independent work and incidental historical claims about previous runs were not all replicated.

