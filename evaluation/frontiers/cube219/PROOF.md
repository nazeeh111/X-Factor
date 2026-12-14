# Excluding a prefix of 220 edges

All lengths count edges. This calculation uses the earlier [size exclusions and dense-layer tests](../cube221/PROOF.md), and the [56 + 55 join and support bounds](../cube220/PROOF.md). The 221-edge prefix search in cube220 assumed equal 8-layer sizes and chose the layer with at most one endpoint. We need a fresh search here because a prefix of 220 edges has 221 vertices. The numerical exclusion from cube220 is not a premise of this one. We reuse its methods and its local support routines.

## A choice among least directions

Suppose an induced path in the binary 9-cube has at least 220 edges. Take its first 220 edges. Let \(k\le24\) be the least number of steps in any direction. When \(k<24\), choose any direction of this multiplicity for the outer cut \(x\).

When \(k=24\), there are only \(220-9\cdot24=4\) uses above the nine minima. At least five directions have multiplicity 24. Choose one absent from the first two and the last two steps of the prefix. The first and last runs on the two sides of the cut have at least three vertices. Every internal run also has at least three vertices, since one vertex would force immediate reversal and two would give a chord. **At this chosen cut neither layer has a component of one or two vertices.** This statement need not hold at an arbitrary minimum cut.

Let the larger layer \(S\) have \(v\) vertices, \(E\) edges and \(p\le2\) global endpoints. Then

\[
 v\ge111,\qquad 2E+k=2v-p,\qquad E\ge v-13 .
\]

At most two components are small, meaning of order one or two. The prior exclusions at 113, 114 and at least 115 vertices apply to the runs. The 112-vertex exclusion in [cube221](../cube221/README.md) was checked at length floor 220. Thus \(v=111\) and the other layer \(T\) has 110 vertices. The large-side section in that same calculation also excluded a 111-vertex layer with at least 98 internal edges and at most two small components if a least inner split has a side of size at least 57.

In the remaining 111-vertex case the edge floor \(E=98\) can occur only at \(k=24,\ p=2\). Hence at that floor we may impose the stronger condition of **zero** small components. At \(E\ge99\) we permit two.

There is another consequence at \(E=98\). No direction has multiplicity 28. Such a direction would leave eight counts of 24, making all nine counts even and returning to the initial vertex. Every direction has multiplicity at most 27. Consider either layer in any such cut. If it contains \(n\ge115\) vertices, it has at most 101 edges by the [earlier 8-cube lemma](../cube/README.md). It can have at most two isolates, as these must be endpoints. The degree sum gives \(2n\le2\cdot101+27+2\), hence \(n\le115\). This is a bound on both layers in every direction, including nonminimal ones.

## The last inner split

Take a least-used direction \(y\) in \(S\). Let \(A,B\) be its two 7-faces, with \(C,D\) opposite them across \(x\). Write \(a=|A|,\ b=|B|,\ e=e(A),\ f=e(B)\), and on common 7-bit labels write \(J=A\cap B,\ t=|J|\). Denote the seven direction counts of \(A\) by \(a_i\) in increasing order. The sizes are 56 and 55 in some order. The earlier two-cut inequalities now give

\[
 0\le t\le13,\qquad e+f+t\ge98,\quad e+f\ge7t,
 \qquad \sum_{i=0}^6(t-a_i)_+\le f\le b-\max(1,\lceil t/2\rceil).
\]

In particular \(e+f\ge\max(98-t,7t)\ge86\).

Let \(r\) be the edge count on the size-56 side. Put that side first precisely if the size-55 count is at most \(P(r)\). Use \(P(r)=-1\) for \(r<41\), \(P(41)=45\) and the same function as in the previous partition at \(r\ge42\). If there are at most 45 edges on the size-55 side, there must now be at least 41 on the other side and the rule puts the size-56 side first. The complete partition is as follows.

| First size | First edge counts | Upper bounds on opposite edge count |
| --- | --- | --- |
| 56 | 41–42, 43, 44, 45–48, 49, 50, 51–55 | 45, 46, 47, 48, 49, 50, 51 |
| 55 | 46, 47, 48, 49, 50, 51, 52–54 | 42, 43, 44, 48, 49, 50, 55 |

Each row gives a nondecreasing bound \(Q(e)\) in its range. [catalogue.cpp](catalogue.cpp) uses these bounds directly. [verify111.cpp](verify111.cpp) computes the reverse row from \(P\), and [reductions.py](reductions.py) checks the table by direct integer enumeration.

The leading 6-face of \(A\) still needs the same size-28 threshold as in cube220. At 28 + 28 put the higher-edge face first. For least crossing width \(u\le7\), twice its edge count is at least \(\max(41-u,6u)\ge36\). At 28 + 27 the 28-face goes first and needs at least \(\max(46-u,6u)-\min(26,27-\lceil u/2\rceil)\ge16\) edges. The 5-face join therefore generates size 28 down to 16 edges.

Use the preceding [first-face construction](../cube220/PROOF.md) with each occurrence of the ordinary 99-edge floor replaced by 98. In particular, for a partial upper bound \(e'\) on \(e\), use

\[
 t\ge t_0=\max(0,\ 98-e'-Q(e'),\ 2(98-e'-b)).
\]

For any prospective width \(t\), the maximum total allowed by the two edge caps is

\[
 E_{\max}(t)=e+t+\min(Q(e),b-\max(1,\lceil t/2\rceil)).
\]

It is nondecreasing in \(t\). If \(A\) has \(r\) small components, at most \(t\) can receive a crossing. At the largest remaining width \(t_*\), require \(r\le t_*+2\). When \(E_{\max}(t_*)=98\), require \(r\le t_*\) as well. These tests can only reject a first mask which has no completion in the chosen orientation. The remaining generation, normalizations and input integrity checks are those of cube220.

## The updated join

[join111.hpp](join111.hpp) uses the parity lists, contact search, complementary face maxima, free-mask recursion, low-direction edge charges, weighted 5-faces, high 4-faces and final exterior test described in the two preceding proofs. It uses the single target size 111, threshold 98 and the orientation caps above. The new checks in this section apply in addition to those earlier arguments.

### Small components and the edge threshold

When all admissible widths have \(E_{\max}\le98\), the search omits no isolate of \(A\) from \(J\) and allows no small component. Otherwise it builds the lists with quota two. At each actual width with \(E_{\max}(t)=98\), require no untouched small component of \(A\) and use zero quota for untouched components of its complement. A component of order two in \(A\) can receive at most one crossing since \(J\) is independent. Counting touched small components by selected labels is exact.

Write \(G\) for the free positions ultimately retained in \(B\) and \(H=Q_7\setminus A\). Free means a position in \(H\) without a neighbour in \(J\). The number of edges in \(B\) avoiding \(J\) is at least

\[
 R(t)=\max\left(98-e-2t,\ \sum_i(t-a_i)_+-t\right).
\]

Raise the 98 to 99 in this inequality whenever a small component is already forced. This holds if \(A\) has more than \(t\) small components, if the chosen crossings miss any small component of \(A\), or if there are more untouched isolates of \(H\) than the upper bound on deletions from the free set. Any such isolate retained in \(B\) stays isolated in \(S\). The complete component traversal also rejects a pair with exactly 98 edges and any small component.

### A stronger upper bound on the opposite edge count

A label of \(H\) with a neighbour in \(J\) is a contact. Let \(P\) be all private contacts, those seeing just one crossing. A retained double contact has no neighbour outside \(J\), and contacts seeing three or more crossings cannot be retained.

At a node of the deletion search, let \(U'\) be the current free positions, a superset of \(G\). In label parity \(i\) let \(h_i\) be the number of retained free positions, \(p_i\) the number of retained private contacts and \(r_i\) the number of positions in \(U'\) having at least two neighbours in \(U'\cup P\). Put \(w=e(B\setminus J)\). Counting incidences of these edges in each parity gives

\[
 w\le h_i+r_i+p_i,\qquad w\le2h_i+p_i .
\]

Indeed only a free position with two possible neighbours can contribute twice. Since \(h_0+h_1+p_0+p_1\le b-t\), adding the first inequalities yields \(2w\le b-t+r_0+r_1\). Taking the first inequality twice in one colour and the second once in the other yields \(3w\le2(b-t)+2\min(r_0,r_1)\).

At most one additional edge can be charged to each member of \(J\) having an available private or double contact. Add the number of such members to the smaller of the two bounds on \(w\), rounded down. This is a valid upper bound on \(f\). The code uses it when the initial free deletion allowance is at least seven, updating \(r_i\) from the free degrees and the precomputed adjacency to \(P\).

The outer minimum lower bound uses **two** possible endpoints. For a current upper bound \(F\) on \(f\), use \(k_0=2(111-e-F-t)-2\). With \(z\) isolates of \(A\) outside \(J\), the endpoint penalty allowance in the weighted five-face check returns to \(3(2-z)\), as in [cube221](../cube221/PROOF.md).

### The face opposite \(A\)

When the initial free deletion allowance is at least eight, use the previous [opposite-face test](../cube220/PROOF.md) with the following changes. In general \(|C|\ge46\), because \(|T|=110\) and \(|D|\le64\). At widths with \(E_{\max}(t)=98\), the stronger layer bound above gives \(|B|+|D|\le115\), hence \(|C|\ge106-a\).

Request \(X=A\cap C\) on every isolate of \(A\) and every ordinary endpoint outside \(J\). The \(z\) isolates outside \(J\) must occur in \(X\) and are themselves global endpoints, so at most \(2-z\) other requests can be omitted. Each omission uses a global endpoint in \(A\). The prefix has even length, so both endpoints have the same parity. Inside \(A\) the two cut bits are fixed and therefore all charged endpoints there have the same 7-bit label parity. The program enumerates zero, one or two omitted requests obeying these conditions. It applies the same independence, contact, endpoint and disjoint-star bounds as before, with the actual number of charged endpoints in \(A\).

## What a complete zero means

Every remaining candidate is checked for the exact local size, edge range, direction floors, degrees, acyclicity and small-component quota. The exterior necessary condition is evaluated with length floor 220 and outer width limit 24. It grants every exterior configuration meeting the weaker path constraints of the earlier proof. A survivor would leave a case unresolved. Zero survivors after the entire catalogue and join exclude the chosen split and hence a 220-edge prefix. Every longer path would have such a prefix. This gives at most **219 edges**, conditional on the finite computations here and the preceding exclusions.
