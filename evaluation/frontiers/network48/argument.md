# Checking whether four ports can serve 48 vertices in three hops

## Statement and scope

No simple undirected graph of order $n$ from 48 through 53 has maximum degree four and diameter at most three. The four-port model places no restriction on symmetry. A graph with more vertices fails the breadth-first count $1+4+12+36=53$. This test excludes orders. It does not produce a construction at 47.

This is a later investigation. Earlier trial scores and their clocks are fixed.

## Reduction to an edge

Any vertex of degree at most three sees at most $1+3+9+27=40$ vertices, so every vertex has degree four. Write $d=53-n$. From each root the 53 non-backtracking walks of length at most three (including the empty walk) reach every vertex, with $d$ occurrences after the first visits.

We need girth at least six. At order 48 use the reviewed [square](square.md) and [pentagon](pent.md) arguments. For larger orders the same triangle and square counts already exceed $d$. To see the pentagon case directly, use the layers $A,B,Z$ and edges $e$ in the [pentagon count](pent.md). In this paragraph only, $A$ means the ten attachments of the pentagon. Put $D=\sum_{b\in B}(m_b-1)$ where $m_b$ is the number of its attachment neighbors. From the five roots the duplication budget gives

$$
 5d \ge 10+2e+\sum_b [m_b(m_b-1)+\max(0,3m_b-5)] \ge 10+2e+3D.
$$

Thus $D\le3$. But $|Z|=n-45+2e+D$. To reach all five centers each vertex of $Z$ must receive at least one extra index from its at most four neighbors. A vertex $b$ supplies at most $(m_b-1)(4-m_b)\le 2(m_b-1)$ extras. This requires $D\ge n-45+2e\ge4$.

From any root, two walks to a repeated endpoint must be internally disjoint paths of length three. Otherwise their union contains a shorter cycle. An endpoint of multiplicity $k$ gives $\binom{k}{2}\ge k-1$ six-cycles through the root. Each cycle is counted once there, by its antipode. There are at least $d$ cycles through each root. The sum of the four incident edge counts is twice the number through that vertex.

Fix an edge $uv$ on the **largest** number $q$ of six-cycles. Then $q\ge\lceil d/2\rceil$. Grow a tree of depth two on either side, excluding the central edge. Girth gives 26 distinct vertices. Call the neighbors of $u,v$ other than each other the six parents. Each parent has three leaves. The three groups of leaves on the left form $A$ and the three on the right form $B$. Write $Z$ for the other $n-26$ vertices.

A leaf–leaf edge can only go between $A$ and $B$. Such a cross edge is equivalent to a six-cycle using $uv$. Every $z\in Z$ must have at least one contact on **each** side to reach $u$ and $v$. Each side has $27-q$ contacts in total. Thus $q\le d$ and the sum of contact counts in excess of one is $d-q\le2$ on each side. Call a vertex of $Z$ ordinary if it has one contact on each side, special otherwise. At most four are special. Each has at most one contact per parent group, by girth.

## What the program enumerates

The three layers of the initial tree have the following labels.

| Part | Indices |
|---|---|
| Leaves $A,B$ | 0–8, 9–17 with each consecutive three in a group |
| $Z$ | 18 through $44-d$, special first |
| Parents | 45–47 and 48–50 |
| $u,v$ | 51 and 52 |

All bit sets use vertex indices. The function `flip` adds an absent edge or undoes that change. A new edge is legal only between vertices at distance at least five in the partial graph. Adding a new vertex with several existing neighbors requires them to have pairwise distance at least four. Both rules exclude only cycles of length less than six.

1. **Cross edges.** The $3\times3$ matrix $m$ of counts between groups sums to $q$. Each block is a matching, since two neighbors of one leaf in a single group would make a square. Entries range from zero to three. Keep the lexicographically first matrix under row and column permutations and transposition. In each block process the matched leaves on the left in increasing order. The right ends remain free choices.
2. **Special contacts.** For each special vertex choose a subset of the six parent groups of size three or four meeting both sides. With $a,b$ chosen groups on the two sides, spend $a-1,b-1$ of their respective excesses. Stop when both are zero. Sort the group masks, allowing equality, and choose a contact in each indicated group. Renaming the special vertices permits this order.
3. **Maximum check.** For a parent $P$ next to $u$, each cross edge $xy$ from a leaf of $P$ to a leaf $y$ of $B$ gives one cycle through $uP$ via $uv$ and one more for each other cross edge at $y$. These other edges end at different parents from $P$. Each special vertex meeting a leaf of $P$ gives one more cycle through $uP$ for every other $A$ contact at that vertex. These are distinct cycles. Reject when this lower count at any parent exceeds $q$. Apply the same rule on the right.

### Why the ordinary contacts have so few choices

An $A$ leaf $x$ must reach every $B$ parent in at most three steps. It can only do so through a direct cross to that group or through $x,z,y$ with $z\in Z$ and $y$ in that group. In particular a path through $v$ is too long. The same holds from the right. Count one incidence per cross and one per pair of opposite contacts at a vertex of $Z$.

Each leaf has three edges outside the tree. Its number of incidences is three plus one extra for each opposite contact beyond the first at each of its special neighbors. The three required parent groups use one incidence apiece. Allocate the extra incidences to groups as follows.

List each leaf once for each of its extras, on separate left and right lists. The list lengths agree. Both equal $d-q+\sum_z(a_z-1)(b_z-1)$, at most four since $a_z+b_z\le4$. In a given block the number of extra incidences counted from either side agrees, since both subtract three from the block total. Thus any actual allocation admits a pairing of the two lists within blocks. The program fixes the first list and tries every distinct permutation of the second. Each pair assigns the two extra incidences to the block of those leaves. The pairing does **not** require these leaves to meet.

For each leaf and opposite group, subtract direct and special incidences from one plus the allocated extras. A negative remainder is impossible. The remainder `want` is exactly the required number of ordinary contacts between that leaf and that group. Both sides of each block have the same sum.

### Completing the special vertices

Every special vertex $e$ has at most one remaining edge. If it still misses a parent, that edge must lead to another vertex $w$ of $Z$ in contact with a leaf of the missing group. The only other route through a single new edge to a parent would require changing a cross edge. Those are already fixed. Try every available existing $w$ and the possibility of a fresh ordinary $w$. In the latter case choose its two contacts at once, subtracting both requirements. Subsequent special vertices may reuse $w$ if it has space. Ordinary vertices carry labels in order of introduction.

Once all special vertices have degree four, consider leaves still farther than three from $e$. New routes must be of one of two forms.

- $e,x,z,y$ with $x$ a leaf contact of $e$ and $z$ a future ordinary neighbor of $x$. For each group of target leaves the sum of the corresponding requirements at the contacts $x$ bounds how many targets this can reach.
- $e,w,z,y$ with $w$ the unique neighbor of $e$ in $Z$. Each remaining slot at $w$ can reach at most one leaf on each side through the ordinary vertex $z$. It cannot reach a group already touching $w$, since then $w,z$ and their contacts with that group would give a triangle or pentagon.

Subtract the first allowances, flooring each deficit at zero. Reject any remaining need in a forbidden group, or a sum on either side above the second allowance.

Complete all other ordinary contacts block by block. Choose the first left leaf with remaining need and try each right leaf with positive need in that block. Introduce one ordinary vertex and repeat until the block is exhausted. This covers every pairing by ordering the as-yet unnamed vertices according to their left contacts.

**Leaf labels throughout.** Within each group the used labels form an initial segment. Whenever a choice involves an unused leaf, try just the first unused label. A permutation of the untouched leaves preserves all decisions so far. Prior to computing requirements those leaves only have their parent. At and after that computation untouched leaves also have identical requirements, one per opposite group, because none carries an extra. For a sorted matching within a block, list already labeled left endpoints first and give the new ones consecutive labels in that order. These conventions discard no unlabeled possibility. The counts need not be counts of distinct isomorphism classes.

## Testing the last edges

All leaf degrees are fixed. The only possible additions are between ordinary vertices of $Z$. For a leaf $x$, a missing leaf $y$ at distance greater than three requires a new middle edge in $x,z,w,y$. Count the remaining edge slots at the neighbors $z$ of $x$. Each slot can supply at most one missing leaf on each side, because $w$ is ordinary. Reject a shortage. In case of equality on one side, every such new edge must lead to a vertex touching a missing leaf on that side.

For each free vertex take every other free vertex allowed by girth and all those equality constraints, requiring permission at both ends. A vertex needs at least as many candidates as its unfilled degree. Every missing leaf pair needs some candidate edge. Pick a pair with the fewest candidates and branch over all of them, recomputing these necessary tests. A leaf has at most three neighbors in $Z$, so there are at most nine choices per pair. Each recursive step adds one edge and reduces the remaining degree.

If a partial graph passes the degree test and covers every leaf pair, the program stops with status 2, even if other distances still fail. The [review](audit/README.md) explains why the order of those two tests matters. Normal completion requires rejection of every branch. The mathematical conclusion depends on coverage of the cases and on faithful execution of the finite check. This is a computer-assisted argument.
