# A sharp hot-preparation exclusion and a small-span example

## Main result

For the four-state process of the question with **any** strictly ordered finite energies, positive symmetric conductances and m>0, the hot target is impossible. In fact define θ by

    ((1−θ)/θ) exp(−1/(1−θ)) = 3,    0.098991578113852 < θ < 0.098991578113853.

Then for θ ≤ h < c < 1 one always has |b(h)| > |b(c)|. This rules out even a strictly positive G under target 1, independently of the prescribed margin sizes and with no energy cutoff. The bound θ is sharp if the only margin requirements are m>0 and G>0. The sharpness argument does not assert that either prescribed numerical margin can be maintained up to θ.

The left side defining θ is continuous and strictly decreasing from infinity to zero on (0,1). The interval code first verifies opposite signs at 0.098 and 0.1, then bisects 90 times using the endpoint exponential enclosure described below. The conclusion extends the supplied hot exclusion over a one-parameter family to all allowed inputs. It is consistent with the supplied Petkov example at h near 0.02, and goes beyond a finite search with a fixed x2 and bounded span.

## Proof and independent check

Read the proof below in order. For the two finite interval inequalities and the bracket on θ, run `python3 -B -S evidence/hot.py` in a fresh directory with the evidence folder present. The only local dependency is evidence/certify.py, which implements outward-rounded integer intervals. No parameter search or numerical eigensolver enters the exclusion. The small-span example at the end is logically independent.

For clarity, L = −M^T acts as (Lf)_i = Σ_j q_j d_ij(f_i−f_j). Its quadratic form in the q-weighted inner product is Σ_{i<j} q_i q_j d_ij(f_i−f_j)², so L is self-adjoint, its kernel consists of constants, and its other eigenvalues are positive. Any eigenfunction with nonzero eigenvalue has q-weighted mean zero. In particular b(1)=0.

# Slow eigenvector restrictions

Write energies as 0,x,y,z and bath weights as 1,r,s,t. Denote P=1+r, Q=P+s, T=Q+t, δ=1−r. Parameterize the conductances by

    d12=U, d13=V, d14=W, d23=V+A, d24=W+B, d34=W+B+C.

In any triple with conductances a,b,d in the corresponding order, set Z=q_j/q_i, H=q_k/q_i. After division by q_i the high-K residual is (1−Z)(a−b)+(Z+H/2)(d−b). At the switch a=(b+Zd)/(1+Z), this equals (2Z/(1+Z)+H/2)(d−b). It increases with a. Thus positive applicable residual always implies both d>b and positive high-K residual, on either side of the switch. In particular A,B,C>0, and

    V−U < (r+s/2)A/δ,   W−U < (r+t/2)B/δ,
    W−V < (s+t/2)(B+C)/(1−s).                                   (1)

For the slow mode choose sign and scale so that f1−f2=1. Use coordinates α=f1−f2, β=(f1+r f2)/P−f3, γ=(f1+r f2+s f3)/Q−f4 on functions modulo constants. All three coordinates are strictly positive with this choice. To see this, set Vb=V+rA/P, Wb=W+rB/P and D=B/P+C. In these coordinates the action of −M^T is

    [PU+s(V+A/P)+t(W+B/P), −s(A+tB/Q), −tB]
    [−r(QA+tB)/P², Q Vb + t(Wb+P D/Q), −tD]
    [−Tr B/(PQ), −TsP D/Q², T(Wb+sD/Q)].

This follows by taking the three indicated differences after applying L. All off-diagonals are negative. Subtracting from a sufficiently large scalar times the identity gives a strictly positive matrix. Its Perron eigenvector corresponds to the smallest of the three positive decay rates, giving the claim. Equivalently, positivity follows by minimizing the quadratic form in these orthogonal weighted contrasts after replacing coefficients by their absolute values.

Define u=Pβ and v=Pγ+s u/Q. Up to addition of a constant the entries P f_i are r,−1,−u,−v. Both u,v are positive, and F=Qv−su>0. Let Δ=u−v and k=v/u. Subtracting the first coordinate eigenvalue equation from the second and the second from the third, after dividing by the respective nonzero coordinates, yields

    P²u(V−U) = A(1−u)(su+rQ)+tB(1−u)(v+r)−tPCΔ,                    (2)
    [W−V+(r/P)(1−1/u)(B−A)] F
        = Δ[(s+t k)(B/P+C)+rT B/(Pu)].                            (3)

When u≤v and u<1, (1) and (2) give P²u(r+s/2)/δ > (1−u)(su+rQ). The difference of the two sides factors as (2u−δ)(rP+s(r+δu/2))/δ, so u>δ/2. This holds trivially for u≥1.

Suppose u>v and u≤1. Substitute (2) into (3) to eliminate V−U. With J=t(v+r)+rP the resulting identity is

    (W−U)F = B[Δ(su+tv+rT)/(Pu) + F(1−u)J/(P²u)]
             + CΔ s[1+t(1−k)/P] + A F s(u+r)(1−u)/(P²u).

The last two terms are nonnegative. Since F=Pv−sΔ<Pv and su+tv+rT>J, (1) gives

    (r+t/2)/δ > Δ J/(P²uv) + (1−u)J/(P²u) = (1−v)J/(P²v).

The same factorization shows v>δ/2. Retaining F in the preceding identity gives the stronger estimate, with L0=rP+t(r+δv/2),

    (2v−δ)L0 > sΔ[P(1+t/2) − tδ(v+r)(1−u)/(Pu)].

For instance, multiply the bound on (W−U)F by Puδ, collect the terms without Δ using F=Pv−sΔ and Δ=u−v, and use P²v(r+t/2)−δ(1−v)J=(2v−δ)L0. Since P(1+t/2)−L0=δ[P+t(1−v)/2]>0, it follows that

    2v−δ > sΔ − δ/3.                                             (4)

Indeed the subtracted error is bounded by δ st/[r(P+t)] ≤ δ r/(P+r) ≤ δ/3, using Δ≤u, v+r≤P, L0≥r(P+t) and t≤s≤r.

The more precise error estimate needed below is

    2v−δ > sΔ − ε,   ε = δ st/[r(P+t)] ≤ δ t/P.                    (5)

Finally suppose u>v and u≥1. From (1), (3) and A>0, with J0=(s+t/2)/(1−s), at least one of these inequalities holds:

    (P J0+r) F > [s+t k + rT/u] Δ,      J0 F > (s+t k) Δ.          (6)

Indeed these result from comparing the coefficients of B and C, respectively, after relaxing the left side upwards, dropping its nonpositive A term. To see v>δ/2, suppose otherwise. Then 0<F≤P(δ−s)/2 and

    J0(δ−s) = s+t/2 − r(s+t/2)/(1−s) < s+tδ/2.

On the right of the second inequality of (6), (s+t v/u)(u−v)≥(s+t v)(1−v)≥(s+tδ/2)P/2. The last step follows since t<s, so the expression decreases in v on [0,δ/2]. The first inequality has the additional lower bound rTP/2 from rT(1−v/u), and (P J0+r)(δ−s)<P(s+tδ/2)+r(δ−s)≤s+tδ/2+rT. Both possibilities fail.

In this case put j=v/Δ. Since F/Δ=Pj−s, (6) implies

    Pj > s+H,    H = s(1−s)/[(3/2)P s + r(1−s)].                  (7)

Here J0≤(3/2)s/(1−s) and both P J0+r and J0 are bounded by (3/2)Ps/(1−s)+r.
# Proof of monotonicity for inverse-temperature ratios at least the threshold θ

Use the notation and bounds (1)–(7) above. In particular u,v≥δ/2 for all configurations. Denote the inverse-temperature ratio by b0 and the three upper Gibbs weights by ρ,σ,τ. Write Z=1+ρ+σ+τ. Direct differentiation gives

    N = P Z² b'(b0)
      = P x ρ + σ[(r+u)y + ρ(u−1)(y−x)]
              + τ[(r+v)z + ρ(v−1)(z−x)] − σ τ Δ(z−y).             (8)

The derivative here uses the original normalized projection, with f1−f2=1. The constant discarded in the representation P f=(r,−1,−u,−v) does not affect (8).

For any nonnegative b0, both square brackets in (8) are positive. For instance if u≤1 the first is at least y(2u−δ), with positive slack for u<1 because x>0. If u>1 both terms are positive. Thus the result is immediate for Δ≤0. For Δ>0, N/(σ τ) increases with b0. The first term increases, and the first bracket divided by τ increases for u≤1 since the bracket itself is positive and nondecreasing. For u>1 its two terms after division are positive multiples of exp(b0 z) and exp(b0(z−x)). The other bracket divided by σ works identically. So it suffices to show N>0 at b0=θ.

Henceforth ρ=exp(−θx), σ=exp(−θy), τ=exp(−θz). We have τz≤1/(θ e)<3.76. For y≥4 the mean energy E=(ρx+σy+τz)/Z is less than y since τ(z−y)≤1/(θ e)<y. At fixed x,y,z, the coefficients of u,v in (8) are σZ(y−E) and τZ(z−E), both positive. Replacing u,v by δ/2 gives a positive lower bound by the Δ=0 observation. We may now assume 0<x<y≤4, Δ>0.

## Case u≤1

Since v<u, bound both brackets in (8) from below by y(2u−δ) and z(2v−δ), respectively. Using (5) and 2u−δ=2Δ+2v−δ gives

    N > P xρ − ε(σ y+τ z)
        + Δ σ [(2+s)y − τ((1−s/σ)z−y)].                           (9)

The first line is positive. Indeed ε≤δt/P, and t(σ y+τ z)≤2z exp(−z)≤2/e. For 0<x≤4,

    P xρ/δ = x exp(−θx) coth(x/2) ≥ 2 exp(−0.4) > 1.

For the bracket let a=1−s/σ=1−exp(−(1−θ)y). Maximizing exp(−θz)(a z−y) over z gives the upper bound (a/θ) exp(−1−θy/a). Since a≤(1−θ)y and convexity of the exponential gives a/y≤(1−θ)(1+exp(−(1−θ)y))/2, this bound divided by y is at most

    ((1−θ)/(2θ)) exp(−1/(1−θ))(1+exp(−(1−θ)y)) = (3/2)(1+exp(−(1−θ)y)) ≤ 2+s.

For the last inequality, both sides agree at zero and the right minus the left has positive derivative. This proves (9) positive. The numerical constants follow, for example, from the Taylor lower sums through degree 8 for exp(1), and exp(0.4)≤1/(1−0.4).

## Case u≥1

Hold k=v/u in (0,1) fixed. Then N/u is affine in 1/u. We will check positivity at 1/u=1 and 1/u=0 using the same k at both endpoints. Only inequality (7) is used for the endpoints, so the endpoint values themselves need not be attainable slow modes. Let j=k/(1−k), H as in (7) and D0=P+s+H. Two compact-domain inequalities used below are

    D0 (xρ+yσ) > 3.76 [ρ−r+σ−s−H],                               (10)
    σ D0 [y+ρ(y−x)] > 3.76 [Pσ−(1+ρ)(s+H)].                      (11)

At u=1, v=k, multiplying (8) by 1+j gives

    (1+j)N = (1+j)P(xρ+yσ)
             + τ[z(r+Pj−ρ−σ)+ρx+σy].

The first term is greater than D0(xρ+yσ), and the potentially negative part of the second term has magnitude bounded by 3.76 max(ρ+σ−r−s−H,0). Positivity follows from (10).

At 1/u=0 the limiting value of (1+j)N/u is

    σ(1+j)[y+ρ(y−x)] + τ j[y+ρ(y−x)]
      + τ(z−y)[(1+ρ)j−σ].

Multiply by P. After multiplication, the first term exceeds σ D0 [y+ρ(y−x)], the second is positive, and (11) bounds any negative part of the third by the first. This finishes the proof, subject to checking (10)–(11).

## Reproducible finite interval check of (10)–(11)

Run `python3 -B -S evidence/hot.py` with certify.py in the same evidence folder. The code is self-contained apart from the Python standard library. It divides each left-minus-right by y, writing a=x/y in [0,1] and y in [0,4]. To avoid loss of precision at zero it uses the decreasing function

    φ(t) = integral from 0 to 1 of exp(−tw) dw,     φ(0)=1,

and the exact substitutions

    dr=(ρ−r)/y=(1−θ) a ρ φ((1−θ)x),     ds=(σ−s)/y=(1−θ) σ φ((1−θ)y),
    h0=H/y=s φ(y)/[(3/2)P s+r(1−s)].

The normalized differences to check are therefore

    D0 (aρ+σ) − 3.76(dr+ds−h0),
    σ D0 [1+ρ(1−a)] − 3.76[P ds−s dr−(1+ρ)h0].

All expressions extend continuously to y=0. In hot.py the names R,T,H,D stand for ρ,σ,h0,D0. The box indexed by i,j,n covers a in [i/n,(i+1)/n], y in [4j/n,4(j+1)/n]. For x=a y we enlarge each endpoint outward to an integer multiple of 1/n. Endpoint bounds on the decreasing functions exp(−t), φ(t) enclose their values on the whole interval. For 0≤t≤4 the alternating tail gives lower and upper Taylor sums of φ through degrees 67 and 68, using coefficients (−1)^m/(m+1)!. At endpoints use exp(−t)=1−tφ(t). All algebra uses the integer interval operations of certify.py with scale 10^48. Box subdivision is into four children, beginning with the entire domain and accepting a box only when both lower endpoints are strictly positive. The result is 2230 accepted boxes, largest n=128, lower bounds 0.000041593624805 and 0.309331796409384 respectively. The entire interval 0.098≤θ≤0.1 is enclosed by using the corresponding ranges for θx, θy, 1−θ and its products with x,y. No assumption of monotonicity of the two differences is made.

# Completion and sharpness

For f1−f2=1 we proved b'(b0)>0 on [θ,1]. As b(1)=0 this gives b(h)<b(c)<0 there, proving the claimed strict exclusion. The normalization and sign of a slow eigenvector have no effect on the modulus ratio.

For sharpness, fix any h in (0,θ). Use the notation of the proof, take z=1/[h(1−h)], x=y², and let y decrease to zero through positive values. Set

    U=1/2,   V=W=1,   A=1,   B=2y²,   C=y².

For sufficiently small y, both residuals in every triple are positive. The low-K signs follow from A,B,C>0. In the high-K formula divided by q_i, triple 123 tends to 3/2, triple 124 equals −δ/2+2y²(r+t/2)>0 since δ≤y², triple 134 equals 3y²(s+t/2), and triple 234 equals (1−s/r)(1−2y²)+(s/r+t/(2r))y². The energies are distinct at each such y.

The three-coordinate matrix tends to a block diagonal matrix with upper 2 by 2 block

    [5/2+t,    −1 ]
    [−3/4,  9/2+t ]

and third entry 3+t. The smaller block eigenvalue lies strictly below 5/2+t, is simple, and has a positive eigenvector. Thus with α=1 the coordinate u tends to a finite positive limit by continuity of a simple eigendirection. The third equation, whose diagonal stays separated from the slow rate, gives γ=O(y²), since B,D=O(y²). In particular v=s u/Q+O(y²), and Δ tends to a strictly positive limit. Replacing r by 1, x by 0 and v by s u/(2+s) in (8) changes N by O(y²), with h and z fixed. At b0=h this yields

    N/(σΔ y) → 3 − exp(−hz)((1−h)z−1)
              = 3 − ((1−h)/h) exp(−1/(1−h)) < 0.

Indeed the replaced expression is σΔ[(2+s)y−τ((1−s/σ)z−y)] with Δ likewise replaced. Hence b'(h)<0 for sufficiently small positive y.

To check the sign of b(h), the mean-zero eigenfunction is the sum of three contrasts with coefficients α,β,γ>0. For the i-th contrast put p=q1+...+q_i. Its first i entries are q_{i+1}/(p+q_{i+1}), the next entry is −p/(p+q_{i+1}), and subsequent entries are zero. Each has mean zero under q and exactly one of the three difference coordinates equal to 1, the others zero. Tilting q by the strictly increasing factors exp((1−h)x_j) makes each contrast's expectation strictly negative. Thus b(h)<0, and any sufficiently close c>h below 1 gives |b(c)|>|b(h)|. This proves sharpness for strict margins. It also identifies why passing to exactly coincident levels in the argument would lose the effect.


# Additional result on a span of six

Use the generator, preparation convention and applicable residuals of the question. All decimal inputs are exact. My small-span example is

* energies (0, 0.0000001, 0.224, 6)
* conductances (0.000001, 0.99, 1, 2.2, 1.00101, 1.0038) in order 12, 13, 14, 23, 24, 34
* inverse-temperature ratios h = 0.0000001 and c = 0.054.

For the minimum margin and reversal strength I obtain

    0.001010131537216 ≤ m ≤ 0.001010131537217
    0.009576964757897 ≤ G ≤ 0.009576964757898.

Thus the margin exceeds 0.001 and the gain exceeds 0.0095 but falls short of 0.01. This example improves both numbers of the supplied small-span observation. It does not meet the hotter-preparation constraint h ≥ 0.1. It concerns the asymptotic slow projection alone.

| Triple | K (rounded) | Applicable | R/max(a,b,d), lower bound |
|---|---:|:---:|---:|
|123|1594999.97|+|0.769811638932785|
|124|1000505.00|+|0.001010131537216|
|134|1.011806|+|0.001035258483432|
|234|0.455568|−|0.001013677021772|

Here + means K > 1. The limiting triple is 124. Both raw residuals are strictly positive in every triple, as the verification output records. There is no ambiguous branch.

## Verification

Run `python3 -B -S evidence/certify.py` in a fresh directory containing the evidence folder. It uses only Python integers and rational input parsing. An interval is a pair of integers in units of 10^(-48). Operations round outwards, including the reciprocal of an interval of definite sign. For exp(−x) on [0,6], consecutive Taylor truncations at degrees 89 and 90 give lower and upper bounds by the alternating tail estimate. The input checks, branch decisions and all subsequent signs use interval endpoints. Printed bounds round outwards to 15 decimal places.

In more detail, let L = −M^T, so (Lf)_i = Σ_j q_j d_ij (f_i − f_j). Positivity and symmetry of the conductances make L positive semidefinite in the q-weighted inner product with kernel the constants, by its sum of squared differences. In the three coordinates g_i = f_i − f_1 indexed by i = 2,3,4, the induced operator is

    A_ij = δ_ij Σ_k q_k d_ik + q_j(d_1j − d_ij),   d_ii = 0.

Indeed, these are the differences (Lf)_i − (Lf)_1. The weighted mean-zero space is invariant, and the difference map gives an isomorphism on this space. The three roots of det(A − t I) are therefore the positive decay rates. Three disjoint sign-changing brackets exhaust this cubic and ensure simplicity. Bisection gives the enclosures

    [1.038536055628642, 1.038536055628643]
    [2.805844763869631, 2.805844763869632]
    [4.706246850246853, 4.706246850246854].

Taking the cross product of the last two rows at the first root gives a null vector. Append a leading zero, subtract its q-weighted mean, and normalize the first component to 1. The mean is certified nonzero before dividing, so the cross product is nonzero as well. The resulting f is approximately (1, −0.75279447549, −0.30926877928, −0.00096174370). Direct interval evaluation of the normalized expectations gives

    −0.015756250191459 ≤ b(h) ≤ −0.015756250191458
    −0.015908606353857 ≤ b(c) ≤ −0.015908606353856.

Both are negative, so the prescribed gain is 1 − b(h)/b(c).

## Discovery and limits

The search in `evidence/search.cpp` uses floating point, including a cubic solver. It is only a heuristic. To repeat the approximate scan, run `c++ -std=c++17 -O3 evidence/search.cpp -o search` and then `./search`. The exact check above only needs the chosen input. I fixed d14 = 1 and reduced x2 and d12 almost to zero. The high-energy state then has slow eigenvector entry near zero when its three conductances are nearly equal. Between h and c this state's Gibbs weight falls rapidly, increasing the magnitude of the normalized projection despite a declining magnitude of its numerator. Making d23 large can improve mixing of states 2 and 3, but forces d34 − d24 to grow for the 234 margin. I varied d23 and x3, solving approximately for three conductances at the margin constraints and then rounding with slack. The scan fell short of G ≥ 0.01 at m ≥ 0.001. I do not resolve whether both are attainable on a span of six.
