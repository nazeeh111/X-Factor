# Nonnegativity of the Eliahou number for three left primitives with first gap at most six

Let \(S\) be a numerical semigroup with finite nonempty complement, multiplicity \(m\), conductor \(c\) and depth \(q=\lceil c/m\rceil\). Write \(L=|S\cap[0,c)|\) and let \(D\) count distinct sums of two positive elements of \(S\) in \([c,c+m)\).

**Theorem (computer-assisted).** Suppose that the primitives strictly below the conductor are precisely \(m,a,b\), in increasing order, with \(1\le a-m\le6\). Then \(E=3L-qD+qm-c\ge0\) at every depth and conductor. The gap bound is sharp, as the supplied example at gap seven attains \(E=-1\).

The proof uses two reflections of a finite set of exponent pairs. In the resulting identity only a bounded number of terms can be negative. Their positions settle one unbounded case directly and force a finite reduction for the others.

## Least representatives and a direct proof for gap one

Let \(a=m+d\), \(\rho=qm-c\), and let \(G=\langle m,a,b\rangle\). Then \(G\) and \(S\) coincide below \(c\), since any positive left element splits into left primitives by induction on its value. For each residue modulo \(m\) that \(G\) meets, choose the least representative. This has a representation \(w=ia+jb\) with \(i,j\ge0\) (a positive \(m\)-coefficient would allow subtraction of \(m\)). Break ties by least \(j\). Keep the pairs with \(w<c+m\) in \(F\). This is a finite down-set in the nonnegative quadrant, since replacing any subpair by a smaller representative or improving its tie-break would improve the whole pair. Its residues are distinct. We never need every residue to be present.

In \([c,c+m)\) a decomposition uses only left elements, since all positive summands are at least \(m\). Conversely all members of \(G\) there are decomposable, as all three generators lie strictly below \(c\). Thus \(D=|F|\), by taking the unique translate of each representative by nonnegative multiples of \(m\) into this interval. With
\[
u_j=\lfloor jb/m\rfloor,\quad
v_{ij}=\lfloor(jb+id+\rho)/m\rfloor,\quad
t_{ij}=q-i-v_{ij},
\]
we have \(t_{ij}=\lceil (c-w)/m\rceil\ge0\) since \(w<c+m\). Thus \(L=\sum_F t_{ij}\) by counting the translates below \(c\), including zero. In particular \(t_{ij}=0\) exactly at representatives in \([c,c+m)\). Also \(i+j\le q\), since \((i+j)m\le w<c+m\le(q+1)m\).

Let \(R_j\) and \(C_i\) be the last index in the row and column through \((i,j)\), respectively. Then
\[
t_{ij}\ge R_j-i,\qquad v_{ij}+u_{C_i-j}\le v_{i,C_i}\le q-i.
\]
Summing the first inequality by row gives \(L\ge\sum_F i\). Summing the second by column and using reflection gives \(2L\ge\sum_F(q-i)-\sum_F(v_{ij}-u_j)\). Consequently
\[
 E\ge\rho-\sum_F(v_{ij}-u_j).
\]
The part \(v_{ij}-\lfloor(jb+id)/m\rfloor\) is one exactly when the shifted residue \((w+\rho)\bmod m\) is strictly less than \(\rho\), so its sum is at most \(\rho\) by distinctness. This proves the sufficient condition
\[
(jb\bmod m)+id<m\qquad\text{for every }(i,j)\in F.
\]
For \(d=1\), if this failed, the row would contain \((m-(jb\bmod m),j)\) by downward closure, of residue zero, contradicting the presence of \((0,0)\). This proves the gap-one case directly.

That initial inequality alone is insufficient in general. In \((m,a,b,c)=(7,11,12,18)\), the six representatives are \(0,11,12,22,23,24\). The sum of \(v_{ij}-u_j\) is four while \(\rho=3\), giving only \(E\ge-1\) when in fact \(E=0\). The next argument keeps the terms lost in those inequalities.

## A bound uniform in all six gaps

Write \([x]_m\) for the remainder in \(0,\ldots,m-1\), and set
\[
p_i=[id]_m,\quad s_j=[jb]_m,\quad r_{ij}=[id+jb+\rho]_m .
\]
Use Iverson brackets for indicators. For each cell set
\[
Z_{ij}=[p_i+s_j\ge m],\qquad
Q_{ij}=t_{i,C_i-j}-u_j\ \ge\ t_{i,C_i}\ \ge 0.
\]
The inequality follows from \(v_{i,C_i-j}+u_j\le v_{i,C_i}\). Put
\[
P_l=(R_l+1)t_{R_l,l}+\#\{0\le i\le R_l:p_i>r_{R_l,l}\},\quad
H=\#\{(i,j)\in F:r_{ij}<\rho\}.
\]
The exact identity refining the bound above is
\[
 E=(\rho-H)+\sum_l P_l+\sum_F(Q_{ij}-Z_{ij}). \tag{1}
\]
Indeed \(\sum_F Q_{ij}=L-\sum_F u_j\) by column reflection, and
\(v_{ij}-u_j=\lfloor id/m\rfloor+Z_{ij}+[r_{ij}<\rho]\).
In a row with endpoint \(R\),
\[
t_{ij}=t_{R,j}+R-i+\lfloor (R-i)d/m\rfloor+[p_{R-i}>r_{R,j}].
\]
The indicator records whether subtracting \((R-i)d\) from \(jb+Rd+\rho\) requires borrowing a multiple of \(m\) beyond \(\lfloor (R-i)d/m\rfloor\). Sum by row and reflect \(i\mapsto R-i\) to obtain
\(L=\sum_F(i+\lfloor id/m\rfloor)+\sum_l P_l\).
Combining this with \(2L=\sum_F(q-i-v_{ij}+u_j+Q_{ij})\) gives (1).

Call a cell bad when \(Z_{ij}=1\) and \(Q_{ij}=0\). These are the only negative contributions to (1), each of size one. For a bad cell put \(k=C_i\), \(l=k-j\). Then \(j\ge1\), \(i\ge1\), \(t_{i,l}=u_j\), \(t_{i,k}=0\) and
\[
r_{i,l}<m-s_j\le p_i.\tag{2}
\]
In fact \(v_{i,k}=v_{i,l}+u_j+\lfloor (r_{i,l}+s_j)/m\rfloor\le q-i=v_{i,l}+u_j\).

There are at most \(d-1\) possible indices \(j\) among bad cells. Each such row crosses a multiple of \(m\) starting from \(s_j\) in steps of \(d\) by (2). At the first crossing it supplies a distinct unshifted residue in \(0,\ldots,d-1\), with zero already used at the origin. There are at most \(d\) indices \(l\) since \(r_{i,l}<p_i\) similarly forces a crossing starting from \(r_{0,l}\), supplying distinct shifted residues in that same range. Here the first crossing index is the ceiling of the distance to \(m\) divided by \(d\), and belongs to the row by downward closure. Each pair \((j,l)\) is used at most once, since \(t_{i,l}=u_j\) determines \(i\) uniquely by strict decrease. Thus
\[
 \#\{\text{bad cells}\}\le d(d-1)\le30.\tag{3}
\]

In particular (1) gives \(E\ge-d(d-1)\) even for unrestricted first gap under the three-left-primitive hypothesis. Only the last inequality in (3) used \(d\le6\).

### When \(m>qd\) and \(b-a\ge24\)

All cell indices satisfy \(i+j\le q\). Thus \(p_i=id\). Group the bad cells by \(l\), and for each nonempty group write
\[
\delta_l=m-r_{0,l},\qquad K_l=\lceil\delta_l/d\rceil .
\]
By (2) we have \(i\ge K_l\), \(r_{i,l}=id-\delta_l\) and \(P_l\ge K_l\), the last fact following by counting the indices with \(id>R_ld-\delta_l\).
For each bad cell let
\[
 z=id+s_j-m,\qquad \gamma=\delta_l-z.
\]
These unshifted residues \(z\) are all distinct, and
\[
 0<z<\delta_l,\qquad d\nmid z,\qquad r_{i,k}=m-\gamma .
\]
Indeed (2) gives the upper bound, and zero or a multiple of \(d\) would duplicate a residue of row zero at an index at most \(i\). Addition of \(s_j\) to \(r_{i,l}\) gives the last formula.

Each group has size at most five because the pair \((j,l)\) never repeats and there are at most five possible values of \(j\). If \(K_l\ge5\), \(P_l\) already covers the entire group. For each remaining group, \(\delta_l\le 4d\le24\). As \(t_{i,k}=0\), we have \(ia+kb=c+m-\gamma\). Replacing one \(a\) by \(b\) reaches or exceeds \(c+m\), whence \(C_{i-1}=k\) by downward closure and the weight cutoff. Consequently \(t_{i-1,k}\ge1\), so \(Q_{i-1,j'}\ge1\) for every \(0\le j'\le k\).
If \(z<d\), then \((i-1)d+s_j=m+z-d<m\), so \(Z_{i-1,j}=0\), giving a positive unit of (1) to cover the bad cell. These units are distinct and all use \(j\ge1\).

For each remaining group write \(n_l\) for the number of bad cells still uncovered. Discard groups with \(n_l\le K_l\) using their own \(P_l\). In the surviving groups
\[
 2\le K_l<n_l\le5.
\]
The lower bound follows from \(d\le z<\delta_l\). Order the surviving groups by increasing \(K_l\), and denote the resulting data by \((K_1,n_1),\ldots,(K_s,n_s)\), indexing by rank only here. Since the remaining residues are distinct nonmultiples of \(d\) in \([d,dK_t)\) for the first \(t\) groups,
\[
 \sum_{u=1}^t n_u \le (d-1)(K_t-1)\le5(K_t-1).
\]
Hence \(K_1\ge2\), \(K_2\ge3\), \(K_3\ge4\) whenever defined. In detail two groups require at least six residues. For three groups the second requires at least four, as does the third, giving at least eleven in total. Four groups would require at least \(3+4+5+5=17\) residues, impossible since \(K_t\le4\).

For each distinct \(i\) in surviving groups there is a further positive unit at \((i-1,0)\), still unused because \(Z_{i-1,0}=0\) and the previous payments all used positive second indices. Each group has distinct \(i\)'s since \(C_i=j+l\) and \((j,l)\) is unique. Thus there are at least \(\max n_t\) further units when groups survive. This covers \(\sum_t(n_t-K_t)\) after using \(P_l\ge K_l\), except possibly when there are three groups all of size five. Indeed the sum of all but the largest size is at most the sum of the \(K_t\)'s except then. In the exception each of the three original \(l\)'s uses the same five distinct \(j\)'s, since there are at most five in total. The sums \(j+l\) take at least seven values (take the five with smallest \(l\), then the other two with largest \(j\)). Thus there are at least seven distinct \(i\)'s, covering a deficit of at most six. This proves \(E\ge0\) throughout the stated case.

### A finite reduction

Suppose \(E<0\). By (1) and (3) there must be bad cells and all nonnegative terms in (1) together are at most 29. In particular \(Nt_{R_0,0}\le29\) where \(N=R_0+1\) is the number of columns. Since \(N\le D\le m\),
\[
 v_{R_0,0}\le d,\qquad q\le N-1+d+29/N.
\]
For \(1\le N\le29\), \(N+29/N\le30\). Thus if \(q\ge36\), necessarily \(N\ge30\), \(t_{R_0,0}=0\), and \(N\ge q-5\). When also \(m>qd\), \(v_{R_0,0}\le1\) gives \(N\ge q\).

In a column with \(T=t_{i,C_i}\ge1\) all \(Q-Z\) terms are nonnegative. Their sum is at least \(T\) by the cell with second coordinate zero. Also it is at least \((C_i+1)T-5\), since rows with \(Z=1\) number at most \(d-1\) by the first-crossing argument for (3), irrespective of \(Q\). Therefore a contribution of one requires \(C_i\le5\) and \(T=1\), possible for at most six columns by strict decrease of \(t\) along each row. All others with \(T\ge1\) contribute at least two apiece, so at most \(17\) columns have \(T\ge1\). The columns with \(T=0\) end in distinct rows, since \(t=0\) occurs at most once per row. Hence when \(N\ge17\)
\[
 m\ge D\ge (N-17)(N-16)/2
\]
by adding their distinct positive column lengths.

It follows that a counterexample must lie in one of two disjoint boxes, writing \(h=b-m\).

* **A.** \(m\le dq\), \(q\le44\). Indeed \(q\ge45\) would imply \(m\ge(q-22)(q-21)/2>6q\).
* **B.** \(dq<m<hq\), \(d<h\le d+23\), \(q\le87\). The preceding uniform case gives \(b-a\le23\) when \(m>dq\). A bad cell implies \(m\le id+s_j\le id+jh<qh\), using \(i\ge1\). Thus \(m<29q\). If \(q\ge88\), \(m\ge(q-17)(q-16)/2>29q\).

The displayed strict quadratic inequalities hold at the indicated initial integers and their left sides grow faster thereafter.

## Finite verification

The first exhaustive check is `evidence/check.cpp`. It tests the finite reduction directly, including cases below all the supplied cutoffs. For each \(d=1,\ldots,6\) use the following ranges.

* In A, \(2\le m\le44d\), \(m+d<b<44m\) and \(\lceil m/d\rceil\le q\le44\).
* In B, \(d<h\le d+23\), \(2\le m<87h\), \(b=m+h\) and \(\lfloor m/h\rfloor+1\le q\le\min(87,\lfloor(m-1)/d\rfloor)\).

These bounds follow by solving the respective inequalities for the loop variables. Nonempty complement excludes \(m=1\). Require \(a\) not divisible by \(m\), and reject \(b\in\langle m,a\rangle\) by trying \(b-ia\) for every nonnegative \(i\) with nonnegative difference. Require \(c>b\), hence the first depth can also be raised to \(\lfloor b/m\rfloor+1\). These checks are necessary and sufficient for primitivity of the three specified terms. No other left primitive can appear since we take all their combinations below the chosen cutoff.

For depths from `lo` to `hi`, make an array of least levels \(n_r=\lfloor w_r/m\rfloor\) by enumerating \(ia+jb<(\mathrm{hi}+1)m\) and minimizing at each residue. Larger or absent values can be set to \(\mathrm{hi}+1\). Start at cutoff \((\mathrm{lo}-1)m\) with
\[
 L=\sum_r\max(0,\mathrm{lo}-1-n_r),\qquad D=\#\{r:n_r<\mathrm{lo}\}.
\]
Here the running variables count submonoid members below the cutoff and least representatives below the cutoff plus \(m\), respectively. Sweep through every \(c=(q-1)m+1+r\), \(r=0,\ldots,m-1\), in increasing order. Increment \(L\) iff \(n_r<q\), since the newly included \(c-1\) belongs precisely then. Increment \(D\) iff \(n_r=q\), since this means \(c+m-1\) is a least representative. Retain iff \(n_r\ge q\) and \(c>b\), ensuring exactly the stated conductor. At retained positions these counters are the required \(L,D\) by the first section, and the evaluated expression is \(3L-qD+(m-1-r)\). A negative result stops the program with a witness.

### A second exhaustive implementation

The separate C++17 implementation in `evidence/dynamic.cpp` uses ordinary integer membership tables instead of residue representatives. It loops over \(2\le m\le2522\), stopping at \(87(d+23)-1\) for a given \(d\). If \(m\le44d\), it tries \(a<b<44m\), which includes all possible \(b\) in B as well. Otherwise only \(a<b\le a+23\) can be relevant. For each triple it tests the defining inequalities of A and B directly at every depth from 2 to 87, requiring \(qm>b\).

It constructs the table for \(\langle m,a\rangle\) in increasing order by subtracting either generator, starting with membership of zero. It excludes decomposable \(a\) via membership of \(a-m\) and excludes decomposable \(b\) via membership of \(b\). To form the table for \(G\), an integer belongs if it is in the first table or subtracting \(b\) leads to an earlier member. The required table size is at most \(45m\) when \(m\le44d\) because then B has \(q<44\), and at most \(88m\) otherwise. Prefix and sliding window counts give \(L\) and \(D\) directly. The latter counts \(G\) in \([c,c+m)\) as justified in the first section. Retain only missing \(c-1\) with \(c>b\).

Both full scans stop on any negative value. Both completed, and their summary outputs agree exactly. The summaries compare counts, sums and witnesses. A tuple-by-tuple comparison on a smaller range follows separately.

Reproduce with a C++17 compiler from the directory containing `evidence/`.

```sh
c++ -O3 -std=c++17 evidence/check.cpp -o check
./check > output.txt
diff -u evidence/results.txt output.txt
c++ -O3 -std=c++17 evidence/dynamic.cpp -o dynamic
./dynamic > dynamic.txt
diff -u evidence/results.txt dynamic.txt
```

Here \(m\le2522\), \(c\le87\cdot2522<220000\) and \(0\le L\le c\), \(D\le m\). All loop indices, weights, and individual scores fit 32-bit signed integers. Counts and sums use signed 64-bit integers. Even the crude bound of \(6\cdot264\cdot(44\cdot264)^2+6\cdot23\cdot2522\cdot220000\) candidates times \(10^6\) in absolute score fits this type.

### Outcome

The exhaustive check completed with **3,207,821,304 eligible tuples**, including 925,273,979 with common divisor greater than one and 3,186,515,530 with conductor not divisible by the multiplicity. No negative value occurred. The output in `evidence/results.txt` gives counts, sums of E, distinct and maximal attained conductors, minima and minimizing tuples by box and gap. NA denotes an empty set. The minimum over the boxes is zero, for example at \(m=7,a=11,b=12,c=18\) with \(L=5,D=6\). Together with the finite reduction this proves the theorem.

| Gap | Eligible in A | Min E in A | Eligible in B | Min E in B | Largest tested eligible c |
|---:|---:|---:|---:|---:|---:|
| 1 | 0 | NA | 20,178,590 | 2 | 181,569 |
| 2 | 12,565,599 | 3 | 127,917,337 | 1 | 189,138 |
| 3 | 80,365,825 | 2 | 129,244,594 | 1 | 196,707 |
| 4 | 278,415,649 | 0 | 197,267,058 | 1 | 204,276 |
| 5 | 627,957,018 | 0 | 134,268,341 | 1 | 211,845 |
| 6 | 1,291,365,659 | 0 | 308,275,634 | 1 | 219,414 |

Box A is empty for gap one because \(q\ge m\) there. The submonoid \(\langle m,m+1\rangle\) already contains every integer from \((m-1)m\) on, by writing \(km+r=(k-r)m+r(m+1)\) with \(k\ge m-1\) and \(0\le r<m\). Thus \(c-1\) could not be missing. The table counts only the two finite boxes. The proof covers all remaining tuples analytically.

### Independent small check

Run `python3 -B -S evidence/small.py` (Python 3.10 or newer) to reproduce `evidence/small.txt`. Through conductor 80 it compares all 414,071 candidates with \(2\le m<a<b<c\), \(1\le a-m\le6\), tuple by tuple. The literal routine builds membership by addition, computes all sums of two positives using bitsets, and reads off the primitive set, L, D and E. The comparison routine uses least representatives. All 199,647 admissible tuples agree on values, and both routines agree on every rejection. Controls include a multiple of \(m\) as \(a\) in \((3,6,7,9)\), a decomposable \(b\) in \((7,9,16,18)\), an incorrect conductor in \((7,11,12,15)\), the equality case above and the supplied gap-seven witness \((19,26,27,90)\), yielding \((L,D,E)=(23,15,-1)\).

### Tests of the reflection identities

Run `python3 -B -S evidence/reflections.py` to reproduce `evidence/reflections.txt`. Using literal counts as input, the program reconstructs the down-set and tests (1), (2), the bound on bad cells and the assignment of positive terms in the uniform case. It tests every admissible tuple through 80 and selected controls. In total the small range has 6,521 bad cells. In \((241,247,495,9411)\) a single group \(l=0\) has \(K_l=2\) and five bad cells with \(z\ge d\), so the test exercises the use of additional column terms. These tests illustrate the argument. The analytic implications follow from the proof above.

## Scope and prior evidence

The theorem addresses the three-left-primitive restriction of Bacher’s Conjecture 6.7 as supplied in the question. It makes no coprimality assumption and uses no inequality for the Wilf number. The supplied prior results at small depth, small left size, small conductor, or with restrictions on \(a,b\) are consistent with the proof and are not needed as dependencies. In particular the conditional searches through conductors 320 and 400 play no role. No publication-priority claim is made.

For an unbounded example beyond the supplied ranges, take \(m\ge100\), any \(1\le d\le6\), \(a=m+d\), \(b=2m+18\), and \(c\in\{5m-1,5m\}\). Here \(2a<b<3m\), so \(b\notin\langle m,a\rangle\). Below the cutoff every combination \(xm+ia+jb\) satisfies \(x+i+2j\le4\), so its residue is at most 36 and \(c-1\) is missing. The pair \(m,a\) supplies \(1+2+3+4+5=15\) distinct left elements. Counting possible triples separately for \(j=0,1,2\) gives \(L\le15+6+1=22\). Thus \(3L<c\), the genus exceeds 100, \(q=5\), \(3a<c+m\), \(b<c+m-a\), and \((q-1)b\ge c\). This includes \((102,108,222,509)\), with common divisor six among the left primitives and conductor not a multiple of the multiplicity.
