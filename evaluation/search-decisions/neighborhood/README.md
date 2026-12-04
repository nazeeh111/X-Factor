# How many diagonal signs must change to improve the witness?

**At least eight.** The order-23 Toeplitz witness with absolute determinant **2,501,739,991,269,376** uniquely maximizes the absolute determinant among the 54,910,660 assignments within seven diagonal-sign changes. Each exact-distance shell has one maximizing assignment. This is an exhaustive local result. The global Toeplitz maximum remains open in the underlying study. [Frozen witness](../certificates/b-candidate.json) · [Counts and changed diagonal offsets for every shell](results.json)

| Signs changed | Assignments checked | Maximum absolute determinant |
| ---: | ---: | ---: |
| 0 | 1 | 2,501,739,991,269,376 |
| 1 | 45 | 2,495,141,432,524,800 |
| 2 | 990 | 2,320,899,768,320,000 |
| 3 | 14,190 | 2,403,474,704,695,296 |
| 4 | 148,995 | 2,204,745,737,437,184 |
| 5 | 1,221,759 | 1,895,930,987,020,288 |
| 6 | 8,145,060 | 1,855,834,795,540,480 |
| 7 | 45,379,620 | 1,947,028,372,324,352 |

## Replay

From the repository root, use Python 3.10+ and a C++17 compiler. Set `CXX` if needed. The default recompiles both kernels, exhausts distances zero through four, checks all eight recorded shell-winning matrices with the public Python determinant checker, and checks the independent distance-seven interval receipts.

```sh
python3 -B evaluation/search-decisions/neighborhood/replay.py
```

Add `--full` to exhaust all 54,910,660 assignments with each kernel in sequence. To split this longer replay into separate invocations use `--full --kernel bareiss` and `--full --kernel modular`. Each invocation uses one computation worker and a temporary build directory.

## Why the computation is exact

The 45 signs are indexed by diagonal offset from −22 to +22. Matrix entry (i,j) uses offset j−i. Each assignment at distance k corresponds to exactly one increasing k-subset of the 45 indices. The Bareiss kernel branches on each feasible next index and restores its sign on return. The modular kernel enumerates lexicographically by incrementing the rightmost index that can increase, then resetting the suffix to consecutive indices. Each visits all binomial(45,k) subsets exactly once. The replay checks the count, maximum, multiplicity, number of ties with the center, number of strict improvements and maximizing subset for each recomputed shell.

Row and column sign multiplications normalize the first row and column to ones. Subtracting the first row from each remaining row leaves a lower-right block equal to −2B for a binary 22-by-22 matrix B. Expansion along the first column gives |det T| = 2²² |det B|.

**Bareiss.** Fraction-free elimination with row pivoting produces bordered minors. Sylvester's determinant identity makes every update numerator divisible by the previous pivot and gives the next minor as the quotient. The implementation tests the remainder. A missing pivot means a zero determinant. For a k-by-k binary minor M, border 1−2M with a row and column of ones. The resulting sign determinant has magnitude 2ᵏ |det M|, hence Hadamard gives |det M| ≤ (k+1)^((k+1)/2) / 2ᵏ. This is below 2³¹ for k from zero through 22, as checked with integer powers. Each difference of two products has magnitude below 2⁶³ and fits in a signed 64-bit integer. Final rescaling also fits. [Integer kernel](bareiss.cpp)

**Modular Gaussian elimination.** The independent kernel computes det B modulo the prime 4,294,967,291. Hadamard applied to T bounds |det B| by floor(sqrt(23²³)/2²²) = 1,089,457,290, below half the modulus. The centered residue therefore gives the exact signed integer. The largest field product is 18,446,744,022,169,944,100, below 2⁶⁴. Subtractions use an unsigned 64-bit intermediate. The replay checks both primality and the determinant bound. [Modular kernel](modular.cpp)

## Timing and independent coverage

The matched five-minute discovery windows had already closed when these posttrial calculations began. The integer census through distance four took 0.80 seconds. Distances five through seven took another 384.139 seconds of search, or 386.643 seconds including compilation and verification. The framework returned distinct verified findings for these scopes. [Radius-four receipt](receipts/native-through-four.json) · [Extended receipt](receipts/native-five-through-seven.json)

The independent modular census ran through distance four in 1.106 seconds. A separate 478.000-second batch completed distances five and six and the first 33,395,566 ranks of shell seven. The shell-seven part took 405.302 seconds. A subsequent 149.738-second calculation covered the remaining 11,984,054 ranks, starting at zero-based lexicographic rank 33,395,566 and ending at rank 45,379,619. The two adjacent intervals cover all 45,379,620 assignments. The shell winner lies in the second interval at rank 37,126,031. All timings are from the original posttrial executions on a shared host. [Prefix and lower shells](receipts/modular-prefix.tsv) · [Suffix](receipts/modular-suffix.tsv)
