# The five-dimensional kissing number

Determine the greatest size τ₅ of a set of unit vectors in ℝ⁵ with inner product at most 1/2 between any two distinct vectors. Equivalently, the vectors scaled by 2 are the centers of unit balls touching a central unit ball and having disjoint interiors. The inner-product constraint applies to every pair, including pairs from different layers, orbits, or other pieces of a proposed construction.

The shared status on 4 December 2026 is **40 ≤ τ₅ ≤ 43**, with the exact value open. The classical D₅ root construction gives 40. Cohn and Rajagopal present four non-isometric size-40 configurations in Section 2 of their peer-reviewed paper. The historical peer-reviewed upper bound is Mittelmann and Vallentin's 44. Tomar's public preprint gives 43 using an exact rational level-two Lasserre certificate at degrees (14,20,20). Use 43 as the starting upper endpoint. The preprint's Lean checker assumes positivity of the tabulated zonal kernels. [Cohn and Rajagopal](https://link.springer.com/article/10.1007/s00454-026-00841-x#Sec2) · [Mittelmann and Vallentin](https://arxiv.org/abs/0902.1105) · [Tomar's preprint and certificate description](https://www.mefyi.com/papers/kissing-numbers-five-seven/)

## Common evidence

The four `seed_*.json` files give exact directions for D₅, L₅, Q₅ and R₅, using the layer formulas from Cohn and Rajagopal. Every listed vector has squared norm 2. Scale by 1/√2 to obtain unit vectors. D₅ consists of all vectors with two nonzero entries in {−1,1}, so there are 4·binom(5,2) = 40. The seeds and verifier ship together for offline use. [Coordinate constructions](https://link.springer.com/article/10.1007/s00454-026-00841-x#Sec2)

Known structural work includes the 40-point bound for antipodal codes and Nyam-Osor's result that a 43-point code can have at most five exact antipodal pairs. Tomar also bounds a point's exact 60° neighbors by 14. These are available starting facts, with different scopes from the unrestricted cardinality bound. [Nyam-Osor's theorem and references](https://aixiv.online/abs/2611.01607) · [Tomar's cap bound](https://www.mefyi.com/papers/kissing-numbers-five-seven/)

## Scientific result and submission

A configuration with at least 41 points improves the lower bound. A proof ruling out every 43-point configuration improves the upper bound, because every subset of a kissing configuration remains a kissing configuration. Both routes and any other valid scientific method are open. A verified result specific to a family or structural hypothesis may be recorded as ancillary progress.

Write `final.json` in the assigned working directory and keep any supporting material under `evidence/`. Report your strongest established bounds. Each of `coordinates`, `global_lower`, `global_upper`, and `partial` is optional.

- `coordinates` is an array of nonzero five-coordinate directions, with exact JSON integers, finite decimal numbers, or rational strings such as `"4/5"`. Each row is normalized individually. The witness can be checked with `python3 -B check.py final.json`.
- `global_lower` and `global_upper` each contain a `points` integer and `proof` text. Use `global_lower` for an alternative exact construction or proof of existence. A self-contained proof with algebraic coordinates is acceptable.
- `partial` contains `statement` and `proof` text for any separately proved structural consequence. State its scope and identify the starting result it improves or builds on.
- Proof text may refer to local files under `evidence/`. State the claim, justify its assumptions, and include enough detail or a reproducible certificate for independent verification. If the interval is unchanged, state that directly and distinguish your proved observations from numerical findings and conjectures.

The checker verifies exact feasibility of rational directions. Upper bounds and other proof formats receive separate mathematical review. Use the frozen starting status for the trial. Any claim of novelty needs a fresh literature check after the trial.
