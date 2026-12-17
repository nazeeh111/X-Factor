# A necessary triple and an edge on at least four six-cycles

This is a separate post-trial investigation. Let $G$ be simple, undirected, 4-regular of order 48, girth at least six and diameter at most three. Write $q(e)$ for the number of six-cycles containing an edge $e$.

**Claim.** Some pair of vertices is joined by at least three distinct simple paths of length three. This part uses the finite check below. The following short argument then gives
$$
                         4\le \max_e q(e)\le 5 .
$$
In particular, a maximum of exactly three is impossible. The [other independent calculation](contacts.md) handles these remaining possibilities.

## From a triple to a large edge count

Suppose $x a_i b_i y$ for $1\le i\le3$ are exactly the three paths. They are internally disjoint by girth. Write $p,r$ for the unused neighbors of $x,y$ respectively. They are distinct, and $pr$ would supply a fourth path. Diameter forces $pwr$ for some $w$. Indeed, $p$ cannot reach $b_i$ in two steps, since $p x a_i b_i$ has length three and the girth is at least six. Thus a path of at most three steps from $p$ to $y$ must end through $r$. The vertex $w$ is unique by girth.

Each of the two neighbors $p'$ of $p$ besides $x,w$ must reach $y$ within three steps. The ending through $r$ is unavailable, since $p' p w r$ already has length three. The edge $p'y$ would give a fourth path from $x$ to $y$. Thus $p'$ reaches some $b_i$ in at most two steps. The edge $p'b_i$ would give a pentagon through $x,a_i,p$, and $p'a_i$ a quadrangle. Consequently there is a path $p'\beta b_i$ with $\beta$ outside the original three paths, giving the six-cycle
$x p p'\beta b_i a_i x$.
The two choices give distinct cycles containing $x$ and avoiding $y$. The two corresponding choices on the $r$ side give two more, containing $y$ and avoiding $x$. Each of the three middle edges $a_i b_i$ already belongs to two original cycles. The four new incidences force one of those edges onto at least four cycles.

For the upper bound, the distance layers about each vertex have sizes $1,4,12,31$. Its 36 nonbacktracking three-edge walks reach the last layer with five excess occurrences. For a specified first edge, each endpoint is reached through that edge at most once. Every six-cycle through the edge uses one excess occurrence at such an endpoint, proving $q(e)\le5$.

If four paths occur, every first edge already lies on three cycles from those paths. Their common endpoint accounts for three of the five excess occurrences, so a different endpoint must repeat and give a further cycle through at least one first edge.

## Why a pair with three paths is necessary

Assume every pair has at most two three-edge paths. At any vertex $x$ exactly five of the 31 last-layer vertices are reached twice. Call them repeats at $x$ and put $K_x$ equal to the number of edges between them. The last layer spans
$(4\cdot31-36)/2=44$ edges. An edge joining two last-layer vertices gives one seven-cycle through $x$ per pair of paths to its ends. The paths cannot meet internally by girth, and every seven-cycle through $x$ arises once in this way. Each repeat has two neighbors in the layer. Thus the number of seven-cycles through $x$ is $44+2\cdot5+K_x$. Since $7\nmid 48\cdot54$, some $x$ has adjacent repeats $y,z$.

Use the edge $yz$ as center. Its other neighbors are three parents on either side with three leaves per parent. The 26 vertices are distinct by girth. Each parent defines a color on its side, numbered $1,2,3$. The only possible additional edges within these vertices join leaves on opposite sides. Call them arrows. Their number $q=q(yz)$ counts precisely the six-cycles through $yz$. Two arrows cannot use the same two colors, since then the corresponding parents would have three paths of length three, including the one through $yz$. Two arrows cannot even share a leaf, since the shared leaf would have three paths of length three to the opposite center, including one through its own parent. Thus all arrows have distinct ends.

Each of the 22 remaining vertices in $C$ needs at least one leaf on each side as a neighbor by diameter. It has at most two on each side by the no-triple assumption, of distinct colors by girth. In particular, $x$ has exactly two on each side. Call these four the primary leaves and normalize their colors to $1,2$ on both sides. There are $27-q$ incidences from each side to $C$, hence $5-q$ vertices with a double contact on that side. Since $x$ is one of these, $q\le4$.

To reach either missing parent of color 3 from $x$ requires an arrow from a primary leaf on the opposite side. This excludes $q=0,1$. Every arrow incident with a primary leaf goes to the missing color on the other side, since other colors give a triangle or pentagon.

### Exactly two arrows at the primary leaves

Let $k$ count these arrows. Let $D$ consist of the neighbors of primary leaves in $C$ other than $x$. Then $|D|=8-k$, with no duplications or internal edges by girth. Let $F$ be the $k$ nonprimary ends of those arrows. Each has two neighbors in $C$, both outside $D$ by girth. Put $\ell$ equal to the number of leaf incidences of $D$ beyond two per vertex. All 21 vertices of $C\setminus\{x\}$ must be reached from $x$ through $D$, its neighbors, or the $C$-neighbors of $F$. Therefore
$$
21\le(8-k)+2(8-k)-\ell+2k=24-k-\ell.
$$
This excludes $k=4$. If $k=3$, then $\ell=0$ and two primary leaves on one side have arrows to two leaves of the missing opposite color. To reach the third leaf of that color, a path of length at most three from $x$ must go via $D$, since consecutive arrows are impossible and no primary leaf has the missing parent. Every vertex in $D$ has just one leaf contact per side. Thus such a path must begin at one of the two primary leaves with those arrows. This yields a pentagon using the arrow, the vertex in $D$, the third leaf and its parent. Consequently $k=2$ and $\ell\le1$.

### Remaining finite check

Normalize the two arrows to color positions $(1,3),(3,1)$ by swapping colors 1 and 2 on either side. The $q-2$ others occupy a subset of the remaining seven positions. Permuting unused leaves of one color fixes their ends without loss. There are six vertices in $D$. From each primary leaf they occur with multiplicities $1,2,1,2$. The code assigns one opposite leaf to each vertex of $D$, plus at most one extra contact anywhere in $D$.

Let $E=C\setminus(\{x\}\cup D)$. Its 15 vertices must exhaust $12-\ell$ edge ends from $D$ and four from $F$. Each receives at least one of these ends by diameter from $x$. If $\ell=1$, give each a distinct end. Otherwise precisely one pair from distinct sources coincides. The code tries all such pairs. This determines the whole neighborhood except for contacts between $E$ and the twelve leaves outside the primaries and $F$, and edges internal to $E$. Denote the twelve leaves by $Y$.

The following rules suffice for the contradiction.

* Each $E$-vertex can use one or two leaf contacts per side, including contacts to $F$ already assigned. Two on a side spend one of that side's remaining $4-q$ double contacts beyond $x$. Leaf contacts of adjacent vertices of $C$ cannot have a common color on one side, by girth.
* Every primary must reach all of $Y$ within three. Its two-step neighborhood is already fixed. Each still missing leaf must be attached to one of the at most four $E$-vertices in that neighborhood. This gives four independent lists of assignments before compatibility checks. An edge internal to $E$ cannot help with this distance.
* For any $v$ in $D$, the colors of its leaf contacts, the contacts of its neighbors in $C$ and the targets of arrows at its own contacts must cover all six parent colors. These are all routes from $v$ to parents within three steps. The same condition applies to any $E$-vertex already of degree four. Each leaf must reach all three opposite parents via an arrow or a two-edge route through $C$ to the opposite leaves. The code tests this last condition on primary leaves and on any $Y$-leaf that reaches degree four.
* At every stage degrees may not exceed four. Nonbacktracking paths up to length three from any root must have distinct endpoints up to depth two, and depth-three endpoints may repeat only in distinct first branches, with each endpoint seen at most twice and at most five endpoints seen twice. These restrictions are monotone on adding edges.
* Combine the four lists, checking common assignments, degree and double-contact capacities, the last two distance tests above and the short-path restrictions. For a weaker necessary test, the search permits unfilled leaf slots and unspent double contacts, subject to the upper bounds. No four compatible lists survive. Thus edges inside $E$ need never be considered.

The program identifies interchangeable unused leaves in a color by first use, and sorts contact masks on consecutive $E$-vertices having identical fixed neighbors. The optional `--labelled` flag disables both of those reductions. Both reductions use permutations preserving the previously fixed edges. The full proof run used these two reductions. I replayed the positive control with and without them.

## Replay

Compile and run `certify.cpp` in this directory with a C++17 compiler supporting the usual 64-bit population count and trailing-zero builtins.

```sh
clang++ -std=c++17 -O3 -Wall -Wextra certify.cpp -o certify
./certify
```

The default run checks all 29 arrow subsets. Each row counts candidate layouts before and after the initial short-path tests, retained layouts having four nonempty lists, partial joins in order of increasing list size, and surviving neighborhoods. A nonempty result exits with status 1. Counts are of search states. Several states may describe isomorphic graphs.

```text
arrows layouts kept four_groups joins_1 joins_2 joins_3 joins_4 survivors
2 272 225 215 3208 9024 808 0 0
3 2566 2067 454 3074 3344 136 0 0
4 3976 2200 4 8 16 0 0 0
```

### Positive control

`./certify --relax` fixes one layout encountered in the search for $q=2$, then drops the primary-to-$Y$ distance test. The fixed layout has extra leaf contacts $(18,24,25,12,15,16)$ on vertices 27 through 32, and vertices 30 and 31 share an $E$-neighbor. The program searches for an allowed partial assignment and prints the first one. Each number is an adjacency mask in vertex order starting at 0. The control is a partial neighborhood under the same degree and double-contact **upper** bounds as the main run. It does not claim that the omitted distances can be repaired or that the neighborhood can be completed.

```sh
./certify --relax | python3 -B control.py
```

The independent Python traversal checks the control’s short paths from all 48 vertices and the applicable distance tests. It also requires at least one failed primary-to-leaf distance. The recorded control misses five such pairs, namely (8,15), (8,19), (11,18), (17,13) and (20,12). Vertices 9, 15 and 18 have unused leaf slots. This proves the relaxed assignment system admits a witness while the full system does not.

### Limits of additional tests

A stronger exploratory version required all leaf slots to be filled even in the relaxed control. At two arrows 160 four-way joins were attempted, but none met the stronger conditions. A broader four-arrow control also dropped some parent-distance tests. It stopped at its six-second CPU limit and adds no evidence to the exclusion.

## Prior work and scope

[Feria-Purón, Miller and Pineda-Villavicencio, Section 6, especially Proposition 6.3](https://arxiv.org/pdf/1010.5658#page=18) use a count of seven-cycles via the last layer and address three-branch configurations for degree four and defect two. Here the defect is $53-48=5$. Their conclusion about adjacent repeats requires the smaller defect. The count above retains $K_x$, then uses divisibility to force one such adjacency under the no-triple assumption. [Garbe, Theorem 1.3](https://arxiv.org/pdf/2611.26037#page=2) only gives $n<53$ at degree four. A targeted web search found no prior theorem yielding the present obstruction. That search does not establish priority.

This program alone establishes a necessary condition, subject to the reduction and its implementation. It carries no trial credit.
