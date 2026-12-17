# A uniform obstruction to the hot-preparation target

**Theorem.** For every ordered four-state system of the question with m > 0 and simple slow mode, every 0.10 <= h < c < 1 has G < 0.00675. In particular, target 1 is impossible, even without imposing m >= 0.001. The result limits the size of reversal. It does not assume monotonicity of the slow eigenvector. A separate certified point below approaches the other target.

## Conductance restrictions and a sign lemma

Write x=x2, y=x3, z=x4, and P,Q,R for their bath weights. Put Z=1+P+Q+R. In any triple let a,b,d denote its three **conductances** in lexicographic order, p=q_j/q_i, r=q_k/q_i. The residuals divided by q_i are

    p(d-b),     (1-p)(a-b)+(p+r/2)(d-b).

If K>=1 then a <= (b+pd)/(1+p), so positivity of the high residual forces d>b. If K<=1 then the low residual implies d>b and a>=b, so the high residual is also positive. Hence both are positive for each triple, including at equality.

Let lambda be the first positive eigenvalue of -M^T and set rho=lambda/Z. Subtract rho from all six conductances, and denote the resulting six quantities by

    alpha, beta, gamma, beta+e, gamma+U, omega=gamma+U+V.

We have e,U,V>0. The high residuals on 123 and 124 imply

    (1-P)(beta-alpha) < (P+Q/2)e,
    (1-P)(gamma-alpha) < (P+R/2)U.                           (1)

For any conductances the symmetric Laplacian with edge weights q_i q_j d_ij equals diag(q)(-M^T). After subtraction the new symmetric Laplacian is positive semidefinite of rank two, with nullspace spanned by the constant vector and f. Indeed on vectors of weighted mean zero the change to -M^T is minus lambda times the identity, and it vanishes on constants. In particular sum q_i f_i = 0. Put

    H = gamma + P(gamma+U) + Q omega.

The last diagonal entry R H is positive. If zero the entire last row would vanish, contradicting U>0. Thus omega>0 as the largest of the three entries averaged in H.

Eliminate the last row and column by Schur complement. The new three-vertex Laplacian has conductances

    p_ij = (d_ij-rho) + R(d_i4-rho)(d_j4-rho)/H.

It is positive semidefinite of rank one, killing constants and (f1,f2,f3). These two vectors are independent because the fourth equation would extend a constant triple to a constant vector. The matrix is therefore k l l^T where k>0 and l=(f2-f3,f3-f1,f1-f2). Comparing off-diagonal entries gives

    0 < e+R U omega/H = p23-p13
      = k(f1-f2)(f1+P f2-(1+P)f3)/(P Q).

Orient f=(A,-B,-g,-L) so A+B>0. Define F=A-P B=Q g+R L and D_s=F+(1+P)s. Then D_g>0. The fourth equation and weighted mean give

    (H+R omega)L = U A + V F,
    Q D_g (H+R omega) = Z H F - P R U(A+B).

For the second identity substitute (1+P)A=F+P(A+B) and H=(1+P+Q)omega-U-(1+P)V. Consequently F,A,L are positive and D_L>0. Also -b(t)>0 for t<1 by summation by parts since the successive proper partial sums of q_i f_i are A,F,R L and exp((1-t)x_i) increases strictly.

## A quantitative alternative when B>0

Rescale to B=1 for this section. Put k0=2(1-P)/3. We show that at least one holds

    (i)   g>=1,
    (ii)  g>=L>=k0/(Z+k0),
    (iii) L>=g and g >= [k0-R(L-g)]/(Z+k0).                  (2)

Assume g<1. The four centered equations give

    beta D_g = P e(1-g)+R omega(L-g),
    gamma D_L = P U(1-L)+Q omega(g-L),
    -P(A+1)alpha = Q(A+g)beta + R(A+L)gamma,
    -(A+1)alpha = Q(1-g)(beta+e)+R(1-L)(gamma+U).           (3)


Suppose g<=L. If L<=1, then (A+g)/D_g >= (A+L)/D_L since (A+s)/D_s decreases. Thus the first two equations make the right hand side of the third nonnegative. If L>1, use U<omega-gamma in the second equation to obtain (A+L)gamma >= -Q omega(L-g)-P omega(L-1). Since (A+g)/D_g >=1, the third equation implies alpha <= R omega(L-1)/(A+1). In either case beta-alpha >= P e(1-g)/D_g because D_g<=A+1 and L-g>=L-1. By (1), D_g >= k0(1-g) since P/(P+Q/2)>=2/3. With D_g=Zg+R(L-g) this is (iii).

Now suppose L<g<1. Write d=g-L. The second equation gives

    Z L gamma = U[P(1-L)+Q d]+Q V d.

In particular gamma>0. Substitute the first equation into the fourth, using omega=gamma+U+V. Then

    (A+1)(gamma-alpha)
      >= (A+1)gamma - Q R V d(1-g)/D_g
         + R(gamma+U)[(1-L)-Q d(1-g)/D_g].

The square bracket is positive as D_g>=Q d and L<g. The term involving V in gamma covers the negative term since D_g>=Z L and A+1>R(1-g). Hence gamma-alpha >= U P(1-L)/(Z L). By (1) this proves (ii).

## Projection bound

Let X,Y,W denote exp(-t x), exp(-t y), exp(-t z), respectively. Let M=(xX+yY+zW)/(1+X+Y+W) be the preparation mean energy, using M locally for a scalar. Define

    S=(xX+yY)/(X-P+Y-Q),    n=min(M,S),
    T2=xX-n(X-P),    T3=yY-n(Y-Q),    T4=zW-n(W-R).

We show for t>=0.1, t<1 that

    B T2 + g T3 + L T4 >= 0.                                (4)

Since s(w)=w/(1-exp(-(1-t)w)) is increasing and S is a weighted average of s(x),s(y), we have T2+T3>=0 and T3,T4>=0. Also T4/R>=T3/Q as T(w)/exp(-w)=(w-n)exp((1-t)w)+n increases wherever s(w)>=n. This follows from 1-exp(-a)<=a and s(w)<=w+1/(1-t). If T2>=0 the same monotonicity holds from x onward and (4) follows by summation by parts with the positive partial sums above. If B<=0 and T2<0 then (4) follows from F>0, L>0 and T4/R>=T3/Q>=0.

Thus normalize B=1. Case (i) of (2) is immediate. Write J=T2+T3+T4>=M Z since n<=M. In case (ii) or (iii) the left side of (4) is bounded below by

    T2 + k0(T3+T4)/(Z+k0) >= Z(T2+k0 M)/(Z+k0),

using T4>=R(T3+T4)/(Z+k0) in case (iii). To see T2+k0 M>=0, it suffices to bound

    (X-P-k0)/(xX) = [1-(2 exp(tx)+exp(-(1-t)x))/3]/x.

This decreases with t and with x by convexity of the exponentials. At t=0.1 the limit at zero is 7/30 and the value at x=1 is less than 2/13. For x<=1 we have M<4 since M decreases with t by the variance identity, and at t=0.1

    (x-4)X+(y-4)Y+(z-4)W <= -3 exp(-0.1)+20 exp(-1.4)<4.

For arbitrary x we have M<6.5 by 30 exp(-1.65)<6.5 using the same maximum. This proves (4). Differentiating the positive quantity -b shows

    (log |b(t)|)' <= M-n = max(M-S,0).                       (5)

## Uniform estimate for (5)

Use scaled energies a=tx, b=ty, c=tz. At fixed a,b,c the scaled mean tM is constant while s=tS increases with t as its denominator decreases. Thus it suffices to prove t(M-S)<=0.0225 at t=0.1 and <=0 at t=0.13. At either endpoint,

    t(M-S)(1+X+Y+W)=(c-s)exp(-c)-s(1+P+Q)
                         <= exp(-1-s)-s(1+P+Q).             (6)

If a>=0.25, then s>=a/(1-exp(-9a))>=0.279>exp(-1-0.279). If a<0.25 and b>=1, then bY>=cW and X-P+Y-Q <=0.697+exp(-1)<1+P. Here the maximum of exp(-u)-exp(-10u) is below 0.697. Thus s(1+P+Q)>=cW, sufficient by (6).

Otherwise a<0.25, b<1. Let v(u)=t/(1-t)+u/2. For b<=0.25, s is the weighted average of u/(1-exp(-(1/t-1)u)) for u=a,b with weights exp(-u)-exp(-u/t). These weights are increasing on [0,0.25] for both t. The averaged functions are increasing and bounded below by v via coth(w)>=1/w. Therefore s>=(v(a)+v(b))/2. For b>=0.25 use instead v_b=0.279 since bY>=0.25 exp(-0.25)>0.697*0.279 and both weights are <=0.697, giving s>=(v(a)+v_b)/2 as v(a)<=0.279.

With v_b=v(b) or 0.279 respectively and p_b=Q or 0 respectively, convexity and opposite ordering give

    s(1+P+Q)-exp(-1-s) >= [D(v(a),P)+D(v_b,p_b)]/2,
    D(v,p)=v(1+2p)-exp(-1-v).

D(0.279,0)>0. For u in [0,0.25], D(v(u),exp(-u/t)) > -0.045 at t=0.1 and >0 at t=0.13. The finite rational verification is in evidence/constants.py. It divides this interval into 250 intervals of length 0.001, substituting the left endpoint in v and the right endpoint in exp(-u/t). It uses alternating Taylor bounds through degrees 19 and 20. Since 1+X+Y+W>2 this proves both endpoint estimates.

Consequently (5) is bounded by 0.225 up to t=0.13 and by zero thereafter. Integration gives log(|b(c)|/|b(h)|)<=0.00675, proving the claimed strict bound on G.

# Thermal reversal within six bath units

The following point attains the small-span intermediate threshold. All decimals are exact, the energies are in bath units, and the pairs are in lexicographic order.

    x = (0, 0.0000001, 0.222, 6)
    d = (0.000001, 1, 1.01, 2.22, 1.011012, 1.013789)
    h = 0.000001
    c = 0.054

The lower bounds are m >= 0.00100186585097 and G >= 0.00960802651367. This point falls short of G = 0.01. It is distinct from the supplied rational example. I used small positive x2 and d12 to approach the limit in which levels one and two coincide and their direct coupling vanishes. In this limit d23 above d13 creates an appreciable negative f3 when f1 = 1. The fourth state has conductances almost equal, tuned so that f4 is small in magnitude. Its weight decays rapidly in the preparation law as inverse temperature increases. Around these values that shrinks the partition function relatively faster than the slow-mode numerator. A floating point search in x3 and d23 near this limit suggested the point. The verification uses no floating point decisions.

The slow decay rate is about 1.05081042547 and the last three vector entries are about -0.75261033, -0.30888081 and -0.000951996. The values b(h) and b(c) are about -0.01561078929 and -0.01576223325. The high branch applies on 123, 124, 134 and the low branch on 234. Both residuals are positive on all four triples. The applicable margins in that order are about 0.769620865, 0.001002118, 0.001038137 and 0.001001866. The limiting triplet is 234.

## Certification procedure

In a fresh directory run `python3 -B -S evidence/verify.py` with Python 3.8 or later. The alternating Taylor series through degree 73 and degree 74 bounds exp(-z) for 0 <= z <= 6 because the tail decreases from this order. The checker uses rational intervals with outward rounding of these input bounds. For each triple the residuals and the test for K relative to one are divided by q_i. The resulting high-branch residual is

    (1-z)(d_ij-d_ik) + (z+q_k/(2q_i))(d_jk-d_ik).

The low-branch residual is z(d_jk-d_ik). Both are evaluated and the applicable one is compared with the claimed bound after normalization by max(d_ij,d_ik,z d_jk).

For A = -M^T the inner product weighted by q makes A symmetric. Its quadratic form is the sum of q_i q_j d_ij (f_i-f_j)^2 over unordered pairs. Zero is the simple lowest eigenvalue. Scalar Gaussian elimination of A-lambda I in the order 2,3,4,1 has the same diagonal pivots as elimination after the similarity transformation by diag(sqrt(q)). For the latter symmetric matrix the number of negative pivots equals its negative inertia. The checker certifies nonzero pivots at interval endpoints and counts one and two negative pivots respectively. Thus there is a unique simple first positive eigenvalue in the bracket. The first three pivots remain invertible over that bracket. Normalization f1 = 1 and interval back substitution bound the true eigenvector. Finally the script bounds both signed projections, verifies their common negative sign and computes G with the colder magnitude in the denominator. All decimal diagnostics are rounded for display. The final lower-bound assertions are exact.
