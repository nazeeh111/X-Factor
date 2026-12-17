# A separate consequence of the seven-cube table

**Conditional claim.** Every induced path in the binary 9-cube has at most 244 edges, assuming the exact seven-dimensional entries in [Orland et al., v3, Appendix D.1–D.2](https://arxiv.org/html/2607.15270v3#A4.SS1). This is a deduction made during independent review. I found no explicit statement of 244 there. It earns no credit in the original trials and makes no priority claim.

The table gives the following premise. An induced linear forest on at least 57 vertices of a 7-cube has at most 48 edges. Indeed, for one through seven components the maximum vertex counts, obtained by adding the component count to the edge bound, are 51, 52, 53, 56, 56, 56, 56. Eight through sixteen components give at most 48 edges. For at least seventeen components the 64-vertex cap gives at most 47. The half-size cap holds on all faces of dimension at least four by partitioning into 4-faces and checking the 65,536 masks of a 4-cube.

An 8-face containing at least 123 path vertices contains at most 109 path edges. Each split along one of its eight directions gives two 7-faces with at least 59 vertices apiece. Summing the eight bounds of 96 counts each edge seven times, and 768 divided by 7 rounds down to 109.

Suppose there is a longer path and take its induced prefix of 245 edges and 246 vertices. A least-used coordinate is used at most 27 times. For any coordinate used at most 27 times the denser 8-face has at least 123 vertices. If it has at least 124, its incident degree sum in the path forces at least
`ceil((2·124 − 2 − 27)/2) = 110` internal edges, a contradiction. So its two layers each have 123 vertices and at most 109 edges. The split then uses at least `245 − 2·109 = 27` edges. Consequently all nine directions are used at least 27 times. At least seven are used exactly 27 times, since only two uses are left over.

Call these seven directions the selected coordinates and translate the initial endpoint to zero. Each selected bit of the last endpoint is one. Fix any pair of selected coordinates. The four cell sizes for 00, 01, 10, 11 have the form
`x, 123−x, 123−x, x` by the equal layer sizes. All cells have at least 59 vertices, so each contains at most 48 path edges. The two diagonal cells have total degree sum `4x−2` in the path and the other two have `4(123−x)`. Each of the 54 edges crossing one of these coordinates contributes one to each total. The internal edge totals for the two groups of cells are therefore `2x−28` and `219−2x`. Both are at most 96, forcing `x=62`.

For any assignment to `k ≤ 5` selected coordinates define its deficit to be `2^(8−k)` minus the number of prefix vertices there. Deficits are nonnegative integers by the half-size cap. Refining an assignment by another coordinate splits its deficit into two summands. Thus on any fixed set of at most five coordinates the deficits specify ten binary rows, with multiplicity, since the total is `256−246=10`. Restricting rows to fewer coordinates recovers the corresponding deficits. No common multiset on more than five coordinates is assumed.

Every pair has deficits `2, 3, 3, 2`, so it disagrees in six rows.

* On three coordinates the total over pairs is 18 disagreements. Every nonconstant row contributes two. Hence exactly one row is constant, and the deficits of 000 and 111 sum to one.
* On five coordinates the total is 60. A row of weight `w` contributes `w(5−w) ≤ 6`. Equality for every row follows, so all ten rows have weight two or three.

Fix two selected coordinates a and b. For each of the five others k, the deficit of 000 on a,b,k is either zero or one. Choose c,d,e giving the same value. Consider the ten rows on a,b,c,d,e. Exactly two have a=b=0. If the common value is one, each of c,d,e must be zero once among these rows. Each row has room for at most one further zero, a contradiction. If the value is zero, both rows have c=d=e=1, contradicting the bound of one on the deficit of 111. This excludes 245 edges.

The frozen checker separately recomputes the seven-cube premise. Its 227 bound uses a further eight-cube exclusion. Neither the 244 argument nor the published classification is an input to that exclusion.
