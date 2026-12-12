# Inverse heating and powers

I use precisely the Fig. 4 common-prefactor physical rounding region and assumptions of support/frontiers/physics/review/ROUNDING.md, including energy reference zero. All decimal constants in inequalities are exact rationals. Here is a direct uniform guarantee through order **3**, including every finite time.

Use the notation of that note with conductances rescaled by dividing by its B. Thus A=exp((B13-B12)/Tb), B=1, C=exp((B13-B23)/Tb). We have

    .854 < A < 1, .36 < C < .447, 1 < L < 1.016, 1.04 < M < 1.113.

For reproducibility, bound each exp(x) here at the extremal endpoint of its argument. For positive x use the Taylor sum through degree 40 and add to it for an upper bound the term of degree 41 divided by 1-x/42. For negative x invert the positive bounds. Use the supplied note's bounds on the chords, signs and eigenvectors. Write n,p for the negative and positive roots there, and U,V for the slow and fast coefficients of N, S,W for those of the colder-minus-warmer chord. They are all positive. Indeed the decay rate at slope z in rescaled units is z+CL(1-z)+(1+C)M by the third coordinate, strictly increasing. Let g be the gap and s the smaller rate. Use r=exp(-g B_original tau) in (0,1] and k=r^(s/g), so the slow and fast multipliers are k and kr.

Now 1.48<p<3. To see this use Q from the note with rescaled conductances. At 1.48 an upper bound is

    -.854*1.96 + .48*(1.48+1.113) + 1.48*.447*(1.113-.48) < 0.

At 3 a lower bound is -3-2*1.016+2*4-3*.447*(2*1.016-1)>0. By orthogonality,
n=-(M-L(p-1))/(p+(p-1)L)>-.324. Also s/g>1. On the first two zero-sum coordinates H has diagonals A+1+M and (A+C)L+CM, with off-diagonals M-AL>0 and CM-A<0. The diagonal difference is positive (direct substitution of bounds), and at most 1+1.113-.36*2.04<1.38. Hence g<1.38 by the quadratic formula and the trace exceeds .854+1+.854+.36+1.36*1.04>3*1.38. So k<=r.

Let y_i be warm likelihood ratios at time tau, and w_i the cold minus warm **probabilities** then. Both evolved chords retain slopes between n and p, with the slope for the warm-minus-equilibrium chord strictly smaller than the cold-minus-warm slope. This follows by multiplying fast-to-slow coefficient ratios by the same r. The slopes cannot increase from their initial values. In particular w_3<0. By the supplied proof y_3 is the strict minimum.

For every 1<q<=3 a sufficient condition is

    w_1 (y_1^(q-1)-y_3^(q-1)) + w_2 (y_2^(q-1)-y_3^(q-1)) >= 0.

Indeed this is the linear term up to a positive factor, and the power is strictly convex. If w_1<0 the warm slope is negative and y_2>y_1. Since w_1+w_2>0 this case is immediate. So are the cases both nonnegative, or w_2<0 with y_1>=y_2.

In the remaining case w_2<0 and y_2>y_1, the negative-to-positive mass ratio -w_2/w_1 is below .366/1.366 by the slope bound of the supplied note. The ratio of the two parentheses is minimized at q=3. This follows by writing them as integrals of t^(q-2) over [y_3,y_1] and [y_3,y_2] up to a common multiplier. Increasing q reweights toward larger t. Now

    (y_1-y_3)/(y_2-y_3) >= (p-1)/p > .48/1.48

because the slow direction alone gives equality in the first inequality by orthogonality to the fast one, and adding the fast direction raises the ratio (both directional differences from index 3 are positive and the fast direction has component 1 larger than 2).

The initial chord slope z_N>1/2 by the increasing tangent formula of ROUNDING.md, already above 1/2 at beta=0. Thus U=R_N*(p-z_N)/(p-n)<(5/6)*(1/3-13/113) by the supplied lower bound on the warm Gibbs third mass. At time zero y_1>y_2 by Gibbs ordering, so

    0 < y_2-y_1 <= k(1-r) (L(1-n)-n) U / pi_1
                  < .93 r(1-r)

in the remaining case, using pi_1>1/3. Also y_2>1 and y_3>=1-r since the deficit at 3 is k(U+rV)/pi_3. As r(1-r)/(2-r)<=3-2 sqrt(2)<.172, we have

    (y_1^2-y_3^2)/(y_2^2-y_3^2) > (.48/1.48)*(1-.93*.172) > .366/1.366.

This proves the sufficient condition and strict ordering for the full stated range. No lower time cutoff or positive asymptotic margin in absolute distance is needed.

## Upper bound and reduction to a single integer test

Take (E2,E3,B12,B13,B23,Tb,Tc,Th)=(.15,1.015,2.5,1.015,10.2,9.5,.25,.775) and r=.311, admissible even with the barrier requirement. Run

    python3 -B -S evidence/witness.py

from a fresh directory with the supplied support/ and the submitted evidence/. Using the supplied decimal interval machinery, the time in the original dimensionless units is in (1.1663353648270,1.1663353648271). The power sum difference divided by y_2^q is between -.000346 and -.000345 at 209, while it is between .000456 and .000457 at 208. Hence there is strict reversal at 209 and by continuity q*<209. I used floating-point exploration of the interval of times with the warm maximum strictly larger to select this point. The exploration and the prior tie example cannot give a uniform lower bound.

In fact the above easy cases using the linear term work for all q>1. In the remaining case, write x_i for the cold likelihood ratios. If x_1>=y_2 there is still no problem at any order. The gain of probability w_1 through index 1 can be split into first -w_3 then -w_2. The first part has marginal costs at least as large as the loss at index 3 since y_1>y_3. The second part, read backwards from x_1, has marginal costs at least as large as the loss at index 2 read backwards from y_2. Indeed x_1-u/pi_1>=y_2-u/pi_2 for 0<=u<=-w_2 since pi_1>pi_2. This proves the claim by integrating the derivative of the power.

It remains only to consider x_1<y_2 and x_2<y_2. Here x_2>y_1 because y_2-x_2 < (1.016*.366/1.366)(x_1-y_1). Define the hinge difference H(t)=sum_i pi_i [(x_i-t)_+ - (y_i-t)_+]. The order is x_3<y_3<y_1<min(x_1,x_2)<=max(x_1,x_2)<y_2. Thus H is nonnegative up through y_1, where it equals -w_3. It decreases on [y_1,x_1] with slopes -pi_1 or -pi_1+pi_2. After x_1 it is nonpositive. Consequently proving nonnegativity at a single Q>1 in this case proves it at every real 1<q<=Q. Indeed the difference of F_q is the integral of H(t)t^(q-2) on the positive axis by integrating the second derivative. Relative to order Q, the factor t^(q-Q) is nonincreasing and can be bounded for a lower estimate by its value at the sign change on both parts of that integral.
