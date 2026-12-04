# What one more local search could establish

After the five serial windows closed, an independent referee enumerated every one- and two-point replacement within a single row of four 74-block families. Each family admits 108,336 one-point moves and 37,375,920 two-point moves. None reduced its deficit. A different neighborhood can still improve the construction. [Pinned scientific inputs](../serial/families) · [Full hashes and expected counts](expected-neighborhood.tsv)

| Input hash prefix | Starting deficit | Best after exactly one change | Best after exactly two changes |
| --- | ---: | ---: | ---: |
| `279a871f` | 108 | 108 | 108 |
| `af6bebfa` | 110 | 111 | 115 |
| `b52239c9` | 110 | 110 | 116 |
| `cced6d2c` | 105 | 105 | 108 |

The referee used a distinct C++17 implementation to derive the expected counts, reverse the point labels and row order, and recount a minimizing witness for each move size. This Rust implementation and its mathematical derivation were frozen before the four inputs were supplied. The production check compares exact counts and witnesses against the reference figures. Results obtained after the deadline receive no research-window time credit.

## Reproduce the check

From this directory, build with a Rust 2021-compatible compiler and run the Python standard-library wrapper. The command includes a brute-force oracle on small covers, label and row permutation checks, and independent recounts of the two recorded minimizers for each input.

```sh
rustc --edition=2021 -O -D warnings verify.rs -o /tmp/x-factor-cover-neighborhood
python3 check_rust.py /tmp/x-factor-cover-neighborhood
```

For a single family, use `/tmp/x-factor-cover-neighborhood 85 24 input.txt --controls`. Each nonempty input line is one block, with `k` distinct space-separated integer labels in `1..=v`. The input has no header. Row numbers in the report count nonempty lines. The checker rejects malformed blocks, repeated blocks, and empty covers. It supports `3 <= k <= v <= 128` and t = 3.


The report records the original uncovered count, then exact sizes 1 and 2 and their union. The `attempted` column counts all removal/addition choices before duplicate filtering. `duplicate_excluded` counts replacements equal to a different input block. `admissible` counts the remainder. A minimum of `none` means the neighborhood is empty. `strictly_improving` and `equal_to_baseline` count admissible choices by their outcome relative to the original cover. The report includes two global histograms, a row-level summary, and a directly recounted minimizer for each nonempty exact-size neighborhood. The optional controls reverse the labels and the rows in separate runs. Each must match the original baseline and exact histogram, attempt count, and duplicate count for every corresponding row. The self-test also compares the optimized enumeration to a brute-force oracle on small universes.

## Why the count is exact

Fix an original block \(B\), its removed subset \(R\subset B\), and a newly added subset \(A\subseteq [v]\setminus B\), with \(|R|=|A|=s\) and \(s\in\{1,2\}\). The new block is \(B'=(B\setminus R)\cup A\). Each such pair gives a unique block for that original row because \(R=B\setminus B'\) and \(A=B'\setminus B\). There are \(\binom{k}{s}\binom{v-k}{s}\) attempted choices per row. Compare those two set differences against each other input block. The resulting swap matches such a block exactly if both differences agree. Choices on different rows are counted separately.

Write \(u\) for the number of initially uncovered triples. A triple can become uncovered only when its sole original containing block was \(B\) and it meets \(R\). A triple can become covered only when it was initially uncovered and is contained in \(B'\). These events are disjoint. The new count is \(u+\text{losses}-\text{gains}\).

The loss count adds the numbers of uniquely covered triples incident with each removed point and, for two removed points, subtracts the number incident with both. Each initially uncovered triple contained in \(B'\) uses either one added point and two retained points, or two added points and one retained point. For an added point \(x\), the checker starts with the number of initially uncovered triples formed by \(x\) and a pair in \(B\). It subtracts the numbers using each removed point and adds back the number using both when \(s=2\). For two added points \(x,y\), it counts the retained points that form an initially uncovered triple with \(x,y\). Since these classes are disjoint and exhaustive, adding their counts gives the exact gain.

The enumeration certifies the neighborhood of the supplied input only. It supplies no lower bound for changing multiple blocks or for an unrestricted covering design. Elapsed times include parsing, independent recounts and reporting. The `--controls` invocation additionally performs two full neighborhood passes.
