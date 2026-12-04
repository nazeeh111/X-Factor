# Development outcomes

Higher objective values are better. Each cell gives best objective / process CPU milliseconds for eight matched starts. The machine was shared. The JSON records elapsed and process CPU time for each run, plus the starting candidate, final incumbent and score for each restart. Each cell used 2,048 proposals and 2,056 search evaluations, followed by eight independent witness checks.

| Problem | Seed | Late acceptance | Multistart greedy | Annealing |
|---|---:|---:|---:|---:|
| trap | 0 | 33 / 1.8 | 39 / 1.5 | 40 / 1.8 |
| trap | 1 | 32 / 1.9 | 39 / 1.6 | 40 / 1.8 |
| trap | 2 | 33 / 1.9 | 39 / 1.5 | 42 / 1.8 |
| trap | 3 | 32 / 1.9 | 39 / 1.5 | 40 / 1.8 |
| trap | 4 | 35 / 1.9 | 39 / 1.6 | 39 / 1.8 |
| trap | 5 | 32 / 1.9 | 41 / 1.5 | 40 / 1.8 |
| trap | 6 | 32 / 1.9 | 39 / 1.6 | 40 / 1.8 |
| trap | 7 | 33 / 1.9 | 41 / 1.6 | 41 / 1.8 |
| maxcut | 0 | 270 / 13.7 | 297 / 12.6 | 297 / 13.8 |
| maxcut | 1 | 264 / 13.8 | 297 / 13.6 | 297 / 13.6 |
| maxcut | 2 | 262 / 13.7 | 287 / 13.2 | 289 / 13.3 |
| maxcut | 3 | 217 / 12.5 | 238 / 12.2 | 243 / 12.3 |
| maxcut | 4 | 249 / 13.1 | 266 / 13.0 | 273 / 13.2 |
| maxcut | 5 | 267 / 14.1 | 302 / 14.2 | 302 / 13.9 |
| maxcut | 6 | 306 / 15.9 | 336 / 15.9 | 337 / 15.2 |
| maxcut | 7 | 266 / 14.8 | 293 / 14.1 | 293 / 14.9 |

| Problem | Comparison | LA wins | Ties | LA losses | Mean paired objective difference |
|---|---|---:|---:|---:|---:|
| trap | multistart_greedy | 0 | 0 | 8 | -6.750 |
| trap | annealing | 0 | 0 | 8 | -7.500 |
| maxcut | multistart_greedy | 0 | 0 | 8 | -26.875 |
| maxcut | annealing | 0 | 0 | 8 | -28.750 |

The [method archive](methods.zip) includes the original comparison script, fixed development protocol and seed-level data. To rerun, use a checkout of the [frozen candidate](https://github.com/nazeeh111/X-Factor/commit/2137c55cce7134769b327d4bb99066509917ab8c), put its root on `PYTHONPATH`, and run `python3 development/search_comparison.py` from the extracted archive.
