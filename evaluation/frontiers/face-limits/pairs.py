"""Check minimality for fixed pair-budget inequalities only, without geometric assumptions."""
from itertools import combinations
from math import comb

COORDS = range(9)
PAIRS = tuple(combinations(COORDS, 2))
SIX = {(0, 1): 2, (2, 3): 2, (4, 5): 2, (6, 7): 1, (7, 8): 1, (6, 8): 1}


def relaxation(selected):
    """Witness consistent scalar counts at 248 edges. Never a path certificate."""
    degrees = [0] * 9
    for i, j in selected:
        degrees[i] += 1
        degrees[j] += 1
    sizes = [28] * 9
    if 0 in degrees:
        k = degrees.index(0)
        sizes[k] = 23
        sizes[(k + 1) % 9] = 29
    else:
        # Five pairs covering nine coordinates have one common endpoint.
        k = degrees.index(2)
        a, b = [i + j - k for i, j in selected if k in (i, j)]
        sizes[k], sizes[a], sizes[b] = 33, 23, 24
    return sizes


def verify():
    weights = [sum(w for pair, w in SIX.items() if i in pair) for i in COORDS]
    if len(SIX) != 6 or not SIX.keys() <= set(PAIRS) or weights != [2] * 9:
        raise ValueError("Bad weighted cover")
    if (sum(SIX.values()) - max(weights)) * 248 <= 192 * sum(SIX.values()):
        raise ValueError("The weighted inequalities leave 248 open")
    examined = 0
    for five in combinations(PAIRS, 5):
        sizes = relaxation(five)
        if sum(sizes) != 248 or min(sizes) < 0 or sum(x % 2 for x in sizes) != 2:
            raise ValueError("Invalid count vector")
        if any(192 + sizes[i] + sizes[j] < 248 for i, j in five):
            raise ValueError("Fixed-pair witness failed")
        examined += 1
    if examined != comb(36, 5):
        raise ValueError("Missing family")
    print(f"Six fixed pairs suffice. All {examined:,} families of five admit scalar counts at 248.")


if __name__ == "__main__":
    verify()
