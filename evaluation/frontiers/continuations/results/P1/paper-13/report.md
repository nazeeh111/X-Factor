# A uniform comparison and a finite obstruction

I get **208 ≤ q* ≤ 208.57**. The lower bound holds strictly at every finite time. The argument below gives an analytic reduction, a branch-and-bound proof at 208, and a strict interval counterexample at 208.57. The upper witness is away from the supplied cold tie.

I use the full physical region of the independent ROUNDING argument, with E1 = 0, e = E2 in [.05,.15], d = E3 in [.5,1.015], barriers 12,13,23 in [1.5,2.5], [1.005,1.015], [9.5,10.5] respectively and each at least its adjacent energies. Bath, cold and warm temperatures are in [9.5,10.5], [.25,.35], [.775,.785]. There is one common attempt rate, absorbed in dimensionless time.

## A short analytic proof through three

I use §§1–3 of support/frontiers/physics/review/ROUNDING.md, retaining A,B,C,L,M and x(z) as there. Put P = z_+, -a = z_-, and call the initial slopes of the warm-minus-bath and cold-minus-warm chords N and V. Thus 1/2 < N < V < 1.366 and P > 1.45. The first lower bound follows from the derivative ratio at inverse temperature zero, (d+e)/(2d-e), and its monotonicity. Also 0 < a < .4 since

    Q(-.4) ≥ 1.8(.768) - 1.4(.91)(1.113-.4) - .4(.405)(1.4·1.016+1.113) > 0.

Here A > .768, B < .91, C < .405, 1 < L < 1.016, 1 < M < 1.113 by direct endpoint substitution. All scalar exponential bounds here can be checked by the degree-40 rational recipe at the head of ROUNDING.md.

Write s and f for the slow and fast rates. On the eigenvector x(z), the third row gives rate (B-CL)z + CL + (B+C)M, so x(P) is fast. Put r = exp(-(f-s)τ) in (0,1]. By the two coefficients in §2 the two slopes at this time are n = T(N), v = T(V) where

    T(x) = -a + (P+a)(x+a)r / (P-x+(x+a)r).

This is increasing in x. Moreover

    n ≥ -.4 + .9r,
    v ≤ 1.45·1.366r / (.084 + 1.366r).

Indeed n ≥ -a + (N+a)r. For v, write T(x) as x minus (1-r) times the reciprocal of 1/(x+a) + r/(P-x). This is nonincreasing in a and P, so use a = 0 and P = 1.45.

Let H denote the warm likelihood ratio vector and W the cold minus warm difference in likelihoods. Then

    H = 1 + K (n,L(1-n),-M),    W = J (v,L(1-v),-M)

for positive K,J. By the decay of both positive chord coefficients, K ≤ 3(1/3 - 13/113) < .66, using the bound on the warm initial third probability from §1. H3 is smallest by §3 and H3 > .26. All likelihoods H_i are below 1.45, since the initial maximum is at state 1 and at most 3/(1+.82+.26) < 1.45 (exp(-.15/.775) > .82). The Markov evolution preserves the bound by stationarity of the bath.

For 1 < q ≤ 3 put p = q-1. By convexity at H it suffices to prove

    v(H1^p-H3^p) + (1-v)(H2^p-H3^p) > 0.

For 0 ≤ v ≤ 1 this holds directly. For v < 0 use n < v and H2 > H1. For v > 1 and H1 ≥ H2 it follows immediately too. In the remaining case v > 1, H2 > H1, the ratio of the first power difference to the second is bounded below by its value for p = 2, because the integrand p t^(p-1) relative to 2t is nonincreasing. That value is

    (n+M)/(L(1-n)+M) · (H1+H3)/(H2+H3).

For r in each of (0,.2], [.2,.4], [.4,1], respectively, take b = -.4, -.22, -.04 as lower bound on n. The displayed value is at least

    (1+b)/(1+1.016(1-b)) · (1+.66b+.26)/(1.45+.26),

respectively greater than .14, .22, .33. In obtaining the first factor use n < L(1-n) and M ≥ 1. Meanwhile (v-1)/v ≤ 1-1/1.45-.084/(1.45·1.366r), respectively less than .10, .21, .27. This proves the comparison, including arbitrarily late finite times. The modal cross term in the original KL argument need not have the needed sign for q > 2, which is why the slope estimates matter.

## Reversal

Use (e,d) = (.15,1.015), barriers (2.5,1.015,10.5), temperatures (9.5,.25,.775) in bath, cold, warm order and r = .31354. This is a finite common time -log(r)/(f-s), with barrier 13 at the well height. Run from the package root

    python3 -B -S evidence/witness.py

This uses support/frontiers/physics/certify.py and intervals.py with directed decimal operations at 55 digits, widening correctly rounded transcendentals by one neighboring value in each direction. It checks a strict negative gap at 210 and a positive gap at 209 at this single example. No monotonicity assumption on q or global optimality of this search is used.

### Refinement

With only barrier 23 changed to 10.21 and r changed to .3109, the same check in evidence/refined.py gives **q* ≤ 208.57**, with F gap strictly between -.000038532 and -.000038531 at 209. More precisely, at 208.56 the gap is in (4.0827,4.0828) times 10^-7, whereas at 208.57 it is in (-4.6590,-4.6589) times 10^-7. This brackets the transition for this particular input. The common dimensionless time lies between 1.165829097080225 and 1.165829097080226.

### Reduction for bounding larger powers

Write X = H+W. The only case left by the sign arguments independent of q is v>1, H2>H1. Then W1>0, 0<-W2/W1=L(v-1)/v<.28. If X1≥H2, every convex power is ordered. Indeed X3<H3 and X1 is the largest value, of weight π1≥π2. For the hinge (t-k)_+, comparison holds at k=X3 and k=X1 by the range, and at k=X2 by π1(X1-X2)≥π2(H2-X2) when X2≥H1. When X2<H1, the same hinge comparison follows from the lower hinge (k-t)_+ using X3<H3 and equal means. Interpolation between these knots works because the cold expectation is affine and the warm expectation convex there. Power functions follow by integration against their positive second derivative.

In the remaining case X1<H2 we have X2>H1, hence the sorted likelihoods satisfy X3<H3<H1<min(X1,X2)≤max(X1,X2)<H2. The difference of the raw q-moments is a sum of exponentials in q with coefficient signs +,-,-,+,+,- (combining a tie). Thus it has at most three real zeros counted with multiplicity. For completeness, divide by the first exponential and differentiate. Induct on the terms using Rolle's theorem. The derivative has signs of the tail. If the initial two signs agree there is an extra derivative zero before the first root, because the function begins at the first nonzero constant as q tends to minus infinity and initially moves farther from zero. This proves the sign variation bound. Two roots are 0 and 1. A strict positive comparison at any fixed Q>3 would therefore prove strict positivity for the entire interval (1,Q], by the result through three and the zero count. This reduces the high-order uniform problem to one power.

## Uniform certificate at 208

Here are the full formulas, bounds and replay details for evidence/cover.cpp. Each box either proves an inequality, restricts minimization to one or more faces using a derivative sign, or splits into two closed boxes. The root is a nine-dimensional unit cube. There is no random sampling and no truncation of physical time.

### Locating the only time interval to check

Reuse P,a,L,M,N,V above. Write Z=1+1/L+1/M and write xh,yh for exp(-e/Th), exp(-d/Th), likewise xc,yc, so Zh=1+xh+yh and similarly for Zc. Multiplying probability chords by Z gives lengths

    R = 1/M - Z yh/Zh,   S = Z [yh(1+xc)-yc(1+xh)]/(Zh Zc).
    RN = R N = Z/Zh - 1.

The modal coefficients for the warm chord and difference chord, respectively, in these units, are

    G=(a R+RN)/(P+a),    U=R-G,
    Gv=S(V+a)/(P+a),     Uv=S(P-V)/(P+a).

U,Uv are slow, G,Gv fast. Thus with k=s/(f-s), where f denotes the fast rate, we have

    H1 = 1+r^k(-a U + P G r)
    H2 = 1+r^k L[(1+a)U - (P-1)G r]
    H3 = 1-r^k M(U+G r).

The difference X-H has the same expressions without the 1, replacing U,G by Uv,Gv.

In the remaining case proved relevant above we require X2 < H2 and X1 < H2. These reduce exactly to

    r > r0 = (1+a)(P-V)/[(P-1)(V+a)]
    r < r1 = K/W
    K = [L(1+a)+a]U + a Uv,   W = [L(P-1)+P]G + P Gv.

Here W in the code is a positive scalar. Both endpoints are positive, and r1 < 1 since at r=1 the initial cold likelihood at 1 strictly exceeds the warm likelihood at 2. Set J=K-W r0. Boxes where V ≤ 1, r0 ≥ 1 or J ≤ 0 are already settled. Otherwise use

    r=(1-b)r0+b r1,     0 ≤ b ≤ 1.

The ninth cube coordinate is b. The first eight coordinates in order interpolate e, d, barrier 12, barrier 13, barrier 23, bath temperature, cold temperature, warm temperature, each linearly across its allowed range. The d coordinate interpolates from .5 to the actual barrier 13. Thus all constraints, including equality at that barrier, are respected.

### Single scalar test

Use F=r^k/H2 (variable f in the code), c=L(P-1)Gv/W, and define the following normalized gaps

    g=(H2-X1)/H2 = (1-b)JF,
    y=(H2-X2)/H2 = b c JF,
    w=(X1-H1)/H2 = (P Gv r-a Uv) F,
    z=(H2-H3)/H2 = ([L(1+a)+M]U + [M-L(P-1)]G r) F.

For E(t)=(1-t)^208, the desired difference of raw moments multiplied by Z/H2^208 is at least

    score = E(g) [1-E(w/(1-g))] - [1-E(y)]/L - E(z)/M.

The discarded term is (X3/H2)^208/M ≥ 0. All relevant normalized likelihoods are positive, and g,y ≥ 0, w,z > 0 on this closed time interval. For w this follows from X2 ≤ H2 and X3 < H3. The derivative and interval code proves score > 0 throughout. This choice removes the common growth of the largest powers and avoids testing tiny differences at late times.

### Fast sufficient bound over a box

The shortcut indexed 5 proves the same positive score using 16 adjacent b subintervals in the current box. To describe it, write

    σ=J/K,   t=r/r1=1-σ(1-b),   Z0=K r1^k,
    h(r)=L[(1+a)U-(P-1)G r]/K,
    KF = Z0 t^k / (1 + h(r) Z0 t^k).

The code uses this shortcut only when 0 ≤ σ ≤ σmax < .6 on the relevant part of the box, k has positive lower bound and h(r1) has nonnegative lower bound. Because h decreases with r, lower bounds on KF follow from lower bounds on Z0 and t, an upper bound on k, and an upper bound L(1+a)U/K on h. They give lower bounds on w,z using

    w = KF [(P Gv/W)t - a Uv/K],
    z ≥ KF ([L(1+a)+M]U + [M-L(P-1)]G r0)/K.

Indeed P < 2 since Q(2) > 0, directly from A < B and M > L. Thus the coefficient M-L(P-1) is positive. Only strictly positive lower bounds are used.

For an upper bound on JF = σ KF, take Z0 upper, k lower, h(r1) lower and b at the subinterval upper endpoint. Denote these by Z', k', h', b'. For variable s between 0 and σmax let u=1-s(1-b'). The resulting upper expression

    s Z' u^k' / (1+h' Z' u^k')

is increasing while 1-(1+k')s(1-b') ≥ 0, since the numerator increases and denominator decreases. If this condition holds through σmax, use that endpoint. Otherwise drop the denominator and use the numerator's global maximum at s=1/[(1+k')(1-b')]. These two tests are the two branches for amp. Multiplying the upper bound by the upper values of 1-b and bc gives bounds on g,y. Use 1-E(w/(1-g)) ≥ 1-E(w) and the above w,z lower bounds. If the resulting lower score is positive in all 16 subintervals the box is done. All interval gates on positive denominators and power ranges are checked in the code.

### Direct interval and derivative check

The remaining checks use ordinary interval arithmetic plus a centered mean-value form. Each expression D carries a natural interval v, a center enclosure m and nine intervals d for partial derivatives throughout the box. tighten intersects v with m plus the sum of each derivative interval times its coordinate displacement. Coordinates fixed to one point are treated as constants. Standard sum, product, quotient, exp and log rules are implemented. For a box straddling J=0 the code extends J to max(J,0) after the J exclusion test, so derivative bounds are enlarged by the factor [0,1] and the center is also clipped. The mean-value enclosure remains valid by integrating on a line segment. The score agrees with the required expression on J>0. Face reductions are allowed only when J is strictly positive throughout. Thus no derivative monotonicity inference crosses into the excluded region.

For clarity, the non-generic derivative formulas follow from these identities.

* In the code u=A/B, v=C/B denote normalized conductances. The polynomial Q/B is h z²-j z-k0 with h=1-vL, j=u(1+L)+1-M-v(L+M), k0=M-uL. Its roots are P,-a. The root separation times h is Δ=sqrt(j²+4h k0). The eigenvalue gap divided by B is Δ by the third row; the trace divided by B is u(1+L)+1+M+v(L+M), giving sg=k. Implicit differentiation for P and for a uses minus the differential of the polynomial coefficients at P and -a respectively, divided by Δ. For a the sign from negating the root cancels the reversed derivative.
* The improved G derivative follows from (P+a)G=aR+RN and U=R-G. The three coefficients cfP,cfa,cfV are the partials of r0 in the formula above. The first eight partials of r are affine combinations of the respective partials of r0,r1 with weight b, hence enclosed by the hull at the b endpoints. The ninth partial is r1-r0.
* For the sharper partials of A0=JF=KσF at fixed b, write hot=K h(r) and use

      dF/F = [log(r) dk + k dr/r - r^k d(hot)]/H2,
      dr/r = dr1/r1 - (1-b) r1 dσ/r.

  These partials are intersected only if J is positive. Finally differentiate E(g)-E(g+w) using (1-g-w)^207=(1-g)^207 (1-w/(1-g))^207. This gives the qa,qb terms. The remaining terms use the ordinary power and quotient rules.

The code tests the direct intervals and the centered intervals. If undecided, each sign-definite partial allows fixing that coordinate to the endpoint minimizing the score. Other boxes split at a coordinate midpoint. The choices of split and relative widths affect efficiency alone.

### Numerical error and replay

Use IEEE binary64, round to nearest with ordinary subnormal support, with assertions enabled, no fast-math, and contraction disabled. The compilation command below does this on the test machine. All displayed inputs intended as non-dyadic decimals enter the interval program through outer, dn or up. The scalings by 2, sign changes, and dyadic box endpoints are exact. Basic binary64 operations have absolute error at most 2^-53 times the exact magnitude plus 2^-1075. The bounds dn and up widen each endpoint by 10^-15 times its magnitude plus 10^-150, more than covering the operation, the calculation of the widening and final rounded subtraction/addition. Even allowing a full ulp error in conversion of decimal constants leaves slack. Square roots are checked by bounding the squares back against their inputs. Scores use interval multiplication for integer powers, with no library pow calls.

The scalar exp and log routines use these additional absolute bounds before widening.

* For exp, divide by 16 to get |t| ≤ 1. Evaluate the degree-18 exponential by the recurrence y ← 1 + t y/j with descending j. The truncation error is at most 3/19!. Inner exact results are bounded by 3. Given magnitude at most 4, each update adds less than 2·10^-15 local absolute rounding error, from one multiplication, one division and one addition. Error propagation through the update has factor at most 1. Induction therefore preserves the bound 4 and the 10^-13 enclosure has ample room. Four interval squarings undo scaling.
* For log, scale exactly into [.75,1.5] by powers of 2, with at most ten steps. For z=(x-1)/(x+1), |z| ≤ .2, evaluate 2 times the odd series through z^25. The remainder is bounded by 2(.2)^27/[27(1-.04)]. The computed z differs by less than 10^-15. Its contribution to the series error is below 3·10^-15 by the derivative bound 2/(1-z²) on |z|≤.201. In the inner Horner recurrence y ← 1/i + y z², |y|≤2 by induction, and each step adds less than 2·10^-15 local absolute error, with propagation factor below .041. The constant for log 2 is within 2·10^-16 of the true value, checkable with the same exact odd series at 1/3 through degree 39 and geometric tail. The final multiplication and addition errors are below 10^-14 in total. The 10^-13 absolute allowance covers all these errors.

From a fresh directory with support/ and evidence/ run

    c++ -O2 -std=c++17 -ffp-contract=off evidence/cover.cpp -o check
    ./check
    python3 -B -S evidence/refined.py

A normal completed run of check must print “proved 208” and the certified leaf count. A limit, failed assertion or partial run is inconclusive. The separate decimal witness avoids dependence on the branch-and-bound arithmetic for the upper bound.

### Result and limits

The completed check visited 53,350 nodes, depth at most 43, with 24,830 leaves. Of these, 163 used V ≤ 1 and 2,021 used J ≤ 0. The sufficient bound over the b subintervals settled 22,477, the natural score enclosure 32, and the centered score enclosure 137. The leaf count equals the number of binary splits plus one, with the other internal steps being monotone face restrictions.

The direct high-power search with unscaled modal quantities was inefficient near the narrow time interval. The normalization, endpoint reparameterization and subinterval test above resolve that difficulty. The supplied 575 example is consistent with these bounds but does not locate the earlier transition. The checked lower endpoint, the sign-variation argument and the decimal reversal together give a global bracket of width .57. No claim is made that the upper example minimizes the transition order or that every point orders through 208.56.
