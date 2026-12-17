"""Standalone reviewer calculation. Run with python3 -ISB from the project root."""
import collections as co
import heapq
import itertools
import json
import math
import pathlib
import resource
import time

start = time.process_time()
resource.setrlimit(resource.RLIMIT_CPU, (120, 125))
packet = pathlib.Path(".validation/paper-readers/A")
settings = json.loads((packet / "input.json").read_text(encoding="utf-8"))
G, floor = settings["max_genus"], settings["min_slack"]


def shortest(m, a, b):
    """Least generated value per residue. Values above all possible blocks are immaterial."""
    distance = [2 * G + m] * m
    distance[0] = 0
    heap = [0]
    while heap:
        x = heapq.heappop(heap)
        if distance[x % m] < x:
            continue
        for y in (x + a, x + b):
            r = y % m
            if distance[r] > y:
                distance[r] = y
                heapq.heappush(heap, y)
    return distance


def inspect_triple(m, a, b):
    if a % m == 0 or b % m == 0:
        return
    paths = shortest(m, a, b)
    # A composite b not divisible by m uses at least one copy of a.
    if paths[(b - a) % m] <= b - a:
        return
    for c in range(b + 2, 2 * G + 1):
        first = [min(x, c + (r - c) % m) for r, x in enumerate(paths)]
        # In residue r the omissions are r, r+m, ..., first[r]-m.
        genus = (sum(first) - m * (m - 1) // 2) // m
        if genus > G:
            break
        if max(first) - m + 1 != c:
            continue
        q = len(range(0, c, m))
        slack = q * m - c
        if slack < floor:
            continue
        left = {x for x in range(m, c) if x >= first[x % m]}
        assert c - len(left) - 1 == genus
        band = set(range(c, c + m))
        additions = {x + y for x, y in itertools.combinations_with_replacement(left, 2)}
        assert left - additions == {m, a, b}
        assert c - 1 not in left and c - 1 not in additions
        ell = 1 + len(left)
        p = len((left | band) - additions)
        d = len(additions & band)
        E = (p - len(band - additions)) * ell - q * d + slack
        W = p * ell - c
        assert W - E == len(band - additions) * (ell - q) >= 0
        yield q, slack, (genus, m, a, b, c, ell, p, E, W)


def unique_keys(pairs):
    obj = dict(pairs)
    assert len(obj) == len(pairs)
    return obj


def verify(expected):
    for serial in range(1, 16):
        name = f"record{serial:02d}"
        raw = (packet / name / "final.json").read_bytes()
        assert len(raw) <= 32768
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys)
        assert all(type(n) is int for table in obj.values() for row in table for n in row)
        assert obj == expected, name
        print(name, "static tables checked", len(raw), "bytes")


freq = co.defaultdict(lambda: (co.Counter(), co.Counter()))
least = {}
failures = []
common = co.Counter()
common_triples = set()
upper = co.Counter()
common20 = []
positive = co.Counter()
positive_common = 0
zeroes = co.Counter()
difference = co.Counter()
small = co.Counter()
small_positive = co.Counter()
positive_emin = math.inf
# Try all unordered triples of eligible sizes. Reverse conductors are unnecessary,
# and there is no prefix pruning for the generator choices.
for m, a, b in itertools.combinations(range(2, 2 * G - 1), 3):
    if m > G + 1:
        continue
    for q, slack, row in inspect_triple(m, a, b):
        genus, _, _, _, c, ell, p, E, W = row
        u = math.gcd(m, a, b) > 1
        if u:
            common[q] += 1
            common_triples.add((m, a, b))
            if q == 20:
                common20.append((m, a, b, c))
        he, hw = freq[q]
        he[E] += 1
        hw[W] += 1
        choice = E, m, a, b, c
        if q not in least or least[q] > choice:
            least[q] = choice
        if E < 0:
            failures.append(list(row))
        if E == 0:
            zeroes[q] += 1
        if slack:
            positive[q] += 1
            positive_common += u
            positive_emin = min(positive_emin, E)
        if genus <= 10:
            small[q] += 1
            small_positive[q] += int(slack > 0)
        if q == 30:
            upper[c] += 1
        difference[W - E] += 1

result = dict(census=[], minima=[], witness=[], near=sorted(failures))
for q in sorted(freq):
    he, hw = freq[q]
    em = min(he)
    wm = min(hw)
    result["census"].append([q, sum(he.values()), common[q]])
    result["minima"].append([q, em, he[em], wm, hw[wm]])
    result["witness"].append([q, *least[q][1:]])

print("Derived", json.dumps(result, separators=(",", ":")))
print("N, U, distinct noncoprime triples", sum(difference.values()), sum(common.values()), len(common_triples))
print("positive slack N, U, depths, minE, N2", sum(positive.values()), positive_common, len(positive), positive_emin, positive[2])
print("E=0 overall and q=4", sum(zeroes.values()), zeroes[4])
print("W=E, least positive difference", difference[0], min(x for x in difference if x))
print("q=30 conductors", upper)
print("q=20 with gcd>1", common20)
print("genus <= 10 within this census", sorted(small.items()), sorted(small_positive.items()))
print("Rounded failure percentage", 100 * len(failures) / sum(difference.values()))
verify(result)
print("Reviewer's process CPU seconds", round(time.process_time() - start, 3))
