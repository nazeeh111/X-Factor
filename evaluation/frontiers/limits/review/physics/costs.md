# Execution record

Review started 2026-12-15 07:36 UTC. Deadline 09:25 UTC. Maximum 100 child CPU seconds. Only the three named inputs, generated output and public literature were used. No participant work or other local sources were accessed.

Python 3.14.7, one thread, standard library. Five timed checker runs used 0.15, 0.16, 0.16, 0.17 and 0.16 CPU seconds including system time, 0.80 seconds total by /usr/bin/time -p. Shell utilities for reading, writing and checksums were not individually timed. Two preliminary scalar calculations used the tool runtime. Literature lookup used web search, arXiv search and primary documents. There was no parameter optimization, global exclusion or timed participant simulation.

An initial check rejected two Omega root brackets sharing an endpoint. Moving the third upper endpoint from -2.30 to -2.31 maintained the sign change and made separation strict. Early exploratory floating arithmetic was sensitive to the choice of rows for the cross product. All final spectral checks use rational intervals. An inaccessible Hexagon abstract URL was replaced by the versioned PDF. The final run rejected deliberately equal preparation temperatures and a zero triplet residual. Repeating with Python optimizations produced byte-identical output.

From the science folder, run `python3 -I -B output/check.py` and compare to `output/check.log`. To check file integrity, run `(cd output && shasum -a 256 -c SHA256SUMS)`.

The reviewed inputs had these SHA-256 hashes.

```
bfb93df7079914a7af16a13335b148b9ad9c290ed0b2545f18b5e64ef6f3b837  question.md
01adbaa563ce7773ba3a0f54f86b6c9d9c1256f0e2f1a68899192ff37ba24c1e  review-request.md
2670aa4dc2956a57203c51324d6169c516958710535b0b84ac86a6cfe979312e  rubric.md
```
