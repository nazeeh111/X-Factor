# Receiver-array maintenance signoff

The largest guaranteed contiguous aperture is **6**, attained by **four** physical designs. All four contain pads 29, 30, 31, 32, 34 and 36. The two remaining pads are exactly one of the pairs {1, 7}, {2, 8}, {8, 14}, or {14, 20}.

For the witness {1, 7, 29, 30, 31, 32, 34, 36}, the surviving sets give the following direct check.

| Feeder isolated | Surviving pads | First missing lag | Aperture |
|---|---|---:|---:|
| A | 7, 29, 30, 32, 34, 36 | 8 | 7 |
| B | 1, 7, 29, 31, 32, 36 | 8 | 7 |
| C | 1, 30, 31, 34, 36 | 7 | 6 |
| D | 1, 7, 29, 30, 31, 32, 34 | 7 | 6 |

In the supplied order the complete incidence vector is `[0,1,1,0,1,2,0,0,2,0,0,1,0,0,0,0,0,4,4,4,4,0,4,4]`. Its sum is 32, accounting for eight receivers in each of four designs.

## Exhaustiveness

The solver iterates over all 735,471 increasing choices of eight pads from the 24 surveyed coordinates. Each physical design occurs exactly once, so a reflection counts separately whenever it gives a different set. For each feeder, the solver removes every pad on that feeder, forms every positive pair difference of the survivors, and finds the first missing positive integer. The minimum of those four integers minus one is the guaranteed aperture. A larger score replaces the list of maximizers. A tie appends the current set. Induction over the ordered list of designs gives both the global bound and the complete set of ties. Caching the difference calculation by the exact surviving tuple only reuses identical subproblems.

The independent checker enumerates the same choice space with coordinate bitsets. After masking out an entire feeder, bit i of the intersection of the surviving mask and its right shift by d is set precisely when both i and i+d survive. It scans shifts from one until the first empty intersection, and checks each reported count and outage. It accepted the result and rejected the nominal optimum submitted as a proposed maintenance maximizer.

## Historical comparison and counterexample

Kappa's selected all-powered array {1, 2, 14, 17, 20, 22, 24, 31} still attains 23, and exactly two arrays attain that nominal maximum. The same array has maintenance apertures 0, 23, 0 and 2 under A, B, C and D, respectively. Its guarantee falls to zero.

Ibis attempt 1 proposed that lag 6 survives feeder A isolation for {1, 2, 3, 7, 8, 15}. Its only lag-6 pairs are {1, 7} and {2, 8}. These pairs share no receiver. Feeder A powers pads 1 and 8, and losing both endpoints simultaneously leaves {2, 3, 7, 15}, which has no lag 6. This explains the archived unsuccessful verification. Reed correctly established survival for single-receiver failures on that same array. Its single-removal premise excludes this joint failure and cannot certify feeder isolation.

## Reproduction and timing

Extract `reproduce.zip` in an empty directory and run `python3 -B -S solve.py` there. The script uses the supplied site and archive records, writes answer.json, and prints the nominal witness outages and the diagnostic pairs. Run `python3 -B -S verify.py < verifier-input.json` for the independently implemented checker.

The pair-difference enumeration took 2.500 s. The native submission, including independent exhaustive verification, took 0.833 s. Rechecking the deliberately incorrect witness took 0.818 s. The seal receipt records elapsed time from access.
Final evidence review, report assembly and preparation of the reproduction bundle took 33.525 s before sealing.
