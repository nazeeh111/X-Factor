# A uniform comparison and a finite obstruction

I get **3 ≤ q* ≤ 210**. The lower bound holds strictly at every finite time. For the upper bound I move both the parameters and the observation time away from the supplied tie witness.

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

With only barrier 23 changed to 10.21 and r changed to .3109, the same check in evidence/refined.py gives **q* ≤ 209**, with F gap strictly between -.000038532 and -.000038531 at 209. The signs at 208 and 209 bracket the transition for this particular input.

### Reduction for bounding larger powers

Write X = H+W. The only case left by the sign arguments independent of q is v>1, H2>H1. Then W1>0, 0<-W2/W1=L(v-1)/v<.28. If X1≥H2, every convex power is ordered. Indeed X3<H3 and X1 is the largest value, of weight π1≥π2. For the hinge (t-k)_+, comparison holds at k=X3 and k=X1 by the range, and at k=X2 by π1(X1-X2)≥π2(H2-X2) when X2≥H1. When X2<H1, the same hinge comparison follows from the lower hinge (k-t)_+ using X3<H3 and equal means. Interpolation between these knots works because the cold expectation is affine and the warm expectation convex there. Power functions follow by integration against their positive second derivative.

In the remaining case X1<H2 we have X2>H1, hence the sorted likelihoods satisfy X3<H3<H1<min(X1,X2)≤max(X1,X2)<H2. The difference of the raw q-moments is a sum of exponentials in q with coefficient signs +,-,-,+,+,- (combining a tie). Thus it has at most three real zeros counted with multiplicity. For completeness, divide by the first exponential and differentiate. Induct on the terms using Rolle's theorem. The derivative has signs of the tail. If the initial two signs agree there is an extra derivative zero before the first root, because the function begins at the first nonzero constant as q tends to minus infinity and initially moves farther from zero. This proves the sign variation bound. Two roots are 0 and 1. A strict positive comparison at any fixed Q>3 would therefore prove strict positivity for the entire interval (1,Q], by the result through three and the zero count. This reduces the high-order uniform problem to one power.
