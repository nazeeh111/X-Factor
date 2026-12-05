# Exact cube exchange verification

```sh
python3 evaluation/performance/native/replay.py --iterations 15
```

The runner builds a standalone Rust binary with `rustc --edition=2021 -O` and exercises the same normalized edge files with Rust and Python. Run `--python-only` on a machine without a Rust compiler to verify the independently enumerated small cube and the Python controls. The X Factor CLI continues to run with its standard Python installation.

## What the checker establishes

An input is a square-free subgraph of a Boolean cube. Each line contains the two decimal vertex labels of an edge. The checker accepts dimensions 2 through 8 and search radii 1 through 3, under the checked condition that every absent edge lies in at least as many blocking squares as the radius. A blocking square around an absent edge has its other three edges present.

Two different blocking squares around one absent edge share no incumbent edge. A move adding that absent edge must therefore delete at least one edge from each of its blocking squares. Under the minimum-blocker condition, any nontrivial size-preserving or improving move within radius `r` deletes exactly `r` edges. For every absent edge with exactly `r` blockers, the checker enumerates one removed edge from each blocker and groups the resulting possible additions by deletion tuple.

Additions that become feasible individually can form a new square together. The checker evaluates every size `r` and size `r + 1` subset of enabled additions against all squares incident to those additions. If a larger improvement is feasible, one of its size `r + 1` subsets also works. The checker reports counts and a first witness for each size. Witnesses list removed and added dense edge IDs, where an edge with lower endpoint `u` and differing bit index `b` has ID `u * d + b` in dimension `d`.

The radius bounds the number of incumbent edges removed. The checked condition, exact domain and input digest determine which result the certificate supports. Feed a public incumbent explicitly with `--public-case FILE`. The runner requires the pinned SHA-256 and 682 distinct Q8 edges before it runs the public radius-3 check.

## Controls and timing

- The Q4 fixture is a degree-three subgraph with three blockers per absent edge. A brute-force oracle constructs each cube face independently and tests every eligible deletion and addition subset.
- The seeded greedy Q8 radius-1 fixture exercises valid exchanges, improvements and jointly infeasible addition sets.
- A constructed Q8 radius-3 fixture repeats the Q4 graph on its parallel faces. A parity rule selects the connecting edges, giving 640 incumbent edges and at least three blockers per absent edge.
- Both command paths must reject duplicate edges, nonadjacent vertices, an incumbent square and a failed minimum-blocker test.

Recent work and timings are reproducible from the JSON emitted by the runner. Fresh process timings include command startup, reading and validating the same edge file, calculating the answer and delivering JSON. Same-process timings start after reading the file and include construction of the cube geometry and exchange search. The Rust path includes final answer formatting in its search timing. The runner also measures three compilation-and-first-run samples on each available Q8 radius-3 case. No timing incorporates model inference or claims end-to-end research acceleration.

## Hosted result

Python and Rust agreed on counts and witnesses for all three synthetic graphs and rejected the four malformed inputs on Ubuntu 26.04.1 with Python 3.14.4 and rustc 1.100.1. On the 640-edge Q8 radius-three fixture, both checked 6,456 deletion patterns and returned 256 size-preserving subsets and 96 improving subsets. [GitHub Actions run](https://github.com/nazeeh111/X-Factor/actions/runs/47219422084) · [Raw measurements and source hashes](ubuntu-results.json)

| Synthetic fixture | Python fresh process | Rust fresh process | Python same process | Rust same process |
| --- | ---: | ---: | ---: | ---: |
| Q4, radius 3 | 17.750 ms | 0.605 ms | 0.118 ms | 0.026 ms |
| Q8, radius 1 | 21.954 ms | 0.912 ms | 3.130 ms | 0.240 ms |
| Q8, radius 3 | 25.992 ms | 2.156 ms | 6.739 ms | 1.191 ms |

Building for the first time in the job took 11.937 s. Later builds plus first execution took a median 364.785 ms on Q8 at radius three. The time savings apply to a compiled binary that can be reused across checks. Building from source for a single query takes longer than using Python in this environment.


## Pinned public construction

After both cube researchers submitted, the same Rust and Python implementations independently processed the published 682-edge input. Both found 1,133 candidate deletion triples and zero improving exchanges of that radius. On the Ubuntu runner a fresh process took 25.48 ms in Python and 1.44 ms with the built Rust binary. In-process medians were 3.36 and 0.30 ms. The first compiler invocation took 31.06 s; later compile-and-run samples had a 373.69 ms median. These are verifier timings for radius three, separate from the participants’ larger search regions. [Raw measurements](ubuntu-public-results.json) · [Hosted replay](https://github.com/nazeeh111/X-Factor/actions/runs/47221701433)

The first public replay stopped before evaluating a candidate because its input check expected the target edge count, 683. Correcting it to the documented incumbent count, 682, allowed the pinned input to pass; an independent SHA-256 check and the invalid-input controls remain in place.

## Bounded three-cube search

A recognized sum-of-three-cubes investigation offers a `cube_search` tool. It takes an integer radius from 0 through 500 and searches ordered triples in the closed interval `[-radius, radius]`. The default implementation uses Python. For repeated, large searches, build the optional Rust executable once and select it for the research process and any later `xfactor.py submit` process in the same shell.

```sh
mkdir -p .validation
rustc --edition=2021 -O -D warnings integrations/cube_search.rs -o .validation/cube-search-bin
export X_FACTOR_CUBE_SEARCH_BIN="$PWD/.validation/cube-search-bin"
./research --native 'Sum of three cubes for 36'
```

Use an absolute path to your trusted build. `unset X_FACTOR_CUBE_SEARCH_BIN` restores the Python backend. The same JSON tool packet works with either backend. For each first base, Rust scans the second base in increasing order. The required third cube decreases as the second increases, so its index can move monotonically downward. Both backends return the first sorted witness in lexicographic order and its one-based pair count, or exhaust the same pairs and report the bounded scope. Python validates the coordinates, exact sum and pair count of a native witness before returning it. Targets outside the possible interval `[-3r³, 3r³]` use Python's arbitrary-precision implementation. Research receives a tool observation. A submitted witness subsequently goes to the independent exact checker.

```sh
python3 -B -S -m unittest discover -s tests -p test_cube_search_native.py -v
python3 evaluation/performance/native/bench_cube_search.py --iterations 15
```

The controls enumerate all sorted triples at small radii, check both endpoints at radius 500, reject malformed inputs and forged witnesses, and exercise `research` followed by `xfactor.py submit` with each backend. Python-only installations exercise the fallback controls. The Ubuntu workflow also compiles the Rust backend and runs the comparison.

On an arm64 Mac with Python 3.14.7 and rustc 1.85.1, 15 alternating pairs produced the medians below. Fresh times cover the complete Python tool process, JSON I/O, and the additional Rust child when selected. Repeated calls reuse the Python interpreter and still launch a fresh Rust child for every query. The Python backend precomputes cubes once per call. [Measurement and samples](cube-search-macos.json)

| Case | Pairs checked | Fresh Python | Fresh with Rust | Repeated Python | Repeated with Rust |
| --- | ---: | ---: | ---: | ---: | ---: |
| Target 42, radius 500 | 501,501 | 133.09 ms | 63.47 ms | 63.78 ms | 9.83 ms |
| Target 42, radius 50 | 5,151 | 41.50 ms | 53.66 ms | 0.36 ms | 4.92 ms |
| Target −375,000,000, radius 500 | 1 | 65.41 ms | 93.41 ms | 0.30 ms | 8.80 ms |

Building a fresh executable took 775 ms with the toolchain installed. The build plus first full radius-500 observation took 1,152 ms. At the observed fresh-process medians, that cost breaks even on the 16th full search. Short searches and early witnesses favored Python. These measurements cover local tool execution and exclude model inference. Machine load affects both timings and the break-even estimate.
