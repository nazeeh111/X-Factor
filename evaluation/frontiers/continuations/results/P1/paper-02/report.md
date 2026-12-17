# Power comparisons in the heating rounding cell

**Result.** The guarantee holds for all real orders through 3. There is a strict reversal at 209. The proof below uses the full physical rounding cell in the supplied ROUNDING argument and the same fixed common-prefactor generator for both preparations at every comparison.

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

Use E=(0,.15,1.015), barriers (2.5,1.015,10.21) in 12,13,23 order, temperatures (bath,cold,warm)=(9.5,.25,.775). Here B13=E3 is allowed. Take r=.31083 exactly, so τ=-log(r)/(f-s) lies between 1.166053802056 and 1.166053802057. The weighted sum of cold powers minus warm powers at q=209 lies in [-1.6700597001,-1.6700597000] before division by q(q-1). At q=208 the same sum lies in [2.0824789445,2.0824789446]. This improves the supplied upper bound of 575. Searching only at the cold tie gave a weaker bound, so the time was varied independently.

## Reproduction

From the directory containing support/ and evidence/ run

    python3 -B -S evidence/scalars.py
    python3 -B -S evidence/witness.py

The first uses exact rational bounds (degree 40 positive exponential series and geometric tail from the supplied proof). The second uses the supplied Chain spectral formulas and 55-digit outward interval arithmetic, directed on basic operations and widening correctly rounded decimal exp, sqrt and ln by a neighbor each way. Only the exact displayed inputs enter the verification. The isolated positive 208 sign by itself says nothing about other parameters.
