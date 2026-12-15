"""Direct small-input and boundary tests. Run without -O on Python >=3.10."""
from math import gcd


def direct(m, a, b, c):
    """Generate the left side and take its positive pair sumset explicitly."""
    if not 1 < m < a < b < c:
        return None
    # Add unlimited copies of one generator at a time by binary expansion.
    left = 1
    mask = (1 << c) - 1
    for g in (m, a, b):
        while g < c:
            left |= left << g
            left &= mask
            g *= 2
    if left >> (c - 1):
        return None
    positive = left ^ 1
    pairs = 0
    bits = positive
    while bits:
        one = bits & -bits
        pairs |= positive << (one.bit_length() - 1)
        bits ^= one
    if positive & ~pairs != (1 << m) + (1 << a) + (1 << b):
        return None
    L = left.bit_count()
    D = ((pairs >> c) & ((1 << m) - 1)).bit_count()
    q = (c + m - 1) // m
    return L, D, q, 3 * L - q * D + q * m - c


def residue_table(limit, d):
    """Separate traversal by generator triple, with no use of direct()."""
    table = {}
    for m in range(2, limit):
        a = m + d
        if a % m == 0:
            continue
        for b in range(a + 1, limit):
            if any((b - v) % m == 0 for v in range(0, b + 1, a)):
                continue
            # The smallest value in each residue needs no m term.
            reps = {}
            for j in range(0, limit + m, b):
                for value in range(j, limit + m, a):
                    u = value % m
                    if u not in reps or reps[u] > value:
                        reps[u] = value
            for c in range(b + 1, limit + 1):
                if reps.get((c - 1) % m, limit + m) <= c - 1:
                    continue
                q = 1 + (c - 1) // m
                L = sum((c + m - v - 1) // m for v in reps.values() if v < c)
                D = sum(v < c + m for v in reps.values())
                E = 3 * L + q * (m - D) - c
                table[m, a, b, c] = L, D, q, E
    return table


def small(limit):
    total = 0
    for d in range(1, 7):
        other = residue_table(limit, d)
        count = common = nonmultiple = 0
        depths, conductors = set(), set()
        for c in range(1, limit + 1):
            for m in range(2, c):
                a = m + d
                for b in range(a + 1, c):
                    key = m, a, b, c
                    score = direct(*key)
                    assert other.pop(key, None) == score, key
                    if score is None:
                        continue
                    count += 1
                    common += gcd(m, a, b) > 1
                    nonmultiple += c % m != 0
                    depths.add(score[2])
                    conductors.add(c)
                    assert score[3] >= 0, key
        assert not other
        total += count
        print("d", d, "count", count, "common", common, "nonmultiple", nonmultiple,
              "q range", min(depths), max(depths), "first conductor", min(conductors),
              "missing later", sorted(set(range(min(conductors), limit + 1)) - conductors))
    print("All valid small tuples", total)


def examples():
    invalid = [
        (4, 8, 9, 15),     # a multiple of m
        (7, 10, 17, 20),   # b = m + a
        (8, 11, 13, 23),   # c-1 = 2a
        (8, 11, 13, 13),   # b at conductor
    ]
    for case in invalid:
        assert direct(*case) is None, case
    negative = (19, 26, 27, 90)
    actual = direct(*negative)
    assert actual == (23, 15, 5, -1)
    print("Gap seven", negative, "L D q E", actual)
    case = (91, 97, 136, 454)
    assert direct(*case) == (29, 17, 5, 3)
    print("Outside the stated prior inequalities", case, "L D q E", direct(*case))
    for d in range(1, 7):
        assert direct(100, 100 + d, 150, 426) == ((21, 10, 5, 87) if d < 6 else (21, 9, 5, 92))
    for case in [(67, 73, 74, 402), (58, 63, 66, 406), (101, 105, 106, 404)]:
        actual = direct(*case)
        assert actual and actual[-1] == 0
        print("Equality", case, "L D q E", actual)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    examples()
    small(80)
