"""Direct, stateless evaluation of one node from the supplied local data."""

from functools import lru_cache
from itertools import combinations
from math import isqrt


def _ceil(a, b):
    return -(-a // b)


def _exact(a, b):
    q, r = divmod(a, b)
    if r:
        raise ArithmeticError("Nonintegral result for an integer node")
    return q


def _minor(n, edges, separate=False, inverse=False):
    """Laplacian rooted at n-1 and, for a forest, also at 0.

    Return its determinant and optionally the adjugate with a zero border
    for the grounded vertex n-1 (the inverse option is for trees only).
    """
    m = n - 1
    a = [[0] * m for _ in range(m)]
    for u, v in edges:
        if u < m:
            a[u][u] += 1
        if v < m:
            a[v][v] += 1
        if u < m and v < m:
            a[u][v] -= 1
            a[v][u] -= 1
    if separate:
        a = [row[1:] for row in a[1:]]
        m -= 1
    if inverse:
        for i, row in enumerate(a):
            row.extend(int(i == j) for j in range(m))

    # Fraction-free elimination. These principal minors are PSD, so
    # breakdown of an unpivoted positive pivot implies singularity.
    prev = 1
    for k in range(m):
        prow = a[k]
        pivot = prow[k]
        if not pivot:
            return 0, None
        rows = range(m) if inverse else range(k + 1, m)
        cols = range(2 * m) if inverse else range(k + 1, m)
        for i in rows:
            if i == k:
                continue
            row = a[i]
            x = row[k]
            for j in cols:
                row[j] = (pivot * row[j] - x * prow[j]) // prev
        prev = pivot
    if inverse:
        return prev, [row[m:] + [0] for row in a] + [[0] * n]
    return prev, None


def _host(g, p, expanded):
    n = g['vertices']
    if expanded:
        fp, fq = p['hzu'], p['rkq']
        dp, dq = p['dqp'] - fp, p['ijn'] - fq
    best = None
    for edges in combinations(g['allowed'], g['size']):
        deg = [0] * n
        for u, v in edges:
            deg[u] += 1
            deg[v] += 1
        if min(deg) < g['minimum'] or max(deg) > g['maximum']:
            continue
        tau, adj = _minor(n, edges, inverse=expanded)
        if not tau:
            continue
        if not expanded:
            best = tau if best is None else max(tau, best)
            continue

        # Single and double edge-inclusion counts via rank-two update.
        singles = [adj[u][u] + adj[v][v] - 2 * adj[u][v] for u, v in edges]
        for i, j in combinations(range(len(edges)), 2):
            u, v = edges[i]
            x, y = edges[j]
            if u in (x, y) or v in (x, y):
                continue
            cross = adj[u][x] - adj[u][y] - adj[v][x] + adj[v][y]
            a, b = singles[i], singles[j]
            both = _exact(a * b - cross * cross, tau)
            fixed = tau * fp * fq + both * dp * dq
            score = fixed + max(a * dp * fq + b * dq * fp,
                                b * dp * fq + a * dq * fp)
            best = score if best is None else max(score, best)
    if best is None:
        raise ValueError("No valid host or placement")
    return best


def _math(node, g, p):
    if node in ('vke', 'txr', 'vdb', 'okp', 'sgu', 'cwm', 'jay', 'nlc'):
        separate = node in ('sgu', 'cwm', 'jay', 'nlc')
        return _minor(g['vertices'], g['edges'], separate)[0]
    if node == 'gmx':
        return p['vke'] * p['jay'] + p['sgu'] * p['vdb']
    if node == 'frd':
        return p['sgu'] * p['jay']
    if node == 'bci':
        return p['txr'] * p['nlc'] + p['cwm'] * p['okp']
    if node == 'yvb':
        return p['cwm'] * p['nlc']
    if node == 'dqp':
        return p['gmx'] * p['bci']
    if node == 'hzu':
        return p['gmx'] * p['yvb'] + p['frd'] * p['bci']
    if node == 'oom':
        return p['bci'] * p['jay'] + p['yvb'] * p['vdb']
    if node == 'exl':
        return p['yvb'] * p['jay']
    if node == 'ijn':
        return p['gmx'] * p['oom']
    if node == 'rkq':
        return p['gmx'] * p['exl'] + p['frd'] * p['oom']
    if node in ('lwb', 'eps'):
        return _host(g, p, node == 'eps')
    raise KeyError(node)


def _rates(g):
    rates = set()
    for b in range(g['pedestal'] + 1):
        lo, stop = g['low'], g['high'] + 1
        for t, f, y in g['rows']:
            lo = max(lo, _ceil(1000 * (g['bin'] * y - b), t * f))
            stop = min(stop, _ceil(1000 * (g['bin'] * (y + 1) - b), t * f))
        rates.update(range(lo, stop))
    return rates


def _exposure(s, dark, var, target):
    """Smallest positive t with a*t^2 - b*t - c >= 0, s in milli-e/s."""
    a = s * s
    b = target**2 * 1000 * (s + 1000 * dark)
    c = target**2 * 1000000 * var
    t = (b + isqrt(b*b + 4*a*c)) // (2*a)
    return max(1, t + int(a*t*t < b*t + c))


def _best_score(starts, lo, caps, equal):
    # Extend the three moments. No duration is chosen based on live time.
    def visit(i, weight, one, two):
        if i == len(starts):
            return weight * two - one * one
        start2 = 2 * starts[i]
        options = (min(caps),) if equal else range(lo, caps[i] + 1)
        best = 0
        for t in options:
            u = start2 + t
            best = max(best, visit(i + 1, weight + t, one + t*u, two + t*u*u))
        return best

    return visit(0, 0, 0, 0)


def _run(node, g, p):
    starts, end = sorted(g['starts']), g['end']
    lo, hi, read = p['uld'], p['ivn'], p['vri']
    if node == 'jck':
        if lo > hi:
            return 0
        count = available = 0
        for a in starts:
            if available <= a and a + lo + read <= end:
                available = a + lo + read
                count += 1
        return count

    k = p['jck']
    if k == 0:
        return 0
    best = None
    for s in combinations(starts, k):
        caps = tuple(min(hi, b - a - read) for a, b in zip(s, s[1:] + (end,)))
        if min(caps) < lo:
            continue
        if node == 'rrs':
            score = sum(caps)
        else:
            score = _best_score(s, lo, caps, node == 'fde')
        best = score if best is None else max(score, best)
    if best is None:
        raise ValueError("Infeasible visit count")
    return best


def _science(node, g, p):
    if node in ('nxe', 'peb', 'imu', 'arw', 'sjh', 'uqx'):
        x = _rates(g)
        if node in ('nxe', 'arw'):
            return min(x)
        if node in ('peb', 'sjh'):
            return max(x)
        return len(x)
    if node == 'gzk':
        return _exact(g['late'] - g['early'], g['stop'] - g['start'])
    if node == 'xfa':
        r = g['residuals']
        return _exact(sum(x*x for x in r), len(r))
    if node == 'vri':
        return _ceil(g['pixels'] * g['bits'], g['speed'])
    if node == 'keg':
        return p['imu'] * p['uqx']
    if node in ('nes', 'qzj', 'ohm', 'mbr'):
        v, a = g['response'][int(node in ('qzj', 'mbr'))]
        if node in ('nes', 'qzj'):
            return v * p['nxe'] + a * p['arw']
        return v * p['peb'] + a * p['sjh'] + 1000 * p['gzk']
    if node == 'uld':
        return max(_exposure(p[arm], p['gzk'], p['xfa'], g['snr'])
                   for arm in ('nes', 'qzj'))
    if node == 'ivn':
        return 1000 * g['ceiling'] // max(p['ohm'], p['mbr'])
    if node in ('jck', 'rrs', 'fde', 'pva'):
        return _run(node, g, p)
    raise KeyError(node)


def _strip(w, h, a, b):
    # All side lengths augmented by one. Each productive column needs
    # one augmented width. Round up the column demand separately.
    na, nb = h // a[1], h // b[1]
    if min(na, nb) == 0:
        return 0
    k = 1
    while _ceil(k, na) * a[0] + _ceil(k, nb) * b[0] <= w:
        k += 1
    return k - 1


def _free(w, h, a, b):
    # For each exact vector of piece counts, construct all minimal
    # bounding rectangles. A cut now simply adds one axis, maxes the other.
    @lru_cache(maxsize=None)
    def boxes(i, j):
        if i + j == 1:
            x, y = a if i else b
            return ((x, y),) if x <= w and y <= h else ()
        candidates = set()
        for r in range(i + 1):
            for s in range(j + 1):
                if r + s == 0 or (r, s) > (i - r, j - s):
                    continue
                left, right = boxes(r, s), boxes(i - r, j - s)
                for x, y in left:
                    for u, v in right:
                        if x + u <= w:
                            candidates.add((x + u, max(y, v)))
                        if y + v <= h:
                            candidates.add((max(x, u), y + v))
        frontier = []
        for x, y in sorted(candidates):
            if not frontier or y < frontier[-1][1]:
                frontier.append((x, y))
        return tuple(frontier)

    limit = (w*h) // (a[0]*a[1] + b[0]*b[1])
    for k in range(limit, 0, -1):
        if boxes(k, k):
            return k
    return 0


def _engineering(node, g, p):
    if node in ('jvt', 'dwn'):
        return max(g['widths']) + g['margin']
    if node in ('xuz', 'efr'):
        return max(g['heights']) + g['margin']
    if node in ('lab', 'pij'):
        return g['leaves'] * g['caliper'] + g['glue']
    if node == 'qvp':
        return min(g['along'])
    if node == 'wge':
        return min(g['across'])
    if node == 'vhw':
        return _exact(g['span'], g['intervals'])
    if node in ('bdo', 'vsy'):
        width, spine = ('jvt', 'lab') if node == 'bdo' else ('dwn', 'pij')
        return _ceil(2000*(p[width] + g['flap']) + p[spine], p['qvp'] * p['vhw'])
    if node in ('krc', 'tji'):
        height = 'xuz' if node == 'krc' else 'efr'
        return _ceil(1000*(p[height] + 2*g['turn']), p['wge'] * p['vhw'])
    if node == 'rhn':
        return p['bdo'] * p['krc']
    if node == 'pcq':
        return p['vsy'] * p['tji']
    if node == 'lkb':
        return p['rhn'] + p['pcq']
    if node == 'mwl':
        return (g['width'] * g['height']) // p['lkb']
    if node in ('wta', 'spu', 'uyx'):
        w, h = g['width'] + 1, g['height'] + 1
        a = (p['bdo'] + 1, p['krc'] + 1)
        b = (p['vsy'] + 1, p['tji'] + 1)
        if node == 'wta':
            return _strip(w, h, a, b)
        if node == 'spu':
            return _strip(h, w, a[::-1], b[::-1])
        return _free(w, h, a, b)
    raise KeyError(node)


def answer(field, node_id, group, parents):
    """Return one exact integer, independent of versions and call order."""
    if field == 'math':
        return _math(node_id, group, parents)
    if field == 'science':
        return _science(node_id, group, parents)
    if field == 'engineering':
        return _engineering(node_id, group, parents)
    raise KeyError(field)
