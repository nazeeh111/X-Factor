"""Exact minimax selection for finite, integer-valued loss tables."""

import argparse
import hashlib
import json
from pathlib import Path
import sys
from types import ModuleType


def _labels(values, name):
    if isinstance(values, (str, bytes, set, frozenset)):
        raise ValueError(f"{name} requires an ordered collection of strings")
    labels = list(values)
    if not labels or any(type(label) is not str or not label for label in labels):
        raise ValueError(f"{name} requires nonempty string labels")
    if len(set(labels)) != len(labels):
        raise ValueError(f"{name} contains duplicate labels")
    return labels


def _bounds(raw):
    if raw is None:
        return None, None
    if not isinstance(raw, (tuple, list)) or len(raw) != 2:
        raise ValueError("bounds must be None or a pair")
    lo, hi = raw
    if any(x is not None and type(x) is not int for x in (lo, hi)):
        raise ValueError("endpoints must be integers or None")
    if lo is not None and hi is not None and lo > hi:
        raise ValueError("lower endpoint exceeds upper endpoint")
    return lo, hi


class _Row:
    def __init__(self, alt, scenarios, bounds):
        self.alt = alt
        self.cells = []
        for scenario in scenarios:
            lo, hi = _bounds(bounds(alt, scenario))
            self.cells.append(dict(scenario=scenario, lower=lo, upper=hi, exact=None))
        self.refresh()

    def refresh(self):
        self.lower = max((x for cell in self.cells
                          if (x := _lower(cell)) is not None), default=None)
        high = [_upper(cell) for cell in self.cells]
        self.upper = None if None in high else max(high)

    def choose_cell(self):
        # A cell bounded above by the row floor cannot change the row maximum.
        candidates = (cell for cell in self.cells if cell["exact"] is None and
                      (_upper(cell) is None or self.lower is None or _upper(cell) > self.lower))
        return max(candidates, key=lambda c: (_upper(c) is None, _upper(c),
                                               _lower(c) is not None, _lower(c)))


def _lower(cell):
    return cell["exact"] if cell["exact"] is not None else cell["lower"]


def _upper(cell):
    return cell["exact"] if cell["exact"] is not None else cell["upper"]


def solve(problem, budget=None):
    """Return JSON-compatible evidence. Budget counts calls to problem.exact."""
    if budget is not None and (type(budget) is not int or budget < 0):
        raise ValueError("budget must be a nonnegative integer")
    alts = _labels(problem.alternatives, "alternatives")
    scenarios = _labels(problem.scenarios, "scenarios")
    rows = [_Row(a, scenarios, problem.bounds) for a in alts]
    trace = []
    while True:
        floors = [r.lower for r in rows]
        lo = None if None in floors else min(floors)
        hi = min((r.upper for r in rows if r.upper is not None), default=None)
        value_proved = hi is not None and hi == lo
        active = [r for r in rows if hi is None or r.lower is None or r.lower <= hi]
        if value_proved:
            todo = [r for r in active if r.upper is None or r.upper > hi]
        else:
            # Only a row strictly below the incumbent floor can improve its value.
            # Equality remains eligible later, when identifying all ties.
            todo = [r for r in active if hi is None or r.lower is None or r.lower < hi]
        if not todo or (budget is not None and len(trace) == budget):
            break

        # Tighten the best feasible upper bound first. Stable max/min preserve
        # adapter order for indistinguishable alternatives and scenarios.
        row = min(todo, key=lambda r: (r.upper is None, r.upper,
                                       r.lower is not None, r.lower))
        cell = row.choose_cell()
        value = problem.exact(row.alt, cell["scenario"])
        if type(value) is not int:
            raise ValueError("exact loss must be an integer")
        if ((cell["lower"] is not None and value < cell["lower"]) or
                (cell["upper"] is not None and value > cell["upper"])):
            raise ValueError(f"exact loss outside certified bounds for {row.alt!r}, {cell['scenario']!r}")
        cell["exact"] = value
        trace.append([row.alt, cell["scenario"]])
        row.refresh()

    def status(row):
        if hi is not None and row.lower is not None and row.lower > hi:
            return "eliminated"
        if value_proved and row.upper == hi:
            return "winner"
        return "unresolved"

    return {
        "schema": "finite-minimax-v1", "complete": not todo,
        "objective": {"lower": lo, "upper": hi},
        "winners": [r.alt for r in rows if status(r) == "winner"],
        "bound_calls": len(rows) * len(scenarios), "exact_calls": len(trace),
        "exact_order": trace,
        "alternatives": [dict(alternative=r.alt, lower=r.lower, upper=r.upper,
                              status=status(r), cells=r.cells) for r in rows],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter", type=Path, required=True,
                        help="trusted local Python source defining make_problem(config)")
    parser.add_argument("--config", type=Path, help="optional JSON object file")
    parser.add_argument("--budget", type=int, help="maximum number of exact losses to request")
    args = parser.parse_args()
    try:
        if args.budget is not None and args.budget < 0:
            raise ValueError("budget must be nonnegative")
        source = args.adapter.read_bytes()
        config_bytes = args.config.read_bytes() if args.config else b"{}"
        config = json.loads(config_bytes)
        if not isinstance(config, dict):
            raise ValueError("config requires a JSON object")
        path = str(args.adapter.resolve())
        adapter = ModuleType("_minimax_trusted_adapter")
        adapter.__file__ = path
        sys.modules[adapter.__name__] = adapter
        try:
            exec(compile(source, path, "exec"), adapter.__dict__)
            result = solve(adapter.make_problem(config), args.budget)
        finally:
            del sys.modules[adapter.__name__]
        result["adapter_sha256"] = hashlib.sha256(source).hexdigest()
        result["config_sha256"] = hashlib.sha256(config_bytes).hexdigest()
        json.dump(result, sys.stdout, allow_nan=False)
        print()
    except (OSError, KeyError, ValueError, TypeError) as exc:
        parser.exit(2, f"minimax: {exc}\n")


if __name__ == "__main__":
    main()
