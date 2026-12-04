# Post-study exact bound for constructed design A

The catalog SHA-256 is `52ceb11367c4de3d48b33c80133dd9f42f6170c456e4c64a76c0033c74e86115`. The result applies to the two matrices, 80 rows, four groups, and four selections per group in this catalog. This verification is separate from the timed investigations.

## Result

The unique global optimum is **111,804,471,471**. Its 16 IDs are `2, 10, 11, 14, 20, 26, 28, 29, 42, 46, 49, 58, 61, 68, 69, 71`. The two determinants are 111,804,471,471 and 114,407,617,416.

Both timed investigators proposed floating-point trace screens. The follow-up used the direct investigator’s search as a starting point and converted the pruning tests to exact arithmetic. The separate reviewer implemented a different full enumeration.

The completed census accounted for all 551,029,849,700,625 designs. Integer trace tests excluded 551,029,802,284,979. Of the remaining 47,415,646, exactly one had both determinants at least 111,804,471,471. The one-thread census took 0.88 seconds wall and 0.87 seconds user CPU with Apple clang 21.0.0 at `-O3` on arm64. This timing excludes preparation, compilation, controls and the investigations' search. A separate complete run reversed both group order and within-group order, visited 1,749,739 deepest internal nodes compared with 16,313,628 originally, and reproduced the same survivor counts and winning set in 0.79 seconds.

The raw outputs are `receipt.txt`, `timing.txt`, `reverse-receipt.txt`, `reverse-timing.txt`, `controls.txt` and `official-check.txt`. The feasible certificate is `witness.json`.

## Independent replay

Run `python3 -B evaluation/constructive-search/check_ceiling.py` from the repository root with Python 3.10+ and a GCC or Clang C++17 compiler supporting signed 128-bit integers. This command extracts the [proof bundle](ceiling-proof.tar.gz) in a temporary directory and checks its catalog against the original case. It also runs the [independently written enumerator](independent/census.cpp). That implementation visits individual rows in a different order, checks all ten three-by-three principal splits and evaluates the remaining determinants by signed Laplace expansion. It reproduced all 47,415,646 trace survivors and the single winning selection. The reference to `replay.py` below describes the stand-alone bundle.

## How the certificate works

For each model t, let M_t denote the sum of the selected row outer products. The two integer symmetric matrices B_t are supplied in `forms.json`. The verifier checks that all six leading principal minors of each B_t are positive. The arithmetic–geometric mean inequality applied to the six nonnegative eigenvalues of the matrix `B_t^(1/2) M_t B_t^(1/2)` gives

```text
trace(B_t M_t)^6 >= 6^6 det(B_t) det(M_t).
```

If a design has integer score strictly above an integer target L, then for both models its trace must be at least the least integer whose sixth power is at least `6^6 det(B_t) (L+1)`. The verifier computes these thresholds by integer bisection and checks traces as sums of integer row contributions. Their positive weighted sum, with weights 385 and 615, must also meet the weighted sum of the thresholds. The forms' generation used a numerical relaxation. Any positive-definite integer forms give logically valid pruning, independent of how they were found.

Each group has `C(20,4) = 4,845` choices. At an internal node each of the three traces has an upper bound equal to the known prefix contribution plus the sum of the remaining groups' individual maxima for that trace. A failing test eliminates every completion. Choices are visited in descending order of the combined trace. A failed combined test ends the loop, since subsequent choices can only reduce that trace. A failed single-model test skips the current choice. The executable counts the size of every skipped subtree and every surviving leaf. Exhaustion requires that their sum equal `4845^4 = 551029849700625` (the executable computes the count directly).

For surviving leaves, Fischer's inequality gives `det(M) <= det(M[A,A]) det(M[A^c,A^c])` for any principal partition. Two different three-against-three tests can reject a leaf. The remaining determinants are compared by integer fraction-free elimination. For a positive-semidefinite matrix, a singular leading principal block implies a singular full matrix. Otherwise each prior pivot is positive and the fraction-free recurrences are exact minor identities. The final comparison cross-multiplies by that positive pivot. A leaf is reported exactly when both model determinants exceed the requested target.

Every absolute entry of a 16-row Gram matrix is at most 144. Every order-k minor, including nonprincipal minors, has absolute value at most 144^k by Cauchy–Schwarz on exterior products and the Gram–Hadamard bound. Products of three-by-three minors fit in signed 64 bits. Intermediate products in the first four elimination columns are bounded in absolute value by twice 144^8, which fits in signed 64 bits. The final difference uses signed 128-bit arithmetic. The preparation script checks each row trace, pair of integer weights, thresholds, and instance restrictions for the remaining integer arithmetic. The complete design count fits in signed 64 bits.

For a score strictly above **124,405,721,321**, the two necessary traces are at least 5,999,927 and 6,000,433. Their weighted sum must then be at least 6,000,238,190. The catalog allows at most 6,000,237,705, obtained by adding the four largest weighted row contributions in each group. This gives a global upper bound before branching. The feasible witness has exact determinants **111,804,471,471** and **114,407,617,416**. The census target is one below its smaller determinant, so the witness must be recovered.

## Reproduce

The portable replay command is **`python3 replay.py`**. It compiles the census, runs the controls, regenerates the input from the pinned catalog and integer forms, reruns the full census, verifies the winning design independently, and prints a JSON result. It keeps the frozen receipts intact. Requirements are Python 3.10 or newer and a GCC or Clang C++17 compiler with signed 128-bit integer support. Everything uses standard libraries. The default compiler is `c++`, and the `CXX` environment variable can select a different compiler. The exact compile flags are `-O3 -std=c++17`. The executable uses one thread. Run in a writable copy of this directory to allow temporary build output.

`controls.py` independently enumerates all 625 designs in a restricted catalog. It computes determinants using signed subset expansion and checks exact counts for five combinations of threshold and group order. The controls exercise no passing design, one known design, hundreds of designs, all designs, order invariance, and exact and immediately above-exact sixth-root arguments. Three synthetic matrix controls check the threshold on both sides of the largest admissible Gram determinant, exercise the final 128-bit multiplication, and reject a singular Gram matrix after both three-by-three tests pass.

`generate_forms.py` is optional. The committed integer forms suffice for reproduction. The optional argument 120 is a wall-clock limit in seconds. A timeout yields an incomplete receipt and exit code 2, and cannot establish a global optimum.
