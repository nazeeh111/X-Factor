# Exact D5 extension restrictions

The unrestricted interval stays [40,43]. The lower endpoint is witnessed by all 40 roots of D5, scaled by 1/√2. Distinct unscaled roots have inner product at most 1 and squared norm 2. The upper endpoint is the frozen Tomar result in BRIEF.md. All claims below concern extensions of specified root subsets.

Write R for the 40 vectors ±e_i±e_j in R^5, independently signed for i<j. Scale all vectors by √2 relative to unit vectors, so the squared norm is 2 and distinct products must be ≤1. A signed triangle consists of the three roots s_i e_i+s_j e_j on three coordinates, with one fixed sign at each coordinate. A signed full star consists of the four roots s_i e_i+s_j e_j with common i and all four other coordinates j, with one fixed sign at each coordinate.

**Claim 1.** If a kissing configuration contains R minus an omitted set M, and M contains neither a signed triangle nor a signed full star, every additional vector is in R.

Take an additional vector x and order its coordinate magnitudes as a≥b≥c≥d≥e≥0. Choose a sign at each coordinate matching x there, choosing either sign for a zero. Any root with product >1 with x must be omitted. The four same-sign roots centered at the coordinate of a would all violate the bound if a+e>1. Therefore a+e≤1 and a≤1. If b+c>1, all three same-sign roots on the three largest coordinates would violate the bound, giving a signed triangle in M. Thus b+c≤1. Consequently
```
2 = ||x||²
  ≤ [a²+(1−a)²] + [b²+2 min(b,1−b)²]
  ≤ 1+1.
```
Here d,c≤min(b,1−b), and e≤1−a. The first bracket is at most 1 on [0,1]. The second is 3b²≤3/4 when b≤1/2. For b∈[1/2,1] it is 3b²−4b+2, strictly convex with endpoint values 3/4 and 1, so equality is possible only for b=1. Thus a=b=1 and all other coordinates vanish. With the original signs, x is in R.

A concrete 16-point hypothesis is the full D2 root set on one coordinate block and the full D3 root set on its orthogonal complement. All omitted roots run across the two blocks. Three coordinates include a same-block pair and every coordinate has another in its own block. Those retained roots prevent both omitted patterns. All extensions of this 16-point set are subsets of D5, so its only size-40 completion is the full D5 in these coordinates. The argument is invariant under rotations.

**Claim 2.** Every code containing any 37 fixed roots of D5 has at most 40 points.

The omitted set has size 3 and cannot contain a full star. Claim 1 handles every omission except a signed triangle. Suppose exactly that triangle is omitted. For each candidate x outside the retained 37, assign its matching-sign root on its two largest coordinates, resolving ties by any fixed rule. If b+c≤1, the norm argument of Claim 1 makes x an omitted root, which is assigned to itself. Otherwise the roots on its top three coordinates are precisely the omitted signed triangle since each has inner product >1. The assigned root is therefore again an omitted root. For x in this latter case, orient triangle coordinates so the triangle signs are positive. The top three coordinates a,b,c are all positive with c≤b, and both outside coordinates have absolute value at most 1−a since all roots from the coordinate of a to either outside coordinate are retained. In particular a≤1. The norm forces
```
2 ≤ a²+2b²+2(1−a)² ≤ 3a²+2(1−a)².
```
Since a>0, this implies a≥4/5. On [4/5,1] one has a²+2(1−a)²≤1 by convexity and endpoint evaluation, so b²≥1/2 and b≥7/10. An omitted root itself also meets these magnitude bounds, has zero third triangle coordinate and vanishing outside coordinates. For any two vectors assigned to the same root, the contributions on the root's two positive oriented coordinates are at least min((4/5)²+(7/10)², 2(4/5)(7/10)) = 28/25, allowing the larger entries on either coordinate. The third triangle coordinate gives a nonnegative contribution. Each of the two outside coordinates contributes at least −1/25. Their inner product is therefore at least 26/25>1, which prohibits such a pair. At most one vector is assigned to each omitted root, giving at most 37+3=40 points.

The claims build on the D5 construction in the frozen brief. They give sufficient conditions for rigid completion or a 40-point bound under exact containment, with no assumption that an unrestricted 41–43-point configuration would contain those roots. Novelty has not been assessed in this offline trial.

**Claim 3.** Omitting the four roots in any one signed full star still leaves a 36-point subset that cannot extend to 41 points.

The omitted star contains no triangle, so b+c≤1 for every candidate. Unless all four violating roots of the candidate's largest coordinate occur, we have a+e≤1 and Claim 1's norm argument makes the candidate a root. Every nonroot therefore has a+e>1, its largest coordinate is the omitted star's center with the same sign, and every peripheral nonzero coordinate has its prescribed star sign. A zero peripheral coordinate when a>1 would give two violating roots for its opposite signs, contradicting the fixed omissions, so all peripheral coordinates are nonzero. Since c,d,e≤min(b,1−b) and b≤1, we have b²+3 min(b,1−b)²≤1. This follows from 4b²≤1 on [0,1/2] and the convex quadratic 4b²−6b+3 with both endpoint values 1 on [1/2,1]. Thus the squared norm 2 forces a≥1. Any two nonroots of this type have center contribution ≥1 and strictly positive peripheral contributions. At most one nonroot can appear, and it conflicts with all four omitted roots by a+e>1. If all added points are roots there are at most four. Either way the total is at most 40.

The Claim 2 bound also applies with one additional omitted root, provided that extra root does not join a triangle coordinate with the triangle sign to a coordinate outside the triangle. Among four roots no two distinct triangles fit. No full star fits alongside a triangle. In the argument for Claim 2 the roots needed from the largest coordinate to the two outsiders are still retained, and thus the same bound holds for vectors assigned to the three triangle roots. Only the fourth omitted root itself can be assigned outside the triangle.
