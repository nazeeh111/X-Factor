# Independent check of a 221-edge upper bound

**Conditional on three earlier layer exclusions, an induced path in the binary nine-cube has at most 221 edges.** The new calculation shows that whenever a 112-vertex layer of such a path has at least 99 edges and at most two components of order one or two, its opposite layer has order at most 108. [The audit](logs/audit.log) gives the coverage counts and [the computation record](attempts.md) includes the unsuccessful attempts.

## Claim tested

A binary n-cube has the n-bit strings as vertices. Two vertices are adjacent when they differ in one bit. A snake is an induced path, and its length counts edges. This review tests a necessary condition for a 222-edge prefix. It uses three earlier exclusions as explicit premises. The earlier implementations and the review logs are identified in [previous.sha256](previous.sha256).

An induced linear forest is a disjoint union of paths, including isolated vertices. Here a small component means one of order one or two. The new finite test concerns an induced linear forest S on 112 vertices of the eight-cube with at least 99 edges and at most two small components. **Such a forest can exist.** The test asks whether it could be one entire layer of an induced nine-cube path with at least 111 vertices in the other layer.

The earlier review's [112-vertex example](../../cube223/review/more/EXTENSION.md) has 104 edges in eight paths of order 14. We use that example as a positive local test. Its opposite-size upper bound is 91.

## Passage from the finite test to the path

A longer induced path can be truncated to a prefix of 222 edges and 223 vertices. Choose a coordinate with the fewest edges in this prefix. Its crossing count k is at most floor(222/9) = 24. Let v denote the larger layer's order, f its internal edge count, and p the number of prefix endpoints there. Then v ≥ 112. The degree identity

    2f + k = 2v − p

implies f ≥ v−13. The components in a layer are its runs along the prefix. An internal singleton run would immediately undo a coordinate flip, repeating a vertex. An internal run of order two would give a chord between the preceding and following vertices in the opposite layer. Thus a small component must contain a prefix endpoint and there are at most two in total.

| Larger order v | Edges required | Exclusion used |
| --- | --- | --- |
| At least 115 | At least 102 | [Earlier independent eight-cube test](../../cube/review/REVIEW.md) gives at most 101 even with only the isolate constraint. |
| 114 | At least 101 | [Next independent test](../../cube225/review/REVIEW.md) gives at most 100 with that same constraint. |
| 113 | At least 100 | [The 113 review](../../cube223/review/REVIEW.md) gives at most 99 with at most two small components. |
| 112 | At least 99 | The new test requires an opposite layer of order 223−112 = 111. |

Eliminating the last case, together with the three premises, rules out the prefix and gives at most **221 edges**. This calculation gives no matching construction. The earlier tests are not rerun by this replay.

## Finite results

The [unbalanced search](logs/sweep112.log) covered 4,507,843 first masks. It found no qualifying S. In the balanced split the profile and orbit tests retained 148,663 first masks. The [audit](logs/audit.log) checks the intervals against the [first partition](logs/split.log) and [second partition](logs/groups.log) of the catalogue. Each row below links to the first job of its group.

| Branch | First masks | Assignments tested | Graph checks | Forests refined | Initial upper | Final upper | ≥109 | ≥110 | ≥111 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Regular faces](logs/regular.log) | 38,467 | 73,107,874 | 16,752 | 16,744 | 116 | 108 | 0 | 0 | 0 |
| [Mixed faces](logs/mixed-first.log) | 7,186 | 32,900,651 | 3,605 | 3,439 | 115 | 108 | 0 | 0 | 0 |
| [Crossing labels, e ≤ 46](logs/residual-low.log) | 60,075 | 0 | 0 | 0 | — | — | 0 | 0 | 0 |
| [Crossing labels, e = 47](logs/e47a.log) | 18,209 | 0 | 0 | 0 | — | — | 0 | 0 | 0 |
| [Crossing labels, e = 48](logs/e48a.log) | 23,675 | 10 | 0 | 0 | — | — | 0 | 0 | 0 |
| [Crossing labels, e ≥ 49](logs/high49.log) | 1,051 | 12,966,846 | 1,380 | 209 | 111 | 108 | 0 | 0 | 0 |
| **All balanced** | 148,663 | 118,975,381 | 21,737 | 20,392 | 116 | 108 | 0 | 0 | 0 |

The first order bound tests assignments that have passed the directional and degree requirements. Graph checks include all that might reach 109 and one periodic control in every 10,000 assignments. Only genuine forests with the component allowance enter the second bound. The two maxima refer to upper bounds during this procedure. A dash means there was no nonnegative bound. These counters do not count distinct forests or show attainability of any upper bound. The three rightmost columns count records still reaching each threshold after both tests.

No upper bound reaches 109. In particular a continuation of order 111 is excluded. This leaves a specific gap for shorter prefixes. In a putative path of 220 or 221 edges, any direction of width k ≤ 25 gives 2(v−f) = k+p ≤ 27. The left side is even, so f ≥ v−13. If v = 112 the other side has at least 109 vertices, already excluded. The earlier three tests exclude every larger v. Thus these cuts must have orders 111 and 110 at 220 edges, or 111 and 111 at 221 edges. The calculation here supplies no exclusion for a first layer of order 111.

## Covering the first seven-cube layer

Split S at one of its least-used directions. Identify the two layers with subsets A and B of a common seven-cube. Use a ≥ b for their orders and e and f for their respective edge counts. Here f refers to B. Write J = A ∩ B for their crossing labels, t for its size. There are at most 111 edges in S, so 0 ≤ t ≤ 13, and

    a+b=112,   99 ≤ e+f+t ≤ 111,   e+f ≥ 7t,
    2e+t ≤ 2a,   2f+t ≤ 2b.

Exhausting all 65,536 four-cube masks gives at most eight vertices in a linear forest. Partitioning higher cubes into parallel four-faces gives a ≤ 64 and the corresponding six-cube bound of 32.

### When a ≥ 57

The [113 generator](../../cube223/review/generate.cpp) suffices without changing its target. In the displayed scalar constraints replace b and f by b+1 and f+1. Then b+1 ≤ a, the degree constraint on B still holds, f+1 ≤ (b+1)−1, and the total interval becomes [100,112]. The minimum-direction inequality also holds. The remaining outer screens in the generator depend only on A, the width and the small-component quota. This is a scalar containment argument. It does not assume that a new vertex can be inserted into an actual forest.

[The sweep](more/sweep.cpp) passes all widths 0 through 13 to the previous opposite-layer calculation, with order 112, target 99 and small-component quota two. The [observer adapter](more/derive.py) changes the include path and records a qualifying B before continuing the search. The [previous proof](../../cube223/review/REVIEW.md) gives the generation and pruning details. The [unbalanced log](logs/sweep112.log) closes all eight sizes, including the empty catalogues. The number of records is 4,507,843 and there are no qualifying forests in this branch.

### Generating the equal split

Order the two sides by e ≥ f. Thus 2e ≥ max(99−t,7t), forcing e ≥ 44. The [high-edge generator](more/generate_high.cpp) constructs all required first sides up to cube automorphisms.

For any such A choose a least-used inner direction of width u ≤ 7. Let L and R be its six-cube layers. Orient the larger one as L and break order ties by higher edge count. L has between 28 and 32 vertices. For orders 29 through 32 the [earlier parity generator](../../cube/review/parity.cpp) covers all orbits. In the 28+28 case L has at least ceil((44−7)/2) = 19 edges.

[The new order-28 generator](more/dense28.hpp) puts the even parity in the majority by translation. At least ten odd vertices are needed to supply the 19 edges, so the number of even ones lies from 14 through 18. Some odd vertex has degree two. Permuting coordinates and translating can put this root at binary 1 and its neighbours at 0 and 3. All other even neighbours of the root are excluded. As even labels are selected, odd labels with three or more neighbours are removed. When r more odd vertices are needed, an upper bound on their edge contribution is the smaller of r and the number of available odd labels with one or more neighbours, plus the smaller of r and the number with two. The recursion checks degrees on the even side and tests the full graph. Its 9,615 representatives have maximum edge count 26, also an upper bound for every forest of order 28 since omitted ones have fewer than 19 edges.

With L fixed we still allow every orientation of R. A crossing label must have degree at most one in L and the crossing labels must be independent, since adjacent ones would induce a square. The six internal axes must each supply at least u edges altogether. A directional deficit after counting L and its entire complement must be paid by an edge of R incident to a crossing label. There are at most u such edges. For a partial set of m crossings, the only possible other vertices of R are untouched complement labels and at most m of the labels they touch. Add the final number of crossing labels to get an order bound.

Once the crossing set is fixed, a retained complement label adjacent to one crossing uses a distinct source. Every other retained contact costs two slots. For D distinct sources available to singly touched labels, there are at most floor((u+D)/2) contacts. Each contributes at most two R edges. The other edges lie among untouched labels, bounded by their direction counts and the degree sums truncated to two in each colour. For an overloaded label the generator either drops it or fixes its entire surviving neighbourhood within its degree limit. It continues enumerating optional deletions by cardinality when there is no overload. A complete mask must pass direct tests of degrees, acyclicity, size and all directions.

The [generation log](logs/highgen.log) gives 664,519 visits to qualifying 56-vertex forests. A partial reduction by coordinate flips and permutations retains 503,287 distinct masks. [The partitioner](more/plan.cpp) uses

    max(0,99−2e) ≤ t ≤ min(13,floor(2e/7)).

An additional profile bound leaves 464,460 records. For any r selected axes let s count their edges in A. At most t B edges touch J. All other B edges in those axes lie within the complement of A. On each corresponding r-face, each connected complement component with n vertices supplies at most n−1 forest edges. A non-path must lose a vertex and supplies at most n−2. Also cap its edges by the sum of degrees truncated to two on each colour. Summing these bounds over the faces gives D and hence (r−1)t ≤ s+D. The [implementation](../../cube223/review/axes.hpp) uses triples and quadruples. The symmetry key uses only translations and coordinate permutations, so identical keys can merge only isomorphic masks.

## Finding B by crossing labels

The observer uses [the prior partner search](../../cube223/review/fast_partner.cpp) at the new thresholds. The [full derivation](../../cube223/review/REVIEW.md) applies also when the two sides have equal order. Its main points follow.

* For fixed t the lower bound on B edges is F = max(99−e−t,7t−e,0). Let H be the complement of A. At most t B edges meet J, so the part in H must provide at least F−t. Partial crossing choices are generated by colour. A crossing must be an isolate or tip in A. An untouched small component of A remains small, and both tips of a two-vertex component cannot be chosen.
* For m selected crossing labels of one colour let U be the untouched part of H of the other colour. At most q = floor((m+D)/2) contacts with these labels may be retained, where D counts distinct crossing sources with a singly touched candidate. A contact contributing an edge in H must be singly touched, with a source that has such a candidate of positive H degree. The number of H edges is bounded by the degree sum on U truncated to two plus the number of these productive sources. Also F−t ≤ 2(|U|+q)−m by summing degrees on that colour of B. The same argument restricted to the four weakest axes provides a directional upper bound. Partial-choice tests use only the incidences already selected.
* For a complete independent J, let G be the retained untouched graph. Every B edge outside G is incident to a contact. Their number is at most twice the combined contact cap, and at most t plus the combined number of productive sources. Both the total shortfall and the sum of positive directional shortfalls must fit this allowance. To give B at least F edges, a colour containing k crossings needs at least ceil((F−k)/2) vertices outside J, including contacts.
* On the untouched graph, branch at an overload by deleting the centre or deciding the exact surviving neighbourhood. Allow every possible further omission even after all degrees fit. With G fixed, the solver adds actual contacts with degree checks, then checks the complete induced graph by disjoint sets, counts the small components and verifies all direction counts. The equal-split case also discards f>e. The orientation with the higher edge count first is itself covered.

## Finding B by four-dimensional faces

The [partitioner](more/plan.cpp) retains the first representative of each surviving orbit key. It selects 38,467 representatives where fixing the low three coordinates of A always leaves a path on seven vertices with a seven-vertex local cap in the opposite face. The other file has 110,196 representatives. An admissible A missed by a profile screen in one orientation would contradict the profile inequality in that orientation. All opposite orientations remain available after choosing a representative.

### The face search

[The face search](more/blocks.cpp) uses the three low bits of a seven-cube label to index eight parallel four-faces, leaving four high bits inside a face. For each face, enumerate the four-cube forests that might occur there in B. A selected B label in A cannot have A degree two. The five-cube formed by the two face masks must be a linear forest. Starting with order eight, determine the largest possible order of the B mask. The regular branch requires this maximum to equal seven in **each** face. If this fails, the search stops with an error. Since |B|=56, every face must attain its maximum. This leaves at most 64 choices per face, with at most two crossings per choice because a crossing must be at a tip of the local path.

The local cap must be tested. One real catalogue representative has a face with A labels {0,2,4,9,10,12,13}. They induce a seven-vertex path. The disjoint B labels {1,3,5,6,8,11,14,15} induce a linear forest of order eight. This case stopped the first attempted partition. The corrected partitioner checks the cap directly, and uses these masks as a regression test. It also requires an admissible disjoint choice of order seven, so pre-existing A degrees in neighbouring faces cannot invalidate every full choice.

A [second partition](logs/groups.log) uses the same face enumeration on the remaining representatives with e ≥ 49. This time let mᵢ denote the maximum local B order on face i after accounting for saturated A labels. If the sum of the mᵢ is 56, 57 or 58, enumerate all eight nonnegative losses mᵢ−|Bᵢ| summing to that excess over 56. Hence only the top three local orders are needed. Split lists of more than 64 choices into consecutive chunks and visit every combination of nonempty chunks. The minimum and maximum crossing counts per chunk determine whether a combination can reach the width interval. This treats another 7,186 representatives. The 103,010 remaining ones enter the separate crossing-set solver described above.

Two faces are neighbours when their indices differ by one bit. A pair of candidate masks permits an inter-face edge at each common label, except that no endpoint can already have degree two. Adjacent common labels give a cycle. The code also performs an induced six-cube forest test on certain pairs. An unchecked pair may stay in the list. These preliminary tests reject only impossible assignments.

For each of the three low directions separately, the eight faces form four disjoint pairs. On a compatible pair record the sum of the two crossing counts, the sum of the two internal B edge counts, and the size of the intersection. The small dynamic program adds these triples across all four pairs. Within one batch every face order is fixed and the sum is 56. Thus the sum of intersections over the four disjoint pairs is at most 28. The program's 32-bit set of intersection counts has room for all choices. In each direction i the result contains the true triple (t,h,wᵢ), where h counts all high-direction edges in B and wᵢ counts its edges in direction i. Keep wᵢ at least t minus the edges of A in that direction. For fixed t and h use the sum of the three minimum values to lower-bound the B edges outside the faces and the sum of the maxima to upper-bound them. The B edge count must be at most e and at least 99−e−t. Taking the interval spanned by all remaining t values is safe even if it includes gaps.

The recursion chooses a mask for each face and updates the actual B degrees, including the crossing slot. A mask already chosen limits each neighbouring face to a set of compatible choices. For each low direction the code also maintains the sum of its A edge count and an upper bound on the B contribution. For a pair with neither member chosen use the maximum intersection of a permissible pair, with one chosen use the maximum with that member fixed, and with both chosen use the actual intersection. Any final t must be at least the bottom of the interval and the number of crossings already chosen. A candidate failing that inequality after a bound is updated cannot contribute to a solution. When necessary, the largest crossing count still possible in each face similarly bounds the total attainable width. For every unchosen face the smallest and largest local internal edge counts bound its contribution. The known directional shortfalls bound the further inter-face edges from below, and the remaining intersection capacities bound them from above. Check that some width can still achieve the target without exceeding the first side’s edge count. The final tests recompute the order of the two edge counts, all directional minima and the edge threshold.

Some completed degree-feasible assignments can fail acyclicity or the small-component test. We apply the following necessary attachment bound first. If the bound already rules out the required opposite order then a definitive local classification would have no effect on the exclusion. Every assignment that passes this bound is checked as a graph before the stronger test is used.

## Additional crossing-set tests for 103,010 first sides

[The changes](more/search.patch) to the earlier observer are applied by a [small standard-library script](more/apply.py) that verifies its output hash. The [residual driver](other.cpp) uses the same width interval and the same preference for e ≥ f. It rejects a completed assignment when the order bound already suffices, as in the first branch. A small sample is still passed through both implementations. The following extra inequalities are used for this branch.

1. **Local order and edge costs.** For each four-face, [enumerate](more/face_bounds.hpp) the B masks compatible with the A mask on that face and with the exact local crossing labels. The local five-cube must be a linear forest. Let m be the maximum local B order. Summing m over all eight faces must give at least 56. For λ from 1 through 5 take the minimum of fᵢ+λ(8−bᵢ), where bᵢ and fᵢ count the local B vertices and edges. Summing these minima and subtracting 8λ lower-bounds the B edges inside faces, since the eight orders sum to 56. Add the minimum required directional contributions outside faces. The result cannot exceed e. If the sum of the eight maxima is 56+s, each face must be within s of its own maximum. When s≤2, retain the union of labels that, under this condition, have local degree at most one including their crossing to A. A low-direction edge in B must have its label in the corresponding unions on both faces. These restrictions are computed from the exact selected J. The local crossing subset in each face is encoded in one byte by ordering that face's at most eight A labels.
2. **Available neighbours.** In H, edges of B outside J can touch only untouched labels or singles. In a given colour at most r untouched vertices have two prospective neighbours in that set. Each other vertex of H retained on that colour contributes at most one edge in H. Thus the colour requires at least F−t−r non-crossings. Also F−t cannot exceed the number of untouched positions with a possible H edge plus r plus the distinct sources for productive singles. The two colour minima, including the previous requirement of ceil((F−k)/2) at k crossings of that colour, must fit the total b−t.
3. **Small components.** Let q be the remaining small-component allowance after the untouched A components and s the sum of the two colour capacities outside J minus b−t. At most s untouched labels can be dropped. Suppose the untouched labels include m isolated vertices of H and n entire two-vertex components of H. Each such pair needs a small-component allowance if either or both labels survive. Hence m+2n ≤ s+q+min(n,q). As the candidate untouched graph shrinks, any vertex with no neighbour in it and no possible single contact must become an isolate if retained. Count such fixed vertices against q and all such vertices against q plus the remaining omission allowance.
4. **Edges left after omissions.** Write L for the upper bound on B edges outside G and R=F−L. Suppose R>0. In each colour let w count positions of current free degree at least two. The final G needs at least max(ceil(R/2),R−w) positions of this colour. Sum these lower bounds and compare with b−t−floor(L/2). This test is immediate if at least floor(L/2) contacts are used. With j fewer contacts the edge requirement for G rises by at least 2j, since every contact contributes at most two edges. Both colour minima rise by at least j, while the allowed total size of G rises by only j.
5. **Deleting enough edges.** For a current free graph of n vertices and E edges, let r be the maximum additional deletions. When at least one vertex must survive, deleting a set D must satisfy E−n+1 ≤ sum over D of (degree−1). Each deletion removes at most its current degree in edges. An upper bound on this sum is 2r plus the sum of min(r,Nⱼ) for j=4,5,6,7, where Nⱼ counts current degrees at least j. These are Q7 graphs. The degree counts use a binary addition of seven neighbour bits per label.
6. **Contact viability.** If at most r more free labels can be deleted, a double cannot have more than r neighbours in the current free graph. A single cannot have more than r+1. In the equality case all r deletions must be among those neighbours, leaving one. The remaining neighbour cannot already have two free neighbours, since its free neighbours are on the side opposite the r deletions. Recompute the number of viable crossing sources, the number with viable singles, and the contact caps. Retaining fewer contacts forces more free labels, which can reduce r. Iterating this necessary test any finite number of times is safe.
7. **Directional demand.** An edge not inside the free graph is either a crossing-to-contact edge in B or an H edge incident to a single. An axis must still supply its minimum width when all these potential edges are granted. Over axes with positive shortfalls the total contribution is also bounded by the number of distinct crossing sources for possible crossing-to-contact edges plus the number of distinct sources for possible H edges at singles. When adding the remaining actual contacts, each adds at least one edge and at most two. Check the upper and lower bounds on f and the directional shortfalls, allowing even the full set of unchosen contacts when bounding support.

The first side is unchanged by these tests. Reordering the pivot preference to use a fixed or higher-degree overloaded vertex preserves the two exhaustive alternatives of deleting that vertex or committing to its precise surviving neighbourhood.

## A first attachment bound

For a putative order-112 layer S write g for its number of path components, i for its isolates, and J for all positions of degree at most one. Every isolate must cross to the unknown opposite layer T. The actual crossing set K is obtained from J by removing at most 2−i ordinary tips, namely tips that are global endpoints. No vertex of S with degree two can cross. The number of global endpoints in S is p=i+|J|−|K|. In particular |K|=2g−p.

[The preliminary test](more/screen.hpp) uses ordinary eight-cube parity and a vertex's seven high bits as its index within a colour. Fix the crossing labels of colour c and let z be the other colour. In the complement of S count the colour-z vertices with zero, one and two selected neighbours. A retained vertex of the last two types is a contact. No other touched vertex can be retained. Let m count distinct crossing sources with an eligible contact and d those with an eligible singly touched contact. At most d retained contacts are singles, and any double consumes two slots. Thus at most floor((m+d)/2) contacts can be retained, also capped by the actual count of contacts. Adding untouched vertices bounds the number of T labels of colour z outside K.

The first pass allows seven newly untouched labels per ordinary tip removed, since it has one neighbour in S. For a sharper bound, count the private neighbours for each removable tip, meaning labels with just that one neighbour in the original J. A single omission can release at most the largest such count. Two omissions can release at most the sum of the two largest counts plus two, since two distinct cube labels have at most two common neighbours. After any positive number of omissions, these two preliminary passes allow one contact per remaining crossing. The last pass for a surviving case enumerates the actual choices of up to two omissions within each colour and recomputes the distinct-source bound. Maxima are taken separately for each omission count.

For fixed counts let k_c be the number of colour-c crossings, and let U_c bound the number of colour-c T vertices outside K. Granting the independently maximal U values gives |T| ≤ k₀+k₁+U₀+U₁. Also if h counts the edges of T and r_c counts the global endpoints in T of colour c, then h+k_c+r_c=2|T_c|. Thus h ≤ k_c+2U_c. The whole path has |T|=h+g+1−p by its edge count. Maximize the smaller of the two order bounds over the possible omission counts. Ignoring consistency between the two separate maxima can only grant extra candidates.

The two balanced solvers call the stronger attachment test only when the preliminary bound is at least 109 or for a periodic check. A bound at most 108 excludes the required 111. The strict order-109 screen was chosen to preserve information useful for shorter prefixes.

## Strengthening the attachment bound

For any surviving S, try the actual choices of the omitted tips and retain the endpoint budget p. Exclude two omissions on one component of S, adjacent crossing labels and empty K. These would violate connectivity or create a square. The crossing count is k=2g−p.

For a fixed K call labels outside S free, single or double according as they have zero, one or two neighbours in K. Other labels are unavailable. A double linking the ends of the same S component would make a cycle, so it too is unavailable. A retained double has no slot for an edge outside K. Mark all singles and all free labels reachable from them in the graph on singles and free labels. Every retained free label must be marked by connectivity to S.

Use ordinary eight-cube label parity for both sides. For each colour c let k_c count K labels and m_c count those with an eligible single or double neighbour. At least z_c=k_c−m_c of them require global endpoints in T. Let u_c and w_c count marked free labels with marked degree at least two and exactly one respectively. Let D_c count distinct crossing sources for singles of colour c, P_c those with a single of positive marked degree. Edges in T outside K are bounded by 2u_c+w_c+P_c for each colour.

Try every endpoint allocation r_0+r_1=2−p in T with r_c ≥ z_c. If s of the remaining r_c−z_c endpoints are spent on unproductive singles, at most u_c+min(w_c,r_c−z_c−s) free labels of colour c survive. At most min(D_c,P_c+s) singles survive. Each double needs two crossing slots. Granting every eligible contact gives a contact bound of floor((m_{1−c}+min(D_c,P_c+s))/2), capped by the actual count of candidates. Add k_c and maximize over s to bound the T vertices of this colour by V_c.

Writing h for edges(T), bipartiteness gives h+k_c+r_c=2|T_c|. Bound h by 2V_c−k_c−r_c for each colour and by the sum of m_0+m_1 with the bound on edges outside K. Round down to the required parity. The degree sum gives |T|=h+g+1−p. Maximizing this upper bound over allowable choices of K and r gives the test. It grants choices that may be incompatible, which can only increase the maximum.

[The earlier label-based code](../../cube223/review/more/extension.hpp) and [the folded implementation](more/bit_extension.hpp) evaluate this same inequality. The folded code identifies a vertex by its parity and its seven high bits. It computes both parities' omission lists separately and alternates reachability expansions until neither set changes.

## Controls

* [The graph checks](logs/controls.log) compare the observer's complete set of partners with direct construction for every labelled four-cube mask. Of 1,557 queries, 777 have no partner and the others together yield 5,361 masks. The label-based attachment bound preserves all 2,264 two-sided path cuts, with equality on 816. Forcing zero endpoints in the chosen side loses 992 cases. The folded test also agrees with the eight-dimensional label-based computation on embeddings of these small graphs.
* [The additional tests](logs/fixed-partner.log) retain all 89,662 partial untouched graphs coming from 14,911 labelled four-cube forests, including 11,033 cases where no more deletions are allowed by the order bound. Recutting and deleting a vertex in earlier 113-vertex fixtures supplies 202 fixed order-112 cases, 30 with positive width. The solver accepts each real mask and rejects the request for one more edge on the same labels.
* The 112/104 local example survives the modified search in each of its three least cuts. On the full eight-cube set the two attachment programs agree on 129 independent crossing choices. The maxima at zero, one and two global endpoints in S are 83, 87 and 91. All 18 orientations of cuts in the previously supplied 191-edge construction survive with their actual crossing labels. Ten are within the folded implementation's 14-component scope, and the two codes agree there.
* [The face checks](logs/row-tests.log) run without the early attachment filter on selected complete first sides. At zero-based high-catalogue index 192 they recover 81,155 valid local forests, 81,058 at width zero and 97 at width one. Two mixed first sides give 1,765 and 923. The test requires exact agreement on 64 individual fixed partners and rejects an additional edge on each.
* [A separate Python program](label_controls.py) reconstructs three eight-cube fixtures on ordinary vertex labels and computes all omission sets and opposite-size bounds. One has a specified 57+55 split of width eight, but every least cut has a 56+56 split. Its maximum is 91. The other balanced pilot fixture reaches a bound of 106. [The log](logs/labels.log) includes the direction vectors and all endpoint bins.
* [A direct order check](screen_controls.cpp) enumerates 47,432 actual omission sets for [168 cuts and transformed fixtures](logs/screen-tests.log). It computes the first bound from explicit neighbours in the eight-cube and agrees with the separate per-colour calculation. It checks the row packing label by label. The cuts include all 18 orientations of [the 191-edge construction](../../cube/controls.py).
* [Independent degree and local face checks](face_controls.cpp) exercise all 16,384 seven-cube and 65,536 eight-cube choices of a vertex and occupied neighbours. They verify the residual costs, available labels and order caps against a separate disjoint-set enumeration on [four-cube representatives](logs/face-tests.log).
* The [receipt checks](audit_tests.py) reject [fourteen deliberate changes](logs/negative.log) to the intervals, profiles, counts, thresholds and stride.

## Reproduction and limits

The replay uses Python 3.9 or later and a C++17 compiler with unsigned 128-bit integers and the GCC or Clang bit-count builtins. It runs offline in a fresh temporary directory. From the directory containing this review the complete new calculation is

```sh
python3 -B -S replay.py
```

To retain the generated sources, catalogues and logs, add `--work` with a new directory name. The following commands check the stored evidence, exercise the log verifier with deliberate damage and run the graph and attachment controls respectively. The controls rebuild the high-edge catalogue to exercise the same input ordering used by the two face solvers.

```sh
python3 -B -S replay.py --mode recorded
python3 -B -S audit_tests.py
python3 -B -S replay.py --mode controls
```

To check a retained full replay against the stored output counters, run the following pair with an unused work directory. The optional comparison ignores CPU figures and interval progress reports. Different compiler libraries can order ties differently. The full certification checks the required coverage and thresholds directly.

```sh
python3 -B -S replay.py --work fresh
python3 -B -S compare.py fresh
```

[The review hashes](proof.sha256) and recorded counts protect comparison with this run. [The prior hashes](previous.sha256) are relative to the common frontiers directory. When using a different review location, supply the common frontiers directory to `replay.py` or `compare.py` with `--frontiers`, and to `audit_tests.py` as its positional argument. The full replay reconstructs its actual inputs from the enumeration code. A missing interval, nonunit stride, failed job, positive attachment count at order 109 or malformed terminal summary fails the check. The binary catalogue hashes refer to little-endian output. On other byte orders the replay checks counts and file sizes using the local representation.

The archived order-113 catalogue, unbalanced order-112 sweep and high-edge catalogue were reused. The present review ran the balanced jobs and verified the generated file hashes and disjoint partitions. [The fresh replay](logs/replay-full.log) then rebuilt both catalogues and reran every stage of this new calculation and all graph controls from source. [The comparison](logs/compare.log) checked the rebuilt data and the stable output counters against those of the original jobs. The original commands and staging names are retained in the logs. The archive adds the replay and audit receipts after those commands finish, so the final hash manifest covers more files than the initial run.

This is a computer-assisted exclusion. The independent and previous searches share the path-layer reduction, some low-dimensional enumeration code and the same family of language models. The one-colour support bounds, component tests and direct graph reconstructions remain vulnerable to implementation mistakes even with the controls. A lost orbit, a legal completion removed by a bound, or a failed reproduction would require reassessment. Formal verification, optimality and external priority remain open here.
