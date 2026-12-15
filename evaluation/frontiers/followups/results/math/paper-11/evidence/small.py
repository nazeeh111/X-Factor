"""Literal test with positive-summand bitsets against least representatives, including ineligible tuples."""
from collections import Counter

LIMIT = 80


def literal(m, a, b, stop):
    # Generate only values < stop, from which to take all sums of two positives.
    available = 1
    for n in range(1, stop):
        if any(n >= g and (available >> (n-g)) & 1 for g in (m, a, b)):
            available |= 1 << n
    positive = available ^ 1
    sums = 0
    for x in range(1, stop):
        if (positive >> x) & 1:
            sums |= positive << x
    primitive = positive & ~sums
    for c in range(b+1, stop+1):
        left = (1 << c)-1
        if (available >> (c-1)) & 1:
            yield None
        elif primitive & left != (1 << m) | (1 << a) | (1 << b):
            yield None
        else:
            # Summands >=c cannot contribute, as the other one is >=m.
            L = (available & left).bit_count()
            D = ((sums >> c) & ((1 << m)-1)).bit_count()
            q = (c-1)//m + 1
            yield L, D, 3*L - q*D + q*m - c


def levels(m, a, b, stop):
    invalid = a % m == 0 or any((b-v) % m == 0 for v in range(0, b+1, a))
    if invalid:
        yield from [None]*(stop-b)
        return
    reps = [stop+m]*m
    for x in range(0, stop+m, a):
        for w in range(x, stop+m, b):
            reps[w % m] = min(w, reps[w % m])
    for c in range(b+1, stop+1):
        if reps[(c-1) % m] <= c-1:
            yield None
            continue
        D = sum(w < c+m for w in reps)
        L = sum((c-w+m-1)//m for w in reps if w < c)
        q = (c+m-1)//m
        yield L, D, 3*L - q*D + q*m - c


def one(m, a, b, c):
    return list(literal(m, a, b, c))[-1]


def run():
    # A multiple of m, a sum for b, an incorrect conductor.
    assert one(3, 6, 7, 9) is None
    assert one(7, 9, 16, 18) is None
    assert one(7, 11, 12, 15) is None
    # An equality case in the domain and the negative control just outside.
    assert one(7, 11, 12, 18) == (5, 6, 0)
    assert one(19, 26, 27, 90) == (23, 15, -1)
    seen = Counter()
    ok = Counter()
    for d in range(1, 7):
        for m in range(2, LIMIT):
            a = m+d
            for b in range(a+1, LIMIT):
                direct = list(literal(m, a, b, LIMIT))
                test = list(levels(m, a, b, LIMIT))
                assert len(test) == len(direct) == LIMIT-b
                for c, (x, y) in enumerate(zip(direct, test), b+1):
                    seen[d] += 1
                    if x != y or (x is not None and x[-1] < 0):
                        raise ArithmeticError((m, a, b, c, x, y))
                    ok[d] += x is not None
    print('gap candidates admissible')
    for d in range(1, 7):
        print(d, seen[d], ok[d])
    print('totals', sum(seen.values()), sum(ok.values()))


if __name__ == '__main__':
    run()
