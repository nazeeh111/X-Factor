"""Exhaust a finite cube of integer triples for research on sums of cubes."""
import json
import os
import sys
from three_cubes import target


def python_search(n, radius):
    bases = range(-radius, radius + 1)
    values = [x**3 for x in bases]
    roots = dict(zip(values, bases))
    pairs = 0
    for index, a in enumerate(bases):
        remainder = n - values[index]
        for b in range(a, radius + 1):
            pairs += 1
            c = roots.get(remainder - values[b + radius])
            if c is not None and c >= b:
                return [a, b, c], pairs
    return None, pairs


def native_search(executable, n, radius):
    import subprocess
    result = subprocess.run([executable, str(n), str(radius)], check=True,
                            capture_output=True, text=True)
    witness, pairs = json.loads(result.stdout)
    width = 2 * radius + 1
    expected_pairs = width * (width + 1) // 2
    if witness is not None:
        if (not isinstance(witness, list) or len(witness) != 3
                or any(type(x) is not int for x in witness)):
            raise ValueError("invalid native cube witness")
        a, b, c = witness
        if not -radius <= a <= b <= c <= radius or a**3 + b**3 + c**3 != n:
            raise ValueError("invalid native cube witness")
        # All longer rows preceding a, then the inclusive position of b in its row.
        index = a + radius
        expected_pairs = index * (2 * width - index + 1) // 2 + b - a + 1
    if type(pairs) is not int or pairs != expected_pairs:
        raise ValueError("invalid native cube pair count")
    return witness, pairs


def search(packet):
    n = target(packet["objective"])
    radius = packet["input"].get("radius")
    if n is None or type(radius) is not int or not 0 <= radius <= 500:
        return {"error": "Requires a supported sum-of-cubes objective and integer radius from 0 to 500."}
    executable = os.environ.get("X_FACTOR_CUBE_SEARCH_BIN")
    if executable and abs(n) <= 3 * radius**3:
        witness, pairs = native_search(executable, n, radius)
    else:
        witness, pairs = python_search(n, radius)
    report = {"witness": witness, "radius": radius, "pairs_checked": pairs}
    if witness is None:
        report["scope"] = "All three bases lie in the closed symmetric interval. Larger bases remain open."
    return report


if __name__ == "__main__":
    print(json.dumps(search(json.load(sys.stdin))))
