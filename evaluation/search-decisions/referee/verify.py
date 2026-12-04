"""Read a single frozen witness from its file and compute its exact mathematical value."""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path


def autoconvolution(heights):
    # The step at edge i changes unnormalized density by jumps[i].
    # In units of a bin, convolution of two unit Heaviside steps is a ramp.
    jumps = [right - left for left, right in zip([0] + heights, heights + [0])]
    weights = [(i + j, a * b) for i, a in enumerate(jumps) for j, b in enumerate(jumps) if a and b]
    peaks = [sum((t - edge) * weight for edge, weight in weights if t > edge)
             for t in range(75)]
    assert peaks[0] == peaks[-1] == 0 and min(peaks) >= 0
    return Fraction(74 * max(peaks), sum(heights) ** 2)


def determinant(diagonals):
    # Newton identities reconstruct det(T) from traces of its matrix powers.
    order = 23
    matrix = [[diagonals[22 + j - i] for j in range(order)] for i in range(order)]
    columns = list(zip(*matrix))
    power = matrix
    traces = []
    elementary = [1]
    for k in range(1, order + 1):
        traces.append(sum(power[i][i] for i in range(order)))
        signed_sum = sum((-1) ** (j - 1) * elementary[k - j] * traces[j - 1]
                         for j in range(1, k + 1))
        value, remainder = divmod(signed_sum, k)
        assert remainder == 0
        elementary.append(value)
        if k < order:
            power = [[sum(x * y for x, y in zip(row, column)) for column in columns]
                     for row in power]
    value = elementary[-1]
    assert value ** 2 <= order ** order and value % (2 ** (order - 1)) == 0
    return value


def evaluate(case, document):
    if not isinstance(document, dict):
        raise ValueError("expected certificate object")
    cert = document.get("certificate", document)
    if not isinstance(cert, dict):
        raise ValueError("expected certificate object")
    field, length = {"case-a": ("heights", 37), "case-b": ("diagonals", 45)}[case]
    entries = cert.get(field)
    if not isinstance(entries, list) or len(entries) != length:
        raise ValueError("missing or wrong-sized certificate entries")
    if any(type(x) is not int for x in entries):
        raise ValueError("expected JSON integers")
    if case == "case-a":
        if not all(0 <= x <= 10**9 for x in entries) or sum(entries) == 0:
            raise ValueError("invalid heights")
        return autoconvolution(entries)
    if not all(x in {-1, 1} for x in entries):
        raise ValueError("invalid diagonal symbols")
    return Fraction(abs(determinant(entries)))


def score_file(case, path):
    result = {"case": case}
    try:
        data = path.read_bytes()
        result["sha256"] = hashlib.sha256(data).hexdigest()
        score = evaluate(case, json.loads(data))
        result.update(valid=True, numerator=score.numerator, denominator=score.denominator, value=str(score))
    except (OSError, ValueError) as error:
        result.update(valid=False, value=None, reason=str(error))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("case-a", "case-b"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    result = score_file(args.case, args.path)
    print(json.dumps(result))
    raise SystemExit(0 if result["valid"] else 1)
