# Degree four and diameter three allow at most 48 vertices

**Result.** The range in the question tightens to **41 through 48**. The argument below excludes orders 50 and 49. I use the stated previous exclusions of 51, 52 and 53 and the ball bound for larger orders. The supplied example still gives the lower bound. The exact maximum within this interval remains open here.

The proof first rules out pentagons. In the remaining case the nonprincipal adjacency eigenvalues lie in three short intervals. I bound the number in the rightmost interval strictly between 17 and 18 using two polynomial inequalities. The proof includes an integer arithmetic check of the inequalities. No assumption on eigenvalue multiplicities, symmetries, or the structure of the repeat graph beyond what is proved here is needed.

Separately, for the supplied 41-vertex network I obtain a **lower bound of seven lost links** on every qualifying one-vertex upgrade, allowing all injections and arbitrary replacement links.

## Excluding all pentagons at order 50

**Proposition.** Any 50-vertex graph meeting the specification has girth at least six. This argument assumes no symmetry or eigenvalue multiplicity.

Use the supplied premises of regularity, girth at least five, disjointness of pentagons and three excess nonbacktracking walks per vertex. Every such walk of length at most three is a simple path. For a vertex $v$ on a pentagon, two vertices at distance two along that pentagon each receive a length-two path and a length-three path. No other length-three path can reach either of those vertices. Indeed a length-two and a length-three path with common ends are internally disjoint by girth, so another length-three path would give another pentagon through $v$.

Consequently **at most one hexagon passes through $v$**. Its opposite vertex would require two length-three paths, hence a repeat different from the two just counted. There is only one excess walk left, so only one such opposite vertex is possible, with exactly two paths. These determine the hexagon.

Fix a pentagon with vertices $v_i$ in cyclic order, indices modulo five. Its ten external neighbors, two per $v_i$, are distinct by girth. Write $A_i$ for these two neighbors of $v_i$. No two vertices in the union of the $A_i$ are adjacent. Such an edge would give a triangle, a square or a second pentagon according to the cyclic separation of the roots.

Let $B_i$ consist of the other neighbors of the two members of $A_i$. Each $B_i$ has size six by girth, and is disjoint from the pentagon and all $A_j$. If $b$ belongs to both $B_i$ and $B_j$ with $i\ne j$, the four-edge path from $v_i$ through $b$ to $v_j$ rules out adjacent roots, since it would close a second pentagon. Thus the roots have cyclic separation two, and this path plus the short arc gives a hexagon using **three** pentagon vertices. No $b$ can occur in three sets since three pairwise nonadjacent roots are impossible. Moreover two different overlaps would yield distinct hexagons each using three of five roots, contradicting the limit of one hexagon per root.

At least five vertices lie outside all these sets and the pentagon, since $50-5-10-30=5$. Each such vertex $z$ must be adjacent to a member of **every** $B_i$. A path of length at most three from $v_i$ to $z$ must leave the pentagon immediately and have the form $v_i,a,b,z$ with $a\in A_i$ and $b\in B_i$. Since $z$ has degree four, it must be adjacent to a vertex belonging to more than one $B_i$. There is at most one such vertex and it has at most two ports left after its two edges to the $A_i$. This cannot serve five distinct vertices, proving the proposition.

## The spectral obstruction when there are no pentagons

Suppose such a graph exists. By the preceding argument it has girth at least six. Let $A$ be its adjacency matrix and let $J$ be the all-ones matrix. Define
\[
 E=A^2-4I,\qquad Q=J-I-A-E,\qquad B=A^3+A^2-6A-3I-J .
\]
Here $E$ and $Q$ are the indicator matrices for distances two and three. Indeed a two-edge path between distinct vertices cannot join adjacent vertices, and two such paths with the same ends would form a square. The supplied nonbacktracking count shows that $B$ is symmetric, nonnegative integral and has row sum three. It is supported only at distance three. Every path of length at most two is unique between its ends among paths of length at most three, as a different path would make a cycle of length at most five. A nonbacktracking walk of these lengths cannot repeat a vertex.

The graph is connected and 4-regular. Separate out the constant eigenvector and work on its orthogonal complement of dimension 49. All the matrices above are polynomials in $A$ there. For an eigenvalue $x$ on that complement, put
\[
 d=x^2-4,\qquad q=3-x-x^2,\qquad y=f(x)=x^3+x^2-6x-3 .
\]
They are the corresponding eigenvalues of $E,Q,B$. On the constant vector the respective eigenvalues are instead $12,33,3$. Since $B$ is nonnegative with row sum three, $|y|\le 3$ by considering a coordinate of maximum modulus in an eigenvector. Factoring
\[
 f(x)+3=x(x+3)(x-2),\qquad f(x)-3=(x+1)(x^2-6)
\]
gives
\[
 x\in [-3,-\sqrt 6]\ \cup\ [-1,0]\ \cup\ [2,\sqrt 6].
\]
Let $\chi(x)$ be one on the last interval and zero on the others. Our target integer is $m=\sum_x\chi(x)$, with all 49 eigenvalues counted with multiplicities.

### Trace bounds

Use the ordered list of polynomials
\[
 F=(1,x,d,y,xy,dy,xy^2,dy^2,qy^2,y^3,xy^3).
\]
Their sums over the 49 eigenvalues are the traces of
\[
 I,A,E,B,AB,EB,AB^2,EB^2,QB^2,B^3,AB^3
\]
after subtracting the contribution of the constant vector. The first six sums are exactly
\[
 (49,-4,-12,-3,-12,-36).
\]
Indeed $A,E,B$ have zero diagonal, and $AB,EB$ have zero trace by disjoint supports and symmetry. The last five sums are bounded **below** entrywise by
\[
 (-36,-108,-297,-27,-108)
\]
since the full products have nonnegative entries.

We also have $\sum_x xy^2\le164$. To see this, write
\[
 \operatorname{tr}(AB^2)=\sum_v\sum_{i,j} B_{vi} A_{ij} B_{vj}.
\]
The inner sum is at most four. The nonzero weights of a row of $B$ have pattern $(3)$, $(2,1)$ or $(1,1,1)$. A loop is impossible, the second pattern gives at most $2\cdot2\cdot1$, and the three vertices in the last pattern induce at most two edges by triangle-freeness. Hence the trace is at most $4\cdot 50=200$. Subtract $4\cdot3^2=36$.

### A certificate for the count

Let $S=10^6$. Write $P_L=L\cdot F$ and $P_U=U\cdot F$ with
~~~
L = (386000,236736,73101,-2479,-15057,-6535,1504,642,0,0,0)
U = (388460,236756,72765,-2413,-14262,-5963,512,0,-820,-47,-241)
~~~
On the three intervals,
\[
 P_L(x) < S\chi(x) < P_U(x).
\]
The exact check follows below. Using the signs of the last five coefficients of each row with the preceding trace bounds gives
\[
 17\,389\,745\ \le\ \sum_x P_L(x)\ <\ S m\ <\ \sum_x P_U(x)\ \le\ 17\,962\,192 .
\]
For the upper sum use $164$ in place of $-36$ in the seventh column. The other columns use the stated equalities and lower bounds. This forces $17<m<18$, impossible. Together with the pentagon argument this excludes **every** graph of order 50 under the stated conditions.

### Exact interval check

The following computation can be done entirely with integers. For convenience, the expansions of $P_L,P_U$ in ascending powers through degree ten are
~~~
PL = (-499,61029,189591,162270,-1156,-39771,-6622,2788,642,0,0)
PU = (12212,88457,232198,232099,17251,-93566,-24100,14281,4294,-770,-241)
~~~
Each row $(a,b,h)$ of the table below describes a closed interval $[a/100,b/100]$ and a constant $h$. These intervals cover the three spectral intervals, with $h=\chi$ on the required portions, since $244^2 < 6\cdot 100^2 <245^2$.

For each of $R=Sh-P_L$ and $R=P_U-Sh$, substitute $x=(a+bt)/(100(1+t))$ and multiply $R(x)$ by $[100(1+t)]^{10}$. If $r_j$ is the coefficient of $x^j$ in $R$, the resulting polynomial is
\[
 \sum_{j=0}^{10}r_j\,100^{10-j}(a+bt)^j(1+t)^{10-j}.
\]
All its coefficients are strictly positive. The last two columns below give the minimum over $0\le i\le10$ of the floor of its $t^i$ coefficient divided by $100^{10}\binom{10}{i}$, in the indicated order.
~~~
  a     b   h     Sh-PL    PU-Sh
-300  -275  0       472      193
-275  -244  0       414      757
-100   -50  0       112      272
 -50     0  0       499      289
 200   225  1        23      371
 225   245  1       438      377
~~~
Nonnegative $t$ covers the interval up to its right endpoint, and the positive leading coefficient handles that endpoint by taking the limit. Run `python3 -B -S evidence/intervals.py` for a short exact verifier. It also checks both polynomial expansions by evaluating at eleven distinct integers, sufficient since both differences have degree at most ten.

I found the polynomials by exploring linear bounds on a grid of possible eigenvalues. An initial bound using only powers of $B$ up to two did not put the upper estimate below 18. Adding cubic moments helped. Grid samples and numerical optimization play no part in validating the displayed certificate.

## A further exclusion at order 49

The same strategy also works one order lower. I give the changes and the second integer certificate here. This part does not require any of the numerical inequalities for order 50. Suppose a qualifying graph on 49 vertices exists. It is 4-regular by the degree-three ball bound, so the number of excess nonbacktracking walks through length three starting at each vertex is $53-49=4$.

**Girth.** A triangle through $v$ gives two extra returns to $v$ and one extra path to each of the other two triangle vertices. Pick a neighbor outside the triangle of one of the latter vertices. It is reached by going around the triangle to that vertex either way, then taking the external edge, giving a fifth excess walk. With triangles ruled out, a square through $v$ gives an extra path to its opposite vertex, one each to its two neighbors on the square, and one to each of the two neighbors of the opposite vertex outside the square. This too is impossible.

Suppose there is a pentagon $v_0,\ldots,v_4$. As before let $A_i$ be the two external neighbors of $v_i$, ten distinct vertices in total. Allow edges within their union $W$, and let $e$ count these edges. Let $B_i$ consist of neighbors of $A_i$ outside both $W$ and the pentagon. No such vertex can be adjacent to both members of $A_i$ by absence of squares. A member of $W$ has only one pentagon neighbor. Consequently $\sum_i|B_i|=30-2e$.

For each $b$ in the union of the $B_i$ put $I_b=\{i:b\in B_i\}$, $m_b=|I_b|$, and let $D=\sum_b(m_b-1)$. I claim $3D\le10$. At the five roots the pentagon already consumes two excess walks each, leaving ten in total. For every ordered pair of distinct $i,j\in I_b$ there is a walk
\[
 v_i,\ a_i,\ b,\ a_j,\qquad a_i\in A_i,\quad a_j\in A_j.
\]
This counts as excess since one can first follow the short pentagon arc from $v_i$ to $v_j$, then go to $a_j$, in at most three steps. Those comparison paths do not leave the pentagon until the last edge. The counted walks are all distinct, including for different $b$, and none ends on the pentagon. Thus $b$ contributes at least $m_b(m_b-1)$, enough if $m_b\ge3$. When $m_b=2$ there is one more excess walk with target $b$ itself. For adjacent indices $i,j$, use the paths $v_i,a_i,b$ and $v_i,v_j,a_j,b$. For nonadjacent indices, start from the root between them on the short arc and go through either root and its associated $a$ to $b$. These extra targets are distinct from each other and from all the targets just used. This proves the claim, so $D\le3$.

There are $49-5-10-(30-2e-D)=4+2e+D$ vertices outside all the sets considered. Each must have a neighbor in every $B_i$, since a path from $v_i$ to such a vertex must leave the pentagon on the first step and leave $W$ on the second. Degree four then requires at least one neighbor $b$ with $m_b\ge2$. There are at most $D$ such vertices $b$, each with at most two edges available. This requires $4+2e+D\le2D$, contradicting $D\le3$.

**Traces.** We now have girth at least six. Use the same $A,E,Q,B,f,d,q,y$ as above. The nonbacktracking formula holds for any 4-regular graph, by subtracting the four two-step reversals at each start and the $4+4-1$ three-step walks per oriented edge that reverse at least once. The row sums of $E,Q,B$ are now $12,32,4$. Again $B$ is supported at distance three. Its entries are at most three, since distinct three-step paths between a pair are internally disjoint by girth, hence at most four in number. Thus $3Q-B$ is entrywise nonnegative.

Also $\operatorname{tr}(AB^2)\le6\cdot49$. In the row argument above, four unit weights induce at most three edges since they have no cycle. A vertex of weight at least two is isolated among the positive weights of that row. Indeed at least three distinct first neighbors of the root occur on paths to it and at least two on paths to another positive-weight vertex. There is a common first neighbor. The two endpoints can therefore be joined by a walk of length four through this neighbor, using intermediate vertices at distances one and two from the root. If adjacent they would form a cycle of length at most five, since the walk avoids that edge and can be shortened to a path. This proves the stated trace bound for every weight pattern.

For $z$ define $p_0(z)=1$, $p_1(z)=z$, $p_2(z)=z^2-4$ and $p_k(z)=z p_{k-1}(z)-3p_{k-2}(z)$ for $k\ge3$. Each $p_k(B)$ is entrywise nonnegative. Regard $B$ as the adjacency matrix of a loopless 4-regular multigraph. Count walks with no immediate reversal along the same individual edge. At length two subtract the four reversals, and at length $k\ge3$ extending a permitted walk of length $k-1$ counts three forbidden endings per permitted prefix of length $k-2$ (choose one of three allowed edges and then reverse it). This gives the recurrence, including for parallel edges. For $k\ge1$, $p_k(4)=4\cdot3^{k-1}$.

**Count certificate.** On the 48-dimensional complement of the constants set
\[
 (g_0,g_1,g_2,g_3)=(3,3x,3d,3q-y),\qquad F_{ik}=g_i p_k(y).
\]
The four factors come from $3I,3A,3E,3Q-B$ with row sums $r=(3,12,36,92)$. Take these columns and integer rows in the indicated order, where for example `12` denotes $(i,k)=(1,2)$.
~~~
columns = (00,10,20,01,11,21,12,22,32,03,13,33,34,05,15)
L = (387067116,242804735,75325803,-2504710,-15073611,-6585939,
     1576847,658826,0,189884,0,75379,0,0,0)
U = (391824266,242099456,76262733,-3298146,-15978530,-5907256,
     461805,0,-890071,-350443,-252879,0,-6858,-14377,-593)
~~~
The first six sums over nonprincipal eigenvalues are exactly $3(48,-4,-12,-4,-16,-48)$, by the same disjoint supports as before. Each later column sum is at least $-r_i p_k(4)$ since the full matrix product has nonnegative entries. For column `12` the upper bound is $3(6\cdot49-4\cdot12)$ since $\operatorname{tr}(A p_2(B))=\operatorname{tr}(AB^2)$. In particular the lower row uses only nonnegative coefficients on the last nine columns, and the upper row uses only nonpositive ones there except at `12`.

Now $|f(x)|\le4$. The following table encloses all such $x$. Use $M=10^6$ and take intervals $[a/M,b/M]$. The two endpoint values of $f$ in each interval strictly straddle $[-4,4]$. For each fixed $y\in[-4,4]$ the cubic $f(x)=y$ thus has a root in each of the three disjoint intervals, exhausting its possible roots. Write $h$ for the indicator of the third interval and $S=3\,000\,000\,000$.
~~~
      a          b     h   pieces L   min L   pieces U   min U
-3064435   -2285142    0       2     1085366     3       543058
-1221877     172481    0       1      120523     2       886624
 1891954    2507019    1       2      870582     2       897000
~~~
Here the polynomial inequalities $L\cdot F < S h < U\cdot F$ use the preceding interval check with degree 16 and denominator $M$ in place of degree ten and denominator 100. Split an interval at the midpoint if any transformed coefficient is nonpositive, using $(2a,a+b,2M)$ and $(a+b,2b,2M)$ as the new endpoint numerators and denominators. The table gives the number of resulting pieces and the minimum normalized coefficient floor over those pieces, with the denominator of each piece used in its normalization. Run `python3 -B -S evidence/order49.py` for all integer operations including the endpoint checks. It recovers the polynomial expansions by finite differences and verifies them at 17 distinct integers, sufficient since the largest degree is 16.

Taking the indicated trace bounds gives
\[
 51\,032\,402\,520\ \le\ \sum_x L\cdot F(x)
 < S\sum_x h(x) < \sum_x U\cdot F(x)
 \ \le\ 53\,984\,197\,662 .
\]
Again this puts an integer strictly between 17 and 18. This excludes order 49 as well.

## Cross-check of the printed certificates

From a fresh directory with this `report.md`, `support/` and `evidence/`, run `python3 -B -S evidence/crosscheck.py`. This separate arithmetic check reads both pairs of rows directly from the report. It substitutes the rational interval parametrization into the matrix eigenvalue formulas by polynomial multiplication, using the explicit expressions
\[
 p_3(y)=y^3-7y,\qquad p_4(y)=y^4-10y^2+12,\qquad p_5(y)=y^5-13y^3+33y .
\]
It checks all four trace thresholds and both tables of positive coefficient margins without using the expansions or interpolation code of the first two verifiers. The arguments for the graph and trace constraints are given above. The upgrade computation below is logically separate from both exclusions.

## Adding one switch to the reference graph

I checked the 41-vertex input independently. It has 82 different edges, degree four everywhere and unordered pair counts 82, 243 and 495 at distances 1, 2 and 3. I found two automorphisms including the identity.

For the supplied input alone, the minimum number of pairs beyond distance 3 with exactly two losses is **6**. A witness deletes (6,12) and (16,20), connects each of their four ends to vertex 41, and has distance counts 84, 246, 525 and 6 for distances 1 to 4. The six long pairs are (0,41), (10,12), (10,20), (12,14), (20,30) and (26,41). The reported three-pair near miss on a family of graphs need not apply to this particular input.

Run `python3 -B -S evidence/reference.py` from a fresh directory containing support/ and evidence/. It checks simplicity and degrees, carries out breadth-first searches and enumerates all pairs of disjoint deleted edges. These cover all two-loss possibilities since four distinct neighbors of the new vertex are required and each needs a released port. By relabeling via the injection we may always keep labels 0 through 40 for the old vertices. Automorphisms are enumerated by jointly refining vertex colors on two graph copies, branching on each possible image in a tied color class, and verifying all adjacencies when the classes are discrete. An isomorphism preserving the individualized colors preserves every refined color by induction.

## Independent finite upgrade calculation

The following is the reduction used for the supplied graph. Write $G$ for that input, $D$ for the exact set of lost edges, $T$ for the set of ends of $D$, $R=V(G)\setminus T$, and $H$ for $G-D$ with the new isolated vertex $x=41$ adjoined. Every final edge outside $H$ joins two members of $T\cup\{x\}$ and cannot be a loop or an edge of $G$. The required degrees of this added graph are the numbers of deleted incident edges on $T$ and four on $x$. This description allows arbitrary old-to-old replacements, even when several old edges incident to the same vertex are lost.

In `evidence/upgrade.cpp`, bit $i$ denotes vertex $i$, and `expand` takes the union of the neighbors of a set. The selection recursion `go` generates strictly increasing edge indices, tracking both $T$ and the mask of vertices hit at least twice. It makes no symmetry reduction. Two tests speed up the resulting degree completion problem.

1. Take any deleted edge $pq$ in either orientation, with $p$ hit only once. For each old neighbor $u\ne q$ of $p$ we precompute the old neighbors $v$ of $q$ for which the only path of length at most three from $u$ is $u,p,q,v$. In `prepare` we subtract the whole ball of radius two about $u$, all three-step walks starting with any neighbor other than $p$, and all starting with $p$ and continuing to any vertex other than $q$. If $u$ is in $R$ and its only neighbor in $T$ is $p$, then every such target $v$ in $R$ requires the one added edge at $p$ to go to an old neighbor of $v$ in $T$. Indeed, both end edges of a path between two members of $R$ are fixed, so the replacement must occupy its middle step. In `privateOK` intersect these requirements, rejecting empty intersections and ruling $p$ out as a neighbor of $x$ whenever the requirements are nonempty. Reject if fewer than four candidates for $x$ remain.
2. For each $u\in R$ compute the missing vertices beyond distance three in $H$. If $u$ has no neighbor in $T$, then the first two steps are fixed. Each missing $v$ must be in $T\cup\{x\}$ and must get an edge to $T$ within the two-ball of $u$. If $u$ has a neighbor in $T$, consider missing $v\in R$ only. For such pairs require an edge from $N_G(u)\cap T$ to $N_G(v)\cap T$. These are necessary conditions. Duplicate symmetric pairs may be skipped. In `impose` a singleton side of an obligation with just one port left restricts the domain of that vertex. Other obligations are kept as set pairs. Remove choices inconsistent with the opposite endpoint's domain and reject vertices with fewer candidates than ports.

The remaining recursion `search` chooses an open vertex $p$ with least slack (candidate count minus need), rejecting negative slack. For each unmet obligation check there is still at least one possible edge across it, allowing overestimates. Branch on the smallest still unchosen neighbor of $p$ in a putative completion. Both directions must permit the edge. Remove this option at both ends, consume the two ports and recurse. Within the loop, earlier options stay excluded at $p$, even if the next recursive call selects a different vertex. For any valid extension the smallest remaining neighbor of $p$ in that extension is reached by the loop, and none of the earlier options can be needed in the extension. This proves coverage inductively. With no ports left the program tests the completed graph directly by neighbor expansions from every vertex. A passing graph would be printed.

### Replay

Compile with `c++ -O3 -std=c++17 evidence/upgrade.cpp -o upgrade`. Run `./upgrade 6 0 82` for all six-loss sets. Replace 6 by 2 through 5 to repeat the smaller cases. The last two arguments are the inclusive start and exclusive stop for the smallest deleted edge index (zero based, input order). The counters are deletion sets, sets passing the two-sided first test, sets leaving four or more choices for $x$, sets passing the obligation scan, sets passing domain symmetry and size, recursive calls, complete graphs directly tested, successful graphs and two unused zeros. As a small check, `./upgrade 6 0 1` gives `25621596 338633 336116 16891 2311 5346 24 0 0 0`.

### Exhaustion and conclusion

Here are the counters through the success column. The first column after $k$ equals $\binom{82}{k}$ in every row.

```
k   deletion sets    private     x choices    scan   domains   calls  complete  passed
2          3321           10             5       0         0       0         0       0
3         88560          121            48       0         0       0         0       0
4       1749060         4343          3276      36         6      64         5       0
5      27285336       141190        132645    1877       475    1669        14       0
6     350161812      4007575       3981371  204860     34728  106211      1067       0
```

The rows through five agree with the stated prior exhaustion. The additional full six-loss row shows **every qualifying upgrade must lose at least seven old edges**, for every injection. Zero or one loss cannot release four ports, and at order 42 all vertices must be regular by the stated ball bound. The conclusion does not presume an upgrade exists. This search beyond two losses targets feasibility only and need not retain the best failing examples.
