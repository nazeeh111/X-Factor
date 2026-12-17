# Excluding a dense layer of a long snake in the binary 9-cube

All lengths count edges. A linear forest is a disjoint union of paths, with isolated vertices allowed. A small component has one or two vertices. Number the coordinates and the binary labels from zero. The arguments below use integer inequalities, together with the finite computations in this directory.

## Reduction and scope

Let a path in the binary 9-cube be induced, so that its vertices are distinct and two of them are adjacent exactly when they are consecutive. Cutting on one coordinate produces two induced 8-cube linear forests, each consisting of runs of the path. An internal one-vertex run would immediately undo a crossing. An internal two-vertex run would have its two opposite ends adjacent across the cut, giving a chord. Hence the two layers together have at most two small components. All these statements remain true after taking a prefix.

Take a prefix of 222 edges. Choose a least-used coordinate \(x\), of multiplicity \(k\le24\), and its larger layer \(S\), of size \(v\ge112\). With \(E\) edges and \(p\) global endpoints in this layer, summing degrees there gives

\[
2E+k=2v-p,\qquad g=v-E=\frac{k+p}{2}\le13.
\]

The earlier finite exclusions bound \(E\) by [99 on 113 vertices](../cube223/REPORT.md), [100 on 114](../cube225/README.md) and [101 on at least 115](../cube/README.md). Their hypotheses hold for the path runs. This leaves \(v=112\).

The new search tests whether an 8-layer of size 112 with \(E\ge99\) and at most two small components can occur at a **least-used coordinate** of such a path. It uses the path outside the fixed layer. In particular the 112-vertex, 104-edge [product](../cube223/README.md) shows why a standalone local edge bound would be false.

Two sections cover the 112-vertex calculation. The larger-side section also tests 111-vertex layers with \(E\ge98\) when their inner least split has a side of size at least 57. This extra result by itself leaves 56 + 55 open. At each tested size the program checks length floors of 220, 221 and 222 in that order. If a necessary condition fails at an earlier floor, the same path cannot exist at a higher floor.

## Two nested cuts

Choose a least-used direction \(y\) among the eight directions of \(S\). Write \(A,B\) for the two sets of 7-bit labels, with sizes \(a\ge b\), edge counts \(e,f\), and \(t=|A\cap B|\). Write \(C,D\) for the corresponding sets of labels opposite them across \(x\), so the other 8-layer \(T\) has parts \(C,D\). Denote direction counts of \(A\) by \(a_i\). The inner width \(t\) has no prescribed ordering against the outer width \(k\).

Acyclicity gives \(8t\le E\le111\). Thus \(0\le t\le13\) and

\[
 e+f+t\ge v-13,\qquad e+f\ge7t,\qquad
 f\le b-\max(1,\lceil t/2\rceil),\qquad
 \sum_i (t-a_i)_+\le f.
\]

The last two use the degree sum in \(B\) and the seven individual direction floors. Exhaustion of the 4-cube gives a maximum of eight vertices in an induced linear forest. Partitioning into parallel 4-faces therefore gives \(a\le64\).

On a 56 + 56 split take \(e\ge f\), and in an edge tie take \(A\) with fewer unused directions, allowing equality. The two total inequalities imply \(e\ge44\). If \(B\) has zero edges along some direction, at most eight pairs in that direction lie entirely outside \(B\). At most \(t\) edges of \(A\) over all directions meet the crossing labels. Thus, for a tie at \(t>0\), if \(A\) has \(z\) zero counts then at least \(z\) directions have \(a_i\ge t\) and the smallest \(z\) of those counts must satisfy \(\sum (a_i-8)_+\le t\). Failure lowers the opposite edge cap to \(e-1\). The solver uses this cut only on the balanced 112-vertex section.

On a split with \(a\ge57\), the same first-layer generation serves 111 and 112. In the necessary scalar inequalities a solution at 111 gives one at 112 by replacing \(b,f\) with \(b+1,f+1\). No actual vertex needs to be inserted. All screens involving just \(A,t\) are unaffected. The search then uses the actual requested sizes.

## Constructing the first layer

[small.hpp](small.hpp) follows the [113-vertex construction](../cube223/REPORT.md) and extends it to the balanced split. Every 4-cube mask is checked for degree at most two and for acyclicity by stripping paths from their endpoints. All compatible ordered pairs yield the 5-cube lists. To obtain 6-cube sizes 29 through 32, one 5-face has size at least 15 and its partner at least 13. To obtain size 28 the possibilities are 14 + 14, 15 + 13 and 16 + 12. The program generates the extra size-12 list from the same 4-cube check. It reduces only the leading 5-face by symmetry in each 6-cube join. A common coordinate permutation and translation can always be applied to both faces. The second list keeps every orientation. Every joined graph is checked again.

To construct \(A\), split it on a least-used direction of width \(u\) into a larger 6-face \(L\) and its partner \(R\). For \(a\ge57\) the larger side has at least 29 vertices. At \(a=56\) the only additional possibility is 28 + 28. Put the higher-edge side first in that tie. Then

\[
 2e(L)\ge \max(44-u,6u)\ge38.
\]

This justifies keeping the size-28 catalogue down to 19 edges. When size 28 occurs as the opposite side, the larger of 18 and the catalogue maximum is an upper bound. Other sizes below 29 can use the vertex count minus one.

### Complement bounds

In any least-direction split of width \(t\), let the first side have deficit \(h\) below half its cube, and let \(s\) be its edge count in any \(r\) other directions. In those directions \(s+rh\) parallel pairs miss it entirely. At most \(t\) edges of the opposite side can meet the crossing labels. Thus

\[
 (r-1)t\le2s+rh.
\]

For \(r=3,4\), direct maximization over all submasks on an \(r\)-cube verifies that a linear forest disjoint from a linear forest \(P\) has at most \(2e(P)+2(2^{r-1}-|P|)\) edges. Summing over parallel faces gives \((r-1)t\le3s+2h\). Both bounds apply first to the weakest directions in \(L\), then to those in \(A\). The program also uses the exact disjoint maximum on each parallel face in \(A\), for all 35 triples and 35 quadruples of directions. In the exact version the bound is \((r-1)t\le s+\sum_F g(F)\), with \(g(F)\) the computed maximum in the complementary positions of face \(F\). A valid mask attains its own maximum. Otherwise the maximum over all one-vertex deletions suffices.

### Choosing the partner of the 6-face

Put \(d=64-a\), \(j=L\cap R\). There are exactly \(d+u\) positions outside both faces. The labels of \(j\) are independent, since adjacent ones would close a square, and they have degree at most one in \(L\). For any partial choice of \(m\) such labels let \(N\) be their neighbours outside \(L\). A retained neighbour touches at least one source in the partial choice. Each source can have at most one retained neighbour in \(R\). If \(D_1\) sources have a private neighbour, one seeing exactly one chosen source, at most \(q=\lfloor(m+D_1)/2\rfloor\) members of \(N\) can survive. All except at most \(D_1\) cost at least two source slots. This bounds retention even if more crossings are chosen later. Hence \(|N|\le d+\max u+q\).

At a proposed complete crossing set use \(u=m\). The free part outside \(L\cup N\) may lose at most \(d+u+q-|N|\) vertices. At most \(2q\) edges of \(R\) touch retained neighbours of \(j\). When this deletion allowance is at most three, an early check applies the six direction floors and edge floor, allowing those \(2q\) additional edges. In each parity the sum of degrees truncated at two bounds free edges. A degree above two requires deletion of at least one member of a star with three leaves. The early check may accept a relaxation.

The full search assigns zero or one neighbour to each crossing consistently. It then deletes the remaining required number of optional labels, branching on a three-leaf star whenever present. Branches choose the first deletion in the star, preserving earlier candidates. If there is no overload, every remaining deletion set is tried in order. Direction counts only decrease. For a required \(s\) edges in \(R\), each parity must supply \(s\) incidences. A crossing can supply at most one. If \(q_2\) labels can supply two, the retained parity has size at least \(\max(\lceil s/2\rceil,s-q_2)\). These bounds use supersets before deletions.

Every completed \(A\) must be a forest with its six other direction counts at least \(u\). At most \(t\) small components can be touched in the next join. For \(a\ge57\) the first-layer screens test the largest width allowed by the upper bounds. The opposite edge cap falls by at most one at each increase of the width, so this maximizes the total-edge upper bound. The actual search tests all retained widths. Normalization uses only permutations and bit translations. Extra ties or repetitions across batches add work. At size 56 a final pass tries all permutations within tied directional counts and all translations.

## Joining the two 7-faces

[join.hpp](join.hpp) sets \(J=A\cap B\), \(H=Q_7\setminus A\). It chooses \(J\) in each parity separately, using every subset of ordinary endpoints and omitting at most two isolates. A valid pair is independent. Untouched small components of \(A\) remain small. A component of size two cannot receive both crossings, so counting touched small components by their chosen labels is exact.

For one parity and \(m\) selected labels, let \(N\) be their neighbourhood in \(H\), and \(U\) the positions of the opposite parity in \(H\) outside \(N\). The private-source argument gives the upper bound \(V=|U|+\lfloor(m+D_1)/2\rfloor\) on retained labels of this opposite parity in \(B\cap H\). Counting private neighbours before counting their different sources gives a cheaper relaxation.

Let \(v_0\) be the smaller size sought in this invocation. The edges in \(B\) avoiding \(J\) number at least

\[
 R(t)=\max(v_0-13-e-2t,\,6t-e).
\]

The full edge requirement in \(B\) is \(t+R(t)\). Opposite-parity labels in \(H\) supply at most \(2V\) incidences and crossing labels of that parity at most \(t-m\) additional incidences. Consequently \(R(t)\le2V-m\). Independently the edges avoiding \(J\) are bounded by

\[
 \sum_{z\in U}\min(2,\deg_H z)+D_+,
\]

where \(D_+\) counts sources having a private neighbour with positive \(H\)-degree. A retained double contact has no remaining slot. A retained private contact needs its own source and can contribute at most one such edge. The latter bound restricted to the first four axes gives an upper bound on \(3t-s\), where \(s\) is the sum of the first four counts in \(A\). These statements hold throughout partial selection. For a partial bin the code minimizes the required capacity over all possible final counts and widths. It also uses the largest partner count in the other list once available. Sorting by decreasing \(V\) permits stopping when the two upper bounds no longer sum to \(b-t\).

For an accepted pair put \(U\) equal to the union of the two free parts, and \(G=B\cap U\). The number of deletions from \(U\) is at most \(V_0+V_1-(b-t)\). Here \(b=v_0-a\). An untouched isolate of \(H\) must be omitted or consume a small component. The same holds for each whole edge component of \(H\) in \(U\), with both endpoints affordable for one component. Thus if there are \(i\) isolates, \(j\) such edges, deletion budget \(m\), and remaining small-component quota \(q\), require \(i+2j\le m+q+\min(q,j)\).

At most

\[
 L=\min(t+D_{+,0}+D_{+,1},\,2(V_0+V_1-|U|))
\]

edges in \(B\) lie outside \(G\). The sum of the seven directional shortfalls using \(A,U\) cannot exceed \(L\). The graph on \(G\) needs at least \(t+R(t)-L\) edges. Each parity must supply these incidences. The vertex lower bounds from the 6-face construction apply with an upper limit \(b_{\max}-t-\lfloor L/2\rfloor\) on the sum of the two required parity sizes. To see this, let \(q\) contacts be retained. For \(q\ge\lfloor L/2\rfloor\) the vertex limit is immediate. For every contact below that threshold, two more free edges are required relative to the relaxed bound, increasing each parity minimum by at least one and allowing only one more vertex overall.

### Free positions and contacts

Three binary bit planes store the degrees in the current free mask. Deleting one vertex subtracts one at each of its neighbours. For a vertex of degree \(d\ge3\), first try deleting the vertex if allowed. Keeping it forces at least \(d-2\) deletions among its neighbours. Beyond its closed neighbourhood a greedy packing of disjoint three-leaf stars forces one further deletion per star. Rejecting a branch needs only a packing exceeding the remaining budget. If the pivot is kept, choose three neighbouring labels, taking already fixed ones first, and branch on the first deleted one. Three already fixed neighbours make the branch impossible. When there is no overload, test the current mask and then all allowed smaller subsets.

For each target size separately, the free mask dictates exactly how many contacts to retain. A contact cannot meet a degree-two free vertex or have more than two neighbours already fixed. Private contacts use distinct sources. If \(q\) contacts are still needed and only \(r\) candidates see two fixed neighbours, at most \(2q-\lceil(q-r)_+/2\rceil\) edges can be added. Each unsatisfied slot among the others can buy only half an edge to another contact. Try all remaining subsets of the required size respecting the degree limits. Each complete pair is checked against its actual width, size, edge threshold, individual direction floors, component degrees, tree equations and combined small-component quota.

When the targets are 111 and 112 together, using the smaller size for the omission budget and ordinary edge floor and the larger size for the free vertex limit only relaxes the tests. At contact filling both counts are tried, and the exact admissible widths are enforced separately.

## Using the global minimum before completing the layer

This section supplies the extra cuts that let the search handle the balanced cases. The width \(k\) across \(x\) is a minimum in the entire path. If \(F\) bounds the possible final \(f\) from above, the degree identity gives

\[
 k\ge k_0=2(v_0-e-F-t)-2.
\]

The solver uses the smaller of the orientation cap and the current truncated free incidence cap plus \(L\), with the larger orientation cap if there are two target sizes.

Use the first three directions of \(A\), with count sum \(s\), together with \(y\). Outside \(J\) no edge of \(B\) can meet a double contact. Thus edges on these three axes in the current free mask together with the private contact candidates, plus \(t\), bound their count in \(B\) by \(w\). Require \(s+w\ge3t\). Apply the four-direction complement bound to the split on \(x\) to obtain

\[
 3k_0\le3(t+s+w)+2(128-v_0).
\]

### A weighted bound on sixteen five-dimensional faces

Use the five directions \(x,y\) and the first three axes. On each of their sixteen parallel faces let \(a',b',c',d'\) denote the local 3-cube masks in \(A,B,C,D\). Let \(Y\) count edges from \(c'\) to \(d'\), \(W\) count 3-cube edges in \(b',c',d'\) together, and \(K\) count local crossings in direction \(x\). All four directions besides \(x\) have at least \(k\) edges, so

\[
 \sum (Y+W)\ge4k-t-s,\qquad \sum K=k.
\]

[faces.hpp](faces.hpp) constructs all induced 5-cube linear forests by joining all ordered pairs of induced 4-cube linear forests. It gives each the local score

\[
 2(Y+W-K)+4|b'|.
\]

The global score is at least \(6k-2(t+s)+4|B|\). The coefficient of \(|b'|\) rewards occupying enough positions even though local maximization is independent on each face.

Given \(A,J\), request that \(C\) contain all isolates of \(A\) and all ordinary endpoints of \(A\) outside \(J\). Its intersection with \(A\) must be a subset of these requests. Every dropped request costs one global endpoint in \(A\). An isolate of \(A\) outside \(J\) must cross into \(C\) and also be a global endpoint. If there are \(z\) of these isolates, at most \(2-z\) requests can be dropped.

The table has one base-six digit per label in a 3-cube. For a label outside \(A\), the digit says whether it is available in \(B\). For a label in \(A\), it records the fixed membership in \(J\) and whether \(C\) is requested there. Start with exact memberships and maximize over optional positions of \(B\) outside \(A\), and over dropped requests in \(C\) with a penalty of three per drop. At any residual node the available positions include all free labels still present, the single and double contacts, and \(J\). Contacts seeing at least three crossings cannot be retained. If the sum of table entries is \(P\), require

\[
 P+2(t+s)-4b+3(2-z)\ge6k_0.
\]

Every actual completion is among the relaxed choices. It loses at most the displayed endpoint allowance. The code updates only the affected entry on deletion. This cut is used when the initial free deletion budget is at least three. Omitting it in other branches is safe.

## The exterior test on a completed layer

[outer.hpp](outer.hpp) uses all eight directions in the common label cube of \(S,T\). Now put \(H=Q_8\setminus S\) and \(J=S\cap T\). Subscripts refer to label parity. Let \(p_i\) be the number of global endpoints in \(S_i\), and \(p=p_0+p_1\). Isolates of \(S\) must cross and be endpoints. Ordinary endpoints of \(S\) cross unless they are global endpoints. No internal vertex crosses. Hence

\[
 |J_i|=2|S_i|-E-p_i,\qquad k=2g-p.
\]

For a path of length at least \(M\), each global parity has at least \(h=\lfloor(M+1)/2\rfloor\) vertices. Across the cut the global meaning of label parity reverses, so \(|T_i|\ge h-|S_{1-i}|\). Therefore the number of positions of parity \(i\) omitted from both layers is at most

\[
 128-|S_i|-|T_i|+|J_i|\le128-h+g-p_i.
\]

Write \(B_0=128-h+g\). Enumerate at most two global endpoints in \(S\), with \(0\le2g-p\le24\), rejecting adjacent crossing labels. For crossings in one parity mark their neighbours in \(H\) of the other parity. The same private-source bound as before limits retained contacts and gives compulsory omissions. What remains of the parity allowance is the deletion budget in the untouched part.

* A crossing with no neighbour seeing just one or two crossings must be a global endpoint in \(T\). After charging these, at most the remaining number of endpoints in \(T\) can be used by private contacts with no neighbour in \(H\). Tighten the distinct-source cap accordingly.
* An untouched label retained in \(T\) must have positive degree there. With only one possible neighbour it uses an endpoint. Grant it all untouched positions and all private contacts in the other parity. A double contact has no free slot. Count the compulsory deletions and endpoints first using all of \(H\), then with these restricted supplies.
* The number of edges of \(T\) avoiding \(J\) is at least \(M-E-2k\). Bound this number from each parity using the degree sum truncated at two over untouched positions with the restricted supplies, plus the number of distinct sources with a private contact that can reach a noncrossing neighbour.
* Within untouched positions alone, use the smaller truncated incidence sum. All other edges of \(T\) are bounded by the smaller of twice the total contact cap and \(k\) plus the two distinct-source allowances for extra edges. Require at least \(M-E-k\) edges in \(T\).

The preliminary screen uses a union bound. For parity \(i\) take all \(F\) labels of \(S_i\) of degree at most one, including \(z\) isolates. Write \(N\) for their neighbourhood in \(H\), and \(W\) for all opposite-parity labels of \(H\) of \(H\)-degree at most one. Omitting \(r=p_i-z\) ordinary endpoints from \(F\) gives neighbourhood \(N'\). At most \(|F|-r\) members of \(N'\) survive. Each survivor in \(W\setminus N'\) uses an endpoint of \(T\). If \(D\) bounds the loss in \(|N\cup W|\) from these omissions, the parity budget requires

\[
 |N\cup W|-|F|-D\le B_0+2+z-2p.
\]

Use \(D=7r\) first, since an ordinary endpoint has seven external neighbours. Then count the largest \(r\) private-neighbour totals outside \(W\) and add at most two for \(r=2\). Every additional lost position would have to be a common neighbour of the two omitted sources, and two distinct cube vertices have at most two common neighbours. A pass still requires the full test above.

## What the computation certifies

A surviving exterior relaxation would leave the corresponding length floor unresolved. A zero count is meaningful only with complete coverage of the applicable sections. The balanced section covers \(a=56\) at \(v=112\), and the large section covers \(57\le a\le64\) at both tested sizes. In particular, if both sections exclude 112 at a floor no larger than 222, the prefix argument proves at most **221 edges**. The earlier finite claims remain separate computational premises.
