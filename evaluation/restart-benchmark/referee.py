"""Independent integer referee for the thermal-probe certificate contract."""

import json


def load_unique(data):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"duplicate JSON field {key!r}")
            obj[key] = value
        return obj

    return json.loads(data, object_pairs_hook=unique)


def predict(design, pulse):
    fast = slow = 0
    trace = []
    a, b = design["fast_tau"], design["slow_tau"]
    for power in pulse:
        fast = ((a - 1) * fast + power * design["gain"]) // a
        slow = ((b - 1) * slow + fast) // b
        trace.append((16 * fast + design["tail"] * (slow - fast)) // 160)
    return trace


def offset_intervals(trace, sweep, lag):
    return [(low - trace[t + lag], high - trace[t + lag], weight)
            for t, low, high, weight in sweep["observations"]]


def loss(intervals, offset):
    return sum(weight * max(low - offset, offset - high, 0) ** 2
               for low, high, weight in intervals)


def difference(intervals, offset):
    """L(offset+1) - L(offset), nondecreasing for squared distances to intervals."""
    result = 0
    for low, high, weight in intervals:
        if offset < low:
            result += weight * (2 * (offset - low) + 1)
        elif offset >= high:
            result += weight * (2 * (offset - high) + 1)
    return result


def profile(design, sweep):
    trace = predict(design, sweep["pulse"])
    best = None
    for lag in range(-sweep["lag_limit"], sweep["lag_limit"] + 1):
        intervals = offset_intervals(trace, sweep, lag)
        low, high = -sweep["zero_limit"], sweep["zero_limit"]
        # The first offset with a nonnegative forward difference is a minimizer.
        while low < high:
            mid = (low + high) // 2
            if difference(intervals, mid) >= 0:
                high = mid
            else:
                low = mid + 1
        value = loss(intervals, low)
        if best is None or value < best:
            best = value
    return best


class Referee:
    def __init__(self, campaign):
        self.designs = campaign["designs"]
        self.sweeps = campaign["sweeps"]
        for sweep in self.sweeps.values():
            lag_limit = sweep["lag_limit"]
            for tick, low, high, weight in sweep["observations"]:
                if not (0 <= tick - lag_limit and tick + lag_limit < len(sweep["pulse"])
                        and low <= high and weight >= 0):
                    raise ValueError("invalid observation in packet")
        self.scores = {
            name: {sw: profile(design, sweep) for sw, sweep in self.sweeps.items()}
            for name, design in self.designs.items()
        }
        ranking = sorted((max(scores.values()), name) for name, scores in self.scores.items())
        self.bound, self.winner = ranking[0]
        if len(ranking) > 1 and ranking[1][0] == self.bound:
            raise ValueError("packet has no unique minimax design")

    def check(self, cert):
        """Raise on a scientifically invalid final, including any false exact witness."""
        winner, bound = cert["design"], cert["bound"]
        if winner != self.winner or type(bound) is not int or bound != self.bound:
            raise ValueError("incorrect winner or bound")
        if not isinstance(cert["witnesses"], list):
            raise ValueError("witnesses must be an array")
        upper, excluded = set(), set()
        attained = False
        for row in cert["witnesses"]:
            name, sw = row["design"], row["sweep"]
            sweep = self.sweeps[sw]
            if "score" in row:
                value = row["score"]
                if type(value) is not int or value != self.scores[name][sw]:
                    raise ValueError(f"incorrect exact score for {name}/{sw}")
                if name == winner and value == bound:
                    attained = True
                if name != winner and value > bound:
                    excluded.add(name)
            else:
                lag, zero = row["lag"], row["zero"]
                if (type(lag) is not int or type(zero) is not int
                        or abs(lag) > sweep["lag_limit"] or abs(zero) > sweep["zero_limit"]):
                    raise ValueError("infeasible clock lag or zero")
                trace = predict(self.designs[name], sweep["pulse"])
                value = loss(offset_intervals(trace, sweep, lag), zero)
                if "feasible_score" in row:
                    claimed = row["feasible_score"]
                    if type(claimed) is not int or claimed != value:
                        raise ValueError("wrong feasible score")
            if name == winner and value <= bound:
                upper.add(sw)
        if not attained:
            raise ValueError("missing exact attaining sweep")
        if upper != set(self.sweeps):
            raise ValueError("missing winner sweep upper bound")
        if excluded != set(self.designs) - {winner}:
            raise ValueError("missing strict exact competitor lower bound")
