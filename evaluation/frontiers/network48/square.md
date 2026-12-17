# Short cycles in a hypothetical 48-node network

This is an investigation **after** the 32 closed trials. It uses the same undirected graph model. It does not affect a trial score.

Let $G$ have 48 vertices, maximum degree four and diameter at most three. A vertex of degree three could reach at most $1+3+9+27=40$ vertices, so $G$ must be four-regular. From each start there are $1+4+12+36=53$ walks of length at most three with no immediate reversal. Every vertex is reached. Exactly five occurrences duplicate an endpoint, counting multiplicities after the first.

**Claim.** Such a graph has no triangle or square. At 48 the usual five excess paths from a square no longer suffice to get a contradiction. We use the remaining vertices to force a small matching which fails a diameter test.

## A square would use up all five duplicates

A triangle through $p$ gives two extra returns to $p$, two extra walks to its two other vertices and two extras to the outside neighbors of one of those vertices, by either route around the triangle. This exceeds five.

Take a square with centers $0,1,2,3$ in cyclic order. Each center $i$ has two neighbors outside it, called its attachments. From a center, the paths around the square give one extra walk to each adjacent center and the opposite center. The two ways to reach **each** attachment of the opposite center use the remaining two extras. The eight attachments must be distinct. An attachment shared by adjacent centers gives a triangle and one shared by opposite centers creates another duplicate, this time using a direct link to an attachment already reached twice by going around the square.

For every center all the walks of length at most three ending on centers and attachments are now accounted for. Thus no two attachments can be adjacent. Number the next layer by the center of the attachment through which it is reached. Call a vertex of this layer a child. No two attachments have a common child. Otherwise a center at distance at most one around the square from both corresponding centers would reach this child twice within three steps. There are exactly 24 children, six of each index. Denote the remaining twelve vertices by $Z$.

A child of index $i$ must be reachable from the opposite center $i+2$ by a unique path of length at most three. Only a path through an attachment of $i+2$, then a child of that attachment, can do it. An edge between children of equal or adjacent indices would duplicate an existing path from one of the centers. Thus the edges within the children are perfect matchings between opposite indices. Each child has exactly two neighbors in $Z$. Every $z$ in $Z$ must have a child of each index as a neighbor to reach all four centers. These four edges fill its degree, so there are no edges within $Z$.

## Two matchings cannot cover all pairs

Consider indices 0 and 2. Label their attachments independently by 0 and 1. Each of the six edges matching children between the two indices now has type $(a,b)$ given by its two attachment labels. All four types must occur. In fact to travel in at most three hops between attachments of opposite indices, one must cross a matching edge. The table of multiplicities has both row sums and both column sums equal to three. With all cells positive its entries are two ones on one diagonal and two twos on the other.

For $z$ in $Z$, the two children it meets at indices 0 and 2 lie on matching edges of **complementary types** $(a,b)$ and $(1-a,1-b)$. To see this, $z$ must reach both attachments of index 0. Its only routes of length at most three are through its neighbor of index 0 or through the partner of its neighbor of index 2. They must reach different labels. Interchanging 0 and 2 gives the other coordinate.

Take a $z$ touching an edge of a singleton type. Its opposite child must come from the other singleton type. There are exactly four vertices in $Z$ that touch these two edges. Indeed the two edges have eight incidences with $Z$, and every vertex counted takes exactly two. Any path from $z$ to another member of $Z$ of length at most three uses a shared child or two matched children. Through indices 0 and 2 it can therefore reach at most three other members. Through 1 and 3 the two children it meets lie on two edges with at most eight incidences. Two are already used by $z$, leaving at most six other members. In total it can reach at most nine of the eleven required vertices. This contradiction excludes squares.

The argument establishes a necessary condition on a graph if one exists. It does not itself improve the upper bound on the number of vertices.
