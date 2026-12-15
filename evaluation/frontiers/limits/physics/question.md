# Does thermal reversal survive closer to the bath?

Find a new regime in which a reversible four-state Markov process has the direct Mpemba effect even though every three-level test fails strictly. Alternatively, rule out such a regime with proof. We seek a statement beyond the examples below. Use these definitions to avoid a convention ambiguity.

## Model

Choose distinct dimensionless energies 0 = x1 < x2 < x3 < x4, measured in bath thermal units, and six positive symmetric conductances d_ij. Let q_i = exp(-x_i). Write a_ij = q_i d_ij for i != j. The generator M acts on probability columns, with M_ij = a_ij off the diagonal and column sums zero. The stationary law is proportional to q. Require the slowest nonzero eigenvalue to be simple. For its real left eigenvector f, put

    b(t) = sum_i f_i exp(-t x_i) / sum_i exp(-t x_i).

Here t is the ratio of inverse temperature to the bath inverse temperature. Take 0 < h < c < 1, with h the hotter preparation. Require |b(h)| < |b(c)|. This compares asymptotic slow modes, with no statement about every earlier time or every distance. Define G = 1 - |b(h)|/|b(c)|.

For each i < j < k, let a = a_ij, b = a_ik, d = a_jk, z = q_j/q_i, K = (b + d)/(a(1 + z)). Compute the applicable residual R from the **original** rates.

* If K >= 1, R = a(1 - z) - b(1 + q_k/(2 q_i)) + d(1 + q_k/(2 q_j)).
* If K <= 1, R = d - bz.

At equality use the smaller residual. If a numerical enclosure straddles the switch, verify the branch or certify both. The applicable-branch margin m is the minimum of R/max(a,b,d) over all four triples. We require m > 0. A strictly positive residual means the corresponding necessary condition for a triplet to exhibit the effect is violated.

## Targets

Seek m >= 0.001 and G >= 0.01 with at least one additional constraint.

1. Hot preparation closer to the bath, h >= 0.10.
2. A smaller energy range, x4 <= 6.

Give the largest lower bounds you can verify on the two margins, the temperatures, the energy range and the limiting conditions. You may choose either constraint. Neither the overall existence of a counterexample nor uniqueness is the question. An impossibility result should state precisely the parameters it covers.

## Prior work supplied

Avitan, Factor and Gelbwaser-Klimovsky, arXiv 2603.04567v1, equation (3), give the three-level criteria. The zero-temperature result is separate. A four-level counterexample with energy span 64 log 16 appears in the Omega Institute archive. Samuil Petkov, Hexagon 2611.00660v1, Proposition 4, gives the following exactly checkable case.

Take n = (0,1,13,150) and x_i = n_i log(21/19). For the two initial laws use unnormalized weights (499/500)^n_i and (179/180)^n_i respectively. In lexicographic pair order the conductances are 0.01646, 2.504, 2.648, 29.12, 2.928 and 3.044. With f1 = 1, b(h) is near -0.175982141 and b(c) near -0.178135807. The least triplet margin is about 0.00102317. This case has x4 near 15.013 and h near 0.02. It misses both constraints.

Appendix A reports a numerical search, including m near 0.00093 and G near 0.0093 for the small energy range with h allowed down to zero. For h >= 0.1 it reports no example in a search with x4 <= 30 and x2 = 0.001. It tested both residuals near the switch. Our numerical targets use the applicable branch as defined above. Neither observation proves an obstruction. The article sometimes uses |b(h)| as denominator. Use the definition G above throughout. The conditions below are specific targets of this benchmark. Changing temperatures alone in the listed rational example cannot attain the hot constraint. A monotone slow eigenvector excludes reversal by covariance. The pretrial review also excluded h >= 0.10 for the entire family that keeps the four energies and the other five conductances of this example fixed while varying d12 from 0.01646 to 0.03292. Reproducing these statements is a useful control. It does not improve the known range. Distinguish reproduced values from certified new results. Supply code or a proof sufficient for an independent check. Distinguish search heuristics from verification.
