# Four three-edge paths are impossible

**Claim.** Let G be a simple 4-regular graph on 48 vertices of girth at least six and diameter at most three. Every pair of vertices has at most three distinct simple paths of length three between them.

Any two such paths must be internally disjoint, since otherwise their union contains a cycle of length at most five. Suppose there are four paths
\(x a_i b_i y\), with colors \(i\in\{1,2,3,4\}\).
Let \(A_i\) be the two remaining neighbors of \(a_i\), and \(B_i\) those of \(b_i\). Write \(A=\bigcup_i A_i\) and \(B=\bigcup_i B_i\).
The 16 vertices of A and B are distinct and outside the ten path vertices. Indeed, identifications or additional edges among the path vertices would give cycles of length at most five. Both A and B are independent, and no edge joins \(A_i\) to \(B_i\), again by girth.

Let C be the remaining 22 vertices. Every \(z\in C\) has a neighbor in A and a neighbor in B, by its distances to x and y. Write
\[
S_z=\{i:N(z)\cap A_i\ne\varnothing\},\qquad
T_z=\{i:N(z)\cap B_i\ne\varnothing\}.
\]
There is at most one such neighbor per color on each side, and \(S_z\cap T_z=\varnothing\), by exclusion of 4- and 5-cycles. If \(z,w\) are adjacent in C then \(S_z\cap S_w=T_z\cap T_w=\varnothing\), since a repeated color on the same side produces a triangle or a 5-cycle.

Record each edge from \(A_i\) to \(B_j\) as an arrow \(i\to j\), allowing repeated arrows. If e is their total, then
\[
\sum_{z\in C}|S_z|=\sum_{z\in C}|T_z|=24-e,\qquad e\le2,\qquad
d_C(z)=4-|S_z|-|T_z|\le 2.
\]
Thus C is a union of cycles, paths and isolated vertices with total degree deficit \(\sum_z(2-d_C(z))=4-2e\).
A vertex of degree two in C is **ordinary**, and we write its ordered label as \((i,j)\) when \(S_z=\{i\},T_z=\{j\}\).

## Local requirements

For each color \(h\notin S_z\cup T_z\), reaching \(a_h\) and \(b_h\) in at most three steps requires both of the following.
* Some C-neighbor w has \(h\in S_w\), or there is an arrow \(h\to j\) for some \(j\in T_z\).
* Some C-neighbor w has \(h\in T_w\), or there is an arrow \(i\to h\) for some \(i\in S_z\).

Indeed, the final two steps to \(a_h\) must use an \(A_h\) vertex unless z already has a neighbor in \(A_h\cup B_h\). The preceding step into \(A_h\) comes through C or an arrow. The other side is symmetric. These are necessary conditions, even when the arrow may be incident to the wrong vertex of its color.

Three consequences will be used.

1. A degree-one vertex in C misses exactly one color h. Its sole C-neighbor cannot supply h on both sides. Hence at least one arrow involving h is necessary.
2. Call a color active if it occurs both as a tail and as a head of arrows. Two adjacent ordinary vertices can share a color only if it is active. In fact, a shared color i forces labels \((i,j),(k,i)\) up to exchange. Call these vertices \(z,w\). If no arrow leaves \(i\), then \(z\)'s other neighbor \(U\) in \(C\) must supply both missing colors in \(T_U\), since \(T_w=\{i\}\). Nonempty \(S_U\), disjointness and adjacency imply \(S_U=\{j\}\) and \(d_C(U)=1\). Hence \(e\le1\). But \(U\) misses \(i\), and \(T_z=\{j\}\), so \(U\) requires the arrow \(j\to i\). At \(z\), neither missing color is in \(S_U\), and at most one is in \(S_w\). Thus \(h\to j\) is also required for a missing color \(h\). This is a second distinct arrow, a contradiction. Exchange the sides and interchange the two vertices to get an incoming arrow at \(i\) as well. Thus if no color is active, adjacent ordinary labels have complementary unordered color pairs.
3. Suppose an ordinary vertex \((i,j)\) has two ordinary neighbors with the same ordered label \((k,l)\), with all four colors distinct. Then arrows \(l\to j\) and \(i\to k\) are both required. Whenever such arrows are unavailable and adjacent ordinary pairs are complementary, the two neighbors have reversed labels. In particular every cycle with this property has length divisible by four, since moving two steps reverses an ordered pair and the two complementary unordered pairs alternate.

## No arrows

There are no degree-one vertices by consequence 1. Thus C has two isolates and 20 vertices on cycles. The 24 unordered pairs of vertices of A in different colors all require paths of length at most three. With no arrows such paths must be \(A-C-A\) or \(A-C-C-A\), as is seen by listing the neighbors of A. The 20 cycle edges give at most 20 pairs. The two isolates have at most three A-neighbors each, with four A-neighbors in total, and hence give at most \(\binom{3}{2}+\binom{1}{2}=3\) pairs. This falls short of 24.

## One arrow

Write the arrow as \(p\to q\). No color is active, and every ordinary cycle has length divisible by four. A single isolate would leave 21 vertices on cycles, which is impossible. The remaining possibility is one path with two degree-one ends and 20 ordinary vertices in total, including those on cycles.

An end missing q must have p in S and its neighbor must have q in S. An end missing p must have q in T and its neighbor must have p in T. No other color can be missing. In particular the ends cannot be adjacent. Two ends missing the same color could not supply it to each other. If they miss different colors then the end missing p would need q in both S and T.

Let \(z_1,\ldots,z_m\) be the ordinary vertices along the path. Since the ordinary cycles have lengths divisible by four, \(m\equiv0\pmod4\). Complementarity on each consecutive pair of ordinary vertices shows that each color occurs exactly ten times among the ordinary vertices. Each of p and q occurs eleven times in all of C, since each has twelve available incidences in A and B together, one spent on the arrow. Hence exactly one end U misses q and the other V misses p. Orient the path from U to V.

Now \(z_1=(q,t)\) and \(z_m=(s,p)\). As m is even, these pairs are complementary, so \(p,q,s,t\) are all distinct. At U, p is in S and t cannot be in T by adjacency to \(z_1\). Therefore \(S_U=\{p,t\}, T_U=\{s\}\). The two local requirements at \(z_1\) force \(z_2=(s,p)\), since the arrow can supply neither s in S nor p in T. Every two steps through ordinary vertices reverse the label by consequence 3. Since m is divisible by four, \(z_m=(p,s)\), a contradiction.

## Two arrows

All vertices in C are ordinary. For \(i\ne j\), each of the two vertices of \(A_i\) must reach \(b_j\) within three steps. This requires an edge to \(B_j\) or a two-step path through C to \(B_j\). Thus the number of ordinary labels \((i,j)\) plus arrows \(i\to j\) is at least two. The total is \(22+2=24\), so equality holds for every ordered pair.

If exactly one color i is active, it appears in ten labels, since both arrows involve i. The twelve labels avoiding i cannot be adjacent to one another, by consequence 2 and the fact that two 2-subsets of three colors intersect. Their 24 incident edge ends cannot all be matched to the 20 at the other ten vertices.

If two colors i,j are active, the arrows are \(i\to j,j\to i\). The four vertices on the complementary unordered pair \(\{k,l\}\) can have neighbors only on \(\{i,j\}\), by consequence 2. There are only two such vertices, again too few.

Finally, if no color is active, each unordered pair and its complement occur equally often, by counting the edges between them. Their respective counts are four minus the number of arrows on each unordered pair. Hence the two arrows lie on complementary unordered pairs, leaving three vertices of each of those two types. These six vertices form a union of cycles. Consequence 3 forces each cycle length to be divisible by four, since the required arrows would cross between the complementary pairs. This is impossible on six vertices.

This exhausts all cases. The proof rules out a four-path pair only. It leaves open graphs in which each pair has at most three length-three paths.
