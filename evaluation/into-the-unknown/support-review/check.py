#!/usr/bin/env python3
"""Independent exact support replay. Python 3.9+ standard library, one process.

The input is fixed by SHA-256. The certificate logic is also tested directly
on altered, in-memory witnesses, without depending on hash rejection.
"""
import time
START = time.process_time(), time.perf_counter()

import ast
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import struct
import sys
from zipfile import ZipFile
from io import BytesIO

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "evaluation" / "into-the-unknown"
DIGESTS = {
    "contacts/proofs.json.gz": "2cae3a44b172f837d1084888a132413e5dd76aa724a72a009306a272873d83b9",
    "proposal/logs/directed/coefficients.npz": "67465d1b12766d6cb87951eedd830aa95ae9fe95e2159453a58fa25ab64690ae",
    "proposal/logs/directed/data.json": "10710c91f101f0d52345f2ad0de2ddc26957fff80daf0221df96610210ac4b88",
    "proposal/logs/directed/results/witness.npz": "da9e64f3aeded1cfe67d76b8b7fe7558e79824bbe7acb2a068eba4c130a2b23b",
}
I = range(3)
DENSE_ID = (1, 0, 0, 0, 1, 0, 0, 0, 1)
UNIT = 3 * 2**32
EDGES = tuple((i, b) for i in I for b in I if b != i)  # owner, recipient
MASKS = range(64)
COUNT = [bin(m).count("1") for m in MASKS]
SUBSETS = range(1, 7)  # 3-bit sets of copies
VERTICES = list(product(I, repeat=3))  # receivers of disposable 2/3
VBITS = [sum(1 << k for k, (i, b) in enumerate(EDGES) if t[i] == b) for t in VERTICES]
ALLOWED = [[j for j, bits in enumerate(VBITS) if not bits & ~m] for m in MASKS]
RECIP = [[(1 << i) | sum(1 << b for k, (o, b) in enumerate(EDGES)
                         if i == o and m >> k & 1) for i in I] for m in MASKS]


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def no_duplicates(pairs):
    d = dict(pairs)
    require(len(pairs) == len(d), "duplicate JSON key")
    return d


def read_data():
    files = {}
    for key, digest in DIGESTS.items():
        p = (ROOT / key).read_bytes()
        require(sha256(p).hexdigest() == digest, f"input digest changed: {key}")
        files[Path(key).name] = p

    def npy(z, name, dtype, shape, size):
        raw = z.read(name + ".npy")
        require(raw[:8] == b"\x93NUMPY\x01\x00", "NPY version")
        end = 10 + int.from_bytes(raw[8:10], "little")
        expected = {"descr": dtype, "fortran_order": False, "shape": shape}
        require(ast.literal_eval(raw[10:end].decode("ascii")) == expected, "NPY layout")
        require(len(raw) == end + math.prod(shape) * size, "NPY length")
        return raw[end:]

    with ZipFile(BytesIO(files["coefficients.npz"])) as z:
        rows = npy(z, "rows", "<c16", (30, 32, 17, 3, 8), 16)
    with ZipFile(BytesIO(files["witness.npz"])) as z:
        weights = npy(z, "mass", "<f8", (30, 32, 17, 3, 3), 8)
    groups = json.loads(files["data.json"], object_pairs_hook=no_duplicates)
    require([g["run"].split("-")[-1] for g in groups] == ["345", "2217", "6102"], "draws")
    size = 32 * 17 * 3 * 8 * 16
    block = 0
    for group in groups:
        labels = [(p["step"], p["group"]) for p in group["probes"]]
        require(labels == list(product((1, 10, 50, 100, 250), ([0, 2, 4], [1, 3, 5]))), "probe order")
        for p in group["probes"]:
            h = sha256(rows[block * size:(block + 1) * size]).hexdigest()
            require(h == p["code"], f"block digest {block}")
            block += 1
    certs = json.loads(gzip.decompress(files["proofs.json.gz"]), object_pairs_hook=no_duplicates)
    require(all(str(int(i)) == i and 0 <= int(i) < 16320 for i in certs), "frequency index")
    return rows, weights, certs


def scaled(xs):
    """Convert exact binary64 values to integers over one power of two."""
    ratios = [x.as_integer_ratio() for x in xs]
    den = max(d for n, d in ratios)
    return tuple(n * (den // d) for n, d in ratios), den


# Gaussian integers. Matrices below are full 3-by-3 arrays of integer pairs.
def mul(a, b):
    return (a[0]*b[0] - a[1]*b[1], a[0]*b[1] + a[1]*b[0])


def conj(a):
    return (a[0], -a[1])


def norm(a):
    return a[0]**2 + a[1]**2


def dot(v, w):
    # Linear in first argument.
    a = b = 0
    for (x, y), (u, t) in zip(v, w):
        a += x*u + y*t
        b += y*u - x*t
    return a, b


def gram(raw):
    """G/d = XX*/sigma, sigma=11/5. No floating-point operations."""
    v, u = scaled(raw)
    n = len(v) // 3
    rows = [list(zip(v[i*n:i*n+n:2], v[i*n+1:i*n+n:2])) for i in I]
    G = [[dot(a, b) for b in rows] for a in rows]
    return [[(5*x, 5*y) for x, y in row] for row in G], 11*u*u


def minors(A):
    # Three diagonal entries, order-two minors deleting 0, 1, 2, determinant.
    a, b, c = (A[i][i][0] for i in I)
    x, y, z = A[0][1], A[1][2], A[2][0]
    u, v, w = norm(y), norm(z), norm(x)
    t = a*b*c - a*u - b*v - c*w + 2*mul(mul(x, y), z)[0]
    return a, b, c, b*c-u, c*a-v, a*b-w, t


def rank(A):
    m = minors(A)
    require(min(m) >= 0, "non-PSD exact Gram")
    return 3 if m[6] else 2 if any(m[3:6]) else 1 if any(m[:3]) else 0


def lin(terms):
    return [[(sum(c*A[i][j][0] for c, A in terms),
              sum(c*A[i][j][1] for c, A in terms)) for j in I] for i in I]


def resolvent(G, d, weights):
    """R (I + R* diag(weights) R)^(-1) R*, R = X/sqrt(sigma).

    Store the compressed inverse as N/(d*f). Apply one rank-one
    Sherman-Morrison update per nonzero row, in row order. Exact
    cancellation of the previous factor f is checked at each entry.
    """
    N, f = G, 1
    for i, (t, u) in enumerate(weights):
        if not t:
            continue
        h = d*f*u + t*N[i][i][0]
        require(h > 0, "nonpositive update denominator")
        B = []
        for j in I:
            row = []
            for k in I:
                x, y = N[j][k]
                a, b = mul(N[j][i], N[i][k])
                p, rp = divmod(h*x-t*a, f)
                q, rq = divmod(h*y-t*b, f)
                require(rp == rq == 0, "inexact cancellation")
                row.append((p, q))
            B.append(row)
        N, f = B, h
    return N, f


def reference(G, d):
    return resolvent(G, d, [(1, 3)] * 3)


def passes(G, d, ref, W, *, lower=False):
    # 27 times the pooled inverse minus 8 times the sum of local inverses.
    T = [ref] + [resolvent(G, d, w) for w in W]
    denom = math.prod(f for A, f in T)
    coefficients = (-3, 1, 1, 1) if lower else (27, -8, -8, -8)
    diff = lin([(c*(denom // f), A) for c, (A, f) in zip(coefficients, T)])
    require(all(diff[i][j] == conj(diff[j][i]) for i in I for j in I), "non-Hermitian")
    return min(minors(diff)) >= 0


def allocation(N, den):
    # N[b][i] / den[i], with b the copy and i the original row.
    for i in I:
        require(den[i] > 0 and all(N[b][i] >= 0 for b in I), "weight sign")
        require(sum(N[b][i] for b in I) == den[i], "column conservation")
        require(3*N[i][i] >= den[i], "owner floor")
    return [[(N[b][i], den[i]) for i in I] for b in I]


IDENTITY = allocation([[int(i == b) for i in I] for b in I], [1]*3)


def sparse(split):
    require(type(split) is list and len(split) == 6 and all(type(x) is int for x in split), "split format")
    N = [[UNIT * int(i == b) for i in I] for b in I]
    for x, (i, b) in zip(split, EDGES):
        N[i][i] -= x
        N[b][i] = x
    return allocation(N, [UNIT]*3)


def normalize(entries):
    N = [[0]*3 for b in I]
    totals, errors = [], []
    for i in I:
        nums, den = scaled(entries[i::3])
        for b in I:
            N[b][i] = nums[b]
        totals.append(sum(nums))
        errors.append(Fraction(sum(nums)-den, den))
    return allocation(N, totals), errors


def support(W):
    return sum(1 << j for j, (i, b) in enumerate(EDGES) if W[b][i][0])


def outgoing(W):
    return sum(1 - Fraction(*W[i][i]) for i in I)


def min_counts(G, d):
    m = minors(G)
    det = m[6]
    require(det > 0, "column bound requires full rank")
    result = []
    for i in I:
        # a = 3*sigma*(XX*)^-1_ii = numerator/det
        numerator = 3*d*m[3+i]
        result.append(next(q for q in (1, 2, 3)
                           if 8*(3-q)*det**2 <= numerator*(q*numerator + 3*det)))
    return result


def cut_maxima(G, d, cut):
    """Evaluate the cut on all 27 global vertices, then on every mask.

    Multiplication by 81*d^2/sigma^2 clears the Gram-congruence
    denominators. Every recipient choice specifies the remaining 2/3,
    including a choice of self. Complex phases enter both quadratic terms.
    """
    require(type(cut) is list and len(cut) > 0, "cut format")
    base = 0
    squares = [[0]*3 for b in I]
    for vec in cut:
        require(type(vec) is list and len(vec) == 18 and all(type(x) is int for x in vec), "vector format")
        require(any(vec), "zero vector")
        z = list(zip(vec[::2], vec[1::2]))
        total = [(sum(z[3*b+i][0] for b in I), sum(z[3*b+i][1] for b in I)) for i in I]
        for b, v in enumerate((z[0:3], z[3:6], z[6:9], total)):
            image = [tuple(map(sum, zip(*(mul(x, y) for x, y in zip(row, v))))) for row in G]
            real, imag = dot(image, v)
            require(imag == 0 and real >= 0, "quadratic form")
            if b == 3:
                base -= 24*d*real + 8*sum(map(norm, image))
            else:
                base += 81*d*real
                for i in I:
                    squares[b][i] += norm(image[i])
    vertices = [base + 27*sum(squares[i][i] + 2*squares[t[i]][i] for i in I) for t in VERTICES]
    return [max(vertices[j] for j in ALLOWED[m]) for m in MASKS]


def prove(G, d, ref, cert):
    """Require direct coverage of every smaller mask, with no subset tests."""
    require(type(cert) is dict and set(cert) == {"split", "cuts"}, "proof schema")
    W = sparse(cert["split"])
    s = support(W)
    n = COUNT[s]
    require(n and passes(G, d, ref, W), "infeasible sparse split")
    cuts = cert["cuts"]
    require(type(cuts) is list, "cuts format")
    scores = [cut_maxima(G, d, c) for c in cuts]
    require(len(set(map(tuple, scores))) == len(cuts), "repeated cut")
    require(all(c[s] >= 0 for c in scores), "cut excludes feasible mask")
    minimum = min_counts(G, d)
    cover = {}
    useful = set()
    for m in MASKS:
        if COUNT[m] >= n:
            continue
        if m == 0:
            reason = "identity"  # caller has explicitly tested identity
        elif any(COUNT[RECIP[m][i]] < minimum[i] for i in I):
            reason = "column"
        else:
            excluding = [k for k, c in enumerate(scores) if c[m] < 0]
            require(excluding, f"uncovered support {m}")
            useful.update(excluding)
            reason = "cut"
        cover[m] = reason
    require(len(useful) == len(scores), "unused cut")
    return W, minimum, cover


def nonnegative(a, b):
    """a + b sqrt(73) >= 0, including exact zero."""
    if a >= 0:
        return b >= 0 or a*a >= 73*b*b
    return b > 0 and 73*b*b >= a*a


def surd_psd(A, B):
    # Recover every principal polynomial p(t) of A+t B from p(0), p(+-1)
    # and degree-three coefficient det(B) for the last one.
    zero = minors(A)
    plus = minors(lin([(1, A), (1, B)]))
    minus = minors(lin([(1, A), (-1, B)]))
    for j, (a, p, q) in enumerate(zip(zero, plus, minus)):
        c = (p+q)//2 - a
        d = minors(B)[6] if j == 6 else 0
        if not nonnegative(a + 73*c, (p-q)//2 + 72*d):
            return False
    return True


def subset_table(G, d):
    components = [[[mul(G[i][k], G[k][j]) for j in I] for i in I] for k in I]
    B = lin([(3*d, G)] + [(1, C) for C in components])
    table = {}
    for S in SUBSETS:
        k = COUNT[S]
        q = 19 if k == 1 else 35
        values = {}
        for m in MASKS:
            # 54 * minimal mass forced into S in column i.
            need = tuple(54 if not RECIP[m][i] & ~S else 18 if S >> i & 1 else 0 for i in I)
            if need not in values:
                A = lin([((3*q-54*k)*d, G)] + [(q-need[i], C) for i, C in enumerate(components)])
                values[need] = surd_psd(A, B)
            table[S, m] = values[need]
    return table


def decimal(q):
    with localcontext() as c:
        c.prec = 20
        return str(Decimal(q.numerator) / Decimal(q.denominator))


def controls():
    def fixture(rows):
        return gram([v for row in rows for x in row for v in (x, 0)])

    results = {}
    for name, rows, expected in [
        ("zero", [(0,)]*3, 0),
        ("repeated", [(1, 3)]*3, 1),
        ("rank_two", [(1, 0), (0, 1), (1, 1)], 2),
    ]:
        G, d = fixture(rows)
        require(rank(G) == expected and passes(G, d, reference(G, d), IDENTITY), name)
        results[name] = "identity feasible"
    G, d = fixture([(0.5, 0, 0), (0, 2, 0), (0, 0, 4)])
    ref = reference(G, d)
    split = sparse([0, 0, UNIT//2, 0, UNIT//3, UNIT//3])
    require(min_counts(G, d) == [1, 2, 3] and passes(G, d, ref, split), "orthogonal")
    table = subset_table(G, d)
    require(min(COUNT[m] for m in MASKS if all(table[S,m] for S in SUBSETS)) == 3, "orthogonal subset")
    results["orthogonal"] = "3 extra, both lower bounds attained"
    ratio = Fraction(283, 9) * sum(Fraction(1, h) for h in (56, 91, 136))
    require(ratio == Fraction(2264, 1989) > Fraction(9, 8), "scalar ratio")
    for name, x, r in [("scalar", 0, 1), ("lifted", 1/8, 3)]:
        G, d = fixture([[i+3]+[x*int(i == j) for j in I] for i in I])
        ref = reference(G, d)
        table = subset_table(G, d)
        require(rank(G) == r and all(table[S, 0] for S in SUBSETS), name + " subsets")
        require(not passes(G, d, ref, IDENTITY), name + " identity")
        W = sparse([0, 0, 0, 0, UNIT//2, 0])
        require(passes(G, d, ref, W), name + " split")
        results[name] = "all six subset tests pass at identity, optimum 1"
    return results


def record(certs, j, ident_ok):
    key = str(j)
    require((key in certs) != ident_ok, f"missing or superfluous proof at {j}")
    return certs.get(key)


def mutation_controls(G, d, ref, cert):
    # Alter parsed data to exercise mathematical and format checks separately.
    split = cert["split"]
    cuts = cert["cuts"]
    conjugated = [[[v if k % 2 == 0 else -v for k, v in enumerate(vec)] for vec in cut] for cut in cuts]
    cases = {
        "missing_split": ({"cuts": cuts}, "proof schema"),
        "extra_key": (dict(cert, extra=[]), "proof schema"),
        "boolean_weight": (dict(cert, split=[True]+split[1:]), "split format"),
        "negative_weight": (dict(cert, split=[-1]+split[1:]), "weight sign"),
        "owner_below_floor": (dict(cert, split=[2*UNIT//3+1, 0]+split[2:]), "owner floor"),
        "no_links": (dict(cert, split=[0]*6), "infeasible sparse split"),
        "tiny_split": (dict(cert, split=[1]*6), "infeasible sparse split"),
        "feasible_but_nonminimal": (dict(cert, split=[UNIT//3]*6), "uncovered support"),
        "conjugated_cuts": (dict(cert, cuts=conjugated), "uncovered support"),
        "cut_removed": (dict(cert, cuts=[]), "uncovered support"),
        "duplicate_cut": (dict(cert, cuts=cuts+[cuts[0]]), "repeated cut"),
        "truncated_cut": (dict(cert, cuts=[[cuts[0][0][:-1]]]), "vector format"),
        "zero_direction": (dict(cert, cuts=[[[0]*18]]), "zero vector"),
        "wrong_direction": (dict(cert, cuts=[[[1]+[0]*17]]), "uncovered support"),
    }
    for label, (altered, expected) in cases.items():
        try:
            prove(G, d, ref, altered)
        except ValueError as e:
            require(str(e).startswith(expected), f"{label}: unexpected rejection {e}")
        else:
            raise ValueError(f"accepted mutation {label}")
    index_cases = {"missing_record": ({}, False), "proof_on_identity": ({"0": cert}, True)}
    for label, (altered, ident_ok) in index_cases.items():
        try:
            record(altered, 0, ident_ok)
        except ValueError as e:
            require(str(e).startswith("missing or superfluous proof"), "index check")
        else:
            raise ValueError(f"accepted mutation {label}")
    return list(cases) + list(index_cases)


def as_weights(F):
    return [[(t.numerator, t.denominator) for t in row] for row in F]


def edge_check(rows, masses, certs):
    """Check the two nonduplicated FFT columns, without changing the data."""
    stats = Counter()
    for i in range(16320):
        y, x = divmod(i%544, 17)
        if x not in (0, 16) or y > 16:
            continue
        j = i - i%544 + (-y % 32)*17 + x
        a, b = [struct.unpack_from("<48d", rows, t*384) for t in (i, j)]
        if i == j:
            require(not any(a[1::2]), "nonreal self-conjugate input")
            stats["real_self_conjugate_bins"] += 1
            continue
        active = str(i) in certs
        stats["distinct_pairs"] += 1
        stats["active_pairs"] += active
        if any(u != (-v if k%2 else v) for k, (u, v) in enumerate(zip(a, b))):
            stats["imperfect_conjugacy"] += 1
            stats["active_imperfect_conjugacy"] += active
        wi, wj = [normalize(struct.unpack_from("<9d", masses, t*72))[0] for t in (i, j)]
        avg = [[(Fraction(*wi[p][q])+Fraction(*wj[p][q]))/2 for q in I] for p in I]
        if any(avg[p][q] != Fraction(*wi[p][q]) for p in I for q in I):
            stats["unequal_normalized_old_weights"] += 1
            both = True
            for raw in (a, b):
                G, d = gram(raw)
                both &= passes(G, d, reference(G, d), as_weights(avg))
            stats["averaged_old_feasible_on_both"] += both
    return stats


def drop_one(G, d, ref, old):
    """Drop exactly one link, returning all its mass to its owner."""
    failures = 0
    for i, b in EDGES:
        changed = [[Fraction(*t) for t in row] for row in old]
        changed[i][i] += changed[b][i]
        changed[b][i] = Fraction(0)
        failures += not passes(G, d, ref, as_weights(changed))
    return failures


def review():
    rows, masses, certs = read_data()
    result = {"source_sha256": DIGESTS, "verified_block_digests": 30, "controls": controls()}
    hist, ranks, active_ranks = Counter(), Counter(), Counter()
    coverage, last, cut_sizes = Counter(), Counter(), Counter()
    col_links, col_old, col_active = Counter(), Counter(), Counter()
    bounds = {name: Counter() for name in ("column", "singleton", "pairs", "all_subsets", "subsets_and_column")}
    missed = []
    rejected_masks = Counter()
    errors = Counter()
    max_error = sparse_mass = dense_mass = Fraction(0)
    least_owner, least_off = Fraction(1), Fraction(1)
    edge_splits = {}
    raw_upper_fail = raw_lower_fail = 0
    failed_deletions = Counter()
    observed = set()
    mismatches = {}
    for j, (row, dense) in enumerate(zip(struct.iter_unpack("<48d", rows), struct.iter_unpack("<9d", masses))):
        G, d = gram(row)
        r = rank(G)
        ranks[r] += 1
        ref = reference(G, d)
        ident_ok = passes(G, d, ref, IDENTITY)
        cert = record(certs, j, ident_ok)
        require((dense == DENSE_ID) == ident_ok, f"old allocation identity at {j}")
        if ident_ok:
            hist[0] += 1
            continue
        observed.add(str(j))
        active_ranks[r] += 1
        require(r == 3, f"dependent active rows at {j}")
        old, err = normalize(dense)
        for x in err:
            errors[(x > 0) - (x < 0)] += 1
            max_error = max(max_error, abs(x))
        require(support(old) == 63 and passes(G, d, ref, old), f"normalized mass at {j}")
        raw = [[dense[3*b+i].as_integer_ratio() for i in I] for b in I]
        raw_upper_fail += not passes(G, d, ref, raw)
        raw_lower_fail += not passes(G, d, ref, raw, lower=True)
        failed_deletions[drop_one(G, d, ref, old)] += 1
        least_owner = min(least_owner, *(Fraction(*old[i][i]) for i in I))
        least_off = min(least_off, *(Fraction(*old[b][i]) for i, b in EDGES))
        try:
            W, need, cover = prove(G, d, ref, cert)
        except ValueError as err:
            raise ValueError(f"frequency {j}: {err}") from err
        s = support(W)
        n = COUNT[s]
        hist[n] += 1
        col_links[j % 17] += n
        col_old[j % 17] += COUNT[support(old)]
        col_active[j % 17] += 1
        if j % 17 in (0, 16):
            edge_splits[j] = (s, cert["split"])
        dense_mass += outgoing(old)
        sparse_mass += outgoing(W)
        coverage.update(cover.values())
        last.update(reason for m, reason in cover.items() if COUNT[m] == n-1)
        cut_sizes.update(len(cut) for cut in cert["cuts"])
        if cert["cuts"] and "rejected_mutations" not in result:
            result["rejected_mutations"] = mutation_controls(G, d, ref, cert)
            result["mutation_index"] = j

        # Independent of the preceding proof, scan six subset inequalities
        # on every mask, including ones already excluded by a simpler test.
        table = subset_table(G, d)
        single = {m for m in MASKS if all(table[S,m] for S in (1, 2, 4))}
        pairs = {m for m in MASKS if all(table[S,m] for S in (3, 5, 6))}
        both = single & pairs
        cols = {m for m in MASKS if all(COUNT[RECIP[m][i]] >= need[i] for i in I)}
        require(s in both & cols, f"necessary inequality rejects witness at {j}")
        require(min(map(COUNT.__getitem__, cols)) == sum(need)-3, "column bound")
        rules = {"column": cols, "singleton": single, "pairs": pairs,
                 "all_subsets": both, "subsets_and_column": both & cols}
        for name, masks in rules.items():
            lower = min(COUNT[m] for m in masks)
            require(lower <= n, f"bound exceeds minimum at {j}")
            bounds[name][n-lower] += 1
        loose = sorted(m for m in both if COUNT[m] < n)
        if loose:
            missed.append({"index": j, "minimum": n, "passing_smaller_masks": loose})
            rejected_masks.update(cover[m] for m in loose)
    require(observed == set(certs), "bad proof index set")
    require(sum(hist.values()) == 16320, "number of systems")
    total, old_total = sum(col_links.values()), sum(col_old.values())
    expanded, old_expanded = (2*sum(c.values()) - c[0] - c[16] for c in (col_links, col_old))
    for j, (s, split) in sorted(edge_splits.items()):
        y, x = divmod(j % 544, 17)
        other = j - j%544 + (-y % 32)*17 + x
        s2, split2 = edge_splits.get(other, (0, [0]*6))
        if split != split2:
            mismatches[min(j, other)] = [s, s2]
    sparse_mean = sparse_mass / (3*16320)
    dense_mean = dense_mass / (3*16320)
    result.update({
        "systems": sum(hist.values()), "active": len(observed),
        "gram_rank_histogram": dict(ranks), "active_ranks": dict(active_ranks),
        "minimum_histogram": dict(hist), "old_links": old_total, "minimum_links": total,
        "stored_omissions": old_total-total,
        "active_per_column": [col_active[k] for k in range(17)],
        "minimum_per_column": [col_links[k] for k in range(17)],
        "old_per_column": [col_old[k] for k in range(17)],
        "expanded_minimum": expanded, "expanded_old": old_expanded,
        "capacity_1024_minimum_slack_stored_expanded": [1024-total, 1024-expanded],
        "edge_split_mismatch_pairs": mismatches,
        "edge_check": edge_check(rows, masses, certs),
        "single_deletion_failure_counts_per_bin": failed_deletions,
        "old_column_sum_minus_one_sign": dict(errors),
        "max_abs_old_sum_error": decimal(max_error), "old_raw_upper_failures": raw_upper_fail,
        "old_raw_lower_failures": raw_lower_fail,
        "least_normalized_owner": decimal(least_owner), "least_normalized_offdiagonal": decimal(least_off),
        "sparse_mean_fraction": str(sparse_mean), "sparse_mean": decimal(sparse_mean),
        "normalized_old_mean": decimal(dense_mean), "sparse_to_old_mass_ratio": decimal(sparse_mean/dense_mean),
        "required_smaller_masks": dict(coverage), "level_one_below": dict(last),
        "cuts": sum(cut_sizes.values()), "cut_sizes": dict(cut_sizes),
        "lower_bound_shortfall_histograms": bounds, "subset_test_count": len(observed)*64*6,
        "subset_misses": missed, "passing_smaller_masks_excluded_by": dict(rejected_masks),
    })
    return result


if __name__ == "__main__":
    status = "failure"
    try:
        out = review()
        print(json.dumps(out, sort_keys=True, indent=2))
        status = "ok"
    finally:
        record = {"status": status, "cpu_s": time.process_time() - START[0],
                  "wall_s": time.perf_counter() - START[1], "python": sys.version.split()[0],
                  "checker_sha256": sha256(Path(__file__).read_bytes()).hexdigest()}
        print(json.dumps(record), file=sys.stderr)
