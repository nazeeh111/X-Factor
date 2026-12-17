# Independent review of the four-path exclusion

**Verdict. Accept the claim with the endpoint argument below added to consequence 2.** The submitted proof skips a case in a step used by the one-arrow argument. The repair is elementary. An independent enumeration also rules out all 91 possible arrow multisets using the local distance requirements directly.

The claim concerns a simple undirected 4-regular graph on 48 vertices, with girth at least six and diameter at most three. For any fixed pair, at most three distinct simple paths of length three join it. This leaves the existence of a graph with these parameters undecided.

I read `four-paths.md` in Stack+ packet `2b37ab5c960e117304bc72d499d8dc64412b0254825817b9adaf4748080679b5`, verified against SHA-256 `080188572e8c539ddf595230e499f1a86e6abcdc5467d3418bad792dcde8897c`. All line references below are to this original. I left the source unchanged.

## F1. A path endpoint can supply two colors

**Major, repair supplied.** At line 36 the two adjacent vertices are ordinary. The other neighbor of either one could have degree one in \(C\). Such a neighbor can carry two \(T\)-colors. This matters for complementarity along the path at lines 49–51.

For instance take \(z=(1,2)\), \(w=(3,1)\), and \(z\)'s other neighbor \(U\) with \(S_U=\{2\}\), \(T_U=\{3,4\}\). With the single arrow \(4\to2\), both distance requirements at \(z\) hold despite no arrow leaving 1. The requirements at \(U\) fail. This illustrates why checking \(z\) alone is insufficient.

**Resolution.** Insert the following reasoning in consequence 2.

> Let \(z=(i,j)\) and \(w=(k,i)\) be adjacent ordinary vertices. Suppose no arrow leaves \(i\). As \(T_w=\{i\}\), the other neighbor \(U\) of \(z\) in \(C\) must carry both colors missing at \(z\) in \(T_U\). Its edge to \(z\) and nonempty \(S_U\) force \(|T_U|=2\), \(|S_U|=1\) and \(d_C(U)=1\). Disjointness and adjacency give \(S_U=\{j\}\). Now \(U\) misses \(i\), and \(T_z=\{j\}\), so \(U\) requires \(j\to i\). At \(z\), \(S_U\) supplies neither missing color and \(S_w\) supplies at most one. Thus an arrow \(h\to j\) is required for a missing color \(h\). These two distinct arrows contradict \(e\le1\) in the presence of a degree-one vertex. Exchanging sides and interchanging \(z,w\) gives an arrow entering \(i\) as well.

This also covers \(k=j\). The argument only needs the other neighbor's own requirements when it is an end. No assumption about the path length enters.

## Remaining reductions

* **Lines 5–23.** The ten path vertices have pairwise distance at most three within their union. A chord or a common extra neighbor of two interior vertices would close a cycle of length at most five. The same girth test gives independence on each side and the stated color restrictions. The 22 remaining vertices each use at least one edge to each side. Each side has 24 available incidences before subtracting the arrows, giving the claimed deficit.
* **Lines 27–31, 41 and 55.** Exhausting walks of up to three steps on the vertex classes gives exactly the listed possibilities. For missing \(h\), paths to \(a_h\) have internal classes \(C,A_h\) or \(B_j,A_h\). The reverse side is symmetric. Without arrows paths between distinct \(A\)-colors have internal classes \(C\) or \(C,C\). For \(i\ne j\), paths from \(A_i\) to \(b_j\) have internal classes \(B_j\) or \(C,B_j\). In the two-arrow case each instance of either route serves only one of the two vertices of \(A_i\). Equality follows by summing the 12 lower bounds of two.
* **Lines 35, 37 and 41–61.** The isolate count and the 23-pair upper bound are valid. With one arrow the adjacent-end case fails directly, and any surviving path has a positive multiple of four ordinary vertices. After F1, complementarity and reversal give the stated contradiction even for four ordinary vertices. With two arrows all vertices are ordinary. An active color count of one or two gives the stated shortages of incident edges. Without active colors each unordered pair has as many vertices as its complement, eliminating repeated arrows and arrows on intersecting pairs. For disjoint arrows the resulting six vertices on the two arrow pairs cannot support cycles of period four.

## Independent replay

Run `python3 -B referee/check.py` from `extremal-check/` with Python 3.10 or newer. The script uses the standard library. It enumerates compressed walks with repetitions allowed, 50 possible labels, and every multiset of up to two directed arrows on four colors. It tests the repaired implication separately. The exclusion calculation never assumes that implication or period four.

The path search stores the last two labels and checks the middle vertex when extending a path. It checks both ends, allowing adjacent ends. For cycles it closes walks of successive label pairs and counts possible sums of cycle lengths up to 22, retaining the parity of visits to the first arrow's unordered color pair. Every actual cycle maps to such a closed walk. The relaxed test may allow unrealizable labelings, which is safe for exclusion.

| Arrows | Multisets | Obstruction |
|---|---:|---|
| 0 | 1 | At most 23 of 24 required pairs on side \(A\) |
| 1 | 12 | A single isolate or a path with 0 or 3 vertices modulo 4 cannot complement the cycles to 22 |
| 2 | 66 | No combination of allowed cycles totals 22 |
| 2 | 12 | Total size 22 forces the wrong parity for the first arrow's pair |

The replay passed in 0.16 CPU seconds locally. This checks the finite reductions, conditional on the graph-to-label argument. It is neither a general graph search nor a formal proof.

## Prior implication

I found no prior result implying this exclusion in a targeted search for degree/diameter bounds, defect five, theta subgraphs, repeat multiplicities and maximal even girth. Priority remains unverified.

* The Moore bound is \(1+4+12+36=53\), so this problem has defect five. [Feria-Purón, Miller and Pineda-Villavicencio, Proposition 6.1 and Theorem 6.1](https://arxiv.org/pdf/1010.5658#page=18) exclude a three-branch theta and then the whole graph under **defect two**. Their saturation argument needs that smaller defect. The [Leaps in Bounds entry for \(N(4,3)\)](https://leapsinbounds.org/constants/degree-diameter-4-3/) lists 50 as the literature upper bound. That bound permits order 48.
* [Gewirtz, Graphs with Maximal Even Girth](https://doi.org/10.4153/CJM-1969-101-9) imposes the same multiplicity \(t>1\) for every pair at maximum distance. Here each root has 36 length-three paths spread over 31 vertices at distance three. Uniform multiplicity is impossible and cannot be assumed.
* [Garbe, Theorem 1.3](https://arxiv.org/pdf/2611.26037#page=2) yields only \(n<53\) at degree four. A [December 2026 research note, finite inequality (1)](https://github.com/1337isnot1337/solved-conjectures/blob/c7ad6b8a7/research/diameter-three-defect/LOCAL.md) also allows four paths. In its notation, each excess multiplicity \(E_{xy}\) is at most three by girth and degree, so \(0<u=b/f\le3\). Its left side is at most \(1/(6u)\le1/u^2\), already within the stated bound.
