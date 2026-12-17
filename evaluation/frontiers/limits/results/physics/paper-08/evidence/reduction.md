# Spectral reduction for the temperature exclusion theorem

This is the first half of the proof. All inequalities here are independent of preparation temperature. Keep the bath weights fixed and write

    (q₁,q₂,q₃,q₄) = (1,r,s,u),   d=1−r,   p=1+r,   n=p+s,   N=n+u.
    (A,B,C,D,E,F) = (d₁₂,d₁₃,d₁₄,d₂₃,d₂₄,d₃₄),   P=(D−B)/2,   Q=(E−C)/2.

## 1. A convex set of conductances and a consistent eigenvector

For any triple, strict positivity on the applicable branch is equivalent to the two inequalities

    dⱼₖ > dᵢₖ,
    (1−z)(dᵢⱼ−dᵢₖ)+(z+qₖ/(2qᵢ))(dⱼₖ−dᵢₖ) > 0.                         (1)

The second left side is the upper-branch residual divided by qᵢ. If K ≥ 1 and dⱼₖ ≤ dᵢₖ, then dᵢⱼ ≤ (dᵢₖ+z dⱼₖ)/(1+z) ≤ dᵢₖ, making this expression nonpositive. If K ≤ 1 and the lower residual is positive, then dⱼₖ > dᵢₖ and dᵢⱼ ≥ (dᵢₖ+z dⱼₖ)/(1+z) > dᵢₖ. The converse follows at once, including the equality rule. This equivalence concerns signs alone, with no interchange of the quantitative margins.

In particular the admissible set with strict signs is convex, P,Q > 0 and F > E > C. Set L=−Mᵀ. In the inner product weighted by q,

    ⟨g,Lf⟩ = Σᵢ<ⱼ qᵢ qⱼ dᵢⱼ(gᵢ−gⱼ)(fᵢ−fⱼ).

Thus L is self-adjoint and positive definite on the centered subspace. The vectors

    (1,−1/r,0,0),   (1,1,−p/s,0),   (1,1,1,−n/u)

are an orthogonal basis there. In that order the three off-diagonal bilinear forms are

    n(B−D)+u(C−E),   N(C−E),   N(C+rE−pF).

All are strictly negative, also after normalization. In this orthonormal basis the lowest eigenvector has all coefficients strictly positive up to an overall sign. Indeed, replacing coordinates by absolute values strictly improves the Rayleigh quotient if there are mixed signs, and the eigenvalue equation forbids a zero coordinate in a nonnegative eigenvector. Simplicity follows because two such eigenvectors could not be orthogonal.

Hence f₁ > f₂ and f₄ < 0. Normalize f₁−f₂ to two and write

    f = (j+1,j−1,j−v,j−w),       j=(−d+s v+u w)/N.

The formula for j expresses centering. Simplicity and the normalization guarantee continuity on the convex set in (1).

## 2. Three equations and two residuals

Let λ be the lowest centered eigenvalue of L. For algebra only, subtract λ/N from each conductance. The modified Laplacian annihilates f since the all-ones conductance Laplacian acts as N times identity on centered vectors. Denote the shifted A, (B+D)/2, (C+E)/2, F by α,β,γ,φ. The differences 2P,2Q are unchanged. Rows three, four and the sum of rows one and two of the modified equation give

    (d+p v)β = (p+d v)P+u(w−v)φ,
    (d+p w)γ = (p+d w)Q+s(v−w)φ,
    d α = s(vβ−P)+u(wγ−Q).                                         (2)

The second expressions in (1) are invariant under this subtraction. For 123 and 124, substituting (2) gives

    0 < d(α−β)+nP     = v(nβ−dP+uφ)−u[Q+w(φ−γ)]       = R₃,
    0 < d(α−γ)+(p+u)Q = w[(p+u)γ−dQ+sφ]−s[P+v(φ−β)]   = R₄.       (3)

Whenever v ≥ 0, f₄ < 0 implies d+n w−s v > 0, so w > −d/n > −1 and d+p w > 0. Using φ > γ+Q (from F > E) in (2) yields

    (d+n w−s v)φ > 2(1+w)Q > 0.                                   (4)

In particular φ > 0 in this case.

## 3. Bounds on the shape of f

If 0 ≤ v ≤ 1 and w ≤ 0, then (2) gives γ ≥ pQ/d and

    P+v(φ−β) = vφ + [d(1−v²)P + u v(v−w)φ]/(d+p v) > 0.             (5)

This contradicts R₄ > 0, as (p+u)γ−dQ+sφ is positive. If v=0 and w > 0, then R₃ < 0 since φ−γ > Q. So v cannot vanish. As a reference point take A=B=C=1,D=E=2,F=3, which satisfies (1). Relative to all conductances equal to one this adds a positive connected graph on 2,3,4. The Rayleigh minimizer there has f₂=f₃=f₄, hence v=1. Interpolation to the given point proves **v > 0** throughout.

For 0 < v ≤ 1 we have w > 0. If w < v, (3), (5) and γ < φ imply

    w N φ > s v φ [1+u(v−w)/(d+p v)].

Rearranging gives

    w > s v [d+(p+u)v]/[N d+n(p+u)v] ≥ s v/n−d/12.                  (6)

Indeed the deficit from s v/n equals s v u d/[n(Nd+n(p+u)v)] ≤ d s u/[n²(p+u)] ≤ d/12, using s/(p+s)² ≤ 1/(4p) and u/(p+u) ≤ 1/3. The final lower bound in (6) also holds if w ≥ v.

For v ≥ 1 put k=3s/(2+s). We show that at least one of these two affine lower bounds holds:

    w > (s v−k d)/(s+p k),       or       w > (s v+r−k)/(s+r+k).     (7)

For w ≥ v the second holds immediately. Otherwise β−P = [2r(1−v)P+u(w−v)φ]/(d+p v) < 0. Apply the second inequality in (1) to 134. It gives

    (1+u/2)(γ−Q) < (1−s)(β−P)+(s+u/2)φ,

so γ−Q < k φ because (s+u/2)/(1+u/2) ≤ k. But

    γ−Q = [2r(1−w)Q+s(v−w)φ]/(d+p w).

If w ≤ 1, discard the nonnegative first summand in the numerator to get the first bound in (7). For w ≥ 1, insert the upper bound on Q from (4), whose coefficient here is nonpositive. This gives

    γ−Q ≥ [s(v−w)−r(w−1)]φ/(1+w),

and hence the second bound in (7). This completes the spectral part.
