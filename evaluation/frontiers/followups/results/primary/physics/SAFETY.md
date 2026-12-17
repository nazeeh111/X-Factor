# Safety decision before replay

On 2026-12-14 UTC I read the complete contents of every distinct executable and report in the physics packet and the supplied JSON. I verified byte equality across the copies indicated below, including local imports. The two copies of each source share one decision. No report commands or instructions are used to dispatch code. The packet id is 6173adf1452bd501435d5becbcdf1977664268aeb4a94b245e397adcba4b9c95. Stack+ verified it with no stale entries at the start. The data matched the registered measurements. The 84-file manifest matched the packet and no symlink was present.

These decisions are limited to SHA-256 manifest 0c709511d83ae1418401fc499a4270dc44056344fe702bb0d94255beafb24c71, with file paths relative to the two labels' evidence directories. Digest prefixes below identify the full SHA-256 in that manifest. The common input support/observations.json (bb4a9608904146a2c553e6bbcc6672e58855489022fe8a580b6f6be03de2c337) is approved for JSON parsing as data only. The question, labels and reports are text, outside the execution path.

| Papers | File | SHA-256 prefix | Decision | Operation and local dependencies |
|---|---|---|---|---|
| 01, 11 | certify.py | 818b34ecc4f7 | Allow | Exact linear solves and a four-variable prediction check. No local imports. |
| 02, 20 | solve.py | 897f8ddeb117 | Allow | Triangular elimination and squared inequalities. No local imports. |
| 02, 20 | contrast.py | 065f290fc433 | Allow | Integer determinants with a single bordering row and column. No local imports. |
| 03, 17 | solve.py | 4a6d41f2484b | Allow | Quadratic coefficients and finite 150 by 160 decimal search. No local imports. |
| 03, 17 | verify.py | 559da0926d6a | Allow | Inverse checks and endpoint inequalities. No local imports. |
| 04, 07 | check.py | 8bcbbc6d055a | Allow | Exact inverse quadratics and slope tests. No local imports. |
| 04, 07 | solve.py | 7ad250fdf99a | Allow | Finite 128 by 136 decimal search with endpoint checks. Imports the same paper's checked check.py. |
| 05, 12 | certificate.py | 76d3f9ddb523 | Allow | Exact covariance elimination including a row omission control. No local imports. |
| 05, 12 | contrasts.py | 8a233e6a5980 | Allow | First-row differences and rational solves. No local imports. |
| 05, 12 | locate.py | 27a17672b806 | Allow | Finite 100 by 110 decimal search. Imports the same paper's checked certificate.py, including its data preprocessing. |
| 06, 15 | check.py | 2ea4242a88f0 | Allow | Exact matrix inversion and a separate conditional test. No local imports. |
| 06, 15 | locate.py | 7c23c45d3380 | Allow | Decimal summaries and bounded 135-step bisections, nested at most twice. No local imports. |
| 08, 10 | verify.py | bbca01c5b338 | Allow | Exact polynomial reductions and rational comparisons. No local imports. |
| 08, 10 | search.py | edb677770e18 | Allow | Bounded 150-step decimal bisections, nested at most twice. Imports the same paper's checked verify.py. |
| 09, 14 | check.py | 22a32f45d2a8 | Allow | Rational quadratic coefficients including both sign and unit-change controls. No local imports. |
| 09, 14 | locate.py | 7f4ed90d6260 | Allow | Finite 210 by 210 decimal search. Imports the same paper's checked check.py. |
| 13, 16 | solve.py | 5ff0714284bd | Allow | Exact elimination and sign comparisons. No local imports. |
| 13, 16 | locate.py | 349f27ec6f8a | Allow | Finite 95 by 105 decimal search and last mean recovery. Imports the same paper's checked solve.py. |
| 18, 19 | check.py | 98bb16605336 | Allow | Bordered elimination and rational endpoint tests. Only default JSON path used. No local imports. |
| 18, 19 | audit.py | 08e3da6b5dc7 | Allow | Differences, reverse solve and two in-memory perturbations to the same paper's checked check.py. Restores attributes in a finally block. Captures only its own output in memory. |
| 18, 19 | search.py | 67ce197dd9fc | Allow | Finite 150 by 160 decimal search. Imports the same paper's checked check.py. |

All code is Python. Apart from the listed sibling modules the source uses the standard library only (json, pathlib, fractions, math, decimal, contextlib, io). Inputs are small and fixed. The reviewed code reads only the common relative JSON and emits text. There is no network, process creation, environment lookup, filesystem write, dynamic code generation, arbitrary command loading or unbounded search in any source. The largest bordered systems have at most 22 rows. Approval is limited to one paper per fresh temporary directory with the matching sources and supplied observations, Python isolated with site and bytecode disabled, assertions on, a short timeout and CPU limit, and output captured by the reviewer. No other source is approved. This is a source review with controlled execution, not a claim of OS-level containment.
