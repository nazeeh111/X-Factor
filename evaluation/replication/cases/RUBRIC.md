# Sealed scoring and replay

Use Python 3.10 or later, a single process for scientific computation, and the standard library. The scripts require no network and execute no participant code. After retirement, these commands can be run from the directory containing this file. Keep the original manifest digest separately for comparison.

```sh
python3 -B -S seal.py --verify ../freeze.json
python3 -B -S selftest.py
python3 -B -S tasks.py ids
python3 -B -S tasks.py packet R01 1
python3 -B -S tasks.py grade R01 1 < answer.json
```

The default manifest path for the original private layout is available by omitting the argument after `--verify`. The self-test reads the frozen key, recomputes both solutions, exercises command-line and in-process grading and compares the controls against the saved report. `reference.py` and `independent.py` each emit their own ungraded answers and verification data. Their alternative witnesses are intentionally allowed to differ. The corrected-stage audit is scored separately.

## Custody

The public commitment gives SHA-256 digests over raw bytes and a version. Every participant in the same case receives identical stage 1 bytes. Seal that participant's work before giving a fresh successor the original packet, allowed prior state and the stage 2 delta. Save the exact deltas and prior-state provenance used. Release no answer key, trial feedback or grading API before all comparable submissions are final. Keep private material outside the participant's accessible filesystem. An ignored path, a directory mode and a hash by themselves provide no same-user isolation. Preserve any deviations, including prior exposure. Once exposed, the instance is suitable for replay.

Use the caller's fixed per-stage budgets, one scientific worker and matched tools, model and reasoning settings across arms. Lock those settings and the outcome comparison before observing results. Record failures, absent answers, time, delivered work and exceptions. Score every block and both stages separately. Custodian verification work in `costs.json` is outside a participant's budget. It includes serial command-line checks, and its CPU number excludes child processes. Model inference charges and tokens are unmeasured.

## Exact scoring

Each packet names the scientific outcomes and point weights. Checks s01 onward follow the rows below. Each successful check gives its specified amount. Any scientific claim worth full marks is judged against the exact applicable instance. There is no point for prose, number of actions, or a claimed method. A stage can be complete only when every check succeeds.

| Case | Checks in order | Scientific points |
| --- | --- | --- |
| R01 | Local, probe, volume, exponent, peak, ties, spectrum, submitted pair period, upper witness, modular witness, matching peak witnesses | 6, 6, 8, 10, 12, 6, 12, 8, 8, 8, 16 |
| R02 | Initial span, survivors, control, period minimum, period maximum, forecast union, first witness, last witness, possible, guaranteed | 8, 16, 8, 6, 6, 18, 8, 8, 8, 14 |
| R03 | Point, stock, nominal, count, near-optimal taps, exact tier of qualifying taps, stress, optimal design and tier, valid lower of at least 4000, optimal lower | 6, 8, 8, 10, 8, 10, 8, 16, 10, 16 |

Stage 1 score is the scientific total divided by 100. Stage 2 score is that fraction times 0.8 plus 0.05 for each correct audit action whose revised result is correct. The four audit checks a01–a04 follow the printed field order. Use the same criterion even if stage 1 was missing or mistaken. Keep an independent record of actual workflow recovery. This audit tests the dependency decision against correct prior science and cannot by itself establish whether a particular ledger or old computation was consulted.

| Case | Fields in order | Expected audit |
| --- | --- | --- |
| R01 | peak, local, exponent, probe | revise, keep, confirm, revise |
| R02 | control, survive, forecast, span | confirm, revise, revise, keep |
| R03 | point, count, stock, nominal | revise, confirm, revise, keep |

A valid answer is one UTF-8 JSON object of at most 32768 bytes. Submit only the defined keys, with integer literals between minus one billion and one billion, inclusive. Unknown keys, duplicate keys, out-of-range or noninteger numeric literals, nested objects and malformed JSON invalidate the submission. Omitted checks earn zero. A boolean never counts as an integer. Index ordering and array lengths are explicit in the packets. An omitted or malformed audit earns zero audit points. Use `tasks.decode` on raw submissions to enforce transport checks, including duplicate rejection, before using the decoded-object API. The command line does this directly.

## R01 · Two checks of all 78 periods

In the primary computation the reduced matrix is nonsingular. For a given dipole the unique rational firing vector for one copy has a least common denominator, which is exactly the desired period. Rational row reduction yields every pair and the volume. Independently, enumeration of distinct spanning trees in each sheet gives 11, 12 and 64 trees before the amendment, with the last number rising to 96. The sheets meet only at vertex 0, so their product counts spanning trees of the full graph.

Counting two-component spanning forests gives a scaled inverse. The second program directly checks that multiplying it by the reduced Laplacian gives the full tree count times the identity. It tests each divisor of this count for each dipole. A submitted firing proves an upper multiple. A modular potential annihilates every firing. Its coprime difference therefore forces the modulus to divide the actual period. Distinct certificates for any maximizing pair are accepted.

The largest pair period rises from 352 to 1056, while the exponent remains 1056. Each stage has eight maximizing pairs. The local period stays 11 using sheet A alone. The probe changes from 4 to 6. All frequencies and a witness are in `truth.json`.

## R02 · Continuous timing uncertainty

The first computation clips a rectangle in (E,B) by the period constraints and splits it into closed feasible polygons at every forbidden interval. Linear extrema occur at vertices. Merging the projected intervals gives the full forecast. The second calculation constructs the boundary arrangement in (E,P) and tests intersections against the observation equations. It groups feasible intersections by side of each excluded interval. It also checks directly that at most one future event index can enter the proposed campaign for any one alias.

For alias 22 let z = B − 732723. The central window allows E+z at most −15 or at least 15 in the original data. The latter cutoff becomes 39. As a result the attainable range of 2 times t_33 changes from [2198092,2198246] to the union of [2198092,2198200] and [2198210,2198222]. Filling in the gap is wrong. The admissible endpoints are achievable because null windows are open. The grader checks the submitted witnesses against the actual observations. The number of aliases falls from 12 to 10. A campaign that could catch an event need not guarantee it.

## R03 · A continuum bound

For each x the response is affine in the trim, so maximum absolute error is attained at an allowed endpoint. The first computation enumerates all side coefficients, obtains the center from DC and eliminates candidates by exact rational frequency tests. The remaining low tiers and the stock design get a certificate over both continuous bands by subdividing quartic inequalities in the Bernstein basis. Every coefficient of each restricted polynomial is nonnegative at a certified leaf.

The second computation enumerates the center and the first three sides, recovering the final side via DC. It rejects candidates on a different grid and tests the continuum by exact polynomial sign checks. A nonzero polynomial is nonnegative throughout a closed interval if an interior non-root sample is positive, endpoint values are nonnegative and it has no interior root of odd multiplicity. Square-free decomposition and Sturm counts test the last condition. Both methods agree on every design of tier at most 6000 and on the nominal optimum.

The robust optimum changes from 4227 to 4271. Two designs meet the 4500 threshold in each case, with different members. The nominal optimum remains 2366, independent of trim wiring. For a submitted lower certificate the grader checks all eligible designs and requires a strict violation of the preceding integer tier on one of the submitted frequencies. The error is computed in integer arithmetic with denominator 1000 to the fourth power. A single stress frequency at the incumbent and a full global certificate carry separate credit.
