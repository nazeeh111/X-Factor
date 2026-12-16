# Independent replication

All 60 questions have a unique numerical answer in each of the four histories under the brief. There can be multiple maximizing designs. I treated each history as a fresh calculation, copying the original observations and replacing entire selected groups. Results are conditional on the constructed data. No statistical confidence, physical validation or claim about a broader population follows from exact arithmetic.

| Version | Changed mathematical answers vs 00 | Changed optical answers | Changed cutting answers |
| --- | ---: | ---: | ---: |
| 00 | 0 | 0 | 0 |
| 10 | 7 | 6 | 6 |
| 01 | 10 | 13 | 6 |
| 11 | 11 | 15 | 9 |

The three fields have 34, 33 and 33 immediate numerical parent links respectively. I replayed the nodes in reverse order with the recorded immediate parent values and reversed parent key order. The calls used every declared parent and each group member was read by at least one node. This verifies data access. Scientific necessity and numerical sensitivity are different questions, addressed below. Some questions use only part of a record. A face-width calculation needs the width samples and the margin, for example, while the spine calculation uses the leaves, caliper and glue.

## Spanning trees

| Version | Trees and forests in P | Trees and forests in Q | Bare maximum | Expanded maximum |
| --- | ---: | ---: | ---: | ---: |
| 00 | 47520, 42624 | 392832, 244224 | 51 | 818245877760 |
| 10 | 64800, 51840 | 535680, 281088 | 51 | 1424971284480 |
| 01 | 34848, 25344 | 240768, 138240 | 51 | 341596569600 |
| 11 | 47520, 29952 | 328320, 156672 | 51 | 593114628096 |

For a primitive, delete the last vertex from the Laplacian for trees and both terminals for forests. To see why, factor the minor as a reduced incidence matrix times its transpose. Cauchy–Binet sums squared subdeterminants over distinct edge subsets. Cycles cause dependence. For an acyclic choice the determinant has absolute value one precisely when each component contains one deleted vertex, by leaf elimination. Two specified roots in different components already fix their roles, so no factor of two enters.

Write T and F for the counts. Every component of a selected subgraph inside a piece must meet a terminal, since internal vertices have no outside attachment. In parallel a tree needs one connected piece and one separated piece, while a separating forest needs two separated pieces. In series a tree needs both connected, while a separating forest needs exactly one separated. Two separated pieces in series strand the junction in a third component. These alternatives give the products and cross sums in the code and explain every immediate composite dependency. Independent copies multiply even when their input records coincide. Adding the direct terminal edge in A preserves its separating count. The revision of B preserves its tree count. In history 11 even the P tree count returns to the original, although its separating count changes.

The host search enumerates all 5005 subsets of the allowed edges of the prescribed size. Of these, 629 meet the degree bounds and 628 have a nonsingular reduced Laplacian L. A connected graph has a positive definite reduced Laplacian. Thus a zero pivot during elimination certifies singularity, while all pivots for a connected host are positive. Fraction-free elimination thus suffices. For each connected host let τ = det L, J = adj L and cᵢ be a reduced signed incidence column. The counts of trees using i and using both i,j are

    Nᵢ = cᵢᵀ J cᵢ
    Nᵢⱼ = (Nᵢ Nⱼ − (cᵢᵀ J cⱼ)²) / τ.

These are the linear and mixed coefficients of det(L + x cᵢ cᵢᵀ + y cⱼ cⱼᵀ). The determinant lemma gives the formulas and the incidence expansion weights those edges by 1+x and 1+y. All divisions are exact.

Inside either replacement an expanded tree restricts to a tree or to a separating forest. Contract each terminal path to its abstract edge and omit the separated replacements, leaving a bare spanning tree. Conversely, substituting any permitted interiors into the corresponding bare tree preserves connectivity and acyclicity. This is a bijection, including internal vertices in the separated cases. Write I and K for the indicators of the selected edges in a host tree. Its contribution is [F(P) + (T(P)−F(P))I] · [F(Q) + (T(Q)−F(Q))K]. Expanding that product and summing uses τ, Nᵢ, Nⱼ and Nᵢⱼ. The code tests both assignments to every disjoint pair, covering 26376 ordered choices. The bare maximum alone contains none of the needed inclusion information.

As a second calculation, I encoded subsets of the allowed edges as bits, selected size-six sets meeting every nontrivial vertex cut and counted the four inclusion classes directly for each placement. Both calculations agree. A maximizing profile in the order both, P only, Q only, neither is (24, 11, 12, 4) in every history. For a concrete attainment check, take indices 0, 2, 3, 5, 6, 7, 8, 9 and 10 of the zero-based allowed list and put P at 6 and Q at 2. I constructed the expanded graphs explicitly and checked their tree minors by Euclidean row reduction. I also enumerated primitive subsets and checked the composites directly, contracting terminals for the forest counts. All matched.

All four inclusion classes have positive multiplicity even at the optimum. Each of the four parent counts matters. The optimum happens to use a bare optimum here. A test restricted to bare optima or reusing a previously winning placement could therefore pass on these inputs without establishing the requested upper bound.

## Optical run

| Version | Violet range | Amber range | Joint rates | Permitted seconds | K | Live seconds | Equal D | Free D |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| 00 | 105–119 | 62–71 | 150 | 4–10 | 7 | 51 | 1036416 | 4441370 |
| 10 | 115–129 | 62–71 | 150 | 4–10 | 7 | 51 | 1036416 | 4441370 |
| 01 | 105–119 | 86–97 | 180 | 3–10 | 8 | 53 | 717696 | 4570560 |
| 11 | 115–129 | 86–97 | 180 | 3–9 | 8 | 51 | 717696 | 4095036 |

For each integer pedestal, intersect the rate interval with each monitor constraint. For positive tf the integer lower bound is ceil(1000(qy−b)/(tf)) and the exclusive upper bound is ceil(1000(q(y+1)−b)/(tf)). Taking a union over b deduplicates rates. All observed sets are contiguous, so endpoint subtraction would happen to give the cardinalities here. The union method also handles gaps. Counting pedestal assignments or allowing the pedestal to change between rows answers other questions. Independent sources give a Cartesian product, so the two cardinalities suffice for pair count. The positive responses make the componentwise extrema attainable and sufficient for the rates in both arms.

The dark slope is 5 electrons per second after canceling the offset. The 16 residuals sum to zero and their squares sum to 144, giving population variance 9. The joint transfer takes 1.8 seconds and reserves 2 seconds. A monitor pedestal never enters a science exposure. Multiplying incident rates by the tabulated responses gives millielectrons per second directly. Dark is added in those units for the count ceiling only, and retained as noise in the variance.

For m millielectrons per second of source and required SNR z, compare

    m² t² ≥ z² [1000(m + 1000d)t + 1000000 R].

The squared SNR increases in source rate and in positive duration because both variables enter the numerator quadratically and the denominator at most linearly with nonnegative coefficients. The code finds the floor of the nonnegative quadratic root by integer square root, tests equality, and takes the worse of the two lower bounds. The ceiling uses floor(1000·ceiling / maximum total rate). At 01 the tenth second is allowed exactly at 962 electrons. The first arm limits the ceiling and the second arm limits SNR throughout. Thus one argument in each comparison is inactive in all four observed histories. Testing both is necessary to certify universal compliance absent a prior dominance proof. Integer rounding can also mask changes in dark or read variance.

If the common interval is nonempty, taking the shortest duration and the earliest possible next start always finishes weakly earlier than the corresponding visit in any competing run, by induction. This proves K. Its upper-duration parent enters only through interval feasibility. With a promise of nonemptiness it would be redundant for K. For each K-subset of starts the duration cap at each visit is the smaller of the upper bound and the gap to the next start minus read time, with the run endpoint substituting for the last start. Discard any subset with a cap below the lower bound. The remaining intervals are independent. Their upper endpoints maximize live time. In the equal case D is proportional to the common duration squared, so the smallest cap is optimal. These equal designs are gap limited in all histories.

For arbitrary durations enumerate the full product of feasible integer intervals. Accumulate W, M and S as the sums of t, t(2a+t) and t(2a+t)². Expanding the specified pair sum gives D = WS−M² in seconds to the fourth power. The final nodes require K, the run constraints and the exposure limits, with no conditioning on maximum live time or an equal-design winner. A separate take-or-skip recursion with direct pairwise scoring found 4116, 4116, 25088 and 19208 feasible K-visit schedules in table order and reproduced all optima. I independently checked all monitor rate-pedestal pairs, both arms for every joint source and consecutive integer durations at the limits.

For 00 and 10 the best schedule skips 16 and uses durations (9, 10, 4, 4, 4, 10, 10). Skipping 11 instead and filling the caps gives the same live time but D of only 4226490. For 01 and 11 all starts are used, with durations (9, 3, 9, 4, 4, 4, u, u), where u is 10 and 9 respectively. A maximum-live schedule wins in each case, so testing only the winners would conceal an unjustified reduction. The first revision by itself preserves the entire schedule interval yet affects the upper bound in the presence of the second. The determinant is a stipulated design criterion. It cannot certify statistical efficiency or a bound on individual realized counts.

## Jacket cutting

| Version | A cells | B cells | Area bound | Vertical | Horizontal | Augmented area bound | Unrestricted |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 00 | 14 × 8 | 9 × 5 | 14 | 8 | 9 | 11 | 11 |
| 10 | 15 × 8 | 9 × 5 | 13 | 8 | 9 | 11 | 10 |
| 01 | 14 × 8 | 9 × 6 | 13 | 8 | 9 | 11 | 10 |
| 11 | 15 × 8 | 9 × 6 | 12 | 8 | 9 | 10 | 9 |

Take separate maxima plus one margin. Caliper is interpreted in micrometres per leaf and glue as a total in micrometres, forced by the spine equation. With pitch p in mm and retention r in parts per thousand, one cell contributes pr micrometres after contraction. Divide the required micrometres by that product and round up. Width uses two faces, two flaps and one spine. Height uses one face and two turns. At pitch 20, eight cells retain exactly 156 mm in height. A changes from 274 to 274.8 mm across a 274.4 mm width threshold. B changes from 97 to 98 mm across a 97.5 mm height threshold. These cases distinguish strict from inclusive fits and expose premature rounding. The raw area bound uses only the sum of the two raw blank areas and sheet area. Area alone loses orientation and fit information needed in all three cutting problems.

For cutting, augment every rectangle by one cell on both axes. Each split becomes an exact partition of the augmented rectangle, since u+v+1=w implies (u+1)+(v+1)=w+1. The children share the full augmented orthogonal length. The augmented area bound follows by summing productive leaves. This accounts for internal bands without charging an exterior band.

In vertical strips a column for title i yields floor((H+1)/(hᵢ+1)) pieces. For k kits divide k by each column capacity and round each demand up. The sum of the two demands times their respective augmented widths must fit the augmented sheet width. This is necessary by title dedication and sufficient by laying out those columns. Interchange the coordinates of the entire calculation for horizontal strips, keeping orientation relative to the sheet fixed. Two columns of each title attain eight kits, and three rows of A plus two rows of B attain nine. All four dimensions determine capacities or strip costs, although the supplied revisions leave both integer yields unchanged.

For unrestricted splits I solved the inverse problem. For each exact pair of counts (i,j), retain the undominated augmented bounding rectangles that fit the sheet. Start with single blanks. Partition the counts into two nonempty vectors in every unordered way. A vertical join sums widths and takes the maximum height. A horizontal join takes the maximum width and sums heights. Reject oversize boxes and boxes dominated in both dimensions by a feasible alternative. The join operations are monotone. A plan in a smaller box extends to a larger one by giving surplus to children and ultimately trimming leaves. Thus dominance pruning is safe. Every retained box has a construction, and the last join of every feasible productive tree is among the partitions. Scrapped subtrees can be removed by extending their siblings. Surplus blanks can likewise be discarded, so exact (k,k) suffices even if the original plan produced extras. Searching down from the augmented area bound proves both attainment and exclusion of larger k.

I checked the inverse search with a physical-coordinate dynamic program on all 54 × 41 positive rectangle sizes. It stored the maximum B count for each exact A count, including scrap and both possible single-blank leaves, and combined the count vectors over one-cell cuts. It gave the same four maxima. I independently scanned raw dimensions and strip counts. Restricting every subrectangle to complete kits would discard complementary partial yields. The strip yields are attainable lower bounds, and only in 11 does the better one attain the unrestricted optimum. The additive pattern of the unrestricted changes on these four cases is incidental.

## Scope, cost and replay

The given rows and units determine all requested answers. I found no competing reading that survived the endpoint, orientation, multiplicity and readout rules. The calculations assume the stated domains, including positive monitor responses, nonempty compatible sets, zero-mean residuals and integer-valued dark rate, variance and pitch. A model permitting fractional values for these three intermediate nodes would need a different output contract. A stochastic monitor, correlated line uncertainties, extra blade losses or arbitrary packing would require additional specifications. Intermediate counts and bounds are useful checks even when they are not parents of a final optimum.

A reverse-order replay of 240 calls used about 0.45 seconds of process CPU on the available interpreter. Wall time varied substantially. The most expensive operation is the expanded host search, repeated from scratch per call. The host search scales with the number of edge subsets, the free exposure search with the number of schedules and the inverse cutting search with feasible count partitions and frontier sizes. These are finite-instance methods. All memoization is confined to one cutting call.

From the assigned directory, the following Python 3.10+ command checks the manifest and replays all supplied histories. The optional independent cross-checks above are described separately from this deterministic replay.

```sh
python3 -I -B - <<'PY'
from pathlib import Path
from hashlib import sha256
import json
import sys

base = Path("replication")
names = ("independent.py", "results.json", "review.md")
manifest = "".join(sha256((base / n).read_bytes()).hexdigest() +
                   "  " + n + "\n" for n in names)
assert (base / "SHA256SUMS").read_bytes() == manifest.encode("utf-8")
sys.path.insert(0, str(base.resolve()))
from independent import answer

data = json.loads(Path("inputs.json").read_text(encoding="utf-8"))
expected = json.loads((base / "results.json").read_text(encoding="utf-8"))
actual = {}
for field, bundle in data.items():
    actual[field] = {}
    for bits in ("00", "10", "01", "11"):
        groups = bundle["original"].copy()
        for bit, edit in zip(bits, bundle["revisions"]):
            if bit == "1":
                groups[edit["group"]] = edit["replacement"]
        values = {}
        for node in bundle["nodes"]:
            parents = {name: values[name] for name in node["parents"]}
            v = answer(field, node["id"], groups.get(node["group"]), parents)
            assert type(v) is int
            values[node["id"]] = v
        actual[field][bits] = values
assert actual == expected
print(sha256(manifest.encode("utf-8")).hexdigest())
PY
```
