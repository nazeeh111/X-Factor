# The exact boundary in preparation and energy span

This completes the proof in reduction.md. Use its notation. For every fixed hot inverse-temperature ratio 0 < h < 1 and every span L₄ > 0, the necessary and sufficient condition for existence of an example with x₄=L₄, strict m > 0 and some h < c < 1 giving strict reversal is

    ((1−h)L₄−1) exp(−h L₄) > 3.                                    (8)

The energies x₂,x₃ and all conductances are free in this existence statement. No uniform lower bounds on the sizes of the margins are imposed.

## 1. Reducing the derivative to affine functions

Assume (8) fails. For every t in [h,1],

    ((1−t)L₄−1) exp(−t L₄) ≤ 3,

since both factors decrease while the first is positive. Put

    X=t x₂,    Y=t x₃,    Z=t L₄,     R=exp(−X), S=exp(−Y), U=exp(−Z),
    T=1+R+S+U,       μ=(X R+Y S+Z U)/T,
    a=max(9,1/t−1),  b₀=1+a,          ρ=R^b₀,  σ=S^b₀.

Here R denotes a weight. These choices imply

    r ≥ ρ,    s ≥ σ,    d ≤ b₀ X,    r/s ≤ exp(b₀(Y−X)),
    a Z U ≤ 3+U,      b₀ Z U ≤ (10/9)(3+U).                         (9)

Indeed if a=1/t−1 the first bound on a Z U follows directly by failure of (8) at t. If a=9, maximize (9Z−1)exp(−Z) to obtain 9 exp(−10/9)<3. The inequality exp(10/9)>3 follows by summing the Taylor series through degree four. The other estimates use 1/t ≤ b₀ and b₀/a ≤ 10/9.

Differentiating the normalized amplitude gives

    t T b'(t) = A₀+v B₀+w C₀,
    A₀=X R+μ(1−R),   B₀=S(Y−μ),   C₀=U(Z−μ)>0.                      (10)

For 0 < v ≤ 1, use the last bound in (6). To prove strict positivity it suffices to check the resulting affine expression at v=0 and v=1. For v ≥ 1, (7) gives two possible affine lower bounds. Check their values at v=1 and their slopes.

The endpoint at zero is positive since A₀ > d C₀/12. In fact if X ≤ 1, then R ≥ 1/e > 1/3, U ≤ R and

    d C₀ ≤ b₀ X Z U ≤ (10/9) X (3+R) < 12 X R.

If X ≥ 1, then C₀ < Z U ≤ X R by monotonicity.

## 2. All three values at v=1

Write g=2a/3. The three bounds on w at v=1 coming from (6), (7) can respectively be decreased to

    c₁ = σ/(2+σ) − (1−ρ)/12,
    c₂ = (3ρ−1+σ)/(5+σ+3ρ),
    c₃ = (1+2σ)/(7+2σ).                                           (11)

For the first, use s/n ≥ s/(2+s). For the second, (s−kd)/(s+pk) = (3r−1+s)/(5+s+3r), increasing in r and s. For the third, minimize (s+r−k)/(s+r+k) over r ≥ s at r=s and then use s ≥ σ. Each cᵢ is strictly below 1/3.

Put J=X R+Y S and H=(1−c)(1+R+S)−2. For any coefficient c < 1/3, the condition H ≤ g J implies

    T(A₀+B₀+c C₀) = 2J − U[H Z−(1−c)J]
                  > J [2−U(g Z−2/3)] ≥ 0,                         (12)

using (9) in the last step.

To verify H ≤ g J, use the elementary inequality for ξ > 0 and V=exp(−ξ),

    V−V^b₀ ≤ (a/2) ξ V (1+V^a) ≤ (a/3) ξ V (2+V^b₀).             (13)

The first follows by bounding the integral of exp(−y) from zero to aξ by its trapezoid, and the second by 3V^a−2V^(a+1) ≤ 1 (increasing on [0,1]).

* For c₁, if R < 5/12 then H ≤ (13/12)(1+2R)−2 < 0. Otherwise

      H ≤ 2(S−σ)/(2+σ)+(1−ρ)/4 ≤ g Y S + b₀ X/4 ≤ g J,

  using (13) and b₀/4 ≤ (5/12)g since a ≥ 9.

* For c₂, put W=5+σ+3ρ. Then

      W H = 6(R−ρ)+2(3S−2−σ).

  The first term is at most g(6+3ρ) X R by (13), and the second is at most 2(S−σ) ≤ 2a Y S = 3g Y S. If Y ≤ 1, then X R ≤ Y S and the sum is at most g W J. If Y > 1, the second term is less than 6/e−4 < −6/5. Either 6R ≤ g W X R and we are done, or g X R < 6R/W ≤ 6/5. In the latter case the excess of the first bound over g W X R is at most g X R and the negative second term absorbs it.

* For c₃,

      (7+2σ) H = 6(R+S)−8−4σ ≤ 4(S−σ) ≤ 4a Y S.

  Since 4a/7 < g this suffices.

## 3. Both slopes at v ≥ 1

For the lines in (7), the slopes are s/(s+p k) and s/(s+r+k). Decrease them respectively to

    l₁ = (2+σ)/(8+σ),
    l₂ = 1/[1+exp(b₀ D₀)+3/(2+σ)],     D₀=Y−X.

This uses p ≤ 2 and (9). Both lowered slopes are positive and at most 1/3. We show B₀+l C₀ ≥ 0 for either. For Y ≥ 1 this is immediate because μ < 1, by (y−1)exp(−y) ≤ exp(−2) for each of the three positive arguments and 3 exp(−2)<1.

Suppose Y < 1, so X R ≤ Y S. Expand

    T(B₀+l C₀) = S(Y+D₀ R) + U[(1−l)S Y−l X R]
                 − Z U [S−l(1+R+S)].

The middle term is at least U S Y/3. Thus it suffices to prove

    Z U [S−l(1+R+S)]/S ≤ (1+U/3)Y+D₀ R.                            (14)

For l₁, using R ≥ S,

    (8+σ)[S−l₁(1+R+S)] ≤ 4S−2−σ−σS ≤ 2(S−σ) ≤ 2a Y S.

Hence the left side of (14) is at most (a Z U/4)Y ≤ Y.

For l₂ put z=3/(2+σ) ≥ 1. Then

    [S−l₂(1+R+S)]/S
      = [exp(b₀ D₀)−exp(D₀)+z−exp(Y)]/[1+exp(b₀ D₀)+z]
      ≤ [exp(b₀ D₀)−1]/[2+exp(b₀ D₀)] + (1−σ)/(7+2σ)
      ≤ b₀ (3D₀/8 + Y/7).                                         (15)

For the first inequality use (z−1)/(2+z)=(1−σ)/(7+2σ). For the second, 1−σ ≤ b₀ Y and

    (3/8)y(2+exp(y))−exp(y)+1 ≥ y(6−6y+y²+y³)/48 ≥ 0   (y≥0).

The first four nonconstant terms of the Taylor expansion give this polynomial and all subsequent coefficients are positive. For y ≤ 1 its sign is immediate, and for y ≥ 1 use 6−6y+2y² > 0.

Let P₀=3+U and q₀=5P₀/12. By (9), (15), the left side of (14) is at most (10/9)P₀(3D₀/8+Y/7). To compare this with the right side we need

    (q₀−R)D₀/Y ≤ (11/63)P₀.

Indeed q₀ > 1, R ≥ 1−X and D₀/Y ≤ 1−X because Y ≤ 1. Therefore

    (q₀−R)D₀/Y ≤ (q₀−(1−X))(1−X) ≤ q₀²/4
                 = 25 P₀²/576 ≤ (25/144)P₀ < (11/63)P₀.

This proves (14). Consequently (10) is strictly positive on [h,1]. Since b(1)=0, we have b(h)<b(c)<0 whenever h < c < 1 in the specified orientation. Thus strict reversal is impossible whenever (8) fails.

## 4. Attainment on the open side

For any fixed 0 < h < 1 and L₄ satisfying (8), take for small ε > 0

    x=(0,ε²,ε,L₄),       (A,B,C,D,E,F)=(1/2,1,1,2,1+ε²,1+2ε²).

All inequalities (1) hold strictly for sufficiently small ε. For 123 and 124 the upper expressions are respectively −(1−r)/2+r+s/2 and −(1−r)/2+(r+u/2)ε², both positive using 1−r ≤ ε² and r → 1. For 134 and 234 the terms in (1) are nonnegative with strictly positive second terms.

At ε=0 the first three masses are equal and all edges to state four have conductance one. The first-three centered subspace with f₄=0 is invariant, with eigenvalues (7±√7)/2 + u, from the three-vertex Laplacian with weights 1/2,1,2 (nonzero roots of λ²−7λ+21/2), shifted by u. The remaining centered eigenvalue is 3+u. The lowest is simple. Write ℓ=(7−√7)/2. With f₁−f₂=2, its third entry tends to f₃* = −1/(9/2−ℓ) < 0 by row three and centering. This normalization is valid because a nonzero vector of this eigenspace cannot satisfy f₁=f₂ (use rows one and two).

For ε > 0, row four and centering give

    (1+rE+sF+u−λ) f₄ = r(E−1)f₂ + s(F−1)f₃.

The coefficient tends to 3−ℓ > 0, and eigenvector continuity implies f₄=O(ε²). Subtract the centered bath numerator from b(t)'s numerator. For every fixed t in (0,1) this gives

    lim ε→0 b(t)/ε = f₃* (1−t)/(3+exp(−t L₄)).

The positive function (1−t)/(3+exp(−t L₄)) has positive derivative at h precisely when (8) holds. Thus one can fix c slightly larger than h and then take ε small enough to obtain |b(h)| < |b(c)|. The limiting ε=0 system is only used to prove existence with distinct energies at positive ε. As ε tends to zero the triplet margin tends to zero. This establishes the stated strict-sign boundary.
