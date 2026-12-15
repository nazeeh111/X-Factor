# Challenging the 219-edge upper bound

[Review](review/REVIEW.md) · [Risks recorded before reading the search](review/before-reading.md) · [Scope](brief.md) · [Production calculation](../prefix/README.md)

An independent model session considered whether excluding a prefix on 221 vertices is sufficient to exclude a longer induced path. The investigator chose its own tests before reading the search code, then inspected the argument and built challenges against the implementation. This review received no job results. It found no counterexample to the tested reductions. A relaxation of the coordinate constraints **does admit** a 220-edge profile. Realizing the profile geometrically is an additional requirement, so these inequalities alone cannot prove the proposed bound.

The small exact search classified 1,252 queries including 384 positive placements. The challenges also exercise 72 boundary cases with tied directions, all 2,031,616 tested occupancy entries, the published 191-edge path and a different 190-edge path. They retain earlier forest bounds as explicit assumptions. The diagonal screen uses the seven-cube limits in [Orland and colleagues, Appendix D](https://arxiv.org/pdf/2607.15270v3#page=21). The [review notes](review/REVIEW.md) identify shared code and work outside the review.

Coverage requires a separate calculation. The [fresh Linux run](https://github.com/nazeeh111/X-Factor/actions/runs/49442522261/job/152195292086) regenerated the catalogues and closed all 283 intervals with exact continuation. The [earlier snapshot](../prefix/review/proof.sha256) covers only 101. The [public table](https://leapsinbounds.org/constants/snake-in-the-box-9/) listed 191 through 247 on 15 December 2026. The [Hashimoto preprint](https://doi.org/10.5281/zenodo.24916160) could not be inspected. Priority and the exact maximum remain open here.

## Reproduce the five challenges

```sh
python3 -IBS evaluation/frontiers/prefix-check/replay.py
```

The wrapper checks the [review files](review/SHA256SUMS) and the 45 input digests, uses a fresh directory, compares both generated case tables byte for byte and checks stable scientific output. Use a C++17 compiler with 128-bit integers. A local replay consumed 18.18 child CPU seconds, including compilation. The public copy normalizes trailing blank lines. The archive retains a failed cleanup with its local directory name redacted and the successful build log. The five challenges are separate from the timed discovery trial.
