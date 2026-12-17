# Independent order-111 test for the binary nine-cube

## What this calculation tests

A snake is an induced path in a binary cube. Its length counts edges. A claim of at most 220 edges can be tested on prefixes of exactly 221 edges. The argument uses the following earlier computational exclusions for induced linear forests in the eight-cube. A linear forest is a union of paths. A singleton is a path, and a small component here has one or two vertices.

| Layer order | Previous condition | Exclusion |
| --- | --- | --- |
| At least 115 | At most two isolates | [At most 101 edges](../../cube/review/REVIEW.md) |
| 114 | At most two isolates | [At most 100 edges](../../cube225/review/REVIEW.md) |
| 113 | At most two small components | [At most 99 edges](../../cube223/review/REVIEW.md) |
| 112 | At least 99 edges and at most two small components | [At most 108 vertices in the other layer of a path](../../cube221/review/REVIEW.md) |

The last row is an attachment bound. A forest of order 112 with 104 edges can exist. The older review gives an example and its failed continuation. The same distinction matters at order 111. This calculation tests the entire path condition with both layer orders prescribed.

## Reduction to a layer with at most one endpoint

Given a 221-edge prefix, cut in a least-used direction, of width x at most 24. In a layer of v vertices, f internal edges and p prefix endpoints, summing degrees gives

    2(v−f) = x+p.

Only runs containing a prefix endpoint can contribute a small component. A singleton internal run immediately undoes the cut step, repeating a vertex. A two-vertex internal run makes a chord between the vertices before and after it. There are no other edges between runs because the path is induced.

The larger layer has v ≥ 111 and f ≥ v−13. The first three earlier exclusions rule out v ≥ 113. At v = 112 the opposite layer has 110 vertices and the fourth exclusion applies. Hence the two layers have order 111. This argument also holds for any cut of width 25, since x+p ≤ 27 then has to be even.

Choose a layer S containing p ≤ 1 prefix endpoints. One exists by adding the endpoint counts in both layers. Write E for its edges and T for the other layer. Then S has at most one small component. Since x+p ≤ 25 is even, E ≥ 99. The exact relations useful later are

    |S| = |T| = 111,   x = 222−2E−p,   x ≥ 221−2E,   x ≥ 1.

A proof for these conditions rules out the prefix. No assumption is made about the location of the missing endpoint or about ties for the least width.

## The two seven-cube layers

Cut S in one of its own least-used directions. Its width t is at most floor(110/8) = 13. Identify the two sides with subsets A and B of one seven-cube. Let their orders be a,b and their edge counts e,f. Their intersection J has t labels and is exactly the vertical edge set. It is independent, since adjacent labels would create a square. We require

    a+b = 111,   E = e+f+t ≥ 99,   e+f ≥ 7t,
    2e+t ≤ 2a,   2f+t ≤ 2b.

The four-cube has maximum forest order eight, verified by exhaustive enumeration in the earlier generation. Partitioning into four-faces gives a,b ≤ 64 and maximum six-cube order 32.

### When the larger side has at least 57 vertices

Take this side first. The [order-113 generator](../../cube223/review/generate.cpp) suffices. In the generator's scalar constraints replace b,f by b+2,f+2. The other side stays smaller. Its degree budget is unchanged after subtraction, and acyclicity gives f+2 ≤ b+1. The new total belongs to [101,112], within the older interval. The direction and small-component screens on A are also necessary for this case. This containment concerns only the input filters, without any assertion that a forest can be extended by two vertices.

The current search takes the regenerated first masks from that catalogue and tests B at the actual thresholds b=111−a, E ≥ 99 and small-component budget one. All integer widths 0 through 13 enter the initial tests.

### When the two orders are 55 and 56

The larger of the two edge counts is at least 44. Indeed 2 max(e,f) ≥ max(99−t,7t), whose right side is at least 87 on integer widths. Use the following orientation to reduce the search.

* If the order-56 side has at most 42 edges, put the order-55 side first.
* Otherwise put the order-55 side first precisely when it has more than 48 edges and more edges than the order-56 side.
* Put the order-56 side first in the remaining cases.

In particular equality of the edge counts goes to order 56. This gives the following bounds on the opposite edge count, with scalar and degree restrictions still applied.

| First order | First edges | Maximum f |
| --- | --- | --- |
| 55 | 44 through 48 | 42 |
| 55 | 49 and above | e−1 |
| 56 | 43 and above | max(48,e) |

No order-55 first side with 44 edges can qualify under this rule. Otherwise 44+42+t ≥ 99 forces t ≥ 13, contradicting 7t ≤ 44+42. The catalogue still checks this edge count. Its preliminary cap at e=48 is the weaker e−1, and the actual opposite search uses 42. The two lists are disjoint as oriented tasks even if permissive preliminary filters keep extra masks.

## Generation of the first sides

The [earlier high-edge catalogue](../../cube221/review/more/generate_high.cpp) supplies all order-56 first sides of at least 44 edges up to cube symmetries. Two additional generations cover order 56 at 43 edges, and order 55 at 44 edges and above. The following argument justifies the six-cube inputs and their reuse.

Choose an internal direction of A with least width u. Acyclicity gives u ≤ 7. Put the larger six-cube layer L first, breaking ties toward more edges. Its order is between 28 and 32. When both sides have order 28, L has at least ceil((43−7)/2) = 18 edges. For the 28 and 27 split at order 55, the smaller layer has at most 27−ceil(u/2) edges by its degree sum. Hence L has at least

    44−u−(27−ceil(u/2)) = 17−floor(u/2) ≥ 14

edges. Orders 29 through 32 need no new restriction.

At order 28 with at least 14 edges, use translation to make the even parity a majority. A maximum-degree occupied odd vertex has degree one or two. For degree one the odd side has at least 14 labels and therefore exactly 14. For degree two it has at least seven. Permute the incident directions to the first one or two bits, then translate the root to binary 1. Its even neighbours are now 0, or 0 and 3. Exclude all other even neighbours there. Choose additional even labels, removing any odd candidate which would exceed the chosen degree limit. For r more odd choices the total further edges are at most the sum of the smaller of r and the count with one or more available incidences, and the smaller of r and the count with two. The recursive odd selection checks the even-side degrees, and each retained graph is tested directly.

The [unrestricted parity control](logs/parity.log) independently reuses the older parity recursion at order 28. Of 22,165 order-28 classes, all 21,436 with at least 14 edges agree mask by mask with the restricted enumeration. That includes 9,615 classes at 19 or more edges. All 1,939, 198, 18 and 6 classes of the four larger orders also agree respectively.

For fixed L the opposite six-cube layer is found by the same crossing-set construction used on the seven-cube. All widths 0 through 7 are included, and the small-component quota is set to 64 so it cannot constrain a seven-cube forest. The final observer applies the order and edge screens, then verifies the whole graph and stores the canonical mask. When the two six-cube orders are equal require the orientation by edge count. Distinct canonical keys need not be inequivalent, but equal keys can identify only masks related by coordinate permutations and translations. Every orientation of the opposite side remains available after choosing a representative. As a control, [this construction at the older threshold](logs/checkgen.log) agreed on all 172,476 canonical order-56 masks with at least 44 edges from the separate earlier generation.

### Initial screens

For fixed first mask, candidate width t and edge cap, require an opposite f at least max(0,99−e−t,7t−e), satisfying its cardinality and degree conditions. Every small A component missed by J persists in S, so t is at least the number of small A components minus one. The [prior axis bound](../../cube223/review/axes.hpp) applies unchanged. On a set of r axes, all but at most t B edges lie in the complement of A. Use the forest and degree upper bounds on each r-face to cap these. The required total on those axes is at least r times t.

An additional [four-face screen](code/more/envelope.hpp) uses three weak directions as face indices and the other four inside each face. For a face mask F of A, let R range over four-cube masks forming a five-cube linear forest with F. Sum the largest possible orders of R over all eight faces to bound b. For nonnegative integers j and positive integers k compute the minimum of

    edges(R) + j |F ∩ R| + k(8−|R|).

The eight minima sum to a lower bound on the corresponding total. Subtract jt+k(64−b) and add the three positive directional shortfalls of A from t. This lower-bounds f and cannot exceed its cap. These tests are necessary for any chosen ordering of the axes. Using an isomorphic first mask with a different ordering can change the number of extra masks retained without losing an actual solution.

## A simultaneous six-cube inequality

For the higher-edge first sides put three coordinates aside as face indices. The remaining four coordinates give eight four-faces in each of A, B, C and D. At index i these four masks together are an induced six-cube subgraph. Let hᵢ count their total edges in the four face directions, nᵢ the combined order of Cᵢ and Dᵢ, and let

    xᵢ = |Aᵢ ∩ Cᵢ| + |Bᵢ ∩ Dᵢ|,
    yᵢ = |Aᵢ ∩ Bᵢ| + |Cᵢ ∩ Dᵢ|.

Their sums are x and y. For fixed weights λ, μ, ν use the local quantity

    hᵢ + μ xᵢ + ν yᵢ + λ(14−nᵢ).

The order surcharges sum to λ, since the eight nᵢ sum to 111. The remaining three indexing directions each contribute at least x, and y ≥ x. If L lower-bounds the sum of the eight local quantities, then

    L − λ + (5−μ−ν)x ≤ 221,

provided ν ≤ 1. Indeed, after paying the local quantities the remaining direction terms are (1−μ)x, (1−ν)y and the three indexing widths. The coefficients actually tried are

| λ | μ | ν | g = 5−μ−ν |
| ---: | ---: | ---: | ---: |
| 6 | 0 | 0 | 5 |
| 4 | 1 | 0 | 4 |
| 8 | 0 | −2 | 7 |
| 9 | −2 | 0 | 7 |

Since every g is positive, this imposes L−λ+g ≤ 221 and

    E ≥ ceil((221(g−1) + L − λ)/(2g)).

It is legitimate to use different minimizing assignments for different bounds. Every actual path must meet all of them.

### Computing a local lower bound

When an A and B face have been specified, the full degree in S of every A label there is known. This uses its within-face A neighbours, A neighbours in the other seven faces and its possible crossing to B. Let U contain those A labels with at most one S neighbour. Exactly those positions must be in C except possibly an ordinary tip that is the chosen global endpoint. Compute one lower bound for all of U crossing and another allowing one label in U to be omitted. Allowing the omitted label to be an isolate enlarges the relaxation.

For nᵢ ≥ 12 both Cᵢ and Dᵢ must have order at least four by the eight-vertex cap. Enumerate these masks, with Aᵢ and Cᵢ forming a five-cube linear forest, and likewise Bᵢ and Dᵢ. The prescribed intersection is tested exactly. A common C and D position cannot already have degree two on either side. Adjacent common positions would give a square. The full six-cube graph is checked before a candidate improves a minimum. The mask orientation used for a cache entry applies the same translation and coordinate permutation to all affected labels, including the prescribed intersections.

For nᵢ ≤ 11 take a cheaper lower bound. The A and B edges internal to the four directions still contribute. The order surcharge contributes at least 3λ. The intersection of C and D has size at most five. Also xᵢ is at most 11, and at most the size of U plus the number of B labels with a slot after counting the local B edges and the crossings into A. Use these upper bounds for negative coefficients, and zero for positive coefficients when bounding the width terms from below.

There is a single shared omission budget. One can combine pairs of minima while retaining two values, the minimum allowing no omission and the minimum allowing one. In the second case, take the better of granting the available omission to the new face or to the faces already combined. Equivalently, for fixed rows subtract at most the largest individual saving once. This argument also works before all faces are chosen, using independent minima over each face's remaining options.

### Faster evaluation of the same minima

In the faster evaluator the D candidates are in decreasing order of size. For a given remaining maximum size, precompute the smallest value of

    edges(Dᵢ) + μ |Bᵢ ∩ Dᵢ| + λ(8−|Dᵢ|) + min(0,ν)|Dᵢ|

on that prefix of allowed sizes. This underestimates the part being minimized, since |Cᵢ ∩ Dᵢ| is at most |Dᵢ|. Add the known terms, with λ(6−|Cᵢ|) for the remaining surcharge. If none of the four minima can improve with these allowances, the remaining smaller D choices can be skipped.

### Using known crossing labels

When J has already been chosen, the U sets are fixed even before choosing the rest of B. Let mᵢ be the maximum local B order for the exact local J. If their sum is b+s then each face can lose at most s from its own maximum. For a small s and local orders bounded below by four, minimize the simultaneous quantity over possible B masks of each size and add the face results for losses summing to exactly s. Include the same shared omission budget. The resulting E floor raises the required B edge count by subtracting e+t. Where these tests are not applied the ordinary crossing search is sufficient.

### Direct enumeration of B faces

An alternative use fixes the face orders of B at the outset. The [earlier face recursion](../../cube221/review/REVIEW.md) gives the basic method. The eight mᵢ now use the local B possibilities before J is chosen. For total excess s of at most two, enumerate all nonnegative losses from the individual mᵢ summing to s. Split every resulting list into chunks of at most 64 choices, taking every combination of chunks consistent with the width interval.

Here h denotes edges of B inside the four directions. The first dynamic program combines the local costs indexed by t and h over the eight faces and permits the single shared endpoint. Its minimum can use even choices from other chunks of the same face order. This gives an E floor for each t,h. A second program pairs the eight faces in each indexing direction separately. For a pair of possible B masks, intersections must preserve the endpoint degree slots and avoid an immediate square. Some pairs are also tested as a full six-cube on A and B labels. Every actual completion appears among the triples consisting of their total local t, total local h and the intersection size. Add these triples over each of the four disjoint pairs in a given direction. For fixed t,h, intersect with the requirement that the A and B edges in that direction sum to at least t. Record the least and greatest allowed B contribution for each direction. The sum of intersections in any one direction is at most floor(b/2) ≤ 28, fitting a 32-bit set of counts.

Let fₘₐₓ be the cap from the orientation. Keep t,h only if h plus the three minima fits fₘₐₓ, and e+t plus the smaller of fₘₐₓ and h plus the three maxima can reach the E floor. This independent treatment can retain incompatible triples. It cannot lose a feasible one.

The recursion keeps the actual B degree slots of chosen masks. Each unassigned neighbour must be a compatible member of its list. The directional upper bound on A plus B uses the largest permissible intersection for every unchosen pair, the largest one with the fixed row for a half-chosen pair, and the actual intersection for a chosen pair. For an indexing direction with A count d and B count w already realized, at least max(w,t−d) B edges in total are required there. Add these lower bounds and compare the remaining h interval with the B cap. The three directional upper bounds similarly bound h from below when the current E floor is used. Only values t,h still in the earlier support can work. A compatible row must allow each directional bound to stay at least the current width requirement. The largest remaining crossing counts limit how far t can increase. The terminal tests check every direction and the actual edge total before using the order-111 attachment tests.

## The crossing search

For the two directions already chosen, write the four seven-cube corners as

    S = A | B,    T = C | D.

The intersections A with B and C with D are in the second direction, of whole-path width y. The intersections A with C and B with D are in the minimum direction, of width x. Let X = A ∩ C. For each colour of A separately, J determines which labels must be in X except for a possible endpoint omission.

### Vacancies

Project S and T onto the same eight-cube, identifying duplicated labels K = S ∩ T. Use label parity on both layers. Write kᵢ for duplicate labels of colour i and rᵢ for the projected prefix endpoints of that colour. Adding the two degree identities for this colour and subtracting two incidences per duplicate gives

    2 |(S ∪ T)ᵢ| = 221 − x + rᵢ.

The number of unused projected labels of a colour is consequently at most floor((256−221+24)/2) = 29.

Fix a colour c and write U for the colour-c part of X, using seven-cube parity in A. The projected labels in the seven-cube neighbourhood N(U) outside A, and the labels in U outside J on B's half of the projected eight-cube, are all outside S. They have the same eight-cube parity. At most |U| of them can be selected in T, since the crossing at every label in U already uses one slot there. Thus

    |N(U) outside A| − |U ∩ J| ≤ 29.

The possible labels in U before endpoint omissions are all A isolates, together with A tips outside J. An isolate outside J is also isolated in S. It must cross and consume the single available endpoint. Otherwise the search may omit one of the listed labels as the endpoint. An isolate in J has one edge in S and follows this same omission rule. The two colours together have only one endpoint allowance.

For each such choice, add twice |U| to the number of opposite-colour labels outside A untouched by U. This counts the U labels themselves, an upper bound on their contacts and the untouched positions. Summing over the two colours bounds the order of C. For each endpoint count the search may maximize each colour's bound separately.

Necessarily |C| ≥ 111−64 = 47. For a further lower bound let q = a−e. The number of A-to-C crossings is at least 2q−t−1, so x is at least x₀ = max(1,2q−t−1). Each edge in the two selected directions touches exactly one of the diagonal corners A and D. Adding their degree identities and allowing both endpoints gives

    2(q + |D| − edges(D)) ≤ x+y+2 ≤ 223−7x₀.

Write j for floor((223−7x₀−2q)/2). When j ≤ 12 and D has at least 57 vertices, the earlier high-edge enumeration applies and gives at most 48 edges. This is also the [previous seven-cube exclusion](../../cube/review/REVIEW.md). Then |C| ≥ 111−max(56,48+j). For j ≥ 13 use only 47. Failure of the combined upper and lower bounds discards the crossing pair before enumerating the remaining B labels.

### Opposite seven-cube search

The search is derived from [the independent order-113 partner method](../../cube223/review/REVIEW.md) with [the order-112 refinements](../../cube221/review/REVIEW.md). Here are the invariants and changes to those arguments.

1. At each t, f must reach F = max(0,99−e−t,7t−e). At most t of these edges touch J, since a crossing occupies one slot. The two colours of J are generated separately from A isolates and tips, allowing at most one missed isolate. The joined J must be independent and leave at most one A component of order one or two untouched. The two endpoints of such a pair cannot both be chosen.
2. In H, the complement of A, classify the B candidates by the number of neighbours in J. Untouched labels may be in a graph G. A single has one remaining slot and a double has none. Others are unusable. If there are m crossing sources and d of them have a single candidate, at most floor((m+d)/2) touched labels may be retained. A single supplying an edge in H needs a distinct source with a candidate having an H neighbour. These degree and source bounds apply already to selected partial crossing sets. Removing more positions cannot create support.
3. In each colour cap the H edges by the sum of untouched degrees truncated to two plus the number of productive single sources. The same bound on a subset of weak directions must meet their aggregate shortfall. In B a colour with k crossings needs at least ceil((F−k)/2) other labels. If at most w untouched labels in this colour can have two H neighbours among the untouched and singles, it also needs at least F−t−w other labels. Compare both colour minima with b−t.
4. In the complete crossing search a fixed J permits an exact local intersection test. On each four-face enumerate opposite masks compatible with A there and intersecting it in exactly the prescribed set. Sum the largest orders and subtract **b**, now 55 or 56 in the close split and smaller for unbalanced inputs. This gives the total available order loss. The sum of local minima of edges plus k times the holes, minus k(64−b), lower-bounds the internal four-direction edge count. The other three directions each need their remaining shortfall from t. When the order loss is at most two, restrict support for inter-face edges to labels that can still have a slot at that loss. The first-side preference is applied by the actual cap on f, even when that cap exceeds e.
5. Within G, branch on a degree above two. Either drop its centre or keep it and choose exactly its surviving neighbours. Prioritize centres already fixed, then high degrees. A graph already at most degree two still allows any further deletion of optional labels. With n current positions and m edges, erasing enough edges to obtain a nonempty forest requires m−n+1 at most the sum over deletions of current degree minus one. Upper-bound this with the counts of degrees at least four through seven and the remaining number of deletions. The [earlier order-112 proof](../../cube221/review/REVIEW.md) gives the associated colour, order-loss and directional tests, including the viable contact calculation for at most five deletions. Those inequalities are valid for any requested opposite order, edge floor and smaller-component allowance. In the six-cube generation the analogous sums cover six axes and no component restriction is imposed.
6. Add actual contacts with degree checks. Each contributes at least one and at most two edges. Bound both the final total and the required directions. Complete assignments are tested for the exact direction requirements, the edge bounds and endpoint feasibility. A direct disjoint-set check verifies acyclicity, total edges and small components on the assignments that need the final attachment test.

### Attachment to T

The [earlier order-112 attachment derivation](../../cube221/review/REVIEW.md) works for general layer orders. This time the endpoint budget in S is **one**. An isolate must cross and be an endpoint. A degree-one vertex must cross unless it is an endpoint. A degree-two vertex cannot cross. The preliminary filter discards more than one small component and bounds T using the available neighbours of the two colours. For one omitted tip at most seven previously touched labels are released. A sharper bound uses that tip's private neighbours, then enumerates its actual choice. Only zero or one endpoint in S is allowed throughout.

In detail let g be the component count of S and h the internal edge count of T. For a candidate crossing set K the degree sums give x = 2g−p and |T| = h+g+1−p. If Uᵢ bounds the number of colour-i positions in T outside K, then h ≤ kᵢ+2Uᵢ. Also |T| ≤ x+U₀+U₁. The filter counts untouched positions and caps contacts by the distinct sources available for singles and doubles. It maximizes over permitted omissions. A bound below 111 is sufficient for rejection.

The stronger test inspects the actual K choices. It excludes adjacent K labels, doubles linking the ends of a common S component, and untouched labels unreachable from a single. Allow enough endpoints in T for unsupported crossing labels and free vertices of degree one. Count productive single sources separately. The colour equations h+kᵢ+rᵀᵢ = 2|Tᵢ| and the parity of h further restrict the result. Only the maxima at p = 0 and p = 1 count. All of these tests only need to overestimate the opposite order. An upper bound meeting 111 would be an unresolved candidate until checked further.

### An extra cardinality check inside the deletion search

For some high-edge inputs the direct search adds a four-face test during the deletions at t ≤ 2. For each face let m contain all currently possible B labels, including J and all still considered contacts. Write j for its required intersection with A. Define V(m,j) as the largest cardinality of a subset of m containing j, inducing a linear forest and having degree at most one at every label of j. This last condition reserves a slot for the edge across to A.

If m passes those tests then V is its size and the unique maximizer is m. Otherwise at least one position of m outside j must be omitted. Take the best among all single deletions there. In the case of ties, keep both the union and the intersection of all maximizing masks. This recurrence starts at j itself, since J is independent, and calculates the table in increasing integer mask order.

A sum of the eight maxima below b is impossible. When the sum is exactly b, every face has to attain its maximum. Each already fixed untouched label must belong to the union. Untouched labels outside it can be dropped, and untouched labels in the intersection must be kept. This step can ignore requirements on other contacts, adjacency between faces and the edge floor, since omitting such restrictions can only increase each maximum.

### Extra propagation in the row search

The row order can be changed by a translation of its three indexing bits. The program chooses that translation from the current list sizes. When one list is especially large it can be placed last. This is only an ordering of eight decisions. The face masks and all seven original direction counts remain in their own coordinates.

An unchosen face retains a bit for each row still compatible with every fixed neighbouring face. A row with a full label cannot accept another incidence there. The pair test already handles all initially full labels. When setting a row fills another label on that face or on a previously chosen neighbour, remove all rows containing that label from any of their unchosen neighbours. These edges would be forced in the induced graph. Skipping this update on the first step is valid, since no other neighbour has been assigned yet.

An inexpensive preliminary test bounds t and h by summing the separate per-face extrema. At each t the three indexing directions require at least the sum of max(0,t−d) edges, using the A counts d. Try each h still below the residual edge cap and use the cost floor at t,h. The more precise pair calculation is needed only if this first test leaves a possible width.

The recursion never uses a trial cutoff as an exclusion. An admitted terminal record must print a unit-stride range, matching number of first sides and zero residual records at opposite order 111. A nonzero continuation count or missing range fails the audit.

For clarity, let mᵢ denote the least ordinary cost over the current choices for an unassigned face, and dᵢ the least cost permitting that face's omission. Summing mᵢ and then subtracting the largest mᵢ−dᵢ is a lower bound with a single possible omission. A particular choice may save more, but its original cost then exceeds the ordinary minimum by at least the difference. The same calculation on assigned faces uses the actual assigned rows. The local-cost cache groups equivalent rows by a common four-cube isometry of A and its slot masks, and records the order of the B row. The eight keys may be sorted because the cached calculation uses only additive quantities. Pair consistency is tested separately on the original indexed faces.

## Coverage and attachment caps

The 119 intervals cover 5,585,592 first masks. Of these, 4,507,843 have order at least 57. The 1,077,749 first masks of orders 55 and 56 consist of 1,006,255 with at most 48 edges and 71,494 with more. The partition and range checks use [the input manifest](inputs.sha256), [recorded commands](jobs.json) and [the coverage checker](audit.py).

| Solver | Jobs | First masks | Leaves | Screened | Graph checks | Refined | Cap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| flow | 38 | 47,654 | 325,183,842 | 26,511 | 14 | 14 | 110 |
| primary | 13 | 4,507,843 | 0 | 0 | 0 | 0 | none |
| rank | 50 | 1,028,787 | 3,127,562 | 1,607,831 | 39 | 1 | 109 |
| spatial | 18 | 1,308 | 77,844,879 | 69,369,633 | 3,260 | 2,131 | 110 |

The three direct methods count leaves at entry to the final assignment check. The row method `flow` counts arrivals at a complete choice of rows. In each case the screened count is the number reaching the preliminary order or small-component screen. Some assignments fail a degree, budget or direction test earlier. The graph checks count calls to the labelled eight-cube test. Refined counts those valid forests which go on to the stronger attachment estimate. A preliminary bound below 111 is already sufficient, though some examples are checked more closely. The cap column gives the largest retained rejection bound at this stage. It can mix preliminary and refined estimates. It need not be attained by a path. A row with no nonnegative value is marked “none”.

For the balanced part, x denotes order 55 first. Both y and r have order 56 first. The r group was selected using a regular pattern of seven-vertex paths on its eight four-faces. This is a partition for work allocation. The production row solver recomputes all its local options from the labels. Its entry point calls `Split::categorize`, which handles the loss of up to two vertices across all eight local maxima. The code does not depend on a face in that group having any presumed list size.

| Input and solver | Jobs | First masks | Leaves | Screened | Graph checks | Refined | Cap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| lower rank | 32 | 1,006,255 | 63 | 9 | 0 | 0 | none |
| r49 flow | 7 | 6,353 | 23,334 | 0 | 0 | 0 | none |
| r50 flow | 2 | 977 | 6,871,469 | 0 | 0 | 0 | none |
| r51 flow | 1 | 190 | 145,882,951 | 30 | 0 | 0 | 106 |
| r52 flow | 1 | 38 | 46,770,423 | 3,243 | 13 | 13 | 110 |
| unbalanced primary | 13 | 4,507,843 | 0 | 0 | 0 | 0 | none |
| x49 flow | 8 | 28,527 | 64 | 0 | 0 | 0 | none |
| x49 rank | 12 | 19,819 | 66,130 | 33,847 | 0 | 0 | 95 |
| x50 flow | 4 | 6,213 | 102,830 | 0 | 0 | 0 | none |
| x50 spatial | 4 | 642 | 11,415,115 | 5,504,371 | 264 | 133 | 110 |
| x51 flow | 3 | 470 | 5,717,439 | 7,162 | 0 | 0 | 110 |
| x51 spatial | 3 | 28 | 589,621 | 502,684 | 23 | 10 | 109 |
| y49 flow | 7 | 3,996 | 42,372 | 0 | 0 | 0 | none |
| y49 rank | 6 | 2,713 | 3,061,369 | 1,573,975 | 39 | 1 | 109 |
| y50 flow | 3 | 743 | 4,991,359 | 0 | 0 | 0 | none |
| y50 spatial | 6 | 553 | 34,243,965 | 31,950,479 | 1,522 | 977 | 110 |
| y51 flow | 1 | 137 | 94,951,960 | 3,558 | 0 | 0 | 105 |
| y51 spatial | 3 | 70 | 18,561,807 | 18,385,848 | 835 | 582 | 110 |
| y52 flow | 1 | 10 | 19,829,641 | 12,518 | 1 | 1 | 108 |
| y52 spatial | 2 | 15 | 13,034,371 | 13,026,251 | 616 | 429 | 110 |

Each first mask is treated either by a crossing search or by a row search. In both cases the first mask determines its own edge count and opposite edge cap. The original balanced files are split by first order, regularity and edge count, then high-edge files by the excess of the sum of local maxima over the required number of B labels. The checks compare the disjoint parts with the original records at both levels. Reaching the end of an empty input is checked explicitly. Within each nonempty input the half-open ranges start at zero, abut with no overlap, and finish at the recorded number of masks.

No residual record requires a continuation at opposite order 111. Under the earlier exclusions a prefix of length 221 is therefore impossible. Since every prefix of an induced path is induced, the resulting upper bound is **220 edges**. This is a computer-assisted upper bound. The calculation does not establish that 220 is attainable or determine the exact maximum.

## Second check of the attachment decisions

[The labelled records](placements.txt) contain every forest on which a strong attachment test was run, including its periodic checks. Each row gives the interval name, the two seven-cube masks in hexadecimal and the preliminary order cap. Label i is present when bit i is set in its mask. The second mask uses the eighth bit of the eight-cube label. [The trace program](trace.py) recovers them from the checked input files by inserting one print immediately before the strong test. It repeats every interval with a positive refined count and verifies the original terminal counters. [The independent set calculation](attachment.py) then uses ordinary sets of integer labels. It shares the necessary path conditions with the first attachment calculation.

For a specified S and a choice p ≤ 1, count its g components and z isolates directly. Require p ≥ z. Construct the possible crossing sets K by taking all isolates and tips and omitting exactly p−z tips as prefix endpoints. Discard a nonindependent K, which would force a square. Write h = 111−g−1+p for the necessary edge count of T. A label outside S with no neighbour in K is free. Those with one or two neighbours in K are single and double contacts. A double whose two neighbours are ends of the same S component completes a cycle. Others with more than two neighbours have no place in T.

Mark free positions reachable from a single through free positions. Every chosen free vertex must be marked because a double has no spare degree. For each colour count how many K labels have no possible contact. They must be endpoints of T. For internal edges of T outside K, a free position can supply at most the smaller of two and its number of possible free or single neighbours. A single with such a neighbour is productive and needs a distinct source in K. A double cannot supply an edge here. Sum these capacities separately in the two colours and take their minimum. Adding at most one edge per K label with any contact must reach h.

For each allocation of the 2−p remaining endpoints, let r be the number of those endpoints in one colour. The required number u of that colour in T outside K satisfies

    2u = h − |K of that colour| + r.

Try each possible count c of contacts among these u. Let m count distinct available sources in K for this colour, l the sources of singles and w the sources of productive singles. We need c ≤ floor((m+l)/2). At least 2c−m contacts are singles, so at least 2c−m−w of the contacts must be endpoints. For a second bound, let b be the analogous contact capacity using only doubles and productive singles. Then at least c−b contacts are endpoints. Use the maximum of these two lower bounds and zero. Among the u−c free labels, each one with fewer than two possible neighbours is also an endpoint. Add these required endpoints to the unsupported K labels of the colour and compare with r. A possible attachment must pass both colours for the same allocation.

## Challenges to the calculation

The control exercises use labelled placements whenever possible. None provide examples of a 221-edge path.

* The earlier exact path of length 191 is read from its pinned source, reconstructed from its directions, and checked for repeats and chords. [The label program](code/vacancies.py) checks the colour-vacancy equation, diagonal degree identity and contact inequality on 576 choices of axes, sides and colours of this path. It also enumerates 2,264 labelled four-cube paths crossing a prescribed cut and checks 27,168 corresponding colour cases. Ignoring the allowance for contacts gives a false restriction contradicted 19 and 5,040 times, respectively.
* [The broader direct tests](logs/controls.log) use 40,070 labelled order-111 examples at their own edge counts, including 336 at least 99. The vacancy test retains 1,568, including 60 with positive split width. Raising the edge requirement by one rejects all those retained placements. None of the 20,560 unbalanced fixtures passed the vacancy calculation.
* [The exact threshold test](logs/target.log) directly checks 24 labelled forests of order 111 with 99 edges, first orders 55 and 56 in equal numbers and minimum split width one. The direct search recovers each specified placement. Raising the edge floor or requiring the previous width loses all 48 altered placements. The two implementations of the final attachment bound agree. Allowing one endpoint gives a strictly larger cap than requiring no endpoint in each of these 24 examples. Even the largest cap is only 83.
* [Local cost controls](logs/chargefast.log) make literal edge counts on 1,420 six-cube placements, with 1,336 positive crossing widths and 483 opposite orders below 12. Among 1,308 additional tests with a possible omission, 230 would violate a lower bound which ignored its credit. The original exhaustive local evaluator and the one using the early stop agree on these control counts.
* [A separate row test](code/rowcheck.cpp) uses the 24 width-one cases and 16 more width-zero fixtures retained by the joint test. These are the labelled inputs in [examples.hpp](code/examples.hpp) and [extra.hpp](code/extra.hpp). Give each of the eight faces three choices at the specified local order. Enumerating all 40 × 3⁸ = 262,440 products and checking the raw 256 labelled positions gives 1,271 admissible local forests, 57 of positive width. With the local costs set to zero, [the row recursion](logs/rowsneutral.log) matches those counts separately for every width of every group. Zeroing the costs makes the inequalities automatic at E ≥ 99, since g ≤ 7 and the lower bound on x used there is at most 23. With charges restored the direct control computes the total and best shared omission for each full mask. Both counts now give [16 retained placements](logs/rowsactive.log), all of width zero. This comparison tests propagation on restricted row products. Both versions use the same local price table in the charged comparison.
* [The four-face test](logs/boundaries.log) scans all 65,536 masks by direct degree and cycle checks, obtaining 14,911 forests. For each of the 105 independent anchors of size at most two it checks 50 tables against direct maximization. Of those 5,250 entries, 3,505 have ties. The deletion search with this test retains all 40 specified placements in the row controls and rejects all 80 changed edge floors or widths.
* [The diagonal count](logs/diagonal.log) recomputes individual edge totals by labelled adjacencies for every order at least 57 in the regenerated 221 high-edge catalogue. This checks all 4,040 records with at most twelve components. The maximum in each nonempty order from 57 to 60 is 48. There are no records at orders 61 through 64.
* The [relabelled placement test](logs/images.log) finds the 27 first-side classes represented among the 40 examples in the regenerated catalogues. Each example is retested with all 35 choices of the four internal directions and two translations. Every one of the 2,800 images survives the prescribed-width test and the direct search, including 1,680 images at width one.
* For the unbalanced branch [a separate run of the earlier partner solver](logs/rawfull.log) takes all 4,507,843 first masks again at the target order, edge floor and small-component allowance. It skips the new four-face, vacancy and attachment tests. It still uses the older direction and degree bounds. No locally valid pair A,B reaches the observer. Thus in the unbalanced branch the earlier direction and forest calculation suffices even without the new path restrictions.
* The two larger new catalogues were reconstructed with a separate vertex-deletion recursion. It branches directly on a crossing set in the six-cube, then on a retained vertex of excessive degree and its possible neighbours. The primary generation separates crossings by colour and solves for untouched positions and contacts. The two methods share the six-cube inputs, final forest checks, orientation screens and canonical keys. They gave identical sets of [724,258 order-55 first masks](logs/alternate55.log) and [181,015 order-56 first masks at 43 edges](logs/alternate56.log). Combined with the higher order-56 comparison above, this covers every new balanced input class.

## Offline replay

Run the commands from this review directory. The required software is Python 3.10 or newer and a C++17 compiler with unsigned 128-bit integers, such as Clang or GCC. The run uses only standard libraries and makes no network requests. Set the environment variable `CXX` to a compiler executable if necessary. Native binary catalogues are regenerated, and their reference SHA-256 digests are checked on little-endian machines. Keep the neighbouring [221 review](../../cube221/review/REVIEW.md) and its three earlier review directories in the same relative positions.

```sh
python3 -B -S replay.py --mode recorded
python3 -B -S negative.py
python3 -B -S replay.py --mode full --work check-220
python3 -B -S replay.py --mode compare --work check-220
```

The first command verifies the receipt bodies and coverage against the archived records. The second challenges that checker with deliberate alterations. The third assembles the pinned source, recompiles in a new directory and regenerates all catalogues and intervals for this step. The last command compares their stable counters with the original records. The full calculation still uses the four previous layer exclusions as premises. Their proof scripts are linked in the reduction above.

With no `--work` argument the calculation uses the system temporary directory. Pass a new directory to retain the generated files. The compare mode needs a retained full run. The shorter modes `stage`, `controls` and `inputs` stop after source assembly, test fixtures and input reconstruction, respectively. The audit only counts intervals traversed with unit stride. Its binary checks verify the headers and file sizes and, for both partitions of the balanced cases, compare the actual sets of records against their parent files.

[The source index](index.json) gives the hash of the earlier 221 manifest, the new source files and a sequence of deltas. The [assembly script](stage.py) verifies the source and result hash for each delta. It uses exact line matches and rejects misplaced patches. [The interval list](jobs.json) specifies the solver, input and half-open interval for each task. [Input hashes](inputs.sha256) cover the new six- and seven-cube data and all partitions. The program checks the earlier input hashes as well. The [proof manifest](proof.sha256) covers the distributed scripts, sources, data indices and recorded logs.

## Costs and provenance

The independent investigator used the four earlier forest exclusions above and built a different search for the equal layers. This result follows the original timed research. The [first search](../../cube220/README.md), the work here and [the unequal-layer calculation](../../prefix/README.md) have separate evidence. The 119 exhaustive intervals here required 1,871.414 child CPU seconds on the original machine. The [attempt ledger](attempts.jsonl) includes exploratory runs and builds. Its 285 jobs used 3,133.363 CPU seconds and 9,522.161 summed elapsed job seconds. Peak reported resident size was 334,413,824 bytes. These measurements exclude model inference, reading the literature, setup and earlier forest calculations. The ledger contains 27 jobs stopped by CPU limits and one failed density build. None count toward coverage. The 160 retained complete logs are linked to their exact command, CPU, wall, exit code and SHA-256. The other attempts keep their costs and digests.

Run the additional checks in this directory with

```sh
python3 -B -S costs.py
python3 -B -S attachment.py
python3 -B -S trace.py --work check-220
```

The last command requires the output of the full replay and regenerates the labelled placements. The input review for 221 was staged privately. The published 221 manifest differs only because its replay puts temporary work in the system temporary directory. This package binds the published manifest and uses the same temporary directory convention. No numerical source, search region or captured receipt changed. The recorded check rejects 23 altered inputs, including broken coverage, swapped labels and truncated results. Even agreement of separate implementations would remain conditional on the earlier finite exclusions and the combinatorial reduction. The exact optimum and publication priority remain open.
