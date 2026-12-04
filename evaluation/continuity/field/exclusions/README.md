# Portable covering-replacement exclusions

This supplemental replay checks two finite statements from scientific block files:

1. In the pinned complete 75-block (85,24,3) incumbent, removing any 1–5 rows and replacing them by one fewer arbitrary 24-point rows cannot preserve coverage.
2. In the pinned 74-block family missing 129 triples, replacing any 1–3 rows by the same number of arbitrary 24-point rows cannot complete the covering.

Every row outside a removed set is fixed. Neither statement excludes unrestricted 74-block coverings, proves an improved global lower bound, or establishes novelty. This package verifies scientific claims and does not score research sessions or measure handoff benefit.

## Run

Requirements: Python 3.9+ (standard library only), and Clang or GCC with C++17 and `unsigned __int128` support. Tested with Python 3.14 and Apple Clang on macOS arm64. Linux with a suitable GCC/Clang driver is supported by the source requirements but was not tested here; MSVC without a 128-bit integer extension is unsupported. No network access is used.

```sh
python3 -B replay.py --incumbent /path/to/incumbent.txt --near129 /path/to/near129.txt
```

Optional: `--compiler clang++`, `--timeout 120` (seconds per compiler/screen process), or `--controls-only`. Run from any working directory. The package directory must be writable for a temporary build directory, which is removed on completion or a handled failure. The program prints consolidated JSON to stdout; a nonzero exit or timeout never counts as a completed proof. It distributes no compiled binary, raw run logs, input block files, study runner, or model transcripts.

Each nonempty input line must contain 24 distinct decimal integers in 1–85; rows must be distinct. Inputs are pinned by a canonical family SHA-256 that sorts points within rows and sorts rows, so formatting and row order can change. Arbitrary point relabelings are mathematically isomorphic but are outside these input fingerprints.

| Input | Canonical family SHA-256 |
| --- | --- |
| Complete incumbent | `f8af736e0ae05a215ad38a7f2c647fa585319c4beeb3d7aaaaf2561b2d2d55b4` |
| 129-deficit family | `75bff7c4ff2c9bc9a76a9b536a721a4988b288a6d543555ed63f643d89f86c2b` |

The originally checked file byte hashes are respectively `b9358f09388fe754169c337b615ea63974dad97b4a8d1ab672901281c65b187a` and `94c4eba428fa31ee182b56d30a0564d4ec7638d624a1552914fd61c5a5f6cee2`. The replay independently checks coverage: 75 rows/zero missing, and 74 rows/129 missing, out of 98,770 triples.

## Method and exact expected counts

For removed rows S, every triple whose owner rows lie entirely in S must be covered by new rows. In the near-family case, every originally missing triple is also an obligation. Join two points whenever they share an obligation triple. If a point has d neighbors, it must appear in at least ceil(d/23) replacement rows. Sum these minima and compare with 24 times the number of replacement rows.

The C++ screen enumerates every cut using only original missing triples and uniquely owned triples in removed rows. This subset gives a weaker, safe necessary bound. The Python checker reconstructs all obligations for every surviving cut. It also uses disjoint conflicts between adjacent minimum-one points, then enumerates promotions of minimum-one points to multiple occurrences and packs the forced connected-component supports into replacement rows. Every actual replacement induces such a promotion set and support placement; therefore failure of this relaxation excludes arbitrary replacement blocks. Passing the relaxation is only inconclusive.

| Removed rows | Incumbent cuts | Minimum initial appearance bound | Available |
| ---: | ---: | ---: | ---: |
| 1 | 75 | 24 | 0 |
| 2 | 2,775 | 42 | 24 |
| 3 | 67,525 | 59 | 48 |
| 4 | 1,215,450 | 75 | 72 |
| 5 | 17,259,390 | 89 | 96 |

The first four sizes are all excluded immediately. At size five, 17,258,653 cuts are excluded immediately and 737 remain. Exact obligations exclude 106 by degree, 613 by disjoint conflicts, and 18 by promotion/support packing (40,628 promotion states in total). Thus all **18,545,215** incumbent cuts are excluded. The replay checks these numerical totals explicitly.

For the exact 129-deficit family, the 74, 2,701 and 64,824 cuts have minimum initial appearance bounds **60, 70, 85**, exceeding capacities **24, 48, 72** respectively. All **67,599** cuts are excluded immediately. This result does not automatically apply to a different near-family.

## Controls and the relaxation's limit

Every run includes deterministic positive and negative controls. Known feasible examples pass: one 24-point triple family in one size-24 bin (bound 24), two overlapping such families (bound 48), and a sparse feasible example that requires a singleton promotion (base 47, one spare appearance). Known obstructions fail: all triples on 25 points in one size-24 bin (bound 50), and five disjoint four-point triple families in four size-five bins (packing fails even though the total bound equals capacity 20).

A deliberate false positive confirms that passing the relaxation is insufficient: all 2,600 triples on 26 points in three size-24 bins have degree bound 52 <= 72, and the relaxation accepts. But no such three blocks cover them. Choose one point outside each block and extend their union to a triple on the 26-point support; it is outside every block's triple coverage.

## Attribution and license

The graph-degree, promotion and support-packing argument was supplied in the study's research claims. This portable implementation was written separately for independent verification; it reuses no participant search program or framework runtime. The finite claims and their arguments are credited to the study researchers; this package makes no authorship or priority determination. The original research source and the verification contribution should be distinguished when a publication adopts this supplement.

Replay code and documentation: MIT, copyright 2026 X Factor contributors; see `LICENSE`. The inputs are separate scientific data and are not relicensed by this package. The incumbent is by **devin**, via [Cairn Commons C-83](https://cairn-commons.com/claims/C-83), **CC BY 4.0**, with credit to Cairn Commons and a [license link](https://creativecommons.org/licenses/by/4.0/). Retain that attribution and identify modifications when sharing derived families. The separately supplied near-family should carry its author's credit and publication license. The covering-number definition is documented by [Dan Gordon](https://dmgordon.org/covering-designs/).
