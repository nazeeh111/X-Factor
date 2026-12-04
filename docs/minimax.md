# Exact finite minimax selection

For each alternative, take its worst loss across all supplied scenarios. The solver minimizes this worst loss and identifies every tied winner. Losses are integers and may be negative. Run from the repository root with Python 3.8 or later.

```sh
python3 integrations/minimax.py --adapter /absolute/path/to/adapter.py --config problem.json --budget 20 > evidence.json
```

The adapter is **trusted executable Python**. The CLI executes the named source file, calls its factory once, and writes one JSON object to stdout. The adapter controls any imports, file access, charges and other side effects within its code. The helper uses the standard library and has no account, provider, cache, or automatic adapter discovery. Direct adapter logging to stderr. The optional config file contains a JSON object, defaulting to `{}`; the report records SHA-256 hashes of the source and config bytes. Record any additional input or dependency identities alongside the report.

## Adapter

```python
class Problem:
    alternatives = ("small", "large")
    scenarios = ("normal", "peak")
    costs = {"small": {"normal": 2, "peak": 7},
             "large": {"normal": 5, "peak": 5}}

    def bounds(self, alternative, scenario):
        if alternative == "large":
            return (5, 5)
        return (0, None)

    def exact(self, alternative, scenario):
        return self.costs[alternative][scenario]

def make_problem(config):
    return Problem()
```

Both collections must be finite, ordered, nonempty, and contain unique nonempty string labels. Keep their contents stable throughout the solve. Each bounds call returns an inclusive integer pair; either endpoint may be `None` and a bare `None` means both are unknown. An exact call must return a deterministic integer for the same scientific problem. The solver checks all supplied intervals for structural consistency and checks every exact result against its interval. An independent checker must establish the validity of each scientific bound and exact observation used in its decision.

In Python, use `from integrations.minimax import solve` followed by `report = solve(problem, budget=20)`. Each solve requests the bounds for the entire product, exactly once per cell. Its optional nonnegative budget caps **exact calls only**, including when the budget is zero. Without a budget the solver terminates after at most one exact call per cell. Each run starts from the adapter's initial scientific state. A budget-limited report is valid JSON with a successful process exit. Check `complete` before treating its winners as the full set.

## Checking the evidence table

In `finite-minimax-v2`, each cell’s `lower` and `upper` are its current certified endpoints. After an exact evaluation both equal `exact`. The fields `initial_lower` and `initial_upper` preserve the interval supplied by the adapter. Consumers can read the current endpoints directly to certify winners and find elimination witnesses without repeating exact calls. For archived `finite-minimax-v1` reports, consumers must use a non-null `exact` value for both endpoints. Treat an unknown lower endpoint as negative infinity and an unknown upper endpoint as positive infinity. The following checks use only integer comparisons.

1. Check the full alternative and scenario membership against the intended problem. Independently check the adapter's scientific evidence for the cell intervals and observations.
2. For every row, take the maximum lower endpoint and the maximum upper endpoint. These bound that alternative's worst loss. Take the minimum across rows separately for the two endpoints to recover the global objective interval.
3. A row whose lower endpoint exceeds the global upper endpoint is eliminated. When the global endpoints coincide, any row with that same upper endpoint is a proved winner. All other rows are unresolved. A complete report has a finite, single-valued objective and no unresolved rows. Exactly one entry in a complete winners array proves uniqueness.
4. Cross-check the exact call count and ordered observations against the adapter's independent call log. JSON `null` denotes an unknown endpoint or an unevaluated cell, according to its field.

The search starts from the lowest known row ceiling. It tightens rows that could improve the incumbent and then resolves possible ties. Within a row it prioritizes the largest upper endpoint that can affect the maximum. Tied priorities follow adapter order.

## Reproducible synthetic comparison

```sh
python3 tests/test_minimax.py
python3 tests/test_minimax.py --compare
```

The two fixed constructed tasks select a facility by worst Manhattan distance and a job ordering by worst maximum lateness. The adapters respectively certify intervals using a coarse location coordinate and rounded durations. All three methods receive identical callbacks on fresh instances. Full replay evaluates every loss. The screening baseline starts from the best certified ceiling, orders alternatives by ceiling and floor, checks scenarios from highest ceiling down, and stops checking each row as soon as its certificate permits. The test verifies exact agreement on the value and the complete tied winner set.

| Task | Method | Bound calls | Exact calls | Median ms |
| --- | --- | ---: | ---: | ---: |
| Facility | Full replay | 0 | 18,432 | 2.05 |
| Facility | Screening | 18,432 | 16 | 6.54 |
| Facility | Helper | 18,432 | 16 | 10.99 |
| Job ordering | Full replay | 0 | 3,600 | 1.09 |
| Job ordering | Screening | 3,600 | 38 | 3.19 |
| Job ordering | Helper | 3,600 | 38 | 4.64 |

Times are medians of five local in-process runs and include result construction. Adapter construction and JSON serialization are outside the timer. Full replay was fastest for these inexpensive exact callbacks. The helper matched the screening baseline's exact call count and incurred additional time for maintaining and returning evidence. These synthetic tasks were constructed for development. They provide no independent held-out performance result.
