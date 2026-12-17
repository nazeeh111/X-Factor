# Blind engineering assessment

I checked all 102 named inputs against the supplied SHA-256 list before assessing the 20 papers. The unit of review is one paper. I found **seven level 3, four level 2, five level 1 and four level 0**. No submitted central assertion was shown false. A missing result received no credit. Verification in the grade file applies to the specific advance awarded.

## Scope and baseline

The request concerns simple undirected unweighted graphs of maximum degree four and diameter at most three. The allowed premises place the optimum between 41 and 50 inclusive. The graph with 41 vertices, exclusions above 50, background necessary conditions and infeasibility through five lost links are inherited. A restricted two-loss search on a family and one reported three-pair miss do not supply an optimum for this input. I assessed progress against these premises only. Literature priority and discovery order are unknown. No score establishes originality.

I required the actual written argument and, where needed, reproducible computation. The first milestone permits a checked nontrivial restriction. It can therefore be met without a finished six-loss enumeration. A bound of seven lost links means no graph satisfying the specification at order 42 can keep more than 75 of the supplied 82 links under **any** injection. It does not imply existence or sharpness. No paper exhibited a qualifying graph larger than 41. Counts of distances and violations below refer to unordered pairs of distinct vertices. Counts of lost links use original edges, not total additions or all edits.

## Results by paper

Evidence filenames in each entry are relative to that paper's `evidence/`. Only the report and files of that paper support its grade.

| Paper | Level | Strongest checked result and decision |
|---|---:|---|
| 01 | 1 | `reference.py` and the report give the unique two-loss minimum of six missed pairs. The necessary tests and completion argument are credible. Reproduction directions for `upgrade.cpp` contain no reported exhaustion outcome. |
| 02 | 3 | Excludes all of order 50, giving 41–49. The two multiplicity exclusions justify the sixth moment. `integer.py` and `intervals.py` give separate valid polynomial certificates. `search.cpp`, `lower.log` and `six.log` support seven losses. The single-deletion range in `reference.py` is exact. |
| 03 | 0 | Label only. There is no report or research evidence. |
| 04 | 0 | Label only. There is no report or research evidence. |
| 05 | 1 | `base.py` verifies 41. The report proves a useful necessary middle-link test for full vertices and a static restriction on deletion sets, both used by `exhaust.cpp`. It explicitly says counts are pending. No loss budget credited as exhausted. |
| 06 | 3 | Excludes both 50 and 49, giving 41–48. The shell count covers intersecting pentagons at 49. The mixed traces and `spectral.py` force a nonintegral count. `upgrade.cpp` also establishes seven losses. `reference.py` gives the exact two-loss result. |
| 07 | 1 | `reference.py` and the report establish two automorphisms and the unique two-loss optimum. No claim or coverage record for larger budgets accompanies `upgrade.cpp`. |
| 08 | 0 | `base.py` and `upgrade.cpp` are present, but no report. |
| 09 | 1 | The 82 single deletions in `reference.py` leave 10–29 pairs beyond three hops. Sound repair restrictions are stated. No upgrade exhaustion is reported. `six.log` is empty and `search.cpp` alone cannot supply this missing result. |
| 10 | 2 | The written pentagon proof covers all of that case at order 50. The two-loss calibration is exact. The `upgrade.cpp` table stops at five, entirely within the prior exclusion. |
| 11 | 2 | The pentagon proof and an all-injection seven-loss bound both stand. `upgrade.cpp` and `upgrade.log` cover every loss size from two through six. No girth-six exclusion. |
| 12 | 3 | Excludes all of order 50, giving 41–49. The marking argument supplies the required mixed trace bound. `spectral.py` and `crosscheck.py` give valid exact certificates. `inspect.py`, `upgrade.cpp` and `k2.log` through `k6.log` support the calibration and seven losses. |
| 13 | 0 | Label and source files only. No report. |
| 14 | 1 | `inspect.py` and the report give the exact two-loss minimum and two valid partner restrictions. `k6.log` is empty. `upgrade.cpp` has no reported six-loss outcome here. |
| 15 | 3 | Excludes both 49 and 50, giving 41–48. The three-path argument covers both orders. Modulo-three counting handles 49. `spectrum.py` and `spectrum.log` certify 50. The two-loss optimum in `reference.py` and `reference.log`, and the seven-loss bound in `upgrade.cpp` and `upgrade.log`, stand separately. |
| 16 | 3 | Excludes both 50 and 49, giving 41–48. `intervals.py`, `order49.py` and `crosscheck.py` support both spectral steps. The automorphism and two-loss claims in `reference.py` hold. `upgrade.cpp` supports seven losses. |
| 17 | 2 | `pentagon.md` and its proof in the report exclude every pentagon at 50. `base.py` and `exhaust.cpp` support the unique two-loss optimum and seven losses. The full orbit count supersedes the initial restricted run. No exclusion of girth six. |
| 18 | 3 | Excludes 50 by the written pentagon proof and a complete incidence-matrix and component reduction in `six.cpp`, giving 41–49. The calibration in `reference.py` and seven losses in `loss.cpp` also hold. |
| 19 | 2 | Excludes the pentagon case at 50 and proves seven losses by `loss.cpp`. `reference.py` gives the correct two-loss calibration. No girth-six calculation is included here. |
| 20 | 3 | Excludes 50, giving 41–49. The mixed traces and `bands.py` suffice independently of the extra structural appendix. `reference.py` and `upgrade.cpp` support the two-loss result and seven losses. No reported theorem or graph reduction for 49 accompanies `bands49.py`. |

**Material evidence gaps.** For 03, 04, 08 and 13 the missing report is decisive. A report with a supported qualifying result inside that same packet would resolve it. For 01, 05, 07, 09 and 14 an actual completed six-loss outcome together with a justified covering reduction, count and replay would change the upgrade assessment. In 05 the proved restriction itself earns level 1. Reading that milestone as requiring numerical exhaustion even of a restriction would be stricter than its stated alternatives. For 10, 11, 17 and 19 the missing case for the next level is every remaining graph at order 50, or a qualifying larger construction. For 20 a proof justifying the trace assumptions and all order-49 cases would be needed to extend its stated range. The extra arithmetic file does not lower the grade or establish such a proof. I treated missing work as a limitation, never as a false assertion. No unsupported priority claim received credit.

## Direct reference and upgrade checks

My independent program checks endpoints, simplicity and degree and expands shortest-path frontiers on bit sets. The supplied graph has 41 vertices and distance counts **82, 243, 495** at one through three hops. Removing a single link leaves between 10 and 29 pairs beyond three. The frequencies of the number of such pairs excluding the two ends of that link are 5, 32, 28, 4, 12 and 1 at counts 2, 3, 4, 5, 6 and 8 respectively. Mapping vertices bijectively while preserving each incident multiset of single-deletion damage and every already assigned adjacency gives exactly two automorphisms. This invariant can only exclude invalid maps. The nonidentity fixes edges 0–10, 0–26, 10–26, 12–20, 22–37 and 29–32 and exchanges the rest in 38 pairs.

Relabel any injection by sending the image points back to their old labels. Any node of degree at most three could reach at most 40 vertices, so every final degree must be four. For an exact loss set of size k, the old deficits sum to 2k and the new node needs four partners. The k+2 added edges must include exactly k−2 old-to-old nonedges of the input. No original edge can be re-added when measuring the **exact** loss set. These observations also cover repeated deficit endpoints. For k below two there are too few ports. At k=2 only disjoint losses work for regularity, and the new neighbors are forced.

Of 3,075 such insertions precisely one minimizes the number of pairs beyond three. Remove 6–12 and 16–20. The new vertex 41 links to all four ends. The 42-node counts are **84, 246, 525, 6** at distances one through four. The exceptional pairs are (0,41), (10,12), (10,20), (12,14), (20,30), (26,41). No larger loss budget is scored for the best failed distance profile. A search pruned for feasibility does not optimize that statistic.

### Independent enumeration

`independent.cpp` uses the graph alone, no symmetry quotient and no submitted code. It enumerates subsets by their largest index after sorting by the number of internal damage pairs. For each edge e it computes all pairs farther than three in the graph missing just e. These pairs stay broken as more old edges are removed. Write T for the old vertices with a deficit.

* For a broken pair x,y outside T the first and last links are fixed. A new middle link must cross from the neighbors of x in T to those of y in T. If neither closed neighborhood contains a deficit outside the endpoints of e, the only potential crossing is the forbidden e. This gives the first screen. In the remaining sets, any singleton side requires a partner on the other side. Intersect all such requirements for a one-slot vertex, and for a multi-slot vertex require individual availability only.
* If x lies outside the old closed neighborhood of T, the first two links from x must be retained. Any repair to y requires a final link from T within x's original two-ball. This rule also runs in reverse. The two-ball is an overestimate safely used for screening. Reject insufficient reciprocal partner domains.
* In each partial completion, temporarily allow **all** remaining mutually permitted links simultaneously. If this supergraph lacks a radius-three connection the branch cannot succeed. Otherwise choose a vertex of least spare capacity in this graph and choose the complete remaining neighbor subset for that vertex in increasing order. Update the other capacities and recurse. Every admissible completion contains one such subset. Each call settles at least one vertex. With no remaining deficit the test is on the exact graph. This procedure permits arbitrary old-to-old additions and all choices of the four new neighbors.

| k | All loss sets | First screen | Reciprocal domains | Recursive calls | Full assignments reached | Valid |
|---:|---:|---:|---:|---:|---:|---:|
|2|3,321|10|0|0|0|0|
|3|88,560|342|0|0|0|0|
|4|1,749,060|19,930|31|52|0|0|
|5|27,285,336|780,948|879|1,632|0|0|
|6|350,161,812|22,040,769|44,920|59,994|8|0|

These counts check the claimed universal conclusion independently. They do not supply missing results to other entries. The invariant-set generating polynomial for reductions by the involution is (1+t)⁶(1+t²)³⁸. Averaging its k-coefficient with the binomial count yields 1,687, 44,404, 875,174, 13,645,160 and 175,090,682 orbits for k=2 through 6.

### Coverage of submitted upgrade proofs

Each complete paper accounts for arbitrary injections as above. I checked the following specific sources and logic, including termination, bounds and complete candidate sets.

* **02** intersects partner domains for singly deficient vertices, retains possible partners separately for larger deficits and branches over every reciprocal partner. A forced old partner consumes one of 2k−4 old-to-old incidences. At k=6 it reports 226,037 surviving sets and 10,745,609 full visits.
* **06** uses masks for two broken pairs sharing the unique deficient neighbor. If no other deletion touches the mask, no legal new partner can serve both. Repeated targets use the single-demand rule. The suffix bit sets represent every last pair of larger indices. Covering unsatisfied demands spends at most k−2 old-to-old links, then the ordered partner recursion fills every remaining degree. It reports 3,856,595 sets after all masks and 62,977,872 full visits at six. **10** makes the same reduction but presents counts only through five.
* **11** and **15** separately give a search over missing crossings, then any remaining old-to-old edges in nondecreasing lesser-endpoint order. Four distinct residual vertices are necessary and sufficient for the final star. Both report 22,040,769 sets after filtering, 79,741,511 capacity checks and 8,046 visits reaching all old vertices from the new one at six. Each performs all-pairs tests thereafter.
* **12** uses the first asymmetric swapped pair to orient each orbit and weights fixed sets once, others twice. It applies the single-slot tests before recursive reciprocal degree pairing, reporting 109,549 surviving representatives and 7,379,992 final visits at six. **18** and **19** separately use the same orbit sizes and survivor count. Their recursion instead forces a new crossing for a currently distant saturated pair, producing 32 final visits at six.
* **16** processes all subsets. Candidate domains are restricted by singleton obligations and checked for consistency. Selecting the least remaining partner of the chosen vertex in any valid completion survives the progressive removal of earlier choices, even if later recursion changes the chosen vertex. At six it reports 34,728 surviving domains and 1,067 complete graphs.
* **17** verifies the involution and compares a subset to its image by the least differing index at the leaf. Distinct increasing tuples and this final test give at most one tuple per orbit. The exact expected count above establishes none were missed by its prefix shortcut. The report gives 11,022,452 screened orbits and 19 full visits at six.
* **20** uses the two forced-partner filters, then the distance of each endpoint to the remaining deficits. If the sum is greater than two, no path of at most three using a further edge exists. At equality a new edge must join closest deficit sets, and all choices are covered. The positive-distance endpoint scan suffices. At six it reports 218,451 surviving sets and 399,510 nodes, with every branch ruled out before any full visit.

Every branch adds links with positive residual capacities, decreases the number remaining and excludes loops and original links. The differences in internal counts follow from different necessary tests and possible duplicate visits. The claims concern feasibility.

## Upper-bound review

### Pentagon cases

I checked the following counting step in each of 02, 10, 11, 12, 16, 17, 18, 19 and 20. Five centers have ten distinct external neighbors and at most thirty vertices in their second shell. At least five vertices remain in the third shell. To reach every center each needs a neighbor touching two first-shell labels. Equal labels would give a square and consecutive labels an intersecting pentagon. A double attachment therefore makes a hexagon using three centers. The two length-three halves to the opposite endpoint outside the pentagon consume the last excess available from each of those three centers, since the other two excesses already end inside the pentagon. A second different double attachment would give a different hexagon through a common center. There is at most one such attachment vertex, with only two unused links for at least five third-shell vertices. This closes the entire case, without any symmetry hypothesis.

For 06 and 15 at **both** orders, and 16 at 49, the larger defect demands a separate check. The short-cycle counts give at least five excesses for a square or triangle, above the four available. The pentagon argument does not assume disjointness at 49. In 06 a second-shell vertex with m first-shell neighbors contributes at most (m−1)(3−m) towards the necessary n−45 after accounting for the size of the third shell. Only m=2 gives a positive contribution. Each such vertex uses at least three new excesses across the five roots. In 15 and 16 the corresponding overcount D is the sum of m−1. Distance coverage requires D at least n−45, and internal edges of the first shell can only make this stronger. Each ordered pair of its incident labels gives a distinct added walk ending in the first shell. When m=2 the extra pair of walks ending at the vertex itself supplies the third. Thus at 49 at least 12 further excesses would be required and at most 10 are available. At 50 the contradiction is stronger. These arguments account for adjacent as well as separated labels.

### Repeats and moments

Once girth is at least six, equal endpoints of distinct walks of lengths up to three require internally disjoint length-three paths. The repeat matrix B from subtracting J is consequently supported at distance three. Put f(x)=x³+x²−6x−3. On the complement of the constants, B has eigenvalue f(x) at adjacency eigenvalue x. The nonnegative row sums give |f(x)|≤53−n. For n=50 the factors of f±3 yield [−3,−√6], [−1,0], [2,√6]. For n=49 the three disjoint enclosing intervals can be checked by bracketing both cubic levels ±4 in each. Since the equation is cubic these account for all possible real roots. For order 50 the first six power sums are 49, −4, 184, −64, 1144, −1024 by girth and removal of the constant eigenvalue 4. With simple B the trace of B² is 150 and the sixth power sum is 7804. The next checks explain in which papers simplicity or a substitute was actually proved.

* **02** rules out four parallel paths by exhausting the 24 outside incidences on either side. Each remaining vertex has two attachments indexed by distinct i,j and two neighbors indexed by complementary ordered pairs. The two-step change reverses (i,j). Reaching the other copy of an exterior neighbor of each complementary index requires different first indices at every shared second attachment, and conversely. Equal ordered types then cannot be within three, yet there are 24 vertices and 12 types. With exactly three paths, the two unmatched neighbors must have one common outside neighbor. The two other neighbors on one unmatched side cannot reach the opposite root by way of the other unmatched side, by girth. Each forces an extra walk to an already covered endpoint. With the two already spent at the opposite root this exceeds three. Thus simplicity holds.
* **15** obtains the same four-path contradiction at order 50 by forcing each of three second indices at each first attachment via the opposite core vertices. For three paths, a unique common external neighbor of the unmatched pair consumes capacity on both sides. Four distinct forced cross links leave at most 22 incidences per side for n−27 vertices. This fails at 50. Equality at 49 forces the two neighbors of the common vertex outside the shells to have no other external attachments. For one such neighbor its other three neighbors must cover the matched indices on both sides. At any of those three the two matched attachment indices must differ and the remaining neighbor must supply the third index on both sides, creating a pentagon. With multiplicities restricted to 1, 2 and 4, the hexagon count per vertex agrees with its excess modulo three. At 49 their sum would be 49·4 ≡ 1 modulo three, impossible since every hexagon counts six times.
* **12** excludes four paths by the complementary-type rule and the bijections between each pair of two-element attachment sets. A common value for the two indicated bijections forces the displayed pentagon. Each fixed initial attachment can reach at most one of two required destinations. The proof then allows a number a of rows of type {2,1}. A triple-path source marks three distinct first neighbors. Two different marks giving the same pair of repeats would determine their common neighbor and then its unique double repeat, hence the same source. A {2,1} row can receive only one mark and has no adjacent repeat pair. A {1,1,1} row with one mark has at most one adjacent pair since the marked repeats already have a common neighbor. Two marks force the same first-step set for all repeats, hence at most two marks and no adjacency. This gives a≤25 and tr(AB²)≤200−8a. The total hexagon incidence 150+a is divisible by six, so a≤24. The sixth moment increases by 2a. The signs of the mixed terms correctly use the upper bound 164−8a and lower bound −27 after removing the constant eigenvalue.
* **20** gives a four-path appendix. Its alternating types, distinct shared attachments and repeated type four steps forward are consistent with girth and yield the claimed contradiction. The main proof requires no multiplicity reduction here.

### Exact spectral checks

In `verify.py` I evaluated each relevant polynomial independently on enough integer arguments for exact Lagrange interpolation. The degree bound is from each printed basis. Additional negative integer evaluations check the expansion. For a rational interval substitute the midpoint plus its half-width times t, clear the positive denominator and use the constant coefficient minus the sum of the absolute values of the other coefficients as a lower bound on [−1,1]. A failed bound triggers bisection of both halves. All subintervals pass strictly with integers, including the boundary points. No floating sample grid, numerical optimizer or estimated eigenvalue is needed. I also replayed the submitted sign checks separately.

| Paper | Independent calculation and contradiction |
|---|---|
| 02 | The second, integer certificate has traces 17048820467, −1446063280 and 24357594575, scaled by 10⁹. The high count must be at least 18 and the low count at least 12, but 18 + 0.53·12 exceeds the third trace after scaling. Both submitted logs agree with replay. |
| 06 | The two signed upper bounds on 10⁸ times the high count and its negative are 1795403341 and −1741236187 at 50, and 1798490348 and −1702339196 at 49. Thus the count must be strictly between 17 and 18 in both cases. |
| 12 | I read the seven already padded rows from the report. All 31,875 triples consisting of a from 0 to 24 and nonnegative band counts summing to at most 49 are rejected. The largest over triples of the least row upper bound is −142127960. The contradiction even allows all intermediate values of a. |
| 15 | The three exact signs leave 528, 146 and zero of 1,275 count pairs. At the limiting low and high counts 12 and 18 the required negative third sum is already +77. |
| 16 | At 50 the bounds on 10⁶ times the high count are 17389745 and 17962192. At 49 the bounds on 3·10⁹ times that count are 51032402520 and 53984197662. In both cases the integer must fall strictly between 17 and 18. |
| 20 | The bounds on 10⁶ times the high count are 17363096 and 17973990. Again no integer is possible. |

I checked separately the sign assumptions behind the trace bounds, since interval arithmetic alone could not establish them.

* **06** uses nonbacktracking polynomials on the loopless repeat multigraph with reversal of the same individual edge forbidden. The recurrence works with parallel edges and gives nonnegative matrices. Adjacent positive entries in one row require disjoint first-step sets or there is a triangle or pentagon. Each weight on an adjacent pair must therefore be one. The support on at most four vertices is a forest, giving tr(AB²) at most 2(d−1)n for d=53−n. The disjoint distance-zero, one and two matrices bound each sum of their three mixed traces by the total count of such walks. For d=4, B bounded entrywise by four times the distance-three matrix gives the required extra bound by multiplication with the nonnegative third walk matrix. I converted the degree-four basis to the actual d-basis by triangular elimination before removing the principal term.
* **16** at order 50 uses at most four ordered adjacent pairs among three positions with repetitions per row. At 49 the common-first-step obstruction isolates any weight above one, so at most six ordered pairs contribute. Entries of B are at most three because there are at most four internally disjoint paths, giving a nonnegative factor 3Q−B for the distance-three matrix Q. Its row sum is 92. All remaining trace inequalities have the signs required by entrywise nonnegativity.
* **20** has nonnegative R,U,V,T,W by entrywise nonnegativity. The distance-at-most-two indicator gives R+U+V≤450. Three places in an excess row permit at most four ordered adjacent pairs, even with repetition, hence U≤200. The high polynomial has coefficients 782,1339,782,−61,−229 on these terms after extracting the principal contribution. Its upper bound uses 782·450+557·200 in addition to the constant. The lower polynomial adds only nonnegative terms.

### Paper 18, girth-six enumeration

There are at least three hexagons through each vertex since 36 length-three walks cover 33 distinct endpoints and each extra occurrence supplies at least one pair. Consequently an incident edge lies in at least two such cycles. Its two depth-two trees have 26 distinct vertices and the only further tree edges can be crosses between opposite labels. The other 24 vertices must each touch both sides. At most 27−24=3 crosses fit, leaving precisely the three degree patterns described in the paper.

The projection to nine labels per side is binary by girth. Reaching every opposite branch forces every block to have a 1 in each row and column. Total excess over the three entries of a permutation block is zero, one or two. In the separate-endpoint case both group excesses force the same one exceptional block, and its central cell distinguishes the two shapes. In the isolated case the two extra blocks can be matched diagonally, both with central entry present, and off-diagonal exceptional-group permutations must fix position zero. All normalizations relabel the two trees. Interchanging the other two groups on either side and transposing in the first two cases is a true symmetry, including exchange of the two path ends. The claimed eight-action orbit count is (1296+3·36+2·96+2·6)/8=201. In case 1 the exceptional column and row supply 25 or 21 nonoverlapping choices, respectively. Cross counts then follow by choosing three of 27, two of 24 or two of 25 entries.

I checked the submitted early tests in `six.cpp`. After leaving the remaining set W, a path using a new W edge cannot return and still reach a label or branch in three steps. A branch cannot be supplied by a second neighbor on the unknown component. The moving-window test waits for a complete window or an actual path end, with wraparound checked on closure. Paths may consist of one edge. Starting a cycle at its least vertex and orienting it by its two neighbors covers every cycle of length at least six. Each extension consumes a vertex and every closure has positive size.

My separate `girth.cpp` enumerates the normalized block types by permutation indices, accounts for group actions through a set of images, marks special entries and chooses crosses. It then branches on an **unordered edge set** filling degree deficits in W, without generating a list of oriented cycles. The two roots can be omitted in this check since they are already at distance three from W and cannot improve the relevant distances to the fixed targets or return to W within four edges. Every prospective W edge must span distance at least five in the fixed graph. For a settled vertex, current neighbors contribute their fixed two-balls and known second neighbors their fixed one-balls. A missing branch is fatal. If only one possible second-neighbor slot remains, at least one eligible vertex must cover all remaining labels. With more slots the program permits an overestimate. A change can affect a closed vertex only at a new edge endpoint or a direct neighbor, all of which are rechecked. Each branch consumes two free degrees. Every valid completion survives these tests and would reach a terminal assignment.

| Case | Markings | Fixed graphs | Started | Independent calls | Complete assignments |
|---:|---:|---:|---:|---:|---:|
|0|201|587,925|583,803|7,744,954|0|
|1|9,246|2,551,896|1,612,927|1,638,273|0|
|2|864|259,200|0|0|0|

The submitted replay independently matched every reported counter, including 12,526,536 and 2,093,082 path extensions in cases 0 and 1, and zero full decompositions. This result depends only on 18 and the allowed premises.

## Overlap and limitations of blinding

The label files give paper numbers. No personal identity or workflow label was needed or inferred. Exact source matches, parallel wording, progress statements, CPU fields and incomplete logs make some relationships visible and can weaken independence of comparisons.

| Pair | Shared evidence and consequential difference |
|---|---|
|01, 20|Identical reference and upgrade sources. Only 20 reports the six-loss counts and gives the upper-bound proof.|
|02, 09|Identical reference and search sources. 09 has an empty six-loss log. 02 supplies completed counts and an exclusion.|
|03, 04|Only different labels.|
|05, 17|Identical exhaustion source. 05 leaves counts pending. 17 adds the completed orbit accounting and pentagon proof.|
|06, 10|Identical reference and upgrade sources. 10 ends at five losses and the pentagon case. 06 includes six losses and both upper exclusions.|
|07, 16|Identical reference and upgrade sources. 16 adds the complete audit trail and the two upper exclusions.|
|08, 13|Both source files are identical and neither paper has a report.|
|11, 15|Identical upgrade code and log. 15 includes a broader proof, spectral check and controls.|
|12, 14|Identical inspection and upgrade sources. 14 has an empty six-loss log. 12 includes full counts and the repeat proof.|
|18, 19|Identical loss and reference programs. 18 additionally supplies the girth-six enumeration.|

The pentagon shell obstruction, two-loss calibration, seven-loss bound and several spectral strategies recur. Equal findings are not extra validations of independent invention. The order-49 exclusions are additional results within level 3. No later improvements were attributed to the shorter packets.

## Source safety and replay

I treated all submitted files as data until reviewing the code, including dependencies. The following list names paper numbers and files under their respective evidence directories. A shared safety decision covers a digest-identical source only for its own paper and the specified inputs. I ran no shell text from a submission. The harness uses fixed argument lists, checks the file hashes before execution and copies just one paper and the common edge list into a fresh temporary directory for each replay. Standard headers, builtins and Python standard-library modules are the only external code required.

| Files | Decision for the supplied input |
|---|---|
| `reference.py` in 01, 02, 06, 07, 09, 10, 15, 16, 18, 19, 20. `base.py` in 05, 08, 13, 17. `inspect.py` in 12, 14. | Read-only graph checks, safe with the fixed edge list and no optional path. I checked the reported facts independently. I did not run these submitted Python scripts. |
| `upgrade.cpp` in 06, 10, 11, 12, 15, 16, 20. `search.cpp` in 02. `exhaust.cpp` in 17. `loss.cpp` in 18, 19. | Safe finite graph enumeration at the fixed sizes with assertions active. Ran separately on all k from 2 through 6 for each paper, except 10 through 5. No optional truncation, all minimum-index ranges covered. The maximum list sizes follow from at most nine internal neighbor pairs per lost edge, at most 42 vertices and at most eight additions. In 16 the obligation array allows 1,000 entries, sufficient for at most 861 unordered vertex pairs. Its missing pairs with no adjacent deficit at one end must have an open opposite endpoint, since a broken old short path must then lose its last edge. |
| `upgrade.cpp` in 01, 07, 08, 13, 14. `exhaust.cpp` in 05. `search.cpp` in 09. | Static review only for these papers. No external actions needed by their graph algorithms. I withheld execution because no applicable finished result is reported. In particular the unreported fill search in 08 and 13 assumes that when old capacity runs out the new vertex is full. I did not depend on that assertion. |
| `six.cpp` in 18 | Safe fixed enumeration of three finite matrix families, recursive depth at most the size of W plus component overhead. Ran all cases. |
| `integer.py` and `intervals.py` in 02. `spectral.py` in 06 and 12. `spectrum.py` in 15. `intervals.py` and `order49.py` in 16. `bands.py` in 20. | Safe fixed arithmetic and bounded subdivision. Ran all listed files with assertions. |
| `crosscheck.py` in 12 | Safe. Its local import of the inspected `spectral.py` provides the coefficients. Its final step reads its own five text logs as data. Ran with only that evidence directory added to isolated Python's import path. |
| `crosscheck.py` in 16 | Safe. Parses the four small coefficient tuples from its own report with restricted matching and literal conversion. Ran against that report. |
| `bands49.py` in 20 | Arithmetic only with finite integer-width interval splitting. Read as data. No execution or credit for an unreported theorem. |
| `control.py` in 15 | Generates files and rewrites parts of the supplied C++ source to make a separate test program. I did not execute the generator or generated code. I independently checked its intended 40-vertex fixture, distances 80, 240, 460, and the populations 1, 2, 2, 10, 27 at losses 2 through 6. I did not validate the claim that the generated program recovered every planted target. This auxiliary test is unnecessary for the 41-to-42 proof. |

The default replay needs Python 3.10 or newer on a POSIX system with the standard library and a C++17 compiler named `c++` supporting population count and trailing-zero builtins. Use a writable scratch directory for temporary files. Place the three verification files together, supply the packet directory containing `support/` and the paper folders, and run

```
python3 -IBS verify.py PACKET_DIR
```

When running from another directory, give the relative path to `verify.py`. The script reads the 102 listed files by embedded digest and does not load grades. It runs the independent reference, upgrade, girth and spectral checks, then the submitted order-50 enumeration and the listed arithmetic checks. An input, numeric, compilation or coverage mismatch exits unsuccessfully. Add `--counts` to run the separate submitted upgrade replays and compare counters as well. No solver, optimization package or external data is required. The per-subprocess elapsed cap is 5,400 seconds. No range was shortened due to performance.

### Measured cost and failures

Times below are seconds. CPU is process user plus system time, including waited-for child processes where applicable. Elapsed is monotonic time. Host contention made elapsed considerably larger. The independent and submitted batches overlapped, so their elapsed sums should not be read as one end-to-end time. Figures cover the successful measured runs and exclude exploratory runs.

| Default run | CPU | Elapsed |
|---|---:|---:|
|Independent Python arithmetic and graph checks|3.0905|182.1078|
|Independent upgrade executable|14.7246|815.5950|
|Independent girth executable|5.1447|98.1796|
|Submitted 18 girth executable|3.5659|55.8239|
|Complete default run including compilation, submitted arithmetic and harness|34.4874|1,408.7384|

The separate submitted upgrade batch compiled and ran all 11 listed programs. Their reported final counts matched. I also passed the recorded output through the published counter comparisons.

| Paper | Losses | CPU with compile | Elapsed with compile |
|---|---|---:|---:|
|02|2–6|20.5910|950.7568|
|06|2–6|14.8874|735.9241|
|10|2–5|1.5658|24.5783|
|11|2–6|20.1359|338.3794|
|12|2–6|7.9419|100.3222|
|15|2–6|20.1728|235.9407|
|16|2–6|16.4689|219.6521|
|17|2–6|11.8748|156.2231|
|18|2–6|8.2583|79.5217|
|19|2–6|8.2898|60.8356|
|20|2–6|11.3581|68.9292|
|Sum of child timings| |141.5447|2,971.0632|

An initial 180-second elapsed limit expired during the independent six-loss pass. I discarded the incomplete run, allowed more time and verified all five rows. A first temporary-directory cleanup after the submitted girth check was refused by the local filesystem. I left scratch residue there, made cleanup best-effort, and successfully repeated the full check in a new directory. Neither issue affected the final evidence or the coverage. The substantive computations completed. The submitted code was assessed for these fixed instances only.
