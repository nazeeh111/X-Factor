# An algebraic reduction for the hot-preparation question

Use q=(1,r,s,u), d=1−r, p=1+r, n=p+s, N=n+u. Denote the conductances in order by A,B,C,D,E,F and set P=(D−B)/2, Q=(E−C)/2. Strict applicable signs imply P,Q>0, F>E and the upper-branch expressions positive even on the lower branch. In fact the upper expression divided by q_i is (1−z)(d_ij−d_ik)+(z+q_k/(2q_i))(d_jk−d_ik). At K≥1 positivity requires d_jk>d_ik. At K≤1 the latter follows from the lower expression and hence d_ij>d_ik.

Use the weighted inner product with weights q. The nested contrast vectors (1,−1/r,0,0), (1,1,−p/s,0), (1,1,1,−n/u) after normalization give an orthonormal basis of the centered subspace. The matrix of L=−Mᵀ there has strictly negative off-diagonals, by the pairwise Dirichlet form and D>B, E>C, F>E. Thus its lowest eigenvector can be chosen with all three coefficients strictly positive. In particular f1>f2, f4<0. Write, after scaling,

    f = (m+1,m−1,m−v,m−w),  m=(−d+sv+uw)/N.

Let λ be the slow positive decay rate and subtract λ/N from each conductance. The modified Laplacian kills f because it is centered. Denote the shifted A, (B+D)/2, (C+E)/2, F by α,β,γ,φ, respectively. The row equations give

    (d+p v)β=(p+d v)P+u(w−v)φ
    (d+p w)γ=(p+d w)Q+s(v−w)φ
    p α=−s(β−vP)−u(γ−wQ).

Since f4<0, d+n w−s v>0. Since w>−1 whenever v≥0, F>E implies (d+n w−s v)φ>2(1+w)Q>0 in this case. Upper branch positivity at 123 and 124 reads

    0 < R3 = v(nβ−dP+uφ)−u[Q+w(φ−γ)]
    0 < R4 = w[(p+u)γ−dQ+sφ]−s[P+v(φ−β)].

If 0≤v≤1 and w≤0 then d+p w>0, γ≥p Q/d, and β≤(p+d v)P/(d+p v). Thus R4<0, impossible. If v=0 and w>0 then R3<0. Hence v cannot vanish. Continuity by interpolation in the convex strict inequalities with A=B=C=1,D=E=2,F=3 (where f2=f3=f4) shows v>0 throughout.

When 0<v≤1 and w<v, substituting the bound for β in R4, keeping the term u(w−v)φ, and using γ<φ gives

    w > s v [d+(p+u)v]/[N d+n(p+u)v] ≥ s v/n−d/12.

Indeed the deficit from s v/n is s v u d/[n(Nd+n(p+u)v)] ≤ d s u/[n²(p+u)] ≤ d/12. The bound also holds if w≥v.

For v≥1 and w<v, positivity at 134 implies γ−Q < k φ with k=3s/(2+s), since β−P≤0 and (s+u/2)/(1+u/2)≤k. If w≤1, the γ equation gives w>(s v−k d)/(s+p k). If w≥1, use Q<(d+n w−s v)φ/(2(1+w)) in γ−Q to get w>(s v+r−k)/(s+r+k). Both bounds are affine in v. They furnish candidate half-planes for proving a uniform derivative sign.
