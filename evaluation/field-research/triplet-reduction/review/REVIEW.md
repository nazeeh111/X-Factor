# Independent referee check of the attributed O12 witness

Verdict: the supplied four-level fixture is a valid finite-temperature
counterexample to O12 as stated. No consequential mathematical divergence was
found. This independently checks the example, not the author's implementation,
Lean formalization, priority history, or peer-review status.

Attribution stays with The Omega Institute / trureturing, as named in the
fixture: https://github.com/the-omega-institute/trureturing/pull/17892 . That
implementation and its notes were not read. The only mathematical sources read
were the [O12 statement](https://openquantumproblems.com/p/O12) and the original
paper's [Eq. (3) and S10–S14](https://arxiv.org/html/2603.04567v1).

## Intended claim reconstructed before checking

For strictly ordered energies and a positive finite bath inverse temperature,
use a column-conservative detailed-balance generator. Its slowest nonstationary
eigenvalue must be simple. Restrict each three-level test to the original rates
among those levels, without eliminating other levels or changing those rates.
O12 asks whether failure of every such necessary condition precludes a maximum
of the absolute slow-mode thermal coefficient away from the bath. The present
check specifically requires the maximum on the hotter positive-temperature side.

## Pinned artifact and reproduction

- Raw fixture: `../triplet/run/work/omega-witness.json`.
- SHA256: `c9ac7497651e954179fd0ca3b6f7470522358bc035b5111f7318b103760efe34`.
- Independent checker: `check.py`, Python standard library only.
- Run: `python3 evaluation/field-research/triplet-reduction/review/check.py` from the project root.
- Recorded output: `result.json`; run completed successfully.

Every mathematical comparison in the checker uses `fractions.Fraction`.
Decimal values below summarize exact tests; they do not decide them.

## Independently derived certificate

Let n=(0,1,2,64), w_i=16^(-n_i), r=w_4, and
mu=(sum w_i g_i)/(sum w_i), using g and the affine rate coefficients from the
fixture. Lexicographic pairs are 12,13,14,23,24,34. Set upward rates to
a_ji=a_ij w_j/w_i for i<j and diagonals to negative column sums.

All twelve off-diagonal entries are strictly positive. All six downward entries
are at least 1/10. Exact tests give M_ij w_j=M_ji w_i, M w=0, and zero column
sums. The bath has beta_b=1 and the energies are strictly ordered.

Set f=g-mu and v=diag(w)f. Direct rational multiplication gives
M^T f=-f, M v=-v, and sum w_i f_i=0. The checker independently expands the
4-by-4 determinant over its 24 permutations and obtains

    det(t I-M)=t(t+1)(t^2+s t+p),
    s=4.587456597222222..., p=5.236163165442870... .

Exactly s>2, p>0, 1-s+p>0, and s^2-4p>0. For the two quadratic roots,
the sum is -s<-2 and (root_1+1)(root_2+1)=1-s+p>0. They therefore both
lie below -1, and are distinct. Exact sign brackets place them in
(-2.452,-2.451) and (-2.136,-2.135). Thus 0,-1 and the two remaining
eigenvalues are all distinct, and -1 is the simple slowest nonstationary one.

For i<j<k define A=a_ij, B=a_ik, C=a_jk, z=w_j/w_i, u=w_k/w_i,
and v=w_k/w_j. The two Eq. (3) margins, in their printed branch order, are

    D_high=B(1+u/2)-C(1+v/2)-A(1-z),
    D_low=B z-C,
    k=(B+C)/(A(1+z)).

These match S11–S14 with unchanged restricted rates. Results:

| Triplet | k | D_high | D_low | Active branch |
| --- | ---: | ---: | ---: | --- |
| 123 | 2.4689160844 | -0.4808085794 | -0.9119734432 | k>1 |
| 124 | 2.0866565295 | -0.0252031822 | -0.5102793040 | k>1 |
| 134 | 1.0860048676 | -0.0673921131 | -0.0943924565 | k>1 |
| 234 | 0.6588235294 | -0.4375 | -0.0625 | k<1 |

Both inequalities fail strictly for every triplet, including its applicable
branch. No equality boundary or choice at k=1 is involved.

For a thermal initial state put x=16^(-beta_in). Define

    H(x)=(x+(2/3)x^2+(8/15)x^64)/(1+x+x^2+x^64)-mu.

For the right-mode normalization v=diag(w)f, its coefficient is
b_2=H(x)/(sum w_i f_i^2). The denominator is a positive constant: detailed
balance gives the needed dual eigenvector, and f is bath-centered. Hence
|b_2| and |H| have the same maximizing temperatures.

The checker proves, exactly,

    1/16 < 127/128 < 1023/1024 < 1,
    H(1/16)=0,
    H(127/128)>H(1023/1024)>H(1)>0.

Numerically the latter three are 0.48929785675730775,
0.4890370868783024, and 0.48894993894993893. H is continuous on [1/16,1],
its denominator is positive, and an interior point exceeds both endpoint
absolute values. The maximum of |H| on this full closed interval therefore
occurs in (1/16,1), corresponding to 0<beta_in<1. At a maximizer H is nonzero,
so |H| is differentiable and its derivative vanishes. This proves the requested
off-bath hot-side maximum; it does not rely solely on the supplied inversion.

## Consequential findings and resolution observations

| Severity | Finding / qualification | Evidence | Observation that would resolve or change it |
| --- | --- | --- | --- |
| None: acceptance met | The rational witness refutes the finite-temperature implication in the stated O12 assumptions. | Exact positivity, detailed balance, full nondegenerate spectrum, all four restricted tests, and interior-hot-maximum certificate above. | An identified error in the raw fixture interpretation, generator convention, or one exact assertion; a rerun of the portable checker is sufficient to inspect these concrete claims. |
| Informational: scope of proof claims | This check establishes a concrete mathematical refutation, not fidelity or completeness of the reported Lean theorem. | No author code or formalization was read; only raw data was imported. Full-spectrum distinctness and strict branch failures were independently proved rather than assumed from an aggregate verdict. | Inspect the formal theorem statement against these hypotheses, its imported assumptions and exact witness, and rebuild it in a separately authorized formalization review. |
| Informational: zero-temperature boundary | Strictly failing both finite-temperature inequalities does not mean the paper's technical zero-temperature strong-violation hypothesis holds. The first three triplets have k>1. | Exact branch values above; this bath is beta_b=1, not beta_b approaching infinity. | A claim targeting the zero-temperature strong-violation theorem would require a separate witness satisfying that theorem's actual hypotheses. No such claim follows here. |

No framework files or original fixtures were changed. This packet is private
validation material; no external publication or communication was performed.
