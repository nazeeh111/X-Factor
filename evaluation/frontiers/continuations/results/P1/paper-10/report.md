# Power comparisons in the heating rounding cell

**Result.** The guarantee holds for all real orders through 208, including 3. There are strict reversals at 208.565 and 209. Thus 208 ≤ q* < 208.565. The strict upper bound follows by continuity in the exponent at the witness. The short proof through 3 is independent of the subsequent computer-assisted argument through 208. The proof below uses the full physical rounding cell in the supplied ROUNDING argument and the same fixed common-prefactor generator for both preparations at every comparison.

## A short proof through 3

Use the notation of `support/frontiers/physics/review/ROUNDING.md` §§1–2, in particular the conductances A,B,C, the factors L,M, the initial chords N,V and their slopes. Write u,v for its scalar roots z_-,z_+, not likelihood vectors. Put Z=1+1/L+1/M, and x(z)=(z,1-z,-1). Then u<0, v>1.45, 1/2<z_N<z_V<1.366. The extra lower bound follows by evaluating the increasing slope function of inverse temperature at zero. We have positive coefficients in the basis x(u),x(v). These are slow and fast respectively, since the third coordinate gives the eigenvalue
`Bz+CL(1-z)+(B+C)M`, increasing in z. With s,f the slow and fast rates, put
`r=exp(-(f-s)τ)`, `λ=exp(-sτ)`. At time τ any chord J=N,V has become
`λ [a_J x(u)+r b_J x(v)]`
where
`a_J=R_J(v-z_J)/(v-u)`, `b_J=R_J(z_J-u)/(v-u)`.
Thus its current slope is no greater than its initial slope, and the V slope still strictly exceeds the N slope since the transformation is strictly increasing for r>0. Both likelihood directions x(u)/π and x(v)/π have their strict minimum at index 3, by the orthogonality argument in ROUNDING §3. Orthogonality gives
`uv+L(1-u)(1-v)+M=0`,
and in particular -u<M.

Write H for the current warm likelihood p_h/π. A useful bound valid whenever H2>H1 is

    H2 - H1 < .16.

Here are details controlling time and amplitude. We have A>.76, .89<B<.91, C>.33, 1≤L<1.02, 1≤M<1.12. On mass coordinates 1 and 2 the decay matrix has rows
`(A+B+BM, BM-AL)` and `(CM-A, (A+C)L+CM)`.
The upper right entry is positive and lower left negative by the exponent ordering. The diagonal difference is positive (B>C, B>CL and A(1-L)>-.02, using also C≤exp(-9.5/10.5)<1/2). Hence f-s is less than the diagonal difference, at most .91·2.12-.66, while f+s>2·1.98. This proves f+s>3(f-s), so λ≤r. Warm likelihoods start in strictly descending order. With
`D=L(1-u)-u`, the slow contribution to H2-H1 before multiplying by λ is Z a_N D. The opposite fast contribution at r=1 has larger magnitude. Consequently
`H2-H1 ≤ λ(1-r) Z a_N D ≤ Z a_N D/4`.

Set t=-u. Orthogonality gives
`v-u=(M+L(1+t)^2+t^2)/D > 1.7`,
since `2+2t+2t^2 - 1.7(1.02+2.02t)>0` by negative discriminant. Also
`(v-z_N)D < M + L/2 + (L-1)t/2 < 1.642`.
Using Z≤3 and R_N<1/3-13/113 from ROUNDING proves the displayed .16 bound.

Now w=p_c-p_h in probability units has w3<0. For a strictly convex power cost the tangent at H gives a sufficient condition
`Σ w_i H_i^(q-1) ≥ 0`
for strict comparison. When both w1 and w2 are nonnegative this follows at once. When w1<0 the current N slope is below the negative V slope, so H2 is the largest, and the condition again holds. When w2<0 we need only treat H2>H1, as otherwise H1 is the largest. The required ratio satisfies
`-w2/w1 < .366/1.366`
by the V slope bound. We will exceed it with
`(H1^(q-1)-H3^(q-1))/(H2^(q-1)-H3^(q-1))`.
This fraction decreases with q by integrating the derivative of the power over [H3,H2] and observing that increasing q tilts the weight by an increasing function, reducing the fraction below H1.

At q=3 the fraction factors. For the first factor,
`(H1-H3)/(H2-H3) ≥ (v-1)/v > 9/29`.
Indeed the slow vector has this first ratio by orthogonality to x(v), and the fast vector has ratio greater than one. For the second factor, H2≥1 by maximality, and H3≥39/113 since the minimum likelihood cannot decrease (the likelihood evolution is a stochastic averaging map by stationarity) and the initial H3 exceeds this bound by ROUNDING §1. Thus
`(H1+H3)/(H2+H3) > 1-.16/(1+39/113)`.
The product exceeds .366/1.366 as needed. This argument includes τ=0 and all arbitrarily late finite times.

## Upper bound

Use E=(0,.15,1.015), barriers (2.5,1.015,10.21) in 12,13,23 order, temperatures (bath,cold,warm)=(9.5,.25,.775). Here B13=E3 is allowed. Take r=.31083 exactly, so τ=-log(r)/(f-s) lies between 1.166053802056 and 1.166053802057. The weighted sum of cold powers minus warm powers at q=209 lies in [-1.6700597001,-1.6700597000] before division by q(q-1). At q=208.565 it lies in [-0.0023833250,-0.0023833249]. At q=208 the same sum lies in [2.0824789445,2.0824789446]. This improves the supplied upper bound of 575. Searching only at the cold tie gave a weaker bound, so the time was varied independently.

## Reproduction

From the directory containing support/ and evidence/ run

    python3 -B -S evidence/scalars.py
    python3 -B -S evidence/witness.py

The first uses exact rational bounds (degree 40 positive exponential series and geometric tail from the supplied proof). The second uses the supplied Chain spectral formulas and 55-digit outward interval arithmetic, directed on basic operations and widening correctly rounded decimal exp, sqrt and ln by a neighbor each way. Only the exact displayed inputs enter the verification. The isolated positive 208 sign by itself says nothing about other parameters.

## Reduction to a single high power

Here is the one-crossing property needed to extend a high-order check to a full real interval. Use C_i,H_i for the two likelihood vectors, and write
`K(t)=Σπ_i[(C_i-t)_+-(H_i-t)_+]`.
Both vectors have mean one and their respective strict minima at index 3, with C3<H3. All cases in the short proof that used transfer to a maximum work for **any** strictly convex differentiable cost. Thus we need only consider w2<0 and H2>H1. Then C1>H1. Away from the finitely many knots,
```
K'(t) = π3 1_(C3,H3)(t) - π1 1_(H1,C1)(t) + π2 1_(C2,H2)(t).
```
Since H3<H1 and π1>π2, K is nondecreasing up to H1, decreasing until C1 and nondecreasing thereafter. It vanishes outside the knot range. If C1≥H2, it is everywhere nonnegative. Otherwise there is only one change of sign, from positive at low arguments to negative at high ones. This shape also covers any coincidences among knots.

The cold minus warm difference for a cost with second derivative f'' is the integral of K(t) f''(t) over the knot range, by twice integrating from its lower endpoint. For the power cost in the question, f''(t)=t^(q-2). Every likelihood is strictly positive, including at zero time, since the initial Gibbs probabilities are positive and the finite-time likelihood map averages them. Thus if comparison holds for q=208, it holds for all 1<q<208. Indeed the ratio t^(q-208) is decreasing, so one can lower bound the integral by replacing this ratio by its value at the sign change. It remains to check 208 only in the case

    H2 > C1 > H1,     H2 > C2.

### Quantities for the finite calculation

Divide conductances by B, so edge 13 has conductance 1. This preserves r as an abstract time variable in (0,1], and k=s/(f-s) is unchanged. Hence λ=r^k. The slope polynomial of ROUNDING is now
`aa z² - nn z - cc`
with
`aa=1-CL`, `nn=A(1+L)+1-M-C(L+M)`, `cc=M-AL`,
using the rescaled A,C. The discriminant square root is also the rescaled rate gap by the affine eigenvalue formula. Calculate the two initial chords exactly as above. In the code the chord field `first` denotes its **first probability component** R_J z_J. Put
```
Y = Y0 - Y1 r = L[(1-u)a_N - (v-1)b_N r]
R = R0 - R1 r = Y - u a_N - v b_N r
S = S0 + S1 r = Y + M(a_N+b_N r)
U = A0 - a r  = R - u a_V - v b_V r
V' = d r - D0 = L[(v-1)b_V r - (1-u)a_V]
G = Y + r^(-k)/Z .
```
Here the coefficient d in V' is unrelated to E3. In the restricted case, H2=ZλG is maximal among all six values, G>0, and
```
H1/H2 = 1-R/G,   H3/H2 = 1-S/G,
C1/H2 = 1-U/G,   C2/H2 = 1-V'/G .
```
Consequently we only need r strictly between l=D0/d and m=A0/a, with m≤1 because C1>H2 initially. Both slopes a,d are positive. We can always intersect with r≥1/8. Indeed
`l=(1-u)(v-z_V)/[(z_V-u)(v-1)]`.
When z_V≤1 this is at least 1. Otherwise it exceeds
`(1.45-1.366)/(1.366·.45)>1/8`.
These exclusions cover all late times without numerical tail estimates.

### A supporting plane and convex minimization in time

Fix n=208. Divide the desired unnormalized gap by π2 H2^n. It suffices to discard the positive C3 term and prove
```
L(1-U/G)^n + (1-V'/G)^n - 1
      > L(1-R/G)^n + (L/M)(1-S/G)^n .
```
Apply tangent bounds to the two positive powers on the left at x,y respectively. Set
```
w = 1/(n y^(n-1)),        c = L (x/y)^(n-1),
T = [c (n-(n-1)x) + n-(n-1)y - y^(-(n-1))] / n .
```
After multiplication by w, the left side is bounded below by
`T - (cU+V')/G`.
Taking the tangency points near the ratios for the difficult boundary cases makes the relaxation quite tight. The actual x,y in `Tangent` are arbitrary positive dyadic numbers, chosen as simple functions of the B23 midpoint. Their predictive accuracy is immaterial to validity.

On a time subinterval [a,b] bound the right side times w above by E. This uses only endpoints. G is positive on (0,1] by positivity of H2. It is decreasing and convex in r. Since S=S0+S1 r with S1>0 by orthogonality, S/G is minimized at a. For R/G, if both endpoints have ratio at least ρ≥0, the concavity of R-ρG proves the same throughout the subinterval. If a computed R lower bound at either endpoint is nonpositive, one may use zero since only points with R>0 need checking. In the code `Plane::E` bounds both weighted terms at an endpoint, clipping R below at zero for this purpose. The maximum of those bounds plus a separate bound for the third-state term at a is conservative, double-counting the latter in some cases. The code uses the positive part before taking powers, which is safe because all actual ratios of interest are positive.

Given E<T, it therefore suffices to prove positivity of
```
J(r) = (T-E)G(r) - c U(r) - V'(r) .
```
Its curvature equals
`(T-E) k(k+1) r^(-k-2)/Z > 0`.
At the dyadic center r0 just below .311 the program encloses the value and slope of J, with respective lower bound B and slope interval D. On the hull of [a,b] and r0 it bounds curvature below by K>0 using the largest r and the lower k (at least one from the short proof). With δ=r-r0,
```
J(r) ≥ B + inf(D·[a-r0,b-r0]) + K dist(r0,[a,b])²/2 ,
J(r) ≥ B - maxabs(D)²/(2K) .
```
The second inequality minimizes the quadratic on the entire line. Either bound suffices. The implementation tries the linear bound first and may bisect time. If local estimates are too loose it bisects a physical parameter and retries, never using samples to stand in for a box.

### Arithmetic and coverage

The checker uses interval and affine arithmetic in units ε=2^-46. Products and quotients of scaled integers round outward using signed 128-bit intermediates. A floating square root merely seeds the integer search, with the result checked by exact squares. Floating scores choose the split direction only. For exp, arguments up to 8 in absolute value are divided by 64, the degree-10 Taylor sum is enclosed, one unit is added on either side, then six squarings restore the argument. The remainder is at most 2/(8^11·11!)<ε. For log, scale by powers of two into [1,2], using the same enclosure of log 2 each time. The series 2 atanh((x-1)/(x+1)) through exponent 31 has positive omitted tail ≤2/(3^33·33·(1-1/9))<ε.

Each physical input interval has a separate variable ξ_i in [-1,1]. An affine form stores a center m, coefficients d_i, and a nonnegative error e, enclosing
`m+Σ d_i ξ_i + [-e,e]`.
Its radius t is e+Σ|d_i|. Multiplication keeps the constant and first-degree terms, adding
`|m1|e2+|m2|e1+t1 t2+9ε`
to the error budget, rounded upward. For a unary function, `linear` uses interval value and derivative at the center, charging the derivative radius times t, the absolute derivative midpoint times e, eight coefficient rounding units and a quadratic remainder. The multipliers of t² for reciprocal, exponential, and square root respectively are
```
1/(m² l),   exp(h)/2,   1/[2√m (√m+√l)²]
```
on a range [l,h], with the reciprocal and square root applied only when l>0. These follow by exact subtraction of the tangent for reciprocal and square root and by Taylor's theorem for exp.

The initial endpoints are rounded outward from integer thousandths. Each box is intersected with E3≤B13 by clipping the two coordinate ranges, keeping a rectangular superset. A box can terminate by exclusion of the time interval or by success on the whole interval. All subdivision uses both closed halves. Any insufficient range in the arithmetic triggers further subdivision, and exhausting a search limit causes a nonzero exit.

To run the uniform check in the same fresh directory as the two Python checks above, use a C++17 compiler supporting signed 128-bit integers.

    c++ -O1 -std=c++17 evidence/verify.cpp -o verify
    ./verify

The full traversal with no arguments printed `All covered` after 12,239 parameter nodes, 3,399 successful time covers and 43,116 calls to the time test. This is a full box proof, including the boundary where E3=B13. Direct interval evaluation of the original powered differences gave overly loose bounds. Using the supporting plane and curvature keeps the two competing terms correlated. The estimate discards the cold third term and can be conservative. It does not identify the exact extremizing tuple.

### Domain and implementation details

The coordinate order of the interval cover is
```
E2     [.05,.15]       E3    [.5,1.015]
B12    [1.5,2.5]       B13   [1.005,1.015]
B23    [9.5,10.5]      bath  [9.5,10.5]
cold   [.25,.35]       warm  [.775,.785].
```
E1 is fixed at zero. In addition to the listed box, E3≤B13 enforces the only remaining nonautomatic barrier inequality. For clarity, the generator off-diagonal rate from i to j after time rescaling is exp((Ei-Bij)/bath), with diagonal fixed by conservation. At preparation temperature T the probabilities are the normalized weights exp(-Ei/T).

In the arithmetic source, stored affine coefficients and interval endpoints are capped at 8000·2^46 in magnitude, and the largest radius sum has nine such terms. A signed 64-bit integer can hold sixteen cap units. Products are promoted before multiplying, and even three products of cap-sized operands fit in a signed 128-bit intermediate. The largest unscaled multiplier on 2^46 in the tangency formulas is 99894, below the limit 131071. Failure of a cap test rejects the current enclosure and requests subdivision. No failure of a numerical estimate certifies a region.

The comparison for the exact printed tuple and the strict quadratic margin from earlier work alone do not give this order range. The step extending a single large power to all lower orders uses the three-state derivative of K and the ordering π1>π2. The numerical upper bound uses an independently chosen tuple and time satisfying the same physical constraints.
