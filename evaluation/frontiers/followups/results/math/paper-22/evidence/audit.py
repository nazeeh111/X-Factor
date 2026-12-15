"""Check the algebra and injections on small tuples plus the supplied negative control."""
from collections import Counter, defaultdict
from checks import direct, residue_table


def audit(m, a, b, c, score):
    L, D, q, E = score
    d, rho = a - m, q * m - c
    by_residue = {}
    for i in range(q + 1):
        for j in range(q + 1):
            value = a * i + b * j
            if value >= c + m:
                break
            r = value % m
            by_residue[r] = min((value, j, i), by_residue.get(r, (c + m, 0, 0)))
    cells = {(i, j) for _, j, i in by_residue.values()}
    if (c - 1) % m in by_residue:
        assert by_residue[(c - 1) % m][0] == c + m - 1
    assert len(cells) == D
    nrow = Counter(j for i, j in cells)
    height = Counter(i for i, j in cells)
    h = {(i, j): (rho + d * i + b * j) // m for i, j in cells}
    assert L == sum(q - i - h[i, j] for i, j in cells)
    A = plus = raw = 0
    paid = set()
    excess = set()
    slots = defaultdict(list)
    partners = defaultdict(dict)
    late = {}
    for (i, j), hij in h.items():
        k = height[i] - 1 - j
        slack, B = q + 1 - nrow[j] - hij, q - i - hij - h[i, k]
        assert slack >= 0
        A += slack
        plus += max(B, 0)
        raw += B
        for p in range(h[0, j] + 1, hij + 1):
            w = (p * m - j * b - rho + d - 1) // d
            assert 0 < w <= i and 0 <= rho + d * w + j * b - p * m <= d - 2
            late[j, p] = w
        for v in range(-B):
            p = hij - v
            other = q + 1 - i - p
            s, ss = p * m - j * b, other * m - k * b
            U = rho + d * i
            assert 0 < s <= U and 0 < ss <= U and s + ss > U
            assert i not in partners[j, p]
            partners[j, p][i] = (k, other)
            if s > d * i:
                assert 0 <= U - s < rho and U - s not in paid
                paid.add(U - s)
            else:
                excess.add((j, p))
                t = (s + d - 1) // d
                assert (t, j) in cells and 1 <= d * t - s <= d - 1
                slots[k, other, i - t].append((p + t, t, j))
    N = sum(map(len, slots.values()))
    assert A + raw + rho == E == rho - len(paid) + A + plus - N
    assert sum(late.values()) <= A
    assert max(len(excess), len(late)) <= d - 1
    for (k, p, offset), group in slots.items():
        assert 0 <= offset < late[k, p]
        assert len({v[0] for v in group}) == 1
    assert N <= len(excess) * len(late)
    missing = gain = 0
    for j, p in excess:
        s = p * m - j * b
        t = (s + d - 1) // d
        items = partners[j, p]
        assert len(set(items.values())) == len(items)
        missing += sum(i not in items for i in range(t))
        gain += len(items) - t
        assert len(items) - t <= d - 1
        used = set()
        for i, (k, other) in items.items():
            assert 1 <= c + m - i * a - (j + k) * b <= s
            for u in range(late.get((k, other), 0), i + 1):
                z = rho + d * u + k * b - other * m
                assert 0 <= z < s and z not in used and (u, k) in cells
                used.add(z)
            rem = (i - min(items)) * a % b
            assert min(rem, b - rem) < s
        assert sum(i + 1 for i in items) <= s + sum(late.values())
    assert missing <= A + rho - len(paid)
    assert N - missing == gain >= -E
    if E < 0:
        assert gain > 0 and N > sum(late.values())
        collisions = [g for g in slots.values() if len(g) > 1]
        assert collisions
        for group in collisions:
            v, t, j = max(group)
            _, x, y = min(group)
            T, H = t - x, y - j
            eps = H * b - T * a
            assert 1 <= H <= T < t and 1 <= abs(eps) <= d - 2
            assert q <= d * T + d * d + (d - 1) ** 2
            assert height[0] - 1 <= d * H + d + (d - 1) ** 2
            assert (t + 1) * (j + 1) + (x + 1) * H <= m
        print("Negative control", (m, a, b, c), "rho", rho, "A", A, "positive B", plus,
              "P", len(paid), "N", N, "late total", sum(late.values()), "ties", collisions)
    return N, int(N > sum(late.values())), int(bool(late))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for key in [(19, 26, 27, 90), (91, 97, 136, 454), (100, 106, 150, 426)]:
        audit(*key, direct(*key))
    for d in range(1, 7):
        table = residue_table(80, d)
        N = collide = late = 0
        for key, score in table.items():
            u, v, w = audit(*key, score)
            N += u
            collide += v
            late += w
        print("d", d, "checked", len(table), "excess units", N,
              "with forced collision", collide, "with late label", late)
