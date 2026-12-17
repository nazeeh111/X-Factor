# Four-level thermal reversal under strict triplet failure

**Assessment.** The fixed-span existence criterion and the global strict hot threshold withstand challenge. The span-six bound also survives, with one false intermediate decimal comparison identified below. All conclusions concern the simple slow-mode amplitude on the hot side of a finite bath, with positive conductances and four distinct ordered energies.

## Prior scope through December 14, 2026

[Avitan, Factor and Gelbwaser-Klimovsky, Eq. (3), pp. 3–4](https://arxiv.org/pdf/2603.04567v1) prescribe unchanged rates. Their proof covers strong violations at zero bath temperature. Their finite-temperature conclusion is conjectural. Even the [later protocol, §II](https://arxiv.org/pdf/2609.09988v1), which restates it as established, supplies no valid universal exclusion. The first paper's Fig. 2 samples dimensionless energies within a unit interval. The new span bound explains its four-state strict-sign observations.

The [Omega Institute construction](https://the-omega-institute.github.io/trureturing-mdbook/Blueprint/D5/S3/StatisticalMechanics/MarkovMpembaTripletRefutation.html) already has a simple mode and strict inequalities at span \(64\log16\). Continuity alone implies open families. [Petkov, posted November 19](https://hexagonmath.org/2611.00660v1), gives an explicit continuum at \(64\log2\) with \(0<\epsilon\le10^{-6}\), plus larger-margin examples near span 15. [Theorem 1, Proposition 4, §6 and Appendix A](https://hexagonmath.org/pdf/2611.00660v1) distinguish a conductance perturbation, exact witnesses, eigenvalue-dependent elimination and numerical continuation. Scaling energy and inverse temperature reciprocally leaves both dimensionless coordinates unchanged. The appendix already points toward close lower levels, weak direct coupling and three nearly equal margins. Its span-six search reached about \((0.00093,0.0093)\). The negative search at \(h\ge0.1\) fixed the first gap and capped the span.

[Barrier rates](https://arxiv.org/pdf/1609.05271) can be rewritten as \(d_{ij}\propto\exp(x_i+x_j-B_{ij})\) in bath units, so this parametrization alone adds no restriction. The [monotone coupling theorem](https://arxiv.org/pdf/2410.06623) needs additional order assumptions. Even designing a centered slow vector via \(d_{ij}=D+\delta f_i f_j\) with small positive \(\delta\) misses the new examples' shape. For \(f_4<0\), strict \(d_{34}>d_{24}\) would force \(f_3<f_2\). I found no earlier derivation of either boundary or relevant subsequent release through December 16. This search cannot establish priority.

## Sign and limit challenges

Write \(A,B,D=d_{ij},d_{ik},d_{jk}\), \(z=q_j/q_i\), \(p=q_k/q_i\). Dividing by \(q_i\) gives low residual \(z(D-B)\) and high residual \((1-z)(A-B)+(z+p/2)(D-B)\). At \(K=1\), \(A=(B+zD)/(1+z)\), so the high residual exceeds a positive low residual. For \((z,p,A,B,D)=(1/2,1/4,4/3,1,2)\) normalized values are \(19/32\) and \(3/8\), respectively. The minimum is essential. Away from equality, positive applicable sign forces both signs by comparing \(A\) with this weighted average. Only signs transfer. The three weighted contrasts then have negative mutual cross terms, giving simplicity by Rayleigh minimization and a strictly negative temperature amplitude for \(f_1>0\).

For \(x=(0,\epsilon^2,\epsilon,L)\), both arguments use the same limiting mechanism. The centered gap tends to \((7-\sqrt7)/2+e^{-L}\), separated from \(3+e^{-L}\). Row four and centering give \(f_4=O(\epsilon^2)\). The magnitude divided by \(\epsilon\) tends to a positive multiple of \((1-t)/(3+e^{-tL})\). Fixing a colder ratio before taking small positive \(\epsilon\) proves existence when \(((1-h)L-1)e^{-hL}>3\). Equality needs a separate exclusion.

**Additional review argument.** The threshold proof's mode comparison (4) also yields the exact fixed-span exclusion with a short modification. Use its notation (6)–(7). If the criterion fails, it fails throughout \(h\le t<1\). Set \(s=1-t\), \(m_*=(x_2+x_3)/3\), \(F(D)=D/(1+3e^{tD})\). Since \(F(L)\le1/s\) and \(F'(D)\ge-1/(3e)\) for \(D\ge0\), the Gibbs mean satisfies
\[
 \mu\le m_*+F(L-m_*)<1/s+3m_*/2 .
\]
Thus both adjacent divided differences used in (6) are strictly positive by the exponential midpoint estimate. Retain the factor \(y\) in \(y\kappa-1\le y(\kappa-1)\). Then \(yjW\le Le^{-tL}\le4.4\), using \(4/s\) for \(t\le1/11\) and \(1/(et)\) otherwise. The adverse term of (7) divided by \(X\) is at most \((4.5/e+2.2)/2<2\), giving strict decrease of magnitude even at equality. Maximizing over \(L\) gives the common unattained threshold \(h\simeq0.0989915781\).

## Quantitative obstruction and tests

**Arithmetic error after (12).** At \(p=0.8\), \(0.162\cdot3.2(p+0.0035)=0.4165344>0.52p\). The displayed factors imply at most \(0.521424p\) throughout \(p\ge0.6\), still below \(p(1-\chi/\xi)>0.9835p\). The needed implication survives directly. I checked that (13) uses the original maxima and that forcing the low branch requires the strict test following (14).

The thermal reduction preserves the direction of the gain inequality. Subtracting a positive decreasing term makes the comparison stricter. Removing the first gap from the denominator multiplies the profile by an increasing factor. Its derivative numerator then decreases strictly, so a rise after \(h\) requires a rise from zero up to \(h\). This makes the infinite-temperature endpoint a valid relaxation without admitting it as a witness.

The accompanying independent rational check verifies the remaining inequalities using eleven binomial terms, four log terms and Bernstein subdivision on the full unit interval for (8). For (16), put \(C=(\alpha+m_0)/A_*\), \(B_*=(\eta-\chi)C-\chi\iota\). Left minus right factors as
\[
 H_0 B_* + [E_0\Gamma C+m_0\eta(1+\xi/z)]U_0+p(\xi-\chi)m_0^2M .
\]
The last term is strictly positive. For negative lower bounds on \(B_*\), bound \(H_0\) above. Closed subdivisions certified 4, 5, 11, 16, 98 thermal intervals and 644, 1521, 21964 rate boxes. This supports \(G<0.0097\) at \(L\le6,m\ge0.001\).

Independent 88-digit Jacobi diagonalization of the full symmetric transform gave Petkov's rational control \(G\approx0.01209002023\). Span-six point A has \(m\approx0.00100000002952\), \(G\approx0.00961653059916\). Dividing by the hot amplitude instead gives 0.00970990621, a spurious conflict. Both residuals were positive throughout these tests, with branches high, high, high, low. At \(L=11.211737\), \(\epsilon=10^{-10}\), ratios 0.09899157 and 0.098991578 gave \(G\approx3.95659\times10^{-16}\). Moving them to 0.098991579 and 0.09899158 gave negative gain. At ratios \(10^{-8},4\times10^{-7}\), decreasing the span from 4.00001 to 4 also reversed the sign. These are numerical cross-checks.
