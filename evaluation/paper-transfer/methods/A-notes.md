# Independent mathematics review of packet A

All 15 methods are supported and all 15 solver sources are cleared for bounded offline replay on the stated input contract. There are no missing records. I found one minor wording ambiguity and two references to supporting scripts outside the packet. None changes the method or replay decision. No replay score is assigned here.

## Scope, effort and controls

I used Stack+ packet `04e5b1df195f596752f5239a5df5719db5e1121c6ff14027e978da3636fdd185`. I inspected its manifest with `stack+ review show`, read the guide using `--file`, and checked `stack+ review verify` with `--current`. The integrity check passed with no stale entries. I then read each listed file in full. I treated submissions as inert text or JSON data. I did not run or import any submitted solver, report code or shell command. No external sources, other desks, workflow keys, historical results, alternate input files or investigator timing were used. I did not infer identity or use agreement between investigators as evidence.

One Codex model reviewer performed this review in approximately six to seven minutes. No human review time was observed or requested in this step. Human effort elsewhere is unknown. The two original check programs used about 9.74 CPU seconds in total on their respective runs, under the 180-second budget. Process CPU limits were 120/125 seconds and 25/30 seconds for the two programs. The reviewer saw the submitted tables before constructing the checks. This is a model-based technical assessment, subject to transcription and shared reasoning errors. It is neither an independent human replication nor an execution trace of the submitted programs. Their actual runtime behavior, output on other inputs and any historical claims of reruns remain separate questions.

## Independent derivation

Let F be the largest gap. Every element x below the conductor has F−x missing, giving c ≤ 2g. The gaps 1 through m−1 imply m ≤ G+1. Ordered left primitives satisfy m < a < b < F. Repeated splitting of composite elements below c strictly decreases their sizes and terminates in these primitives. Hence the ordered triple and conductor determine the semigroup. A sum in [c,c+m) cannot use a summand ≥ c because the other summand is at least m. At c+m and above subtraction of m always leaves a positive member. Consequently p equals the left primitive count plus m−d. Substitution gives W−E = (m−d)(ℓ−q) ≥ 0, since L contains all q multiples of m from zero through (q−1)m.

My main check uses shortest paths through residues modulo m. For every possible triple, two edges from each residue add a or b at the corresponding positive cost. The distance from residue zero is the least representable integer there. Adding m generates all later integers in that class. Distances at least 2G+m may be ignored, including unreachable residues. I reject a or b divisible by m and reject b if b−a is representable. Any decomposition of b using a would leave such a remainder.

At each c from b+2 to 2G I take the smaller of the generated distance and the first integer ≥ c in each residue. Call these representatives tᵣ. The true conductor is 1+max(tᵣ)−m and the genus is the sum of (tᵣ−r)/m. The latter is nondecreasing as c increases. These tests avoid counting generated bit positions or gap ranks. I reconstruct the positive left set and its full set of unordered pair sums, including doubles. Removing those sums recovers exactly the three required left primitives, as checked on every accepted row. Their intersection with the terminal block counts d, and subtracting the sums from the positive left set together with the block gives the full primitive count. Separate score histograms and a minimum over (E,m,a,b,c) recover all reported fields. This shares the finite conductor bound and the primitive representation with the reports.

The independent result has 379,622 cases across 29 depths, 43,302 cases with gcd > 1 and five failures at depth 4. All five have E = −1, slack zero, ℓ = 13 and d = 10. Their W values in row order are 35, 53, 62, 62 and 71. The least W overall is 2 with six ties. The general comparison proves sufficiency, and the five failures disprove necessity. Strict positivity throughout this restricted census has no implication for the general sign outside it.

After computing the complete tables I parsed each supplied final file as UTF-8 JSON with duplicate-key rejection, checked the size and integer types, and compared all four arrays to my own calculation. All 15 static files matched on the public input, including every tie, witness and negative row. This comparison does not establish that running any solver emits the submitted bytes or predict a separate numerical test.

## Additional checks and uncertainties

- The depth-two count from direct three-element subsets is 67,425, with 9,457 noncoprime cases. The 1,008 ties at E = 0 start at (7,8,10,14).
- Progressions for zero, one and two left primitives give 60, 1,770 and 31,464 cases respectively. Together with the main count these give 412,916 nodes, supporting the reported tree totals in records 01 and 02.
- Record 04's depth-30 conductor counts are 38 at 118, one at 119 and 19 at 120. The census has 4,584 equalities W = E and the least positive difference is 2. The sole noncoprime depth-20 tuple is (6,8,10,116).
- Record 06 describes 43,302 noncoprime triples. This counts semigroups indexed by a triple and a conductor. The census uses only 3,180 **distinct** noncoprime triples. The submitted count is correct for the requested quantity.
- Direct coefficient expansion for the family proposed in record 07 recovers the five stated triples and their terminal pair sums. The full search establishes exhaustiveness. I also find 1,280 zero E scores overall, including 117 at depth 4 as in record 08.
- The positive-slack subset of this public census has 343,826 cases, including 38,932 noncoprime ones. It has all 29 depths and minimum E = 0. The genus-at-most-ten subset reproduces the small counts in record 13. These are subsets of the supplied input, with no unseen inputs consulted.
- Record 04 names `evidence/iter2/analysis.py` and numbered directories through `iter4`. Record 13 names `evidence/iter1/verify.py`. They may reveal some process structure. I recognized no explicit workflow label and made no identification. Those helpers are outside the packet. Both reports give enough proof and worked arithmetic to support the result without them. Claims of prior checks on other inputs, named scripts and published search provenance cannot be authenticated from this packet. No method judgement depends on such claims.

## Static replay review

I assumed a clean Python 3.10+ standard library, a controlled working directory and a regular input file with the two specified integer fields and ranges. The solvers use JSON and integer arithmetic, with math.gcd, pathlib.Path in record 11 and collections for optional or embedded checks in records 08 and 09. Their only data file read is input.json. I found no environmental dependency, network use, command invocation, dynamic evaluation, writing to files, randomness, hidden data or answer constants. Both parameter fields affect the computations. Positive shifts, clearing finite masks and monotone loop indices bound the work. At G ≤ 80 the retained support is at most 241 bits. Transient shift results are bounded by a small multiple of that width. Record 09 runs a second enumeration with at most three recursive primitive admissions and positions through 2G−1. Record 08 defines a second check outside the normal entry point. Neither requires a submitted answer file for the normal replay. My clearance does not cover arbitrary modified source, malformed or oversized inputs, shadowed imports, report snippets or any external helpers.

## Files read in full

All paths are relative to `.validation/paper-readers/A/`. The brief and requirements were `guide.md`, `question.txt` and `input.json`. The other 45 files follow.

| Record | Solver | Report | Saved answer |
|---|---|---|---|
| record01 | `record01/solve.py` | `record01/report.md` | `record01/final.json` |
| record02 | `record02/solve.py` | `record02/report.md` | `record02/final.json` |
| record03 | `record03/solve.py` | `record03/report.md` | `record03/final.json` |
| record04 | `record04/solve.py` | `record04/report.md` | `record04/final.json` |
| record05 | `record05/solve.py` | `record05/report.md` | `record05/final.json` |
| record06 | `record06/solve.py` | `record06/report.md` | `record06/final.json` |
| record07 | `record07/solve.py` | `record07/report.md` | `record07/final.json` |
| record08 | `record08/solve.py` | `record08/report.md` | `record08/final.json` |
| record09 | `record09/solve.py` | `record09/report.md` | `record09/final.json` |
| record10 | `record10/solve.py` | `record10/report.md` | `record10/final.json` |
| record11 | `record11/solve.py` | `record11/report.md` | `record11/final.json` |
| record12 | `record12/solve.py` | `record12/report.md` | `record12/final.json` |
| record13 | `record13/solve.py` | `record13/report.md` | `record13/final.json` |
| record14 | `record14/solve.py` | `record14/report.md` | `record14/final.json` |
| record15 | `record15/solve.py` | `record15/report.md` | `record15/final.json` |

## Reproduction of reviewer checks

From the X-Factor root, the following commands run only reviewer-written programs. The captured outputs are in `.validation/paper-readers/A-work/checks.txt`. The decisions are in `.validation/paper-readers/A-method.json`.

```sh
python3 -ISB .validation/paper-readers/A-work/residue_check.py
python3 -ISB .validation/paper-readers/A-work/crosschecks.py
```
