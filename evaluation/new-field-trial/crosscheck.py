"""Recompute exact trial answers with separate matrix products and determinants."""

from fractions import Fraction

import oracle


def product(a, b):
    return [[sum(x * y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def check_habitat(phase, expected):
    data = oracle.load(oracle.HERE / "common/habitat.json")
    identity = [[Fraction(i == j) for j in range(4)] for i in range(4)]
    total = sum(data["initial"])
    start = [[Fraction(x, total) for x in data["initial"]]]
    for name, sequence in data["plans"].items():
        if phase == 2:
            sequence = [sequence[-1], *sequence[:-1]]
        cumulative = Fraction()
        transition = identity
        for i in range(data["steps"]):
            step = data["kernels"][sequence[i % len(sequence)]]
            probs = [[Fraction(x, sum(row)) for x in row] for row in step]
            transition = product(transition, probs)
            cumulative += product(start, transition)[0][1]
        assert expected[name] == [cumulative, product(start, transition)[0][3]]


def determinant(matrix):
    """Fraction-free Bareiss determinant. Pressure blocks are small and exact."""
    a = [row[:] for row in matrix]
    prior = Fraction(1)
    sign = 1
    for k in range(len(a) - 1):
        leading = next((i for i in range(k, len(a)) if a[i][k]), None)
        if leading is None:
            return 0
        if leading != k:
            a[k], a[leading] = a[leading], a[k]
            sign = -sign
        pivot = a[k][k]
        for i in range(k + 1, len(a)):
            for j in range(k + 1, len(a)):
                a[i][j] = (pivot * a[i][j] - a[i][k] * a[k][j]) / prior
        prior = pivot
    return sign * a[-1][-1]


def check_hydraulic(phase, expected):
    data = oracle.load(oracle.HERE / "common/hydraulic.json")
    for name, change in data["proposals"].items():
        c = {e: Fraction(g) for e, g in data["conductance"].items()}
        if phase == 2:
            c["AD"] /= 2
        c.update({e: Fraction(g) for e, g in change.items()})
        nodes = data["nodes"]
        laplacian = [[Fraction() for _ in nodes] for _ in nodes]
        for edge, g in c.items():
            u, v = map(nodes.index, edge)
            laplacian[u][v] = laplacian[v][u] = -g
        for i in range(len(nodes)):
            laplacian[i][i] = -sum(laplacian[i])
        score = Fraction()
        for drive in data["drives"]:
            fixed = {nodes.index(u): p for u, p in drive["boundary"].items()}
            free = [i for i in range(len(nodes)) if i not in fixed]
            block = [[laplacian[i][j] for j in free] for i in free]
            rhs = [-sum(laplacian[i][j] * p for j, p in fixed.items()) for i in free]
            denominator = determinant(block)
            for node, target in drive["target"].items():
                j = free.index(nodes.index(node))
                replaced = [row[:j] + [b] + row[j + 1:] for row, b in zip(block, rhs)]
                prediction = determinant(replaced) / denominator
                score += (prediction - target) ** 2
        assert expected[name] == score


def check_adverse_grade():
    # Distinguish absent values, wrong values, and Boolean equivalents.
    result = oracle.grade({
        "habitat": {"H0": [0, 0], "ghost": []},
        "hydraulic_best": "unknown",
        "hydraulic_ad_scores_unchanged": 1,
    }, 2)
    assert result["habitat"]["false"] == ["H0", "ghost"]
    assert len(result["habitat"]["missing"]) == 6
    assert result["hydraulic_best"] == "false"
    assert result["hydraulic_ad_scores_unchanged"] == "false"
    assert result["hydraulic_ad_ranks_unchanged"] == "missing"


if __name__ == "__main__":
    for phase in (1, 2):
        expected = oracle.expected(phase)
        check_habitat(phase, expected["habitat"])
        check_hydraulic(phase, expected["hydraulic"])
    check_adverse_grade()
    print("Independent exact matrix-product and determinant replays passed for both phases.")
