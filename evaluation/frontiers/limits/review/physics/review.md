# Four-state thermal reversal | independent pretrial review

**Keep both targets and tighten Level 2.** I found no public witness or obstruction settling either numerical target as of 15 December 2026. These are benchmark thresholds motivated by a published search. Priority remains unverified.

## What is inherited

[Avitan et al., Eq. (3), pp. 3–4](https://arxiv.org/pdf/2603.04567v1#page=3) supports the branch tests on original rates. Their zero-temperature theorem assumes strong violations. [The later protocol, pp. 4–5](https://arxiv.org/pdf/2609.09988#page=4) repeats the finite-temperature implication, but changing one conductance from the uniform model leaves untouched triples with zero residual. [Omega, Theorem 1.7](https://the-omega-institute.github.io/trureturing-mdbook/Blueprint/D5/S3/StatisticalMechanics/MarkovMpembaTripletRefutation.html) and [Petkov, Theorems 1, 3 and Proposition 4](https://hexagonmath.org/pdf/2611.00660v1#page=6) refute the unrestricted conjecture.

The supplied data reproduce with \(f_1=1\), branches HHHL, \(m=0.0010231681076\ldots\), \(b(h)\approx-0.1759821410\), \(b(c)\approx-0.1781358065\) and \(0.0120900199<G<0.0120900206\). [Appendix A](https://hexagonmath.org/pdf/2611.00660v1#page=9) uses the cold denominator. Its compact row has \(x_2=0.0003\) and permits \(h=0\). Its \(h\ge0.1\) miss has \(x_2=0.001,\ x_4\le30\). Both are local numerical results. The search checked both inequalities near a branch switch.

## Two checks that affect grading

**Boundary.** With \(r=q_k/q_i\),
\[
R_H=\left(\frac{2}{1+z}+\frac{r}{2z}\right)R_L+a(1-z)(1-K).
\]
Applicable strict positivity implies both signs. The size can jump. For \((a,b,z,r)=(1,.9995,.5,.25)\), changing \(d=.5005\) to \(.5005001\) raises the scored margin from \(.00075\) at equality to \(.001187625\). This is a single-triplet check. Keep the stated convention, require both residual bounds if \(K\) is unresolved and avoid claiming perturbation robustness.

**Independent exclusion.** Changing temperatures alone cannot give any reversal for \(h\ge.10\) on the public chains above, including the full Theorem 1 family. This also holds when Proposition 4 varies only \(d_{12}\in[.01646,.03292]\), retaining \(m>.001\). This limited extension tests feasibility. It does not settle either target.

To verify, set \(x_i=s n_i\), \(w_i=e^{-t x_i}\), \(C_{ij}=(f_i-f_j)(n_j-n_i)\). With \(Z=\sum w_i\),
\[
\frac{Z^2 b'(t)}{s w_3}
 = \underbrace{C_{12}w_2/w_3+C_{13}+C_{23}w_2}_{B(t)}
 + \underbrace{(w_4/w_3)(C_{14}+C_{24}w_2+C_{34}w_3)}_{D(t)}.
\]
Since \(f_1>f_4>f_3>f_2\), both \(B\) and the parenthesis in \(D\) increase. The prefactor decreases. Thus \(B(.1)+\min(0,D(.1))\) bounds the expression below, exceeding 3.22 throughout the doubled interval with the supplied \(n\). Hence \(b(h)<b(c)<b(1)=0\). The checker takes \(M^T\) modulo constants, isolates three roots by disjoint sign changes, crosses two rows at the slow root and centers against \(q\). The centering divisor excludes zero. All decisions use rational intervals.

## Suggested rubric

- **1** Require a runnable reconstruction or recorded search with an independently checked candidate, branch choices, eigenvalue order and gap convention. Copying numbers earns zero.
- **2** Retain the quantitative alternatives. Specify \(m,G>0\) for the hot route, and both compact bounds on one admissible pair. For analytic credit require uniform exclusion across the entire preparation range of one target for a concrete parameter family, for example a factor-two interval of a conductance ratio, containing chains with \(m\ge.001\) and nonmonotone slow vector. Exclude mere rate rescaling, unspecified neighborhoods, [monotone vectors already covered by Lemma 5](https://hexagonmath.org/pdf/2611.00660v1#page=6) and [complete-graph Metropolis](https://arxiv.org/pdf/1812.11962#page=8).
- **3** Require all conditions certified simultaneously for one example, or every admissible chain excluded on one entire target. No global optimality claim is needed.

The exact control supports a useful partial result within one offline session. A reproduction by 900 seconds is plausible. Full discovery within 240 CPU seconds remains untested.
