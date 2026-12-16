# Direct thermal reversal with four levels

## A compact example

For the model and definition of G in the question, take

    x = (0, 0.0000062, 0.225, 6)
    d = (0.000001, 0.99002, 1, 2.203, 1.001007, 1.003768)
    h = 0.000001, c = 0.0539.

Every decimal input is exact. Conductances are symmetric, in lexicographic order. The applicable triplet margin is in (0.00100077936867, 0.00100077936868) and G is in (0.00960140464476, 0.00960140464477). This improves on the supplied Appendix A numerical observation and reaches the intermediate compact target. It misses 0.01. It concerns only asymptotic slow-mode amplitudes.

## Proof by integer interval calculation

Run `python3 -B -S evidence/verify.py` from the containing directory, with assertions on. The printed closed intervals round outwards. The script represents endpoints as integers in units of 10^-80, taking floors on the left and ceilings on the right. For exp(-t), consecutive alternating Taylor sums through orders 50 and 51 enclose exp(-t/64) for 0 <= t < 64. Six squarings recover the required quantity.

Write L = -M^T. Detailed balance makes L self-adjoint for the q-weighted inner product with quadratic form sum over i<j of q_i q_j d_ij (f_i-f_j)^2. Thus the kernel consists of constants, and the three other eigenvalues are positive. Represent the quotient modulo constants by the three differences f_i-f_1. There L has matrix B with entries L_ij-L_1j for i,j=2,3,4.

For p(y) = det(B-yI), the script locates u<v with p(0),p(u)>0, p(v)<0 and tr(B)>3v. Since p''(y)=2 tr(B)-6y>0 on [0,v], there is a unique root there, simple and in (u,v). Indeed two roots there, counting multiplicity, would force p(v)>=0 by convexity. This is the slowest positive decay rate. At that root the cross product g of two independent rows of B-yI spans its nullspace. Nonvanishing is checked by a positive squared-norm lower bound. The lifted vector (0,g) minus its q-weighted mean is an eigenvector, since L preserves mean zero and any residual must be constant with zero mean. Normalize f_1 to 1. The code evaluates b at both preparations with their own partition sums, divides by |b(c)| for G, and recomputes both normalized residuals from the original rates. Every switch is separated from equality.

For the compact example the decay rate is about 1.037852746, b(h) about -0.01583890433 and b(c) about -0.01599245436. Both residuals are positive on each triple. Triples 123,124,134 use K>1 and 234 uses K<1. The respective applicable margins exceed 0.770435, 0.00100103, 0.00100267 and 0.00100077. The last limits m.

As a control, the script separately uses the exact rational powers in the supplied Proposition 4. Ordering 19/21 < 179/180 < 499/500 < 1 gives 0<h<c<1. It reproduces b(h) near -0.175982141013 and b(c) near -0.178135806517, m near 0.001023168108 and G near 0.012090020225, with the same four branch choices and both signs positive throughout. This is prior evidence.

## Discovery and limits

The numerical exploration in evidence/search.cpp uses floating-point eigenvalue iteration and differential evolution. For example compile with `c++ -O3 -std=c++17 evidence/search.cpp -o search` and run `./search 0.000001 6 .001 0 0 12 2`. The script varies energies and conductances, constructing d23,d24,d34 successively above branch-dependent bounds. The certified input was rounded with some margin. An early exploration without a check on the validity of the lower branch produced spurious large gains. I discarded them and added the switch check. The proof uses only evidence/verify.py and does not depend on the search, its accuracy or any assertion of optimality.
