# The remaining inner split on 111 vertices

All lengths below count edges. We use the [cube221 proof](../cube221/PROOF.md), including its earlier finite premises, the 112-vertex exclusion at length floor 220 and the 111-vertex exclusion at that floor when one side of a least inner split has at least 57 vertices. We describe the extra case and every new screen here. The [controls](CONTROLS.md) distinguish arithmetic checks and reference computations from the necessary full search.

## Choosing a layer by the number of endpoints

A path of length at least 221 has an induced prefix of 221 edges. Fix a least-used direction \(x\), used \(k\le24\) times. If either 8-layer has 112 or more vertices, the previous exclusions apply. Hence both layers have exactly 111 vertices.

Select one of them, \(S\), containing at most one global endpoint. Let \(p\le1\) be this number, \(T\) the other layer, and \(E\) the edge count in \(S\). The degree identity

\[
 2E+k=222-p
\]

forces \(E\ge99\). A run of size one or two in \(S\) must include a global endpoint by the chord argument in the preceding proof. Thus \(S\) has at most one such component. The choice of \(S\) is important here.

Choose a least-used direction \(y\) in \(S\). Its two 7-faces have sizes 56 and 55, since the case with a larger face is already excluded. We name the faces \(A,B\) in a chosen order and their opposites across \(x\) by \(C,D\). Write \(a=|A|,\ b=|B|,\ e=e(A),\ f=e(B),\ J=A\cap B,\ t=|J|\), identifying labels across cuts. The seven direction counts of \(A\) are \(a_i\), sorted in increasing order. Then

\[
 E=e+f+t,\quad 0\le t\le13,\quad e+f\ge7t,\quad
 f\le b-\max(1,\lceil t/2\rceil),\quad f\ge\sum_{i=0}^6 (t-a_i)_+ .
\]

The same degree upper bound applies on the other side. In particular \(e+f\ge\max(99-t,7t)\ge87\).

## Partition by edge counts

For \(r\) edges on the 56-side put that side first exactly when the 55-side has at most \(P(r)\) edges, where

\[
 P(r)=-1\ \ (r<42),\qquad
 P(r)=\min(51,\max(r,\min(r+3,48)))\ \ (r\ge42).
\]

If the 55-side has at most 45 edges, the 56-side has at least 42 and therefore goes first. Otherwise either order is possible under the rule. Since \(P\) is nondecreasing, this gives precisely the following upper bounds on \(f\) in the two orientations.

| First size | Possible first edge counts | Corresponding caps on the opposite count |
| --- | --- | --- |
| 56 | 42, 43, 44, 45–48, 49, 50, 51–55 | 45, 46, 47, 48, 49, 50, 51 |
| 55 | 46, 47, 48, 49, 50, 51, 52–54 | 42, 43, 44, 48, 49, 50, 55 |

[verify111.cpp](verify111.cpp) checks the partition and uses these caps. [reductions.py](reductions.py) separately enumerates the admissible integer triples and checks the two lists. In particular the generation only needs \(e\ge42\) on 56 and \(e\ge46\) on 55.

## Generating the first face

[catalogue.cpp](catalogue.cpp) uses the preceding [small-cube construction](../cube221/small.hpp). Split \(A\) along a least-used direction of width \(u\le7\). Call its larger 6-face \(L\) and the other \(R\). As before use the 6-cube lists through size 32, and for a tie 28 + 28 put a side with at least as many edges first. For this tie,

\[
 2e(L)\ge\max(42-u,6u)\ge36 .
\]

On 55, a size-28 first side means a size-27 partner. It satisfies

\[
 e(L)\ge \max(46-u,6u)-\min(26,27-\lceil u/2\rceil)\ge16 .
\]

These are the only size-28 first sides. The direct 5-face join from the earlier proof now keeps size 28 down to 16 edges. Every size-28 forest with at least 16 edges occurs up to symmetry. The maximum used on the partner side is at least 15, so the unlisted lower edge counts are covered as well.

The generation of \(R\) uses the same independent crossing labels, private-neighbour bound, residual deletions, parity incidences, star branching and final forest check as in the preceding proof. In particular the upper bound on \(e(R)\) also uses \(|R|-\max(1,\lceil u/2\rceil)\), from the degree sum. The upper bound decreases by at most one on increasing \(u\) by one. Consequently adding \(u\) gives a nondecreasing upper bound, so testing the largest admissible \(u\) for the edge floor is safe.

The catalogue temporarily uses a relaxed opposite cap \(Q(e)\). At size 56 use 45, 46 on 42, 43 edges and \(b-1\) thereafter. At size 55 use 43, 44 on 46, 47 edges and \(b-1\) thereafter. Each cap covers the corresponding entry in the partition. If \(e'\) is any upper bound on \(e\), then a necessary lower bound on \(t\) is

\[
 t_0(e')=\max(0,\ 99-e'-Q(e'),\ 2(99-e'-b)).
\]

This follows by using \(f\le Q(e)\) and \(f\le b-t/2\) separately. The function \(Q\) is nondecreasing over the applicable edge range. Before the last deletions in \(R\), each current count \(a_i'\) bounds the eventual \(a_i\) from above, so the code requires

\[
 \sum_i(t_0-a_i')_+\le b-\max(1,\lceil t_0/2\rceil).
\]

The completed \(A\) also needs at most \(t+1\) small components before adding crossings. The complement bounds in the preceding proof limit \(t\) from above. Using the largest allowed \(t\) for the total-edge test again gives a valid relaxation. All remaining widths receive the original direction and incidence tests in the final join.

Masks are transformed only by translations and permutations of coordinates. On 56 with at least 44 edges and on 55 with at least 48, a second pass normalizes over all tied counts and all translations. The other groups retain the first orientation, which may leave symmetry repetitions. Sorting and removing exact duplicates produces the ordered catalogue. It records size, edge count and the low and high 64 bits of the mask. The replay checks its digest and group counts. The solver recomputes every size, forest condition and direction count, verifies order and requires the complete number of rows at each size.

## Joining the second face

[join111.hpp](join111.hpp) follows the parity and contact search of [cube221](../cube221/PROOF.md). It works with a single size \(v=111\), a small-component quota of one and a required total of 99 edges. At most \(t\) edges of \(B\) meet \(J\). The number of other edges is therefore at least

\[
 R(t)=\max\left(99-e-2t,\ \sum_{i=0}^6(t-a_i)_+-t\right).
\]

All the previous private-source, incidence, contact and free-mask bounds apply with this requirement. Write \(H=Q_7\setminus A\), and call a label in \(H\) a contact if it has a neighbour in \(J\). The other labels in \(H\) form the free set \(U\). Along a deletion branch let \(U'\subseteq U\) be the remaining free set, initially \(U\). If the initial deletion allowance is \(m\) then at least \(d=|U|-m\) free positions must be retained throughout that branch.

The outer minimum also gives a tighter lower bound. If \(F\) is an upper bound for the final \(f\), use

\[
 k\ge k_0=2(111-e-F-t)-1.
\]

The program takes the minimum of the orientation cap, the partner degree bound and the current truncated free incidence bound plus the allowance for edges added by contacts. For the weighted five-face bound in [faces.hpp](../cube221/faces.hpp), the available endpoint penalty is \(3(1-z)\), where \(z\) counts isolates of \(A\) outside \(J\). Each such isolate must cross into \(C\) and be an endpoint in \(A\). This accounts for the reduced endpoint allowance in both tests.

### Edges in the first three directions

Call directions 0, 1, 2 low and the others high. Set \(s=a_0+a_1+a_2\). A retained contact with two neighbours in \(J\) can have no other neighbours in \(B\). A private contact has exactly one neighbour in \(J\) and can support at most one further edge. Higher contact multiplicities are impossible. Hence an upper bound on the number of edges avoiding \(J\) is obtained by taking all free and private labels, counting one incidence at every label with a neighbour in that pool and a second at each free label with at least two. Take the smaller of these sums in the two colours. This gives the all-direction support check.

For low edges there is a sharper rule. Keep only the free labels and the private contacts whose source in \(J\) is a low neighbour. At most \(t\) low edges of \(B\) are lost when restricting to this pool. Indeed, directly charge a low edge incident to \(J\) to its crossing label. Each discarded private contact with a high source can lose at most one further low edge. Charge it to that source, choosing either if both endpoints were discarded private contacts. The source cannot have another neighbour in \(B\). No two charges use the same source. Double contacts have no remaining edge to lose. This proves the rule even if an edge is lost away from \(J\).

Denote by \(l\) the low edges among the actual retained members of the pool. The three direction floors force \(l\ge\sum_{i<3}(t-a_i)_+-t\). For a second bound use the four-direction complement inequality at the split on \(x\), on directions \(y,0,1,2\). In \(S\) these have at most \(t+s+t+l\) edges. Thus

\[
 l\ge\max\left(\sum_{i<3}(t-a_i)_+-t,\quad
 k_0-2t-s-\left\lfloor\frac{2(128-111)}{3}\right\rfloor\right).
\]

The program first uses an incidence bound in each parity, counting a second incidence only at free labels. It can also count all low edges of the current pool as an upper bound on \(l\). In the latter test it uses the weaker sum condition \(s+t+l\ge3t\).

### Maximization on parallel four-faces

[support.hpp](support.hpp) uses the directions \(y,0,1,2\). For each of the sixteen blocks, fix its labels in \(A,J\) and make the current free labels and the retained type of private contacts available in \(B\). Restricting an induced linear forest to this smaller set of allowed positions preserves its type. In the local mask the available free positions are exactly the optional labels without a low neighbour in \(J\).

Over every valid local choice maximize \(\alpha l_{\rm local}+\beta d_{\rm local}\), where \(d_{\rm local}\) counts selected free labels and \(l_{\rm local}\) counts low edges between selected optional positions. The coefficient pairs are \((1,0),(2,1),(1,1),(1,2),(1,4),(0,1)\). The program does this for all \(2^{16}\) combinations of fixed and allowed positions. Try retaining all optional positions if legal, and include the maxima after each one-position deletion. Each subset is thereby considered.

The sum of the sixteen local maxima minus \(\beta d\) bounds \(\alpha l\) from above. For \(\alpha=0\) this difference must be nonnegative. For positive \(\alpha\) test the best normalized bound at the initial state and continue updating that choice on each deletion. A deletion changes just one block. The lower bound \(d\) remains valid. This test is used when \(m\ge1\).

A separate bound when \(m\ge7\) uses the four high directions. On each of eight parallel faces, precompute the largest cardinality of a linear forest inside the current free positions by the same deletion recursion. The sum of these eight maxima must be at least \(d\). The generator permutes the high axes within a face, which leaves its maximum unchanged.

### A necessary test for the opposite face

When \(m\ge8\) also consider \(X=A\cap C\). Since \(|T|=111\) and \(|D|\le64\) by the 4-cube cardinality bound, \(C\) needs at least 47 vertices. Request all isolates of \(A\) and all its ordinary endpoints outside \(J\). Each omitted request consumes an endpoint in \(A\), in addition to the \(z\) already charged. An actual \(X\) therefore occurs among the requested set and the sets obtained by dropping at most \(1-z\) requests. Let \(p_A=z+\#\text{drops}\).

For each choice \(X\) require independence. In \(H\) mark contacts to \(X\) and their multiplicities. As before no contact seeing three or more sources is possible. With \(r=|X|\) and \(r_1\) the number of sources with at least one private contact, at most \(\lfloor(r+r_1)/2\rfloor\) contacts can be retained, also limited by the number of usable contacts. The other candidates for \(C\) are \(X\) itself and the untouched positions \(V\) of \(H\).

A member of \(X\cap J\) cannot also lie in \(D\) because that would complete a square. If it lacks a usable contact it must use a global endpoint in \(C\). A retained label of \(V\) with no neighbour among \(V\) and the private contacts must also be a global endpoint. It cannot use a double contact, and only the crossing toward \(D\) is left. Charge these against the at most \(2-p_A\) remaining endpoints, requiring omissions from \(V\) for any excess of the latter type. In addition each disjoint three-leaf star in \(V\) requires one omission. These stars cannot include the positions charged for having no neighbour. If even this upper bound on \(|C|\) is below 47 for every \(X\), the join branch is impossible.

## Final test and conclusion

The deletion and contact enumeration, complete component checks and exterior relaxation are those of the [preceding proof](../cube221/PROOF.md). The exterior test checks lengths 220, 221 and 222 until the first failure. It grants up to two global endpoints in \(S\), a relaxation of the chosen orientation. A path at length 221 would pass both the 220 and 221 exterior tests.

The required conclusion is zero survivors at **221** after full catalogue and join coverage. That excludes the last split of the chosen layer and implies at most **220 edges**. A zero at the lower exterior threshold alone would still leave open the case of an actual 220-edge prefix. Such a prefix has only 221 vertices, so one cannot force equal 8-layer sizes, choose the larger layer with at most one endpoint or demand 47 vertices in \(C\) by this argument.
