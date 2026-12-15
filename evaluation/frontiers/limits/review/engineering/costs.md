# Reproduction and limits

Run from the assigned engineering directory. These checks use local inputs, Python 3.10+ standard library, a POSIX resource meter and a C++17 compiler supporting the Clang/GCC bit-count intrinsics. Each search is single-threaded. Run sequentially. The programs write no benchmark inputs. The compiler uses temporary files under output. Use the saved logs to check counts, since times will vary.

```sh
python3 -B output/check.py
python3 -B output/run.py direct.cpp
python3 -B output/run.py filter.cpp
python3 -B output/run.py radius.cpp
python3 -B output/probe.py
(cd output && shasum -a 256 -c SHA256SUMS)
```

The following measurements include compilation where relevant. The .time files give measured user plus system CPU and wall time for each job. The .txt files separate compiler and search costs for the three main C++ jobs.

| Job | CPU seconds | Wall seconds | Result |
|---|---:|---:|---|
| Reference and sparse6 | 0.10 | 1.85 | Match |
| Direct through four losses | 13.89 | 326.67 | Complete, wrapper cleanup failed afterward |
| Preliminary static filter | 26.75 | 727.94 | Timed out at five losses, discarded |
| Final dynamic filter | 3.84 | 90.78 | Complete through five losses |
| Independent radius check | 3.69 | 87.05 | Complete at five losses |
| Preliminary Python control search | 3.01 | 97.23 | Timed out, discarded |
| C++ control search with Python BFS | 1.86 | 36.23 | Bad graph exposed |
| **All measured jobs** | **53.14** | **1,367.75** | Includes both abandoned runs |

The five successful calculations total 23.38 CPU seconds and 542.58 wall seconds. Wall time here included considerable host contention. File inspection, writing and hashing are outside those job timers. Review budget was 100 child CPU seconds. No tests above five losses or attempts on the whole open problem were made. The participant limit is 240 child CPU seconds, one thread, 2,700 wall seconds and an update at 900 seconds.

The first wrapper's temporary directory cleanup was denied after compiler and executable success. It left an empty directory. The wrapper now uses a temporary executable and was exercised on both later checks. The preliminary static variant exhausted its per-process 25 CPU-second cap. The released version branches on mandatory repairs and uses a 20-second cap per process. The preliminary Python-only control search exhausted a three-second cap. The released control uses the direct solver to locate its example and a 12-second cap. The failed variants were superseded. Their timing records are retained, with personal paths omitted. A web-result extraction attempt initially used the wrong return type and succeeded on retry. The Allwright publisher page and a Zenodo landing page were inaccessible directly. The indexed Allwright abstract, Comellas archive, public construction and accessible primary papers support the review. Search coverage cannot establish priority.

The supplied packet digest was 7631227197b0db0d0d4263d828a1adf5006ca17126de718a736803374a3e5664. Individual pinned-file digests are in inputs.sha256. SHA256SUMS covers every output file other than itself.
