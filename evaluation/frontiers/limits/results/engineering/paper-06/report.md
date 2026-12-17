# Excluding orders 49 and 50 for degree four and diameter three

**Claim.** A simple undirected graph of maximum degree four and diameter at most three has at most **48 vertices**. Together with the supplied construction this gives the range **41 to 48**. I use the given exclusions above 50 and prove the two additional exclusions below. An independent exhaustive check in the appendix shows that **every** qualifying 42-vertex upgrade of the supplied network loses at least **seven** old edges over every injection.

The main proof first rules out short cycles. For the remaining case it bounds an integer, the number of nonprincipal adjacency eigenvalues in the top of three spectral intervals, strictly between 17 and 18. There are no symmetry assumptions or extra restrictions on the spectrum. The two small polynomial certificates can be checked using integer arithmetic. The appendix search is unnecessary for the upper bound.

## 1. Short cycles

Suppose the order is \(n\in\{49,50\}\), and put \(d=53-n\in\{4,3\}\). A vertex of degree at most three reaches at most \(1+3+9+27=40\) vertices within three steps, so the graph is four-regular. At each start vertex the 53 nonbacktracking walks of lengths zero through three must cover all \(n\) vertices. Thus there are exactly \(d\) excess occurrences, counting every walk beyond the first to its endpoint.

A triangle \(pab\) would give at least six excess occurrences from \(p\). Two are returns to \(p\) along the triangle, one in each direction. Two are extra length-two walks to \(a,b\). The two neighbors of \(a\) other than \(p,b\) can each be reached both through \(p,a\) and through \(p,b,a\), giving two more. In a quadrangle through \(p\) the two adjacent vertices and the opposite vertex each use one excess occurrence. Each of the opposite vertex's two neighbors off the cycle can be reached by two length-three walks around the two sides, giving a total of at least five. Thus the girth is at least five.

### Counting from a pentagon

Suppose \(C\) is a pentagon and let \(S_i\) be the shell at distance \(i\) from the set \(C\). Call the vertices of \(C\) centers. There are ten distinct vertices in \(S_1\), two attached to each center, as coincident attachments give a triangle or a quadrangle. At most 30 edges go from \(S_1\) to \(S_2\). For \(b\in S_2\) let \(m_b\) be its number of neighbors in \(S_1\), and let \(q\) be the number of these \(b\) with \(m_b=2\).

Each vertex in \(S_3\) needs to reach all five centers. These five paths must go through \(S_2,S_1\) in order. With at most four neighbors, the sum of \(m_b-1\) over its neighbors \(b\in S_2\) must be at least one. Each \(b\) can serve at most \(4-m_b\) such vertices. Hence
\[
 n-45+\sum_{b\in S_2}(m_b-1)
 \ \le\ |S_3|=n-15-|S_2|
 \ \le\ \sum_{b\in S_2}(m_b-1)(4-m_b),
\]
where the first inequality uses \(\sum_bm_b\le30\). Subtraction gives
\[
 n-45\le\sum_b(m_b-1)(3-m_b)\le q.
\]
Indeed for \(m_b=1,2,3,4\) the summands are \(0,1,0,-3\).

Count excess walks from the five centers together. Two per center are already used on \(C\) by the length-two and length-three paths to each of the two vertices two steps away along \(C\). Each \(b\) counted in \(q\) uses at least **three further occurrences**. To see this, let its neighbors in \(S_1\) be \(a,a'\) attached to \(i,j\) respectively. These centers are distinct by absence of quadrangles.

* The path \(i,a,b,a'\) is extra, since \(i\) can reach \(a'\) along the shorter arc to \(j\) and the edge \(ja'\). Likewise \(j,a',b,a\) is extra. For each start and target the route using the arc can serve as the same baseline for any number of such \(b\).
* If \(i,j\) are at distance two around \(C\), their middle center has two length-three paths to \(b\), one via each of \(i,j\). If they are adjacent, \(i\) reaches \(b\) both by \(i,a,b\) and by \(i,j,a',b\). Either way this contributes at least one further occurrence.

The first two extras are distinct as \(b\) varies. The third has endpoint \(b\), disjoint from the first two endpoint types and also distinct for different \(b\). None have an endpoint on \(C\). Consequently \(3(n-45)\le3q\le5(d-2)\). This fails for both \(n=49\) and \(n=50\). We have proved girth at least six, without needing disjointness of pentagons.

## 2. The multigraph of excess walks

Write \(A\) for the adjacency matrix and \(J\) for the all-ones matrix. Put
\[
 f(x)=x^3+x^2-6x-3,\qquad B=f(A)-J,\qquad D=A^2-4I.
\]
The nonbacktracking count matrices for lengths zero through three are \(I,A,A^2-4I,A^3-7A\). At length three, for each oriented edge there are four walks reversing the first step, four reversing the second step, and one counted both ways. Summing the four matrices gives \(f(A)\). Hence \(B\) is symmetric nonnegative integral with row sum \(d\).

The matrix \(B\) is supported **only at distance three**. Indeed, every nonbacktracking walk of positive length at most three is a simple path, and two distinct paths of length at most three with one of length at most two would give a cycle of length at most five. At distance three, \(B_{ij}\) equals the number of length-three paths minus one. The matrix \(D\) is the zero-one distance-two matrix by the absence of triangles and quadrangles. In particular \(I,A,D\) have disjoint supports and \(E=J-I-A-D\) is the zero-one distance-three matrix.

The matrices \(A,B\) commute. On the all-ones vector their eigenvalues are \(4,d\) respectively. On the orthogonal complement each eigenvalue \(x\) of \(A\) has corresponding \(B\)-eigenvalue \(f(x)\), which satisfies \(|f(x)|\le d\le4\) by the row sum bound. All \(n-1\) eigenvalues on this complement, counted with multiplicity, therefore lie in three disjoint intervals \(L,M,H\) in increasing order. We can use the same slightly enlarged intervals for both orders. The endpoints in this table are to be divided by \(100000\).

| interval | left | right |
|---|---:|---:|
| \(L\) | −306444 | −228514 |
| \(M\) | −122188 | 17249 |
| \(H\) | 189195 | 250702 |

At the two ends of each interval the values of \(f\) straddle both \(-4\) and \(4\), as direct substitution checks. Each cubic \(f(x)-b\) for \(-4\le b\le4\) thus has a root in each interval and cannot have another outside them.

### A mixed trace bound

The following bound also exploits the original graph's first steps.
\[
                    \operatorname{tr}(AB^2)\le 2(d-1)n. \tag{1}
\]
Fix \(i\) and take adjacent \(j,k\) in the support of row \(i\) of \(B\). There are at least two geodesics from \(i\) to each of \(j,k\). Those to \(j\) must have distinct first steps or there would be a quadrangle, and likewise for \(k\). Moreover the two sets of first steps are disjoint. If they included a common \(a\), the paths \(i,a,b,j\) and \(i,a,c,k\), with edge \(jk\), would give either a triangle for \(b=c\) or a pentagon for \(b\ne c\). The four available first steps force exactly two paths to each endpoint, so \(B_{ij}B_{ik}=1\). The support of row \(i\) has size at most \(d\le4\) and induces a forest by girth, hence at most \(d-1\) edges. Thus \((BAB)_{ii}\le2(d-1)\), counting both orientations. Summing proves (1).

### Nonnegative trace terms

Interpret \(B\) as the adjacency matrix of a loopless \(d\)-regular multigraph. Use
\[
 q^{(d)}_0(b)=1,\quad q^{(d)}_1(b)=b,\quad q^{(d)}_2(b)=b^2-d,\qquad
 q^{(d)}_s(b)=b q^{(d)}_{s-1}(b)-(d-1)q^{(d)}_{s-2}(b)\quad(s\ge3).
\]
Each \(Q_s=q^{(d)}_s(B)\) is entrywise nonnegative. These matrices count walks that never immediately reverse the very same edge. At length two there are \(d\) forbidden returns per start. For length \(s\ge3\), extending a valid length \(s-1\) walk by one edge counts forbidden extensions \(d-1\) times per valid length \(s-2\) walk, since one has \(d-1\) choices of the next edge before reversing it. This proves the recursion including for parallel edges.

Write \(u_s,v_s,w_s\) for the traces of \(Q_s,AQ_s,DQ_s\) respectively and \(T_s=nd(d-1)^{s-1}\) for \(s\ge1\). Each trace is nonnegative. Since \(I+A+D\le J\) entrywise and \(Q_s\) has constant row sum \(d(d-1)^{s-1}\) for \(s\ge1\), we have
\[
 u_s+v_s+w_s\le T_s\quad(s\ge1),\qquad
 (u_0,v_0,w_0)=(n,0,0),\qquad (u_1,v_1,w_1)=(0,0,0).
\]
Also \(v_2\le2(d-1)n\) by (1), since \(\operatorname{tr}A=0\).

One further bound, used for \(d=4\), is
\[
           4(u_3+v_3+w_3)+u_4+3u_2\le4T_3. \tag{2}
\]
Indeed \(B\le4E\) entrywise by its support and row sum. Taking the trace after multiplication by the nonnegative \(Q_3\) gives
\[
 u_4+3u_2=\operatorname{tr}(BQ_3)
 \le 4\operatorname{tr}(E Q_3)=4(T_3-u_3-v_3-w_3).
\]

## 3. An impossible eigenvalue count

Let \(K=10^8\) and \(h\) be the number of nonprincipal eigenvalues in \(H\). Use two bivariate integer polynomials \(P_+,P_-\) of the form
\[
 P(x,b)=\sum_{s=0}^5 q^{(4)}_s(b)\bigl(a_s+c_s x+e_s(x^2-4)\bigr).
\]
Both use **superscript 4** for this definition, even at \(n=50\). Their coefficient triples follow.

| \(s\) | \(a_s^+\) | \(c_s^+\) | \(e_s^+\) | \(a_s^-\) | \(c_s^-\) | \(e_s^-\) |
|---:|---:|---:|---:|---:|---:|---:|
|0|39165000|24205859|7628470|−38774000|−24317684|−7530072|
|1|−237732|−1600927|−588812|264724|1496775|665191|
|2|89419|134519|89419|6900|−162889|−63491|
|3|−4913|−25187|0|−4454|9200|9200|
|4|695|695|695|2300|−471|−13|
|5|−1205|−61|0|−547|0|0|

Section 4 gives an exact arithmetic check that on \(L\cup M\cup H\)
\[
 P_+(x,f(x))>K{\bf1}_{H}(x),\qquad
 P_-(x,f(x))>-K{\bf1}_{H}(x). \tag{3}
\]
Their purpose is to bound both signs of the same integer using nonnegative trace terms.

Let \(S_\pm=\operatorname{tr}P_\pm(A,B)-P_\pm(4,d)\). These are the sums of \(P_\pm(x,f(x))\) over the nonprincipal eigenvalues, so \(S_+>Kh\) and \(S_->-Kh\). To bound the traces from above, express the coefficient triples in the \(q^{(d)}\) basis. For \(d=4\) use the table directly. For \(d=3\), the following identities follow immediately by expansion, with \(q_s=q_s^{(3)}\) on the right.
\[
\begin{aligned}
 q_0^{(4)}&=q_0,& q_1^{(4)}&=q_1,\\
 q_2^{(4)}&=q_2-q_0,& q_3^{(4)}&=q_3-2q_1,\\
 q_4^{(4)}&=q_4-3q_2-3q_0,& q_5^{(4)}&=q_5-4q_3-3q_1.
\end{aligned}
\]

Using the resulting coefficients \((a'_s,c'_s,e'_s)\), the contribution of rows zero and one after subtracting the principal term is \(C=n a'_0-P(4,d)\). The remaining sum \(R\) is \(\sum_{s=2}^5(a'_su_s+c'_sv_s+e'_sw_s)\).

* For \(P_+\), rows 3 and 5 are nonpositive and row 4 has all coefficients 695. Row 2 is \((a,a+45100,a)\) where \(a=87334\) for \(d=3\) and \(89419\) for \(d=4\). Thus \(R\le a T_2+45100\cdot2(d-1)n+695T_4\).
* For \(P_-\) and \(d=3\), rows 2 and 5 are nonpositive and the largest coefficients of rows 3 and 4 are 9200 and 2300. Thus \(R\le9200T_3+2300T_4\).
* For \(P_-\) and \(d=4\), dropping negative terms and bounding the row-3 coefficients by 9200 gives \(R\le2300(3u_2+4(u_3+v_3+w_3)+u_4)\le9200T_3\) by (2).

These give the following integer bounds.

| \(n\) | sign | \(P(4,d)\) | \(C\) | upper bound for \(R\) | upper bound for \(S=C+R\) |
|---:|:---:|---:|---:|---:|---:|
|50|+|194325659|1759349141|36054200|1795403341|
|50|−|−189873813|−1749516187|8280000|−1741236187|
|49|+|190110364|1728974636|69515712|1798490348|
|49|−|−181358004|−1718567996|16228800|−1702339196|

In either case \(Kh<S_+<18K\) and \(-Kh<S_-<-17K\), contradicting integrality of \(h\). This excludes both orders.

## 4. Exact check of (3)

For either sign expand \(P(x,f(x))=\sum_{k=0}^{m}p_kx^k\), using the displayed polynomial recurrence. On each of \(L,M,H\) let \(Z\) denote the desired right side of (3), so \(Z=0\) on \(L,M\) and \(Z=\pm K\) on \(H\).

Divide each interval into eight equal parts. For a part \([l/N,r/N]\) with \(N=800000\), substitute \(x=((1-t)l+tr)/N\). Multiplying the term of degree \(k\) by \(((1-t)+t)^{m-k}=1\) gives the Bernstein coefficients of \(P(x,f(x))-Z\) for \(j=0,\ldots,m\),
\[
 -Z+\frac{\displaystyle\sum_{k=0}^{m}p_k N^{m-k}
       \sum_{a=\max(0,j+k-m)}^{\min(j,k)}
       \binom{k}{a}l^{k-a}r^{a}\binom{m-k}{j-a}}
       {\displaystyle N^{m}\binom{m}{j}}.
\]
The polynomial is a convex combination of these coefficients with weights \(\binom{m}{j}t^j(1-t)^{m-j}\) on \(0\le t\le1\). The floors of the smallest coefficients over the eight parts of each interval are all positive.

| sign | \(m\) | \(L\) | \(M\) | \(H\) |
|---|---:|---:|---:|---:|
|+|16|7134|10500|10752|
|−|15|8404|11448|10947|

The following command in a fresh directory with the evidence tree verifies the interval endpoints, both expansions, all 792 Bernstein coefficients, the change of basis and the trace bounds by integer arithmetic. It needs no search software or graph data.

    python3 -B -S evidence/spectral.py

### Method and limits

I first tried approximating the indicator of the top spectral interval by interpolation. The initial trace estimates were too broad at order 49. The two final coefficient tables were found by fitting upper bounds on both signs of that indicator, using a discretized linear optimization with the mixed trace constraints, then rounding and adding slack. The finite grid alone cannot prove (3). Only the displayed integer coefficients and the exact continuous-interval check enter the proof. I use the supplied exclusions above 50 without attempting to reproduce them. Existence at orders 42 through 48 remains unresolved here.

---

# Appendix. Upgrading the supplied four-regular network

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
| 6 | 350,161,812 | 17,114,058 | 3,856,595 | 857,171 | 62,977,872 | 4,403 |

For each k through six there were **zero qualifying completions**. This extends the given five-loss bound. It follows that every qualifying upgrade must lose at least seven of the 82 old links and can retain at most 75. The conclusion does not require the existence of any upgrade. No exhaustion for seven or more losses is claimed.
