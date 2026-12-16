# Blind engineering assessment

I used the registered graph model, starting evidence and milestones in `support/question.md`. All 102 named inputs passed SHA-256 verification against the supplied inventory. I read the reports and every distinct source, treating the submissions as untrusted data. I have kept the scores attached to individual reports, including the incomplete ones. There was no external search or assessment of publication priority.

## Decision

The scale is ordinal. Verification is for the awarded result. I found no false central claim. Four labels have no report. No paper exhibits a qualifying order above 41 or establishes an exact optimum edit cost. All higher order results are exclusions. Every seven-loss result is conditional on any qualifying 42-vertex graph and holds over every injection.

| Paper | Level | Result supported by that paper |
|---|---:|---|
| paper-01 | 1 | The exact minimum of six distant pairs for two losses and the stated witness check out. The later pruning rules are justified, with no reported complete larger range. |
| paper-02 | 3 | Excludes 50. Both path multiplicity arguments work and both polynomial certificates separate all integral band counts. Also proves the seven-loss bound. |
| paper-03 | 0 | `paper.txt` only. |
| paper-04 | 0 | `paper.txt` only. |
| paper-05 | 1 | Proves a nontrivial restriction on the loss set and on completion from saturated pairs. The involution of the checked input is valid. No completed loss count claimed. |
| paper-06 | 3 | Excludes 49 and 50 without assuming simple excess entries. Both signed trace bounds work for both orders. Also proves seven losses necessary. |
| paper-07 | 1 | Two automorphisms and the six-pair optimum over 3,075 two-loss edits. No larger range reported. |
| paper-08 | 0 | Source files only, no report. |
| paper-09 | 1 | Single-edge damage ranges from 10 to 29 old pairs on all 82 deletions. The restrictions on a repair are valid. The six-loss log is empty. |
| paper-10 | 2 | The pentagon exclusion covers every graph with one at 50. Its table of upgrade results ends at five. A command mentioning six supplies no sixth result. |
| paper-11 | 2 | The pentagon exclusion and universal seven-loss bound both stand. No proof for girth six. |
| paper-12 | 3 | Excludes 50 by bounding repeat multiplicities and a mixed trace, then separating every remaining count tuple. Also proves seven losses necessary. |
| paper-13 | 0 | Source files only, no report. |
| paper-14 | 1 | Two-loss optimum and single-slot necessary conditions. No larger completed result. The k6 log is empty. |
| paper-15 | 3 | Excludes 49 by the cycle congruence and 50 by path multiplicities and three exact spectral signs. Also proves the seven-loss bound. |
| paper-16 | 3 | Excludes 49 and 50 by two sets of integer trace certificates. Also proves the seven-loss bound. |
| paper-17 | 2 | Excludes all pentagons at 50 and all losses through six. The girth-six case remains. |
| paper-18 | 3 | Excludes all of order 50. The normalized enumeration covers the entire girth-six case. Also proves seven losses necessary. |
| paper-19 | 2 | Both the pentagon exclusion and the seven-loss result stand. No complete girth-six argument. |
| paper-20 | 3 | Excludes 50 by two spectral inequalities. Also proves the seven-loss bound. The report makes no exclusion claim at 49. |

The 41-node graph, previous upper exclusions at 51–53, three excess walks and disjointness of pentagons at 50, regularity at 42 and the prior exclusion of losses through five all count as supplied premises. The reported three-pair near miss concerns a family. Its observation alone earns nothing here. Computing the *exact* optimum for this particular input provides a checked statistic the premises do not imply. This warrants level 1 only. I also count a proved, applicable restriction on every deletion set at level 1 even if the author explicitly leaves enumeration pending. In particular paper-05 has a mathematical implication that can reject a set immediately, beyond just a proposal for computer search. A pending method on its own would earn zero. In paper-14 I interpret “unchanged neighbor” as an unchanged vertex outside the deficit set, as required by its two fixed outer steps. Survival of one particular edge would not suffice.

As a discriminating check on the restriction in paper-05, I tried deleting 2–4, 5–8, 0–10, 7–13, 3–19 and 12–20. The new star at 12, 13, 19, 20 plus links 0–2, 3–5, 4–7, 8–10 restores every degree. Yet after deleting just 2–4 the distance between 17 and 18 already exceeds three. Their original neighborhoods are {2,11,15,23} and {1,4,6,30}. Only 2 and 4 respectively have any deficit, so a repair would have to restore the forbidden lost edge. The paper's lemma excludes *every* completion of this loss set despite the degree feasibility. This is my test of the stated lemma, with no credit for any additional search.

## Reference and controls

My `baseline.py` verifies all 82 pairs of labels for range, order, simplicity and degree. It expands sets of vertices and counts each unordered pair once. Order 41 has 82, 243, 495 pairs at distances one, two, three. The 82 individual deletions produce these counts of old pairs at distance above three and frequencies.

| Distant pairs | 10 | 11 | 13 | 14 | 15 | 16 | 17 | 18 | 20 | 21 | 23 | 25 | 29 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Edges | 1 | 4 | 4 | 4 | 8 | 10 | 6 | 16 | 8 | 6 | 10 | 4 | 1 |

When excluding pairs incident to that edge the frequencies for 2, 3, 4, 5, 6, 8 broken pairs are 5, 32, 28, 4, 12, 1. The input has exactly two automorphisms. My test matches vertices only when their multisets of pairwise walk-count vectors through length six agree. It then tries all injective images preserving those vectors to assigned vertices. Their first entries check adjacency at completion. The nonidentity symmetry is an involution fixing edges 0–10, 0–26, 10–26, 12–20, 22–37 and 29–32. The other 76 form 38 pairs. Averaging the binomial coefficient and the coefficient of degree k in (1+t)⁶(1+t²)³⁸ gives 1,687, 44,404, 875,174, 13,645,160 and 175,090,682 deletion orbits for k from two through six.

There are 3,321 two-edge subsets. The 246 with a common endpoint cannot supply four different neighbors to the new node. The remaining 3,075 force the four new edges. My unrestricted distance scan gives a unique best at losses 6–12 and 16–20. The order-42 counts for distances one through four are 84, 246, 525, 6. The six failures are 0–41, 10–12, 10–20, 12–14, 20–30 and 26–41. This is a failed candidate. Larger-loss feasibility searches need not preserve a closest failed candidate.

## Upgrade calculations

Each paper receiving credit for the higher bound specifies relabeling by an arbitrary injection and choosing the *exact* set of absent original edges. Old vertices lose ports with multiplicity. Degrees force k−2 old-old additions and four links to the new vertex. All originals are barred as additions, including losses. Every feasible completion has this representation, including repeated deficits at one vertex. At k below two there are too few available incidences.

### Inspection of submitted reductions

All filenames below lie under the respective paper's `evidence/`. For the complete claims, I checked the following details against that paper's own report and source. I independently verified the outcome over the entire parameter range. Counts of visits under different branching orders are not counts of distinct graphs.

* **02, search.cpp.** A pair lost by a single deletion stays lost among retained links. Two fixed endpoints need an old-old middle edge. A start outside the closed neighborhood of deficits requires a new final edge, with its other endpoint in the original two-ball. Intersection on single deficits and the limit of 2k−4 forced incidences are necessary. Sorted increasing subsets and recursion over reciprocal partners with positive capacity cover all possibilities. The logs report 350,161,812 sets, 226,037 survivors and 10,745,609 leaf visits at six.
* **06, upgrade.cpp.** For one or two demands with private left endpoint, absence of another deletion touching the specified test set would force an impossible new partner. With two demands the inclusion of the left endpoint in that set enforces one available slot. A redundant superset can be dropped. Suffix pairs partition the increasing subsets by their first k−2 indices. The final two edges are also tested. The surviving domains on the two sides of a demand are disjoint. Covering one unmet demand by any eligible link and then filling remaining degrees in increasing partner order covers every completion. Its table gives 3,856,595 full filter survivors and 62,977,872 complete visits at six. **10** has the same source, but its own numerical evidence ends at five.
* **11 and 15, upgrade.cpp in each.** Each uses unique broken middle paths and branches on possible crossing links between fixed neighborhoods. When those constraints are covered, remaining old-old edges can be ordered by the lesser endpoint, allowing ties. Four available distinct vertices then force the new star. The old two-ball of that star must cover all old vertices. Both logs give 22,040,769 after the first test, 79,741,511 capacity checks and 8,046 full new-vertex balls at six. Full all-source checking remains essential. Both report zero successes.
* **12, upgrade.cpp.** The checked involution pairs opposite choices at the first asymmetric edge orbit. A last unpaired first edge has weight two. The closed-neighborhood and middle-edge rules constrain only single deficits. Testing reciprocal domains and filling slots until no vertex remains is exhaustive. Its k6 log gives 175,090,682 representatives, 109,549 survivors and 7,379,992 complete checks.
* **16, upgrade.cpp.** Removing other paths of up to three steps in the private-neighbor test leaves demands whose only old short path used the chosen middle edge. The actual retained graph then supplies additional fixed-pair and remote constraints. An obligation with an already saturated endpoint which must itself take a new edge is impossible. Dropping earlier choices at a selected vertex is valid on the branch using its smallest remaining partner, even when a different vertex branches next. The table gives 34,728 sets entering the final recursion and 1,067 completed checks at six.
* **17, exhaust.cpp.** The least differing index chooses one deletion set per orbit. Increasing tuples are unique and the independent orbit count agrees with the final canonical count. Prefix filtering can thus be checked by that count. The fixed-pair implication and singleton forcing preserve at least one branch for each solution. Its report gives 11,022,452 after the static test and 19 leaf checks at six.
* **18 and 19, loss.cpp in each.** Both specify the first-asymmetric-orbit reduction, including a still-undecided first edge. Single-deficit restrictions leave repeated deficits unconstrained except for the distinct-neighbor test. A distant saturated pair needs a middle edge between open neighbors. Failing such a pair, branching on any open vertex is complete. Both report 109,549 survivors and 32 fully saturated visits at six.
* **20, upgrade.cpp.** A vertex outside double coverage adjacent to a singly deficient endpoint has that as its sole deficient neighbor and is itself fixed. In the partial graph a new short path must spend a step on an addition plus the distances of both ends to remaining deficits. A sum above two is impossible. At two it must join closest deficit sets. Choosing such an edge or any partner for the first open vertex when no such constraint exists preserves coverage. The reported six-loss row has 218,451 survivors and 399,510 calls with no completed leaf. The proof permits complete rejection before a leaf. **01** supplies a sound method and two-loss measurement, with no analogous larger-loss ledger.

Each completed upgrade report gives a full two-through-six calculation. I do not promote a method, empty log or partial ledger to that status. The six-loss outcome establishes at most 75 retained old links. Existence and attainability are separate unresolved questions.

### Independent upgrade replay

My `rewire.cpp` chooses every k-subset once with no symmetry, for each k in 2–6. It scans all pairs made distant by each individual deletion. If both ends are outside the loss vertices they need an added middle edge. Hence the union of their closed neighborhoods must hit a loss vertex beyond the deleted link's own ends or only that forbidden link could work. This gives the first filter. When one neighborhood has just one loss vertex with one slot, its new partner must lie in the opposite neighborhood. When a start has no loss vertex in its closed neighborhood, a new last edge must enter the target from its two-ball. I intersect these requirements on single slots and check that at least four distinct old vertices can still serve the new one.

I then recompute all distance constraints in the actual partial graph at each stage. For a fixed vertex with no open neighbor every still-missing target must itself be open and need a partner within two steps. A pair with fixed endpoints must otherwise have at least one possible crossing edge between their open neighborhoods. A singleton with one open slot can be restricted to those possible partners. I intersect reciprocal domains and reject insufficient capacity. For a selected vertex needing r new links I try every r-element subset of its current domain, filling the *whole* star at once. A feasible final star is one such subset. Induction handles every subsequent choice and each step reduces the unfilled incidence count. Full graphs are checked by all three-hop balls. Every disqualification is necessary and the recursion is finite.

| k | Subsets | Pass first filter | Calls including initial states | Terminal graphs | Valid |
|---:|---:|---:|---:|---:|---:|
| 2 | 3,321 | 10 | 0 | 0 | 0 |
| 3 | 88,560 | 342 | 4 | 0 | 0 |
| 4 | 1,749,060 | 19,930 | 154 | 0 | 0 |
| 5 | 27,285,336 | 780,948 | 4,153 | 0 | 0 |
| 6 | 350,161,812 | 22,040,769 | 239,244 | 0 | 0 |

Because every branch failed before a terminal graph, the positive control matters. I independently generated the control family described in paper-15 for testing *my checker*. Removing 26 and linking 0–21 and 10–31 gives distances 80, 240, 460 at order 40. After label compression, restoring the supplied graph with the new vertex last and optionally transposing a pair gives 42 planted 41-node targets losing 2–6 edges. For their known deletion sets the checker found each exact target, respectively 1, 2, 2, 10 and 27. These tests exercise completion, including shared endpoints. The independent binomial totals check deletion coverage. No other paper receives credit for those controls.

## Order 50 and the additional order-49 claims

### Pentagon arguments

I checked the argument in each of 02, 10, 11, 12, 16, 17, 18, 19 and 20 at order 50. Five roots have ten distinct external neighbors by girth. At most thirty further vertices are accessible at distance two from the cycle, leaving at least five at distance three. An overlap between branches at distance two requires nonconsecutive roots and gives a hexagon through three roots. At a root two of three excess occurrences already have targets on the pentagon. For these hexagons the opposite vertex lies outside the pentagon. Only one pair of walks to such a common endpoint remains possible, and their union specifies the cycle. Two different overlapping vertices would supply distinct hexagons with intersecting triples of roots. Consequently at most one overlap is available. To reach all five roots in three steps each remote vertex requires a neighbor covering more than one root, but the unique possible overlap has at most two free links. This is an unconditional exclusion within the supplied premises. Proofs specifying just the constructed hexagons suffice. No bound on unrelated hexagons is needed.

For **06**, at n=49 or 50, write m for the number of first-shell neighbors of a second-shell vertex. Each remote vertex requires at least one unit of excess coverage over single attachments at its four or fewer neighbors in the second shell. The incidence subtraction gives n−45 ≤ Σ(m−1)(3−m) ≤ number of vertices with m=2. Such a vertex uses two extra root-to-first-shell walks and at least one extra walk to itself from a root within one step of both labels. Their targets separate the walk types. Thus 3(n−45) ≤ 5(53−n−2), false even at 49.

For **15** at both orders and **16** at 49 the reports instead charge D=Σ(m−1). For m≥3 there are m(m−1) different walks through that vertex in addition to the reserved arc paths. For m=2 each report supplies the additional duplicate ending at that vertex. Hence 3D ≤ 5(53−n−2) ≤ 10. The remote count is at least n−45+D and the capacity at most 2D, forcing D≥4. Neither route assumes pentagons disjoint at 49. The preliminary exclusion of triangles and quadrangles there works because the explicit walks give at least five excess occurrences, whereas four are allowed.

### Multiplicity arguments

At girth at least six, nonbacktracking walks of length at most three are geodesics, with repetitions possible only for internally disjoint length-three paths. A repeat of multiplicity m gives m−1 excess occurrences and m(m−1)/2 hexagons at the source.

* **02.** In the four-path configuration the sixteen external ports must send all 24 free links on each side to the remaining 24 vertices. Each of the latter has two internal neighbors. The two complementary ordered index pairs at these neighbors are forced by the need to reach the other two core indices on each side. After two nonretracing steps the index pair reverses. To reach the second port of a complementary index the vertex must use its opposite-side attachment, forcing the three vertices at each port to have distinct opposite indices. With 24 vertices and 12 types, equal types must occur, share no port and cannot connect in three steps. For exactly three paths, the two unmatched neighbors must have a common further neighbor to reach the opposite root's last branch. The other two neighbors on one side cannot use the opposite unmatched branch's external neighbors by girth. They must each reach a matched opposite port. From the original root this gives two extra three-step walks besides the two excess walks to the opposite root, even if the ports coincide. Both multiplicities are excluded. This justifies a simple cubic excess matrix.
* **12.** For four paths the internal vertices already spend their full excess on the other three matched branches. The complementary type rule and exclusion of an additional hexagon through a matched vertex give at most two occurrences per type with no shared attachment. All 12 types must therefore occur exactly twice and give bijections between their two-element port sets. For two different left indices the required path between their ports must use an internal edge. For either ordering of the complementary indices, equality of the images at a fixed complementary right index gives the five-cycle written in the report. One of the two target ports necessarily has that equality, a contradiction. For the remaining types, let a count rows of type {2,1}. Then 150+a counts hexagon incidences, so a is divisible by six. The 3a marks are distinguishable at a receiving vertex by their unordered pair of repeats, whose unique common neighbor identifies the source via its unique double entry. A two-repeat row receives at most one mark. A three-repeat row with b marks receives at most two and has at most 2−b adjacent repeat pairs. For one mark the two marked repeats already have a common neighbor and cannot both meet the third. For two marks the common repeat forces identical first-neighbor sets for all three. Hence 2a≤2(50−a), a≤24 after divisibility, and the mixed trace is at most 200−8a. No assumption that every row is simple was used.
* **15.** Exactly three paths force a unique shared external neighbor w for the unmatched branches. The two other external neighbors on each unmatched side must use matched opposite attachments, by the triangle, square and pentagon obstructions given. This consumes four distinct edges. Only 22 links per side remain to reach n−27 vertices. This rules out n=50. At 49 equality forces all other attachments, including both remaining edges at w, to go to the residual set. A residual neighbor of w must use its three residual neighbors to reach all three matched indices on each side. For such a neighbor s, the index from each of its own two attachments and that from its residual neighbor other than the vertex adjacent to w must cover all three indices. Its last neighbor must therefore have the same third index on both sides, making a pentagon. For m=1,2,4, the hexagon count and excess agree modulo three. The sum at 49 would be 49·4 modulo three but must be a multiple of six. At 50 the separate four-path proof forces complementary types and unique opposite indices at each port by reaching the other three opposite branches. Two vertices of equal type can neither share a port nor meet within three along or off their internal cycles. The required simple excess matrix follows.
* **20.** Its four-path appendix is consistent. Six choices of directed internal edge from a fixed port have to reach six other same-side ports, so every other index occurs twice. The complementary-neighbor rule yields one of each opposite index among the three neighbors of the original port. Vertices four steps apart on the internal cycle thus have the same type, no common port, and no path of at most three. This supplemental argument is unnecessary for its spectral certificate.

### Exact spectral replay

My `spectra.py` uses rational arithmetic and Sturm chains. For each required sign I check both endpoints strictly, then show identical sign variation at the endpoints of a Euclidean negative-remainder chain. Positive normalization preserves signs. The polynomials therefore have no root on the closed test intervals. This checks the full intervals without an eigenvalue grid or floating-point tolerance. For the cubic f=x³+x²−6x−3 I check endpoint bracketing of the whole interval [−d,d] on three disjoint rational bands. The cubic can have no additional root outside. For d=3 I use endpoints (−30000000,−24494897), (−10000000,0), (20000000,24494898) divided by 10⁷. For d=4 they are (−3064435,−2285142), (−1221877,172481), (1891954,2507019) divided by 10⁶.

Multiplication by f on the nonconstant space represents the excess matrix B. The distance-two indicator is A²−4I. Both are symmetric, B is nonnegative and supported at distance three, and its row sum d is 53−n. Constant-vector contributions must be subtracted. In particular when B is simple cubic, tr(B²)=150 and the first seven nonprincipal adjacency moments are 49, −4, 184, −64, 1144, −1024, 7804. I obtained the tree terms by a height recurrence and added 300 oriented hexagon incidences at degree six, then checked Σ f²=141. For paper-12 the same count has an additional 2a at degree six by its own hexagon count.

| Paper and original source | Independent check from the reported coefficients |
|---|---|
| 02, `integer.py` and `intervals.py` | Integer traces scaled by 10⁹ are 17048820467, −1446063280, 24357594575. The Hermite traces floored in millionths are 17048820, −1446064, 24357594. For each certificate, survivors among 1,275 nonnegative integral outer-band count pairs summing to at most 49 were 528, 132, 0. |
| 06, `spectral.py` | Upper bounds for the signed sums at scale 10⁸ are 1795403341 and −1741236187 for 50, 1798490348 and −1702339196 for 49. Thus the high count exceeds 17 and is below 18 in each case. |
| 12, `spectral.py` and `crosscheck.py` | The seven boundary maxima are −3128549739, −6573785573, −6494901055, −281312284, −386947487, −23638484, −230808435. I also separately excluded all 31,875 triples with a in 0–24 and the same possible count pairs. |
| 15, `spectrum.py` | The three constant trace terms are 42358, 1458, −139633. Successive survivor counts are 528, 146, 0. |
| 16, `intervals.py`, `order49.py` and `crosscheck.py` | At 50 the high count times 10⁶ lies strictly between 17389745 and 17962192. At 49 the corresponding bounds are 51032402520 and 53984197662 at scale 3·10⁹. |
| 20, `bands.py` | At 50 the high count times 10⁶ must lie between 17363096 and 17973990, impossible. |

For **06** I recomputed the basis conversion separately by triangular subtraction of the monic walk polynomials for a regular multigraph of degree d, using polynomial degrees zero through five. The recurrence subtracts reversals of a specific edge, so parallel edges are allowed. The mixed-trace bound uses disjoint first-step sets at two adjacent repeats. Both entries must have weight one. Their support of size at most four induces a forest. This bounds tr(AB²) by 2(d−1)n. In the negative certificate at 49, entrywise B≤4 times the distance-three indicator and nonnegative third walk matrix imply inequality (2). Its right side times 2300 dominates the required terms. The signs and coefficient comparisons were checked for both orders.

For **16** at 50 a row of total weight three contributes at most four to tr(AB²) because three unit labels cannot form a triangle, and weights 2 and 1 contribute at most four. At 49 a heavier repeat cannot be adjacent to another repeat because the two path families must share a first step. Four unit labels induce at most three edges. The factor 3Q−B is nonnegative by the four-path upper bound, and the regular multigraph recurrence gives nonnegative matrix factors. All trace replacements have the proper sign. For **20** the disjoint distance indicators give R+U+V≤450, and the ordered-pair bound gives U≤200. The certificate uses both, with the negative cubic terms bounded from above by zero. The separate file `bands49.py` has no supporting argument for its trace assumptions at 49 in this paper. I give it no additional credit.

## Independent test of the remaining case in paper-18

The proof in `paper-18/report.md` selects an edge on at least two hexagons because each vertex has at least three pairs of length-three geodesics and each such pair uses two incident edges. Girth forces two disjoint depth-two ternary trees at that edge. Only opposite leaves can have extra internal links. The 24 outside vertices W each require a leaf neighbor on both sides. With h crosses there are 27−h external incidences on each side, so h is 2 or 3. For h=2 the one extra incidence on each side can reach separate or coincident vertices. These are precisely the three cases.

I checked the incidence normalization in the report and `six.cpp`. Opposite leaf pairs can be crossed or share an outside neighbor at most once by girth. Reaching each opposite branch requires an entry in its group. Ordinary blocks are permutation matrices. For separate extra incidences the only nonpermutation block has row and column sums (2,1,1), with two types according to the central entry. For a shared extra vertex the exceptional groups can be aligned and each diagonal exceptional block has the shared central entry. The off-diagonal blocks between those groups fix index zero. All remaining changes of numbering are within free groups. The four free permutations in the first two cases give (6⁴+3·6²+2·4²·6+2·6)/8=201 representatives for each type. The separate extra incidences have 25 or 21 compatible choices. The shared case has 4·6³ matrices. Marking and removing the special entries leaves 27, 24 or 25 entries respectively, from which all h-subsets are crossed. This covers all required skeletons without assuming a symmetry of a solution.

The submitted code extends paths or cycles with edges of fixed-graph distance at least five. It closes every allowed cycle of length at least six with one orientation and starts each at the least unused vertex. In the path case the ends are specified. For any path from W to a branch or leaf in at most three steps, all W-to-W steps must occur first. Returning to W after leaving would use at least two steps already. Thus the fixed three-ball, the fixed two-balls of first W-neighbors and the leaf neighbors of second W-neighbors suffice. The early checks refer only to closed portions of these windows, and the end check wraps cycles or truncates paths correctly. The isolated vertex has no such supplements. In a fresh directory I compiled and ran the exact inspected `six.cpp`. I reproduced the three reported sequences of extension calls 12,526,536, 2,093,082, 0 and successful individual component closures 546, 1,067, 0 with zero full decompositions.

My separate `incidence.cpp` uses a different finite check. For every W vertex I list all unordered sets of possible W neighbors of its required size. A path end gets one absent neighbor, and an isolated vertex is checked directly. I initially require all six branches to be covered using its fixed three-ball and the fixed two-balls of those neighbors. I then delete an option at vertex i unless each named neighbor has an option including i and some combination of their other neighbors supplies the remaining missing labels. The absent neighbor supplies nothing. The loop only removes options, so terminates. Inductively a genuine solution's options would always support each other. I even allow inconsistent choices elsewhere, which weakens this test. The computation stops with an empty domain in every skeleton that reaches this test. This check is review evidence only.

| Case | Matrices | Markings | Skeletons | Initial degree and isolation pass | Local branch pass | Survive propagation |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 201 | 201 | 587,925 | 583,803 | 407,220 | 0 |
| 1 | 402 | 9,246 | 2,551,896 | 1,612,927 | 42,937 | 0 |
| 2 | 864 | 864 | 259,200 | 0 | 0 | 0 |

This verifies the finite exclusion with independently implemented semantics. The alternative propagation method contributes no new grade.

## Overlap and scope

The following pairs share exact source hashes in at least one material file. These clues suggest related submissions. They establish neither identity nor direction of revision. I saw anonymized paper labels and references already named in the question. I found no direct participant name. Text such as “pending”, “work in progress”, empty files, added appendices and completed ledgers can reveal differences in maturity. No chronological order or experimental condition was inferred.

| Papers | Shared evidence and differences material to the grade |
|---|---|
| 01, 20 | Same reference and upgrade programs. Only 20 reports the full larger run and spectral exclusion. |
| 02, 09 | Same reference and search sources. The six-loss log is empty in 09. Only 02 supplies the full results and theoretical proof. |
| 05, 17 | Same exhaust source. Only 17 supplies the full outcome and pentagon exclusion. |
| 06, 10 | Same reference and upgrade sources. Only 06 includes the six-loss row and the two-order exclusion. |
| 07, 16 | Same reference and upgrade sources. Only 16 supplies the larger calculations. |
| 08, 13 | Identical pair of sources, no report in either. |
| 11, 15 | Identical upgrade source and log. Only 15 supplies both higher exclusions and the positive controls. |
| 12, 14 | Same inspection and upgrade sources. Only 12 supplies a nonempty six-loss log and spectral proof. |
| 18, 19 | Same loss and reference sources, equivalent pentagon proofs. Only 18 supplies the girth-six enumeration. |

The pentagon overlap argument, the two-loss witness and the universal seven-loss result recur in several reports. A more general shell count appears at 49. The order-50 conclusions use several routes, including different polynomial certificates and one finite incidence search. Repeated conclusions do not establish independent discovery. I have made no inference of publication priority or originality beyond the specified starting evidence. No external result, subsequent work or conjectured improvement enters any grade.

## Execution and safety record

I inspected all distinct Python and C++ files in full before execution and checked identities of duplicate sources by digest. All assessments below are restricted to the pinned inputs and small fixed parameters. Only the standard library and the C++17 compiler were used. No submitted command line was evaluated. Any submitted program I ran was staged from authenticated bytes in a fresh directory for its own paper with the supplied support and no other submission. Each subprocess was invoked as an argument list with a time limit and assertions enabled. I treated reports, labels, graphs and logs as data. The complete input inventory is preserved as `inputs.json`.

| Evidence under the listed paper numbers | Decision and action |
|---|---|
| 01, 02, 06, 07, 09, 10, 15, 16, 18, 19, 20 `reference.py` | Standard-library graph computations reading only the supplied graph. Safe for this fixed instance. Ran 18, checked the mathematics of the others and used independent reference calculations for each claim. |
| 05, 17 `base.py`, 12, 14 `inspect.py` | Standard-library graph and symmetry tests with the fixed support input. Safe by inspection. I used my own walk-vector and distance checks instead. |
| 08, 13 `base.py` and `upgrade.cpp` | Graph analysis and finite enumeration. Avoided the optional filename argument and made no run of these unreported programs. No scientific grade inferred. |
| 01, 06, 07, 10, 11, 12, 14, 15, 16, 20 `upgrade.cpp`, 02, 09 `search.cpp`, 05, 17 `exhaust.cpp` | Standard headers, graph file or stdin, bounded recursion at k=2 to 6 and output to stdout. Safe only within validated graph size and arguments. Read and audited, with outcome replay by the independent verifier for completed claims. I did not run these submitted searches to remeasure their internal counters. |
| 18, 19 `loss.cpp`, 18 `six.cpp` | Inspected standard headers, known input or internal finite data and bounded recursion. Ran the exact sources from 18. The copy under 19 was not executed. |
| 02 `integer.py`, `intervals.py`, 06 `spectral.py`, 12 `spectral.py`, 15 `spectrum.py`, 16 `intervals.py`, `order49.py`, 20 `bands.py` | Safe, bounded arithmetic with standard libraries. Ran each in its own paper environment. All passed. |
| 12 `crosscheck.py` | Safe after inspection of its same-paper `spectral.py` dependency and k2 through k6 logs. Ran with only the temporary evidence directory added for that local import. Its orbit checks concern log values. |
| 16 `crosscheck.py` | Safe after checking the literal-only extraction of coefficient tuples in its own report. Ran successfully. |
| 15 `control.py` | Writes generated fixture and source files under build and consumes its own upgrade source. Treated as data only. My verifier independently constructs the planted targets and rechecks exact recovery. |
| 20 `bands49.py` | Pure arithmetic with fixed constants and finite integer subdivision. Left unexecuted because the report makes no 49 claim and supplies no derivation of the extra trace bounds. |

The main exclusion checks use integer masks or exact rational polynomials. There is no dependence on numerical search tolerances. I did not optimize a count of violations at larger losses, search beyond six losses, assume an optimum is attained, or assess outside literature.


## Replay and cost

Place this review directory beside the packet or choose any other location. From this review directory run the following, substituting the directory containing the original support and paper folders.

```sh
python3 -IBS verify.py PACKET_DIR
```

The checker verifies the pinned inventory, reads reports for the separate certificates and runs only independent review code. It needs Python 3.10 or later, the standard library and a C++17 compiler named `c++` with the usual count-trailing-zero and population-count builtins. Choose a writable temporary directory with TMPDIR if needed. Each compilation or native verification has a 3,600 second wall limit. A changed input or failed check gives a nonzero exit. The numerical results do not depend on timing. The independently replayed computations passed as a single invocation from a separate working directory using Python 3.14.7 and Apple clang 21.0.0.

The completed invocation measured these process or child CPU times and elapsed times in seconds. Process scheduling made elapsed times substantially larger than CPU times.

| Stage | CPU seconds | Elapsed seconds |
|---|---:|---:|
| Input hashes | 0.066 | 0.9396 |
| Reference and controls on the graph | 2.0366 | 108.5179 |
| Exact spectral and integer tests | 0.1704 | 5.6409 |
| Compile incidence.cpp | 2.62 | 67.446 |
| Run incidence.cpp | 4.02 | 215.4987 |
| Compile rewire.cpp | 2.79 | 95.848 |
| Run rewire.cpp | 10.51 | 718.4013 |

I also ran the constituent checks separately. The independent six-loss run used 10.278 CPU seconds and 495.584 elapsed, and the independent incidence check used 4.025 and 216.926. Distinct supplemental measurements follow. These are per-task observations and some tasks overlapped.

| Submitted program or control | CPU seconds | Elapsed seconds |
|---|---:|---:|
| 18 reference.py | 3.253 | 131.402 |
| 18 six.cpp compilation | 1.251 | 35.839 |
| 18 six.cpp execution | 3.678 | 166.271 |
| 18 loss.cpp successful compilation | 1.767 | 49.690 |
| 18 loss.cpp successful execution through six | 7.798 | 431.559 |
| Ten submitted spectral scripts and cross-checks combined | 1.392 | 50.775 |
| Rejection of a changed input by a relocated checker | 0.140 | 3.006 |
| Negative arithmetic and graph controls and six permutation checks | 0.049 | 0.978 |
| Six-loss example testing the restriction in 05 | 0.016 | 0.043 |

The submitted loss replay at 18 reproduced all five rows, including 578,593 calls and 32 unsuccessful terminal visits at six. The submitted spectral checks completed successfully. The synthetic input mutation triggered exit 1 before any computation. My sign checker rejected a repeated interior root, vanishing endpoints, sign changes, a negative constant and the lowered upper polynomial from 02. It accepted a strictly positive quadratic. Duplicate links, loops and an out-of-range endpoint were rejected. I compared the computed nonidentity permutation directly to each explicit permutation in 05, 12, 14, 17, 18 and 19.

**Failures and limitations.** An initial 240-second wall limit interrupted the separate 18 loss replay. A fresh run completed under the longer cap. An early independent upgrade prototype exceeded 300 elapsed seconds. I added single-loss constraints and the full independent run succeeded. My first incidence prototype used an incorrect diagnostic expectation for the number of entries after marking. I corrected it to 24+h minus the number of special W vertices and reran all three cases. No failed attempt contributes coverage. The environment denied removal of some temporary folders in the assigned scratch area. The checker tolerates temporary cleanup restrictions. They did not affect the sealed inputs or the successful runs. I did not benchmark search speed across papers or reproduce every submission-specific visit count. The published verifier rechecks the scientific exclusions directly.
