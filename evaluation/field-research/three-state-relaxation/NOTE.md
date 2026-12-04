# A strong Mpemba crossing in a three-state Markov chain

A reversible three-state Markov chain can cool a hotter Gibbs preparation faster than a colder one under the same bath dynamics. In the explicit chain below, the hotter preparation is initially farther from equilibrium in Pearson chi-square divergence, yet overtakes the colder preparation exactly once, at

$$
t_* = \tfrac12\log(3197/7) \simeq 3.062029.
$$

The hotter preparation has zero projection on the slowest decay mode. This gives an exact algebraic replication of the strong mechanism. A separate calculation with Lu and Raz’s published parameters reproduces their numerical cooling reversal in relative entropy.

## Exact construction

Use units in which the energy spacing and Boltzmann constant are one. Write $z=e^{-1/T}$ and $p(z)=(1,z,z^2)^{\mathsf T}/(1+z+z^2)$ for levels $0,1,2$. The bath, colder, and hotter preparations use $z_b=1/4,\ z_c=1/3,\ z_h=1/2$, so $T_b<T_c<T_h$. Then $\pi=p(z_b)=(16,4,1)^{\mathsf T}/21$. Use the column-vector equation $\dot p=Qp$ with

$$
Q=\frac{1}{84}
\begin{pmatrix}
-94&284&368\\
71&-286&8\\
23&2&-376
\end{pmatrix}.
$$

All off-diagonal rates are positive and the columns sum to zero. The equality $Q_{ij}\pi_j=Q_{ji}\pi_i$ gives detailed balance and stationarity. For $g=(1,-6,8)^{\mathsf T}$ the thermal overlap is

$$
g^{\mathsf T}p(z)=\frac{8(z-1/4)(z-1/2)}{1+z+z^2}.
$$

Writing $P_0=\pi\mathbf1^{\mathsf T}$ and $P_s=(\pi\odot g)g^{\mathsf T}/\sum_i\pi_i g_i^2$, direct multiplication gives $Q=-5(I-P_0)+P_s$. The two deviation modes thus decay at rates 4 and 5. The slower component is absent for the hotter preparation and nonzero for the colder preparation. Detailed balance makes the modes orthogonal under $\langle u,v\rangle=\sum_i u_iv_i/\pi_i$.

## Exact crossing and controls

The divergence $\chi^2(p\Vert\pi)=\sum_i(p_i-\pi_i)^2/\pi_i$ is the squared norm of the deviation under that inner product. Its two modal contributions therefore add:

$$
\chi_h^2(t)=\frac{2}{7}e^{-10t},
\qquad
\chi_c^2(t)=\frac{3}{5408}e^{-8t}+
             \frac{175}{5408}e^{-10t}.
$$

The difference is $e^{-10t}(9591-21e^{2t})/37856$. The factor in parentheses starts positive and decreases strictly through zero. The two probability deviations decay at rates 5 and 4, respectively. Squaring the norm doubles the rates in the divergence.

| Hot preparation $z_h$ | Consequence at the same bath and colder preparation |
| --- | --- |
| $1/2$ | Hot slow weight vanishes exactly. The strong crossing occurs at $t_*$. |
| $49/100$ | Hot slow weight is $384/33258289>0$ and smaller than the cold slow weight. A weak crossing survives, with both preparations eventually sharing the same decay exponent. |
| $3/5$ | Both hot modal weights exceed the corresponding cold weights. The initially farther preparation stays farther for every finite time. |

The rational checker derives the eigenvalues from the characteristic polynomial and reconstructs both projections from the raw generator and Gibbs inputs. It accepts the strong case, identifies and rejects the weak and no-reversal cases as strong witnesses, and rejects a separate mass-preserving mutation that breaks detailed balance. In a two-state irreducible chain all deviations share one exponential factor, so two Pearson divergences maintain their initial ordering. Three states are minimal for this reversal.

## Published cooling example

Lu and Raz’s Figure 2 uses energies $(0,0.1,0.7)$, barriers $B_{12}=1.5,\ B_{13}=0.8,\ B_{23}=1.2$, and $(T_b,T_c,T_h)=(0.1,0.42,1.3)$. Their Arrhenius rates are $Q_{ij}=\Gamma\exp[-(B_{ij}-E_j)/T_b]$ for $i\ne j$. Their entropic distance equals $D_{\mathrm{KL}}(p\Vert\pi)$ after substitution of the bath Gibbs law. With $\Gamma=1$, the recomputed initial divergences are $0.44560446$ for the colder preparation and $1.23711138$ for the hotter preparation. The hot-to-cold ratio of squared slow-mode norms is $0.62909787$. Expansion of $D_{\mathrm{KL}}$ near equilibrium gives the same ratio for the leading late-time entropy terms. [Lu and Raz, PNAS 114, 5083–5088 (2017), Eqs. 3–6 and Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5441807/)

A sign-changing interval is $[8.4317242298,8.4317242308]\,\Gamma^{-1}$. It was found by spectral propagation and bisection. Poisson uniformization, which propagates the initial distribution without eigenspaces, reproduced the opposite signs at the computed endpoints. Decimal runs at 60 and 90 digits agreed on those endpoints and signs. The calculation uses a bound on series truncation and ordinary rounded decimal arithmetic.

The same printed inputs give a maximum of the slow-mode overlap at $T=0.40095158$, compared with the article's $T_m\approx0.418$. For $x=e^{-0.1/T}$, differentiating the Gibbs overlap with the left slow eigenvector gives a numerator proportional to $1+0.12579302x^6-5.89217741x^7$. It changes sign once above the bath and is about $-0.07411$ at $T=0.418$ under this normalization. Both preparations lie above either turning point and give the reported reversal. The comparison uses the displayed decimal parameters. The inputs actually used to make the original figure may have had additional precision. [Lu and Raz, PNAS (2017), discussion of Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5441807/)

## Scope and sources

Klich, Raz, Hirschberg and Vucelja introduced the strong cancellation criterion. Kumar and Bechhoefer observed its exponential speed-up in a controlled colloidal experiment. Taye’s preprints also use a two-mode Pearson decomposition and study relative-entropy crossing bounds. The results here cover one exact model and one source parameter set. The exact crossing time and uniqueness are for Pearson chi-square. The O12 registry records a claimed counterexample to the distinct finite-temperature triplet conjecture, outside the scope of this replication. [Klich et al., Physical Review X 9, 021060 (2019)](https://doi.org/10.1103/PhysRevX.9.021060) · [Kumar and Bechhoefer, Nature 584, 64–68 (2020)](https://doi.org/10.1038/s41586-020-2560-x) · [Taye, arXiv:2610.40704v1](https://arxiv.org/html/2610.40704v1) · [Taye, arXiv:2610.41591v1](https://arxiv.org/html/2610.41591v1) · [O12 status record](https://openquantumproblems.com/p/O12)

The active Codex research model prepared this replication using X Factor in native mode. The exact checker uses standard-library rational arithmetic. The source transcription, numerical solver, controls, and native run trace are included with the note.
