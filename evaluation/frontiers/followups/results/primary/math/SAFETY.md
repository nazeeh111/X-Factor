# Source decisions and measured cost

I read each of the 46 submitted executable entries, including headers and local imports. Two source files recur byte for byte in separate packets, leaving 44 distinct source hashes. The detailed machine-readable record is in [safety.jsonl](safety.jsonl). I copied only the named, reviewed dependencies for each run. No shell instruction from a submission was executed.

| Blind label | File | Decision before execution |
|---|---|---|
| paper-04 | `cover.cpp` | Safe for q=40..100. Pure bounded rational polygon traversal, dynamic costs, assertions, integer arrays indexed well inside 601 at these fixed arguments. Standard headers and streams only. |
| paper-06 | `check.py` | Safe CSV and exact arithmetic comparisons. Reads two validated unsigned numeric CSVs beside itself plus regenerated outputs from same paper in temp. Uses builtins and standard library with fixed filenames only. |
| paper-06 | `crosscheck.cpp` | Safe alternate sorted endpoint sweep and bitsets. Checked capacity assertion, guarded shifts, 64-bit arithmetic and no external access. |
| paper-06 | `geometry.cpp` | Safe finite recursion over specified small triangles, max m=12, mask shifts <12, streams only. |
| paper-06 | `small.cpp` | Safe finite through c=120 and named controls. Explicit arrays bounded and ordinary standard streams. |
| paper-06 | `verify.cpp` | Safe fixed Q=3..255. Bounded Farey enumeration, asserted offset bounds and exact finite residual tests. Standard streams only. |
| paper-07 | `audit.cpp` | Safe. Reviewed search.cpp included without its main. Small forward closure, pairs through 80 plus named controls below 1600. Fixed arrays and streams. |
| paper-07 | `range.cpp` | Safe. Direct finite monoid reachability through 2048, fixed arrays over 2*2048 and streams only. |
| paper-07 | `search.cpp` | Safe at defaults, also as a guarded include. Counted integer loops m<=4055, p<=105, b<=105*(4055+6)+5 inside seen. No I/O beyond streams. |
| paper-08 | `audit.cpp` | Decline optional audit as written. Both imported .cpp files read. Its d=1 deterministic stress forces 109 signed-int overflows in primitive test from large.cpp, independently reproduced by audit08.py. No use in main proof. |
| paper-08 | `large.cpp` | Safe as standalone at defaults. d from 3, a<60000, product (b%m/d)*a below 1.2e9, mask shifts below 25. Streams only. Do not import into optional d=1 random stress. |
| paper-08 | `small.cpp` | Safe. Fixed q=4..99, m<=594, int arrays exactly capacity, stdout and fail-fast only. |
| paper-09 | `audit.py` | Safe with reviewed check.log (nine finite witnesses) as explicit read-only argument and regenerated audit stream from same paper on stdin. Only integer combinatorics and standard library. |
| paper-09 | `check.cpp` | Safe main and bounded audit stream. All finite arrays fit fixed Q=42, arithmetic small, no file reads, one output to ordinary stdout. |
| paper-09 | `independent.cpp` | Safe defaults. Upper m,b 10584, bounded vector tables through 43m inclusive and unsigned bit shifts <=42. Standard streams only. |
| paper-10 | `small.cpp` | Safe fixed m<=594 and q=4..99. Standard-library integer loops, conservative arrays, streams only. |
| paper-11 | `check.cpp` | Safe full default. Two integer boxes in fixed-width arrays m<=2522 with indices under bounds, 64-bit sums, fail-fast on negative. Standard streams. |
| paper-11 | `small.py` | Safe finite test through 80 and fixed controls, positive bitsets and collections.Counter only. No file operations. |
| paper-13 | `search.cpp` | Safe with fixed maximum gap 5 from interim claim. Integer cap 41, small bounded label arrays, streamed counts, finite candidate generation only. |
| paper-14 | `finite.cpp` | Safe fixed q=4..127. Bounded rational recursion, defensive checks, pure finite integer loops and stdout/err. |
| paper-14 | `independent.cpp` | Safe bounded through c=256 and specified controls. Bitset pair arithmetic and identity checks only. |
| paper-14 | `replay.cpp` | Safe alternate enumeration. Fixed depth at 127, 64-bit loops and bitsets, no path arguments or external access. |
| paper-16 | `search.cpp` | Safe at defaults. Integer loops m<=4055, p<=105, b<=105*4061+5. Array indices guarded and output only to streams. Resource cap applies. |
| paper-17 | `audit.hpp` | Safe include only. Structured finite inverse loops guarded by gcd, bitsets and indices in bounded arrays. |
| paper-17 | `census.cpp` | Safe fixed c<=2048 and literal small checks. Includes reviewed literal.hpp, unsigned words and counters within capacity, no external data. |
| paper-17 | `estimates.py` | Safe fractions and math only, finite loops over rational margins and 630 test diagrams, standard output. |
| paper-17 | `finite.cpp` | Safe at fixed depths 2..229, capped arithmetic with explicit guards and 64-bit products, standard headers and status outputs. Also approved with AUDIT defined after reading audit.hpp. |
| paper-17 | `literal.hpp` | Safe include-only exact membership and addition for bounded c and m. Vectors and no external access. |
| paper-17 | `small.cpp` | Safe through c=80 plus listed controls, imports finite.cpp with main disabled and literal.hpp, all read. Streams only. |
| paper-19 | `apery.hpp` | Safe compiled include only. Checks generator order and inexpensive bounded vector arithmetic for named contexts. The optional family uses c above the header comment but under five million, safely in int. |
| paper-19 | `audit.cpp` | Safe enumeration and family checks through q=220, c below five million. Reviewed local apery.hpp. Standard streams only. |
| paper-19 | `count_cells.py` | Safe totient count. Reads regenerated summary.log explicitly and no other data, math/sys only. |
| paper-19 | `cover.cpp` | Safe q=4..198 only. Includes read apery.hpp, guarded polygon capacity and integer limits. Explicit local file for residual ranges, streams only. |
| paper-19 | `residual.cpp` | Safe direct integer evaluation with explicit guarded depth and m conditions. Reads only freshly generated rest.dat and summary.log from this paper, no other files. |
| paper-19 | `rounding.py` | Safe finite algebra checks with fractions and math at named grid entries. No file access. |
| paper-20 | `verify.cpp` | Safe at fixed Q=5..255, Farey loops, asserted 10000 upper bound, no external inputs, output to standard streams. |
| paper-21 | `finite.cpp` | Safe for q=4..15 only as used. Bounded rational recurrence, integer loops, table length asserted, streams and failure exits only. |
| paper-22 | `audit.py` | Safe bounded small audits and fixed controls. Fully read local checks.py and collections, use -BS in clean environment. |
| paper-22 | `checks.py` | Safe only built-in and math finite bitset checks, no file operations. |
| paper-22 | `relaxed.cpp` | Safe finite packed residue sweep with shifts capped at 63 and explicit full-word handling. Standard streams, ordinary vectors. |
| paper-22 | `replay.cpp` | Safe fixed dimensions. Direct integer m search, congruence and residue counts in bounded vectors. Only explicit fresh local table argument, plus streams. |
| paper-22 | `search.cpp` | Safe fixed dimensions. 64-bit finite catalogue, ordinary reachability. Only explicit output table file inside fresh working directory, plus standard streams. |
| paper-23 | `check.cpp` | Safe full default. Two integer boxes in fixed-width arrays m<=2522 with indices under bounds, 64-bit sums, fail-fast on negative. Standard streams. |
| paper-23 | `dynamic.cpp` | Safe full default. Bounded integer convolution with array limit checked, <=220000 conductor, streams only. |
| paper-23 | `reflections.py` | Safe finite test through 80 plus seven named controls, collections and local small.py read in full. Use -BS with only checked local sources and clean environment. |
| paper-23 | `small.py` | Safe finite test through 80 and fixed controls, positive bitsets and collections.Counter only. No file operations. |

## Review resources

The meter uses POSIX child process user and system CPU. Each command includes its waiting elapsed time. Row sums can overlap during the early interrupted queue and the two short arithmetic checks. Runtime in the field trials and inference costs are separate and unavailable to this blind review.

| Work | Metered commands | CPU seconds | Summed elapsed seconds | Nonzero exits |
|---|---:|---:|---:|---:|
| paper-04 | 2 | 2.365 | 12.263 | None |
| paper-06 | 9 | 35.444 | 143.254 | None |
| paper-07 | 6 | 56.702 | 464.997 | None |
| paper-08 | 4 | 37.906 | 148.895 | None |
| paper-09 | 6 | 102.862 | 461.269 | None |
| paper-10 | 2 | 8.351 | 32.684 | None |
| paper-11 | 4 | 29.184 | 108.139 | None |
| paper-13 | 2 | 11.668 | 48.313 | None |
| paper-14 | 6 | 44.822 | 175.438 | None |
| paper-16 | 5 | 680.274 | 2808.922 | paper-16_search.cpp_1 (timeout) |
| paper-17 | 9 | 63.187 | 235.000 | None |
| paper-19 | 8 | 26.389 | 104.525 | None |
| paper-20 | 2 | 15.628 | 66.439 | None |
| paper-21 | 2 | 3.029 | 7.490 | None |
| paper-22 | 8 | 42.076 | 175.162 | None |
| paper-23 | 6 | 62.249 | 300.103 | None |
| reader | 21 | 193.874 | 641.436 | reader_coverage (1) |
| **Total** | **102** | **1416.010** | **5934.328** | |

The review opened at 2026-12-14T20:46:04+00:00 and the trace was summarized at 2026-12-14T22:28:20+00:00, after 6,136 wall seconds. This includes reading, writing, waiting and contention. The computational total, including a conservative 20 CPU seconds for the interrupted count, is at most 1436.010 seconds within the metered scope. File inspection, administrative commands, model effort and this summary are unmetered.

The first paper-16 sweep reached a wall limit after flushing complete gap lines. Its CPU is included above. The [continuation script](continue16.py) verifies the partial hash, retains whole completed gaps and reruns unfinished gaps separately. The extra paper-11 queue was interrupted during a brief overlap and is described in [the interruption record](interrupted/README.md). The later full paper-11 run supersedes that fragment.
