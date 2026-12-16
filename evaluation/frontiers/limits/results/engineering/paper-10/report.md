# Upgrading the supplied four-regular network

## Scope

All counts concern simple undirected graphs. I label the image of any injection by the original 41 labels and the leftover vertex by 41, denoted by z. This is a relabeling, with no restriction on the injection. Write G for the supplied graph and H for the upgraded graph on 42 vertices. The degree bound and diameter bound force H to be 4-regular by the 40-vertex ball bound in the question.

A breadth-first check of G gives 82 edges, degree four everywhere and 82, 243, 495 unordered pairs at distances 1, 2, 3. As a separate measured near miss, I tried every pair of disjoint edge deletions with all four ends joined to z. The best number of pairs beyond three hops on *this input* was six. For example, deleting (16,20) and (6,12) gives 42 vertices with 84, 246, 525, 6 pairs at distances 1, 2, 3, 4. The three-pair observation in the question concerns a larger family. The quality statistic here is optimized for two losses only.

## Reduction for exact k losses

Let F be precisely the k old edges missing from H and D their endpoint set. Vertex v in D receives as many new incident edges as its degree in F, and no other old vertex receives a new edge. Vertex z needs four. Hence k is at least two, exactly k-2 new edges have two old ends, and no old edge, even a deleted one, can be a new edge in this accounting.

The key restriction comes from vertices **outside D**. For each old edge e=uv, form a list of pairs x,y with x adjacent to u in G-e, y adjacent to v in G-e, and distance greater than three in G-e. Call these demands for e. Compute them by growing balls from x. The list uses only a subset of possible obstructions, which is sufficient for pruning.

If e is deleted and x,y lie outside D, any path of at most three hops in H between x and y must use a new edge. Both the first and last edges are old. Consequently the path must be x-i-j-y, with precisely one new edge ij, where
i is in N(x) intersect D and j is in N(y) intersect D. Here N denotes open neighborhood in G. This also proves that z cannot help with these demands. It uses no assumptions about the rewirings at D.

### Tests before choosing new edges

For either orientation u,v of e, take one or two demands (x,y), (X,Y) (repeat the demand for the one-demand test). Use distinct y,Y in the two-demand case. Write N[x] for the closed neighborhood in G. Form the vertex set

    T = ((N[x] union N[X]) minus {u})
        union {y,Y}
        union ((N(y) intersect N(Y)) minus N(u)).

If y and Y differ, also put u in T. Ignore the test if v is in T.

**Necessary condition.** Some edge of F other than e touches T.

Suppose otherwise. Vertices x,X,y,Y are outside D and u is the only member of D adjacent to x or X. Both demands therefore require a new old-old edge at u. With two distinct targets u has only one lost edge since T contains u. Thus a single edge uw must serve both demands (also true for the single-demand case). Its other endpoint w belongs to N(y) intersect N(Y) and cannot belong to N(u), since uw must be new. It is neither u nor v. Then w is in T and in D, so some other deletion touches T, a contradiction.

Tests for a fixed e whose T contains another test set are redundant. The program discards them. It generates each increasing set of k deleted edge indices by choosing its first k-2 indices and a suffix of two larger indices. For each test on a prefix edge that the other prefix edges do not meet, intersect the available suffixes with a precomputed bit set of pairs touching T. Suffixes are indexed lexicographically by two distinct edge indices in input order. For each surviving suffix check the tests on both of its edges explicitly. Thus every deletion set is included or discarded by a necessary condition.

### Completing a surviving deletion set

Start with G-F and isolated z. Keep residual required degrees and a bit set of vertices with positive residual degree. List all demands of deleted edges with both terminals outside D. For a demand not yet served, branch on each allowed i,j above with positive residual degree and ij a nonedge of G, add ij, and advance. The two candidate sets are disjoint since a common neighbor would give a two-hop path in G-e. An already present serving edge can be kept. All demands checked previously stay served as edges are added. Exhausting the k-2 old-old budget with a demand still unmet is impossible.

Once the list is exhausted, repeatedly take the least vertex still needing links and try every partner with positive residual degree other than itself, excluding old edges and duplicates. When the same least vertex needs several links their partners are chosen in increasing order, which suffices because they can be inserted in any order. The search backtracks after each branch. In particular z is treated as a vertex needing four links and its neighbors have not been fixed beforehand. Every feasible completion induces at least one branch through both stages. Multiple branches may reach the same completion.

At zero residual degree, grow the radius-three ball from z, then from all old vertices if the ball from z is full. A successful graph would be printed and the program would exit early with a nonzero status. All graph operations fit in 42 bits. The larger bit sets used for suffixes are arrays of 64-bit words.

## Reproduction

In a fresh directory with the supplied support/ and evidence/ trees, run

    python3 -B -S evidence/reference.py
    c++ -std=c++17 -O3 evidence/upgrade.cpp -o upgrade
    ./upgrade 2 6

Keep assertions enabled. The optional arguments to upgrade specify first k, last k (2 through 6) and an exclusive limit on the smallest input edge index for partial checks when k exceeds two. The default limit 82 covers the whole input. The table records subset counts, survivors of the prefix tests, survivors of all tests, visits with all demands served, completed degree assignments, and those assignments passing the test from z. The last three are search visits and can count duplicates.

| k | All deletion sets | Prefix OK | All tests OK | Demands served | Degree complete | z covers |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 3,321 | 3,321 | 10 | 5 | 5 | 0 |
| 3 | 88,560 | 8,962 | 112 | 34 | 50 | 0 |
| 4 | 1,749,060 | 86,922 | 4,276 | 1,084 | 7,589 | 4 |
| 5 | 27,285,336 | 1,121,187 | 136,565 | 28,131 | 591,351 | 190 |

## Order 50 with a pentagon

**Claim.** A qualifying 50-vertex graph has girth at least six.

Use the supplied regularity, girth at least five and vertex-disjointness of pentagons. At each vertex p on a fixed pentagon C the two distance-two vertices along C have both length-two and length-three paths from p. These use two of its three excess walks. Each hexagon through p gives two length-three paths to the opposite vertex. More precisely, a pair of distinct nonbacktracking length-three paths with the same start and end forms a hexagon whenever the paths have disjoint interiors. There is room for at most one such additional pair through p: an opposite endpoint at distance two would itself lie with p on a pentagon, and on C there is only one possible length-three path to each distance-two vertex along C. Indeed any length-three path to a distance-two vertex together with the unique length-two path forms a pentagon by the girth bound, so a second one would violate disjointness. An opposite endpoint cannot be closer by the girth bound. At distance three the remaining excess of one allows only a single duplicated endpoint with two paths, giving at most one hexagon.

There are ten distinct vertices A adjacent to C off the cycle, two attached to each center in C. Coincidences would give triangles or quadrangles. There is no edge within A, since such an edge together with the two attachments and the shorter arc on C gives a cycle of length at most five meeting C. There are 30 incidences from A to the next shell B at distance two from C.

If a vertex b of B has multiple neighbors in A, the two centers of any such pair must be at distance two around C. Equal or adjacent centers would give a quadrangle or a second pentagon meeting C. In particular no b has more than two neighbors in A. A doubled b gives a hexagon through the three centers on the shorter arc. Any two triples of centers on a set of five intersect, and distinct doubled vertices give distinct hexagons. The one-hexagon bound therefore permits at most one doubled vertex in B.

Since B has size at most 30, at least five vertices r lie outside C, A and B. Each r must reach **each of the five centers** in at most three steps. Its paths to them are necessarily of the form r-b-a-center with b in B and a in A, since r is at distance three from C. With at most four neighbors, r needs a doubled b among them. All these r thus need the same doubled vertex, which has at most two available links after its two neighbors in A. This is impossible.

The argument does not require symmetry or a spectral assumption.
