# Independent 220-edge prefix test in the binary nine-cube

## Reduction

An induced path with 220 edges has 221 vertices. A longer example would give such an example by taking a prefix. The two prefix endpoints have the same vertex parity. All claims below concern this fixed prefix. I use the four earlier eight-cube exclusions as computational premises.

| Order of the induced linear forest | Necessary hypotheses | Bound used |
| --- | --- | --- |
| At least 115 | At most two isolates | [At most 101 edges](../../cube/review/REVIEW.md) |
| 114 | At most two isolates | [At most 100 edges](../../cube225/review/REVIEW.md) |
| 113 | At most two components of order one or two | [At most 99 edges](../../cube223/review/REVIEW.md) |
| 112 | At most two such components and at least 99 edges | [At most 108 opposite vertices](../../cube221/review/REVIEW.md) |

A cut in a least-used coordinate has width x at most 24. On a side with v vertices and p prefix endpoints, its internal edge count f satisfies 2(v−f)=x+p. The induced graph there is exactly the union of the runs on that side. An interior run of order one immediately retraces the cut step. A run of order two between crossings makes a chord between its predecessor and successor. Thus only a run containing a prefix endpoint can have order one or two.

The larger side has order v at least 111 and f at least v−13. The first three exclusions rule out v at least 113, since 115−13=102, 114−13=101 and 113−13=100. At v=112 the opposite order would be 109, excluded by the fourth. Consequently x is positive and the sides have orders 111 and 110. Call the order-111 side S, with E internal edges, and the order-110 side T. No premise about excluding a prefix of 221 edges has been used.

| Endpoints in S | Possible crossing widths by parity | Least E |
| --- | --- | --- |
| 0 | Even, 2 through 24 | 99 |
| 1 | Odd, 1 through 23 | 99 |
| 2 | Even, 2 through 24 | 98 |

All three arrangements are included. We have x=222−2E−p and E at least 98. A forest with E=98 requires both endpoints in S and x=24. S may have two small components. We may choose any least-used coordinate. The proof uses the lower bound x on every other width, allowing ties.

## Second cut and orientation

Choose any direction achieving the least width t inside S. Then t≤13 because E≤110. Denote the four seven-cube corners by S=A|B and T=C|D, with the outer coordinate matching A to C and B to D. Put a=|A|, b=|B|, e=edges(A), f=edges(B), J=A∩B in common labels. A four-cube forest has at most eight vertices, checked by enumeration of the 65,536 subsets in the unbalanced generator. Partitioning by four-faces gives the caps 32 and 64 in six and seven dimensions. The intersection J is independent since a neighbouring pair there would give a square. The following are necessary.

    a+b=111,  t=|J|,  E=e+f+t≥98,  e+f≥7t,
    2e+t≤2a,  2f+t≤2b.

If the larger corner has at least 57 vertices, orient it as A. The previous order-113 input generator covers this case. In its scalar tests replace b,f by b+2,f+2. The new order still does not exceed a. The degree constraint on B is unchanged, and the new total lies in [100,112]. The small-component allowance is two in both problems. The projection screens on A depend only on A and t and remain necessary. This comparison concerns input filters, with no assumption that B itself can be extended. The search for B uses the actual required order 111−a and actual edge constraints.

Otherwise the orders are 55 and 56. Put the order-55 corner first if the order-56 corner has at most 42 edges, or if the order-55 corner has over 48 edges and strictly more edges than the order-56 corner. In all remaining cases put the order-56 corner first. When the order-56 corner has at most 42 edges, its mate must have at least 44, since e+f≥max(98−t,7t)≥86 for integral t. Thus the oriented searches use the following ranges.

| First order | First edges e | Upper bound on f |
| --- | --- | --- |
| 55 | 44–48 | 42 |
| 55 | 49 and above | e−1 |
| 56 | 43 and above | max(48,e) |

The case e=44 at first order 55 must be included here. In particular (e,f,t)=(44,42,12) satisfies the scalar constraints exactly at E=98. Using a stricter floor based on an earlier length would lose this boundary.

## Balanced generation

For each first corner choose an internal direction of least width u≤7. Put the larger six-cube side L first, resolving ties in favour of more edges. Its order is 28 through 32. In a 28+28 cut the first side needs at least ceil((43−7)/2)=18 edges. In a 28+27 cut the other side has at most 27−ceil(u/2) edges, so L has at least 44−u−27+ceil(u/2)≥14. These are the only bounds used to reduce the six-cube input.

Translate to make the even colour a majority, allowing equality. For order 28, a maximum-degree occupied odd vertex must have degree one or two. Degree one forces all 14 odd vertices to be present in a balanced split. Degree two requires at least seven odd vertices. Permute axes and translate the root to label 1 with neighbours 0, or 0 and 3. The translation is even, preserving the colour choice. The even-side recursion excludes the other even neighbours there and deletes odd candidates of excessive degree. The odd-side recursion checks capacities at selected even neighbours. With r odd labels still needed, the number of further edges is at most the sum of min(r, number still available with positive degree) and min(r, number still available with degree two). At the leaf, explicit component checks enforce acyclicity and degree. For orders at least 29 the earlier parity recursion includes the all-even case and maximum occupied odd degree zero.

For each L the mate is enumerated by the crossing construction below with six dimensions, all widths 0 through 7, total order 55 or 56 and edge floor respectively 44 or 43. The quota 64 cannot restrict these forests. A final check enforces the actual edges and forest condition. A preliminary test admits only potential first sides with a scalar width, sufficient crossings to cover all but two small components, and feasible projected bounds on f. These are necessary constraints as detailed below.

Coordinate permutations and bit translations preserve cube adjacency and can be applied simultaneously to the remaining layers. The parity generator and balanced enumeration store one mask per equal canonical key. Each key is itself an image under such isometries, so equal keys only merge equivalent inputs. Axis sorting and the weaker normalization in the unbalanced generator may retain additional representatives. Every allowed position of the other layers remains available. Multiple choices of least-used coordinates and extra equivalent representatives can only duplicate work.

## Crossing construction

Use a label in the lower-dimensional cube for each possible pair across the chosen coordinate. For a fixed first side A, the opposite side B is determined by J=A∩B and the selected labels in H, the complement of A. The intersection is exactly the set of crossing edges. Adjacency of two such labels gives a square, so J is independent. No label of A of degree two can be in J.

The solver represents each colour by a word, using the colour and the label divided by two as an invertible coordinate system. Flipping the low bit leaves the word index unchanged. Flipping any other bit changes exactly one index bit. The implementation checks all 128 single-label transformations before searching. In the six-dimensional generation stage the high half of each word is empty. Using one extra potential neighbour outside that cube cannot delete a genuine neighbour inside the cube.

### Width and order tests

For a fixed t, B needs at least F=max(0,98−e−t,7t−e) edges. A direction used d times in A requires at least max(0,t−d) in B. The crossing endpoints in B have only one slot still available, so at most t internal B edges can touch J. For any r directions, at least rt minus their total in A is needed in B. Subtract t, then upper-bound the remaining possible edges in H. On each component of the projected r-face of H, use the smaller of the two sums of degrees truncated to two, taken separately by colour, and at most the component order minus one. When a component has a cycle or excessive degree, at least one vertex must also be deleted. This is the three- and four-direction test in the earlier axes.hpp.

In four-faces defined by the last four axes, an opposite mask must form a five-cube linear forest with the given A mask. Enumerate every such pair. The sum of the eight maximum opposite orders must reach b. If a face has opposite order v, h internal edges and j crossings, the minima of h+u j+w(8−v), for fixed nonnegative u,w, sum to a lower bound for the total. Subtract ut+w(64−b) to obtain a lower bound on the four-direction B edges. Add the shortfalls in the other three directions. This works before the crossings are chosen and, once J is specified, with the face intersections prescribed exactly. A lower bound over the applicable cap rules out that width.

A small A component missed by J persists in S. There may be at most two of these. The solver first chooses the two colours of J separately, with at most two omitted A isolates in each colour. It joins them only if independent and if they touch enough small components. A dyad cannot be counted twice since its two ends are adjacent. In the six-cube generation all eligible crossings are enumerated without a restrictive quota.

### Vacancy and diagonal bounds

Write y for the whole-prefix width of the second cut. Project S and T onto a common eight-cube. For colour i let rᵢ count the projected endpoints and kᵢ the duplicate labels. Adding the two degree sums for that colour and accounting for duplicates gives

    2 |(S∪T)ᵢ| = 220−x+rᵢ.

At most 30 labels of either colour are unused. In one colour of A let U be the labels duplicated in C. The positions of N(U) outside A, together with the labels of U outside J on the B half, all lie outside S and have the same projected colour. At most |U| can be selected in T since each crossing in U can take one more incidence there. Therefore

    |N(U) outside A| − |U∩J| ≤ 30.

Let H' consist of the labels of H of the opposite colour to U. Among them the selected C labels are either untouched by U or use a slot from U. Consequently the two colour contributions

    2|U| + |H'| − |N(U) outside A|

sum to an upper bound on |C|. This counts each U itself once, grants one contact per U, and counts all untouched candidates.

Before endpoint omissions, U consists of the A isolates and all A tips outside J in that colour. Every A isolate outside J is also isolated in S and must cross and consume a prefix endpoint. All remaining omissions are ordinary tips of S. In A a tip outside J has at most six neighbours in H. An isolate in J has at most seven but loses a unit of intersection credit upon omission. Thus one omission can reduce the vacancy expression by at most six and raise the order contribution by at most five. The two prefix endpoints are of the same cube parity. If both occur in A they are of the same A colour. Combine one colour with no endpoints and the other with an allowance of two, trying both assignments.

Let q=a−e and let M cap f, including the orientation and degree bounds. There are at least 2q−t−2 crossings from A into C. Also x≥220−2E. Hence

    x₀=max(1, 2q−t−2, 220−2(e+t+M)) ≤ x.

Each edge along either selected coordinate meets exactly one of A and D. The other seven directions are used at least x times each. Their combined contribution and the two endpoints give

    2(q+|D|−edges(D)) ≤ x+y+2 ≤ 222−7x₀.

Put j=floor((222−7x₀−2q)/2). If j≤12 and D has at least 57 vertices then its edge count is at most 48 by the [earlier independent seven-cube calculation](../../cube/review/REVIEW.md). Thus |C|≥110−max(56,48+j) in this case of j≤12, including when D is smaller. For larger j use only |C|≥46. The vacancy and diagonal bounds apply only to the 111-vertex layer search.

### Untouched positions and contacts

A candidate of H is untouched, single, double or unavailable according as it has zero, one, two or more than two neighbours in J. For m crossing sources with d distinct sources of singles, the number of contacts selected is at most floor((m+d)/2). Indeed each selected single needs a distinct one of those sources, and every other selected contact needs two. The same calculation can use only sources with available contacts. Only a single can contribute a further edge in H, and it must have a possible H neighbour to do so.

The colour bounds already apply while growing a partial J. The final selected positions touched by the current sources must respect their slots. Every other retained H position is still untouched by those sources. Later exclusions cannot create a missing neighbour or release a current slot. Upper-bound the available H incidences in each colour by summing degrees truncated at two on untouched positions and adding the distinct sources of productive singles. The same test on weak directions must support the sum of their shortfalls after granting at most t edges incident with J. A colour with k crossings needs at least ceil((F−k)/2) other labels. If only w untouched labels there can have two neighbours in the possible H graph, it also needs at least F−t−w. The selected counts in H must sum to b−t.

These tests are combined again using both colours. Potential H edges can use only untouched positions and singles. For direction shortfalls outside the untouched graph, count once each crossing source with a possible edge in those directions, then once each source of a single having a possible further edge there. A pair of singles may count twice, which is safe. Untouched isolated positions and untouched whole dyads in H either cost deletions or use the residual small-component allowance. If there are v singletons and w dyads, a remaining quota u can save at most u+min(u,w) of these v+2w deletions.

### Branching

Write G for the current set of possible untouched positions. Maintain a subset fixed as retained. To remove an excessive degree, drop its centre if optional or retain it and specify its entire surviving neighbourhood among the current neighbours. Every feasible subset is represented in one of these alternatives. When degrees are at most two, try the current set and every further subset by ordered optional deletions. Try the remaining contacts in order, testing the induced edges and keeping the slots already used by J. A new contact contributes between one and two edges. The scalar and direction requirements still apply. A full graph check counts components, directions and small components, and rejects cycles.

Here are details of the branch bounds. Let L cap the edges involving contacts and let R=F−L. The untouched graph must supply at least R edges. Each colour needs at least ceil(R/2) vertices and at least R minus the number that can have degree two. With fewer than floor(L/2) contacts, each further lost contact raises R by at least two relative to that baseline. The two colour minima then rise by at least one apiece while the permitted untouched order rises by only one. Thus a failed comparison at the baseline cannot be repaired with fewer contacts.

With r deletions at most, a single contact can retain at most one of its present G neighbours and a double none. If a single currently has r+1 such neighbours, all r deletions go there, so its surviving neighbour must already have degree at most one in G. The neighbours of that survivor are of the other colour and cannot have been among these deletions. Filtering contacts this way can reduce the deletion allowance, in which case the test can be repeated. The program uses it for r≤5.

If G has n vertices and m edges, put Hᵢ equal to its number of degrees at least i. Deleting k≤r vertices erases at most

    3k + sum_{i=4}^7 min(Hᵢ,k)

edges. This grants the three low incidences even to lower degrees. A nonempty surviving forest has at most n−k−1 edges. Further, at least b−t−n+k contacts must be added and each costs at least one edge. Subtract k from the displayed allowance and use r in the resulting increasing function. The two tests compare it with m−n+1 and m+b−t−n−M respectively. The latter uses the cap M on B. A height or timing cutoff is never a logical rejection.

For small t the solver also projects the remaining possibilities, including still possible contacts, onto eight four-faces. For each available mask with a prescribed independent crossing subset, the maximum induced forest order reserving one slot at the crossing labels is computed by deletion of a single noncrossing label whenever the full mask fails. If the full mask succeeds, it is the unique maximizer. Otherwise take the best over deletions and accumulate the union and intersection of tied maximizers. The sum of maxima must reach b. At equality, labels outside these unions cannot be retained and untouched labels in the intersections are mandatory. Disregarding additional contact and inter-face restrictions is a relaxation.

### Extra tests in the second crossing implementation

The first implementation uses the contact calculations above and the face occupancy recurrence for t≤2. The second uses three further tightenings. None changes the required prefix or the admissible endpoint counts.

1. A single omitted tip releases only the neighbours private to that tip. Two omitted tips can also release at most two neighbours previously common to them, since two distinct cube labels have at most two common neighbours. For a colour of A, let r,s be the two largest eligible private counts with respect to the provisional A-to-C crossing labels. With one omission the vacancy expression can decrease by at most r, and the order contribution can improve by at most max(0,r−2). With two it can decrease by at most r+s+2 and the contribution can improve by at most max(0,r+s−2). These are upper bounds even when fewer tips are omitted. In the colour with no omissions, the available single and double contacts give a further upper bound on its contribution to C by the same distinct-source argument used in the crossing construction.
2. Once J is known, the four-face lower bound on f can also raise F. In each direction a deficit of A from t must be met by B, so the sum of the seven deficits can raise F as well. The solver sometimes repeats the face occupancy bound for t up to six. If a face has more than two local anchors the recurrence can discard those anchors while retaining their positions as possibilities. This enlarges its local domain.
3. If the sum of the maximum B orders in the eight faces at fixed J equals b+s with s≤2, only masks within s of their face maxima matter. Compute the union of their occupied positions, the intersection of their occupied positions, and the unions of positions with one or two slots remaining. Every neighbouring face mandatory at a position consumes one slot there if the position is chosen. A neighbouring mandatory position with no possible slot forbids the position. Three mandatory neighbours also forbid it. The solver checks forced positions, removes forbidden ones, marks required untouched positions and recalculates the contact capacities. It may skip this propagation for some edge counts and widths.

## A second search by four-dimensional faces

For the costliest first sides the program chooses one of two equivalent coverage strategies. It computes the maximum B order in each four-face, disallowing intersections at labels already of degree two in A. Negative total excess over b is impossible. Excess above two uses the second crossing method. For the remaining cases, the program enumerates all losses from the eight local maxima summing to the excess. Losing at most two per face justifies the three order lists kept at each face. All compatible four-cube B masks are included. Every list longer than 64 is split into chunks of at most 64 and the program tries every combination of chunks that can support a required width.

### A simultaneous inequality

For a fixed index i in the three weak directions, the four local masks of A,B,C,D form an induced subgraph of a six-cube. Write hᵢ for the sum of the edges of the four masks in their four internal directions. Put nᵢ=|Cᵢ|+|Dᵢ|, xᵢ=|Aᵢ∩Cᵢ|+|Bᵢ∩Dᵢ| and yᵢ=|Aᵢ∩Bᵢ|+|Cᵢ∩Dᵢ|. Compute lower bounds for

    hᵢ + μ xᵢ + ν yᵢ + λ(14−nᵢ)

for the following four choices.

| λ | μ | ν | g=5−μ−ν |
| ---: | ---: | ---: | ---: |
| 6 | 0 | 0 | 5 |
| 4 | 1 | 0 | 4 |
| 8 | 0 | −2 | 7 |
| 9 | −2 | 0 | 7 |

The order terms sum to **2λ** because the opposite order is 110. Each indexing direction contributes at least x, and y≥x. If L lower-bounds the sum of the eight expressions, the actual 220 edges must satisfy

    L−2λ + gx ≤ 220.

Indeed the terms still needed are (1−μ)x, (1−ν)y and the three indexing widths. As x≥max(1,220−2E), this also gives

    L−2λ+g ≤ 220,
    E ≥ ceil((220(g−1)+L−2λ)/(2g)).

Each inequality may use its own minimizing assignment.

Given a fixed pair of A,B rows, the degree in S of every A label of this row is known, including all A neighbours in adjacent faces. The A labels of degree at most one must occur in C except for at most two endpoint omissions across all rows. Allowing omission of an isolate also would only enlarge the relaxation. For nᵢ≥12 both C and D have order at least four. Try all opposite masks of these orders forming five-cube forests respectively with A and B. Check the prescribed intersections with A. A duplicate in C and D has to have a slot on both sides, and adjacent duplicates make a square. A direct six-cube check is performed before a candidate improves a minimum.

For nᵢ≤11 use the known A and B edges, a surcharge at least 3λ, and nonnegative remaining edge counts. When their coefficients are negative, bound the C,D overlap above by five and xᵢ by the smaller of eleven and the number of available A and B labels. Here the B labels need only have room after their local edges and crossings into A. A positive width coefficient can use zero as a lower bound.

D masks are visited in decreasing order of size. For remaining sizes at most m, precompute the minimum of

    edges(Dᵢ)+μ |Bᵢ∩Dᵢ|+λ(8−|Dᵢ|)+min(0,ν)|Dᵢ|.

This underestimates the D contribution since |Cᵢ∩Dᵢ|≤|Dᵢ|. Adding the exact other terms, including λ(6−|Cᵢ|), permits an early stop only when no remaining choice can improve any minimum. Cached local calculations apply the same four-cube isometry to all labels and their required intersections.

### Joint support and recursion

Let h count just the B edges in the four internal directions. A dynamic program combines local minima by t,h with an allowance of zero, one or two omitted tips. For two, take the least among giving both to earlier faces, one to each, or both to the new face. This applies the omission allowance exactly once to the whole sum. The program can minimize across the whole row list of the specified order even when the active chunk is smaller. It only needs a lower bound. The resulting table gives an E floor for each t,h.

A separate calculation pairs the eight rows along each of the three indexing directions in turn. For a compatible pair, record local t, local h and the size of the intersection between B rows. A pair cannot exceed the remaining degree slots or contain adjacent duplicate labels. Some pairs are also checked as a six-cube on A and B. Combine the triples across the four disjoint pairs, requiring that this direction's contribution with A reach t. Every actual assignment is in each resulting support. The aggregate intersection in one direction is at most floor(b/2)≤28, so a 32-bit set suffices. Add the three independent minima and maxima of intersections for given t,h. The lower sum plus h cannot exceed the cap M on f. The upper sum plus h, truncated at M and augmented by e+t, must reach the E floor. The implementation also remembers how many indexing edges would be necessary to reach that floor.

The recursive search assigns one face at a time. Each unassigned neighbour retains a bit for every row still compatible with the assigned neighbours. When a new edge fills a slot at a label of an assigned row, remove rows containing that label from all unassigned neighbours of that row. This is forced by inducedness. The face ordering may translate the three index bits to place a long list last. The original coordinates of labels and directions do not change.

For each indexing direction, upper-bound its final B width by using actual intersections for assigned pairs, row-specific maxima for half-assigned pairs, and pair maxima for wholly unassigned pairs. If w is the B width already used and d the A width in that direction, at least max(w,t−d) is needed. Compare the possible h interval with these bounds, the cap M and the support table. The maximum total of the indexing widths must also be sufficient for the earlier E floor. Lists are sorted by local t. The lowest and highest set bits give bounds on the crossing count contributed by each unassigned face. All nonempty lists remain represented. When only one face remains, the final h and indexing counts can be checked directly before copying the new state.

To bound the simultaneous costs while walking, store a baseline minimum without omissions and the savings permitting one or two omissions. For disjoint groups, the best two-omission saving is the maximum of the two individual two-omission savings and the sum of their one-omission savings. This rule is used on assigned rows at their actual labels and on each unassigned row at its own minimum over permitted choices. A final assignment must pass all seven direction requirements, the actual edge constraints and the simultaneous bounds before the attachment tests. These tests may admit assignments later found to contain cycles.

## Attachment and exact continuation

The two finite searches pass their survivors to the same attachment tests. An inexpensive upper bound can be used before acyclicity of S is checked. Its derivation applies to any legal candidate. Every survivor requiring refinement is checked as a labelled eight-cube graph, counting edges and directions and testing degrees, cycles and component orders.

Let S have g=111−E components, z isolates and p prefix endpoints. Write K=S∩T for the crossing labels and h for the number of edges in T. A degree-two vertex of S cannot cross. An isolate must cross and be a prefix endpoint. Every ordinary tip crosses except for p−z tips serving as endpoints. Thus

    |K|=x=2g−p,   |T|=h+g+1−p.

In particular the opposite target is 110. All p=0,1,2 permitted by the isolates are tested. A bound sufficiently small for p≤1 alone would not suffice.

For each colour of K let k be its size. A position outside S can be untouched, single, double or overfull according to its contacts with K. Each K source has at most one remaining slot. If m sources can reach any contact and l can reach a single, at most floor((m+l)/2) contacts can be selected. Thus untouched positions plus this cap upper-bound the order in T outside K on the opposite colour. If Uᵢ denotes the resulting upper bound on colour i outside K, then

    |T| ≤ x + U₀ + U₁,   h ≤ kᵢ + 2 Uᵢ   for each colour i.

Omitting an ordinary tip releases at most seven neighbours and loses one crossing. An initial bound allows this full release. A sharper one uses the largest private counts and at most two additional common neighbours for two omissions. If necessary, enumerate the actual omissions by colour and maximize the resulting contact capacities independently for each omission count. These preliminary calculations use the degree equations, with no dependence on the measured frequencies of particular cases.

### Refined upper bound

Try each actual crossing set, discarding two omitted tips of the same S component because the component would be disconnected. A nonindependent K forces a square. A double contact joining the ends of one S component would give a cycle and is unavailable. An untouched label retained in T must be reachable from a single through untouched labels. A double has no remaining slot. Remove unreachable labels from the bound.

On each colour count reachable free labels with at least two possible free or single neighbours, and those with exactly one. The latter require an endpoint in T. A single with any such neighbour is productive. It needs a distinct crossing source. The number of possible edges outside K is bounded by twice the first count, plus the second, plus the number of sources of productive singles. Take the smaller of the two colour bounds. Edges touching K can add at most the number of supported crossing sources.

An unsupported K label must consume an endpoint in T. Try all allocations of the 2−p endpoints between projected colours. On each colour also allocate the remaining allowance between weak free labels and unproductive singles. With rᵢ endpoints on the colour and Nᵢ available positions in T on that colour, require

    h ≤ 2 Nᵢ − kᵢ − rᵢ,   h + kᵢ + rᵢ even.

For Nᵢ add crossing labels, all strong free labels, the permitted weak free labels and the contact bound, restricting the number of single sources to productive sources plus permitted unproductive singles. The largest resulting h+g+1−p upper-bounds the opposite order. These conditions use more placements than a full path might realize. Any upper bound reaching 110 is a residual, not a construction. The search prints every such pair of labelled masks.

### Exact labelled test of residuals

The separate Python calculation reads the printed masks as unsigned 128-bit integers, with A in the low half of S. For a chosen common endpoint parity c measured in the full cube with S at bit zero, every S endpoint has projected parity c and every T endpoint projected parity 1−c. For each p choose the p−z omitted ordinary tips of this parity and require all isolates of S also have this parity. In T the exact number of positions of projected parity i is

    110 + [i≠c] − |S of projected parity 1−i|.

This follows from the 111 vertices of endpoint parity and 110 of the other parity on an even-length path. K has to be independent and of order from one through 24.

Start with K fixed, permitting K and every position outside S. Each selected position needs internal degree two, minus one for membership of K, minus one if it is a T endpoint. A label with too many fixed neighbours or too few possible neighbours must be deleted. The same condition at a fixed label is a contradiction. A selected label already at capacity forbids its optional neighbours. A selected label exactly at its minimum possible supply forces all its possible neighbours. When the 2−p endpoints are accounted for by fixed labels with deficient supply, all other vertices require full degree.

The exact colour orders force further deletions or inclusions whenever a bound is tight. The untouched-plus-contact upper bound still applies and equality forces every free position of that colour. In each of the eight directions having w edges in S, the possible T positions must supply at least x−w edges. At equality every endpoint of these possible edges is forced. Remove any component of still possible positions that cannot reach K.

Repeat these implications to stability. Otherwise branch on one optional label, omitting or retaining it. The optional count strictly decreases. At a fixed assignment use the original nine-bit labels to verify that there are exactly two degree-one vertices, no degree above two, and that a walk from one endpoint visits every label. This last check uses all induced adjacencies. Returning a path stops the exclusion with a nonzero exit. Every residual must be counted, including repetitions.

### A second calculation on the residuals

The script [contact_control.py](code/contact_control.py) reads the same masks as ordinary sets of labelled vertices. It forms S components directly and tries the endpoint allocations using the parity and degree equations. Its purpose is to challenge the final exclusion by different necessary tests. The primary continuation test enumerates the full remaining binary choices.

For a fixed K, an outside label cannot touch three crossings or touch both ends of one S component. Consider the possible edges between outside labels. A double has no slot for another edge. Two labels using the same crossing source cannot both be chosen. Remove positions that cannot obtain their required degree. In particular a free position that needs two edges must have a pair of possible neighbours with disjoint sets of crossing sources. Unsupported members of K consume T endpoints. An untouched component with no route to a single cannot connect to S. Iterate the deletions.

For either colour, allow all remaining free positions. The maximum number of contacts if only the source slots are enforced has a simple matching bound. Each source having a single option can be given such a single. In a maximum-cardinality selection of contacts, if a source with a single is using a double instead, replace the double by its single. This preserves the number and frees the other source. If such a source is unused, add its single. On the remaining sources the possible doubles form an ordinary graph. Select a maximum matching by branching on whether the smallest remaining source is unmatched or paired with each of its possible partners. Compare the resulting upper bound with the exact required colour order outside K. Further upper bounds count the available edges and the possible contributions to deficient directions.

For display, the checker can count symmetry classes of the residual records. Since S has odd order, orient each coordinate toward its unique majority side. Sort by the minority order, direction count and minority edge count, then try all permutations within ties. The least resulting integer mask is an isometric image of S. Both continuation calculations test the original labelled masks, independently of this grouping.
