# Two quantitative core obstructions for five-dimensional kissing configurations

Let C be any unit-vector set in R^5 whose distinct pairwise inner products are at most 1/2. All distances in these statements are Euclidean distances between unit vectors. The reference cores may be rotated arbitrarily.

## A perturbed orthonormal axis core

If C contains ten points, one within 1/200 of each of the signed vectors of an orthonormal basis, then |C| ≤ 40.

Set b = 101/200. Every remaining point x has each coordinate in [-b,b], by Cauchy–Schwarz against the two nearby core points for that coordinate. The ten neighborhoods are disjoint. Assign each remaining point a sign word in {−1,+1}^5, using either sign at a zero coordinate. For two points with the same sign word, their absolute coordinate vectors a,c satisfy a_i c_i ≥ b(a_i+c_i)-b². Each absolute coordinate sum is at least 1/b because a_i²≤b a_i and the squared norm is one. Thus the points have inner product at least 2-5b² > 1/2. Each sign word is occupied at most once.

For the point at an occupied word, put u_i=b-a_i, U=Σ_i u_i, and D=5b²-1. Then 0≤u_i≤b and Σ_i u_i(2b-u_i)=D. If all its deficits are at most t≤b, we have U≤D/(2b-t). Take two occupied words differing at coordinate i. Write v and V for the deficits and sum at the second point. Their inner product is exactly

    3b² - b(U+V) + 2b u_i + (2b-u_i)v_i + Σ_{j≠i} u_j v_j .

The last two terms are nonnegative. If all deficits at both words are at most t, the constraint on the inner product therefore gives u_i ≤ F(t), where

    F(t) = (1/2-3b²)/(2b) + D/(2b-t).

If there are at least 31 points outside the core, there is at most one unoccupied word. There is a sign word whose entire Hamming ball of radius three is occupied. When a word is missing, choose its antipode as the center, since its distance from the missing word is five. With all words occupied, any center works. Starting with t_0=b throughout the ball, each application of the edge inequality tightens the bound t_{k+1}=F(t_k) on every deficit of every vertex in the ball of radius 2-k. For each such vertex and coordinate, its neighbor and itself are both in the preceding ball. After three rounds, all five deficits at the center are bounded by t_3. Exact rational arithmetic gives 0<t_3<46/1000, 0<t_1,t_2<b, and 5(46/1000)(2b-46/1000)<D. Because u↦u(2b-u) increases on [0,b], this contradicts Σ_i u_i(2b-u_i)=D at the center. The code has at most 30 remaining points, proving the claim. The argument includes five exact mutually orthogonal antipodal pairs as a special case.

## A perturbed equatorial D4 core

If C contains 24 points, one within 19/1000 of each of the normalized D4 roots in a common four-dimensional linear subspace, then |C| ≤ 40. The approximate core points themselves may leave the subspace.

Write a remaining point as (h,y) with h in the reference subspace. If A≥B≥0 are the two largest absolute coordinates of h in the D4 coordinate frame, comparisons with the nearby roots give A+B≤sqrt(2)(1/2+19/1000). Also ||h||²≤A²+3B²≤(A+B)², by A≥B. Put H²=2(1/2+19/1000)²≤20/37. Thus |y|≥sqrt(1-H²)>1/2 and the remaining points occupy two disjoint caps. A point with h=0 is alone in its cap.

For two points in the same cap with horizontal lengths r,q>0, their horizontal unit vectors have inner product at most

    g(r,q) = (1/2 - sqrt(1-r²)sqrt(1-q²))/(rq).

For fixed q the derivative with respect to r is [sqrt(1-q²)/sqrt(1-r²)-1/2]/(r²q)>0. The same holds in the other variable. Hence g(r,q)≤g(H,H)=1-1/(2H²)≤3/40.

A code of horizontal unit vectors in R^4 with distinct inner products ≤s=3/40 has at most eight points. To see this, use f(t)=(t-s)(t+a)² with a=5/6. It is nonpositive on [-1,s]. In the basis 1,t,(4t²-1)/3,2t³-t its constant coefficient is 83/240 and the other coefficients are nonnegative. The three nonconstant kernels in this basis have positive semidefinite Gram matrices on the unit sphere: the first is the vector Gram kernel, the second is proportional to the Gram kernel of the traceless matrices vv^T-I/4, and the third is proportional to the Gram kernel of the traceless symmetric tensors v⊗v⊗v-(v_i δ_jk+v_j δ_ik+v_k δ_ij)/6. For the last kernel the tensor inner product is t³-t/2, by direct contraction. Therefore summing f over all ordered pairs in an m-point code gives at least (83/240)m², while off-diagonal nonpositivity gives at most m f(1). The ratio f(1)/(83/240)=4477/498 is less than 9. There are at most eight points in each cap, so |C|≤24+16=40.

## Scope

These are conditional exclusions of cardinalities 41, 42 and 43. They build on the frozen D5 lower construction and complement the frozen constraint on the number of exact antipodal pairs in a 43-point code through a metric restriction. They give no unconditional exclusion. The exact orthonormal-axis case follows from the perturbed result. No literature novelty claim is made.
