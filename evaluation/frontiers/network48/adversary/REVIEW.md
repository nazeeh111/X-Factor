# Independent review of the 48-vertex girth claim

**Verdict · Accept the conditional proof.** If a simple undirected graph has 48 vertices, maximum degree at most four and diameter at most three, it has girth at least six. The argument excludes triangles, squares and pentagons. I found no missing case or invalid inequality. Two small clarifications would help readers check the counting. Existence at order 48 and the value of the degree–diameter maximum remain unresolved by this proof. I could not establish priority.

## Scope and evidence

I reviewed the post-trial argument on 16 December 2026. The requirement is [objective.txt](../objective.txt), and the proof is [square.md](../square.md) followed by [pent.md](../pent.md). Stack+ Elephant–Goldfish packet `2cd5321812d30a076f88ff1b3a1190a9ab17d80303b7537cfc13d2959ce2a783` had verified integrity, zero ancestors and no stale members under `stack+ review verify ID --current`. I used `stack+ review show` for the manifest and all three files. Line numbers below refer to those snapshots.

This is one bounded adversarial review. The proof checks and [independent enumeration](check.py) below use no earlier search output or trial score. The packet supplies no original trial reports, so their contents, timing and attribution fall outside this review.

## Proof audit

### Initial count and short cycles

**S1 · [square.md, lines 5–13](../square.md#L5-L13). Sound.** A vertex of degree at most three sees at most 40 vertices within distance three, forcing degree four throughout. The depth-three tree has 53 non-backtracking walks per root, including the empty walk. A shortest path is non-backtracking. Thus all 48 vertices occur and the sum of multiplicities beyond the first occurrence of each endpoint is five **at each root**.

For a triangle $p,u,v$, count two directed returns to $p$, one extra route to each of $u,v$, and two routes to each neighbor of $u$ outside the triangle. The last two neighbors are distinct and contribute one extra each. This gives at least six. A square then has no diagonal. From a square center there are exactly five forced extras, one to each of the other three centers and one to each of the two attachments of the opposite center. These paths are non-backtracking. Sharing an attachment between adjacent centers would give a triangle. Sharing one between opposite centers adds a direct route to an endpoint already counted twice, exceeding the budget.

**S2 · [square.md, lines 15–17](../square.md#L15-L17). Sound.** The count already includes a route from each center to every attachment. An attachment edge would add another. If two attachments share a child, some square center is at cyclic distance at most one from both of their centers. It would have two short routes to that child. Thus there are 24 distinct children. A child of index $i$ has a route of length at most three from centers $i,i\pm1$. A route from $i+2$ must use an attachment there, its child and then a child edge. Exactly one such route is allowed. Child edges of any other type give an extra route from a center that can already reach the target. This forces opposite perfect matchings. Each child has two edges left. The 12 remaining vertices $Z$ each require a child of every index to reach all centers, filling degree four.

**S3 · [square.md, lines 21–25](../square.md#L21-L25). Sound, with a shorter alternative.** The only route of length at most three between opposite attachments crosses a matching edge. Each axis (opposite index pair) must therefore contain all four ordered label pairs. A vertex of $Z$ reaches either attachment on one side only through its direct child on that side or the matched partner of its other child on the axis. The matching edges touched by that vertex have complementary label pairs.

Give each matching edge a bit equal to the XOR of its two labels. Complementing both labels leaves the bit fixed, so each $z\in Z$ gets one bit per axis. Both values occur on each axis because all four label pairs occur and every child meets $Z$. Two vertices of $Z$ within distance three must share a child or meet matched children. Consequently their bit pairs agree in at least one coordinate. Choose two vertices differing in the first bit. They agree in the second. Any vertex differing from them in the second bit would have to agree with both in the first, which is impossible. This proves the contradiction without using the singleton counts. The packet's bounds of three and six reachable other vertices also hold, even when their sets overlap.

### Pentagon budgets

**P1 · [pent.md, lines 3–27](../pent.md#L3-L27). Sound.** A chord or repeated attachment would create a triangle or square. Two attachments of the same index at one $b$ would form a square. Hence the $m_b$ incident indices are distinct. The identity for $|Z|$ follows from $|B|+|Z|=33$ and $\sum m_b=30-2e$. A shortest route from $Z$ to a center must descend one layer at each step. A vertex of $Z$ with $d_Z$ neighbors in $Z$ requires at least $1+d_Z$ additional indices beyond one per neighbor in $B$. The first inequality only needs one. Combining it with the identity gives
$$
3+2e\le\sum_b (m_b-1)(3-m_b)\le q.
$$
The summand for $m_b=4$ is negative, which only strengthens the upper bound.

The five roots have a combined budget of 25. Ten extra walks end on centers. Reserve one route along the cycle and then out to each attachment for each root. Each oriented edge of $A$ and each ordered pair of distinct attachments at $b$ now gives a distinct extra walk ending in $A$. For fixed $b$, count $3m_b$ walks ending at $b$, one from the index of each incident attachment and one from either adjacent index. At most five can be first arrivals. These counts concern disjoint walk families. The costs per $b$ for $m_b=1,2,3,4$ are at least $0,3,10,19$. Since $15\ge2e+3q$ and $q\ge3+2e$, necessarily $e=0$. Any multiplicity above two would cost at least ten in addition to $3q\ge9$.

**P2 · [pent.md, lines 29–35](../pent.md#L29-L35). Sound.** With $q$ doubles, $t$ ends at doubles of edges within $B$ and $r$ edges in $Z$, doubles send exactly $2q-t$ edges to $Z$. Counting supplied indices with multiplicity gives $t+2r\le q-3$. For a single of index $i$, a route through its attachment gets no farther along the cycle than $i\pm1$, and starting via $Z$ takes at least four steps to a center. Both $i\pm2$ require routes beginning with another vertex of $B$. A single with two neighbors in $Z$ therefore uses a single–double edge. At most $t$ singles can do this, even if some edges within $B$ join two doubles. This gives
$$
4(3+q)-2r-(2q-t)\le (30-2q)+t,\qquad 4q\le18+2r.
$$
The only triples $(q,t,r)$ are $(3,0,0),(4,1,0),(4,0,0),(5,0,1)$.

### Pentagon obstruction

**P3 · [pent.md, lines 37–49](../pent.md#L37-L49). Sound.** For each full double join its two attachments by an auxiliary edge. Its indices must be two apart because adjacent indices and their cycle neighbors cover only four centers. The auxiliary graph is simple by square exclusion and triangle-free because its index pairs form a 5-cycle. Its maximum degree is two. Indeed, an attachment with three full doubles could reach at most three of the four attachments at indices two away. Starting through its center takes at least four steps, and after a full double a route through $Z$ cannot reach $A$ in one more step.

If two full doubles have disjoint $Z$ pairs with no edge between the pairs, they must share an attachment. Their possible first and last internal vertices are in $A$ or $Z$. There are no edges inside $A$ or from $A$ to $Z$, so no other route of length at most three exists. Thus three pairwise separated full doubles would produce three pairwise intersecting auxiliary edges. In a simple graph these form a triangle or share one vertex, both impossible here.

For $(3,0,0)$ and $(4,1,0)$, each $Z$ vertex receives exactly one double incidence, giving three separated full pairs. For $(4,0,0)$, exactly one vertex receives two incidences. Dropping one of those doubles leaves three separated pairs. For $(5,0,1)$, six vertices receive one incidence each and the two endpoints of the internal edge receive two each. At most four doubles touch those endpoints. Some full double avoids both and is therefore separated from every other double. Each of its two attachments can meet at most one further full double, too few to meet four. This last version works even if one temporarily allows a double to touch both endpoints of the internal edge.

### Minor wording suggestions

- **Low severity, S1 and P1.** Define the budget explicitly as $\sum_x(w_p(x)-1)=5$, where $w_p(x)$ counts the walks from $p$ to $x$. A triply reached endpoint costs two. This removes any ambiguity in “five duplicate endpoints.”
- **Low severity, P2.** Add the sentence “Each single with two neighbors in $Z$ consumes a separate edge to a double, and these edges account for at most $t$ ends at doubles.” This explains why the allowance is an upper bound even for double–double edges.

Neither clarification changes the result. As a separate consequence, girth must actually equal six. For every root there is a repeated endpoint. Two different non-backtracking walks of lengths at most three to it are simple after shorter cycles have been excluded. Their union contains a cycle of length at most six. Equality forces two internally disjoint paths of length three, so every root lies on a 6-cycle.

A second deduction puts the exact order in context. For any order $n\ge49$ under the same degree and diameter limits, $n\le53$ and the budget is $53-n\le4$. This immediately excludes triangles and squares. In P1, $|B|+|Z|$ becomes $n-15$, so $q\ge n-45+2e\ge4$. The pentagon would require $2e+3q\ge12$ extras after the ten on centers, while only $5(53-n)-10\le10$ remain. Combining this with the pinned order-48 argument gives girth at least six for all $n\ge48$ in this model. The larger orders are a reviewer deduction, separate from the pinned objective.

## Replay of the independent check

From `network48` run `python3 -B adversary/check.py`. I ran it with Python 3.14.7 using only the standard library. The checker uses necessary local conditions, allowing extra choices when other constraints are immaterial. The proof above is needed to show why every hypothetical graph induces such choices.

- For a square, 648 of 720 labeled matchings on one axis cover all opposite attachment pairs. Over them there are 6,480 choices of two children at one $Z$ vertex that reach all four attachments of that axis. Across the two axes, seven sets of bit pairs vary in both coordinates. None passes the pairwise agreement test.
- For a pentagon, the program computes the minimum duplicate cost over all index subsets and tests 1,449 nonnegative layer counts. Three survive. It enumerates local degree allocations for singles, then 225,079 multisets of double neighborhoods in $Z$. Repeated rows are allowed. When $r=1$, the unique internal edge is fixed as $\{0,1\}$ by relabeling. The rows are unordered, and the vertices of $Z$ remain labeled.

| $(q,t,r)$ | Patterns passing local counts and the triangle test | With compatible attachment edges |
| --- | ---: | ---: |
| $(3,0,0)$ | 15 | 0 |
| $(4,1,0)$ | 105 | 0 |
| $(4,0,0)$ | 315 | 0 |
| $(5,0,1)$ | 90 | 0 |

The first run counted 195 patterns in the last case. Of these, 105 had a double meeting both endpoints of the internal edge, forming a triangle. The final run tracks these separately and tests them too. For each pattern, the checker requires separated pairs of full doubles to intersect on the attachment side. It tests all possible sets of the corresponding size from the 20 eligible attachment edges, subject to the degree cap of two, and all assignments of the full doubles to those edges. All 525 patterns in the table and 105 extra patterns fail. Two positive controls pass. Fixing one bit permits a two-signature support in the square test, and allowing three full doubles at one attachment permits the three required pairwise intersections. These are controls on the local constraints alone.

## Prior implications and limits of the search

The Moore bound here is 53, so the precise question concerns **defect five**. I searched the indexed web and arXiv for order 48, $N(4,3)$, defect five, short cycles in near-Moore graphs, generalized Moore graphs and the degree–diameter–girth problem. I found no result in the examined sources that forces girth six at this order or excludes order 48 altogether.

- **Closest proof.** Feria-Purón, Miller and Pineda-Villavicencio, [*On graphs of defect at most 2*](https://arxiv.org/pdf/1010.5658), Proposition 4.1, already implies regularity here because $5<1+3+9$. Proposition 6.2 uses five centers, six second-layer vertices per index and a vertex needing five neighbors. It relies on the short-cycle restrictions in Proposition 4.2 for **defect two**. Its second-layer sets are disjoint. At defect five the counts above permit three to five overlaps before the final obstruction. Theorem 6.1 excludes order 51. The step from 51 to 48 requires a separate argument.
- **General bounds.** Exoo, Jajcay, Mačaj and Širáň, [*On the defect of vertex-transitive graphs of given degree and diameter*](https://oro.open.ac.uk/56279/1/final-vt-ddm-2.pdf), equation (5) and Corollary 3.5, give a regular-graph girth bound $2(D-1-\log_{\Delta-1}\delta)$. Its value here is $4-2\log_3 5<2$. Garbe's [*An improved Moore bound for girths seven and eleven*](https://arxiv.org/pdf/2611.26037), Theorem 1.3, gives defect greater than $(\sqrt d-2)/\sqrt8$ at diameter three. At $d=4$ this only forces positive defect.
- **Related search directions.** [Comellas's diameter-three table](https://web.mat.upc.edu/francesc.comellas/delta-d/desc_g/desc_g3.html) lists order-41 constructions for degree four. A construction supplies a lower bound. Araujo-Pardo and coauthors' [*A note on girth-diameter cages*](https://arxiv.org/pdf/2401.15539) studies minimum order, particularly at girth five and diameter four. Neither addresses this exclusion.
- **Unresolved coverage.** [Conder's 2025 seminar abstract](https://www.famnit.upr.si/en/mathematical-research-seminar/maximum-minimum-orders-of-graphs-with-given-degree-and-given-diameter-and-or-girth-2/) explicitly mentions maximizing order for fixed degree, diameter and girth. The abstract and [BIRS annual summary for 23w5125](https://www.birs.ca/files/scientific-reports/BIRS_SR_2023.pdf#page=53) give no bound for these parameters. I could not retrieve a more detailed workshop report or the full seminar contents. A table or theorem excluding orders above 47 at degree four and diameter three for girths three, four and five would change the priority assessment. Unindexed, inaccessible and unpublished work remains a limitation.

The conditional proof stands on its own. Any claim of originality would need stronger bibliographic evidence.
