"""Deterministic single-stage task API. Never imports or runs submitted code."""
import json
from fractions import Fraction as Q
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
TRUTH = json.loads((BASE / "truth.json").read_bytes())
WEIGHTS = {
    "R04": [6, 6, 6, 8, 8, 8, 8, 8, 6, 8, 10, 10, 8],
    "R05": [6, 8, 6, 8, 8, 8, 8, 8, 8, 16, 16],
    "R06": [6, 6, 8, 8, 8, 8, 8, 8, 12, 8, 20],
}
LIMIT = 10**18
MAX_BYTES = 32768


def ids():
    return sorted(WEIGHTS)


def _check_id(task):
    if type(task) is not str or task not in WEIGHTS:
        raise ValueError("unknown task")


def packet(task):
    _check_id(task)
    return (BASE / (task+".txt")).read_bytes().decode("utf8")


def _input(task):
    return json.loads(packet(task).split("\nData\n")[1].splitlines()[0])


def _int(x):
    return type(x) is int and -LIMIT <= x <= LIMIT


def _str(x):
    return type(x) is str and len(x) <= 512 and all(" " <= c <= "~" for c in x)


def _item(x, depth=0):
    if type(x) is list:
        return depth < 2 and len(x) <= 512 and all(_item(y, depth+1) for y in x)
    return _int(x) or _str(x)


def _record(x):
    return (type(x) is dict and len(x) <= 64 and
            all(_str(k) and _item(v) for k, v in x.items()))


def decode(raw):
    """Invalid transport yields the empty submission, including duplicate keys."""
    def distinct(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("duplicate key")
        return obj

    def number(token):
        if len(token) > 20 or not _int(int(token)):
            raise ValueError("out of range")
        return int(token)

    def reject(token):
        raise ValueError("integer literals only")

    if type(raw) is not bytes or len(raw) > MAX_BYTES:
        return {}
    try:
        x = json.loads(raw.decode("utf8"), object_pairs_hook=distinct,
                       parse_int=number, parse_float=reject, parse_constant=reject)
    except (ValueError, RecursionError):
        return {}
    return x if _record(x) else {}


def _vec(x, k):
    return type(x) is list and len(x) == k and all(map(_int, x))


def _rows(x, k, n=512):
    return type(x) is list and 1 <= len(x) <= n and all(_vec(r, k) for r in x)


def _language(a, record, d):
    key, F = record["answer"], record["terms"]
    checks = [a.get(s) == key[s] for s in ("anchor", "first")]
    lost = a.get("lost")
    def hit(b):
        return b in lost*2 or b[::-1] in lost*2
    checks.extend([_str(lost) and len(lost) == key["first"][0] and
                   set(lost) <= {"0", "1"} and not any(map(hit, d["blocks"])) and hit(d["add"]),
                   a.get("old") == key["old"]])
    for p in (2, 3):
        c, h = "c"+str(p), "h"+str(p)
        v = a.get(c)
        valid = (type(v) is list and 1 <= len(v) <= 100 and all(_int(t) and 0 <= t < p for t in v)
                 and all((F[i+len(v)]-sum(t*F[i+j] for j, t in enumerate(reversed(v)))) % p == 0
                         for i in range(100)))
        checks.extend([valid, valid and len(v) == len(key[c]) and a.get(h) == key[h]])
    return checks+[a.get(s) == key[s] for s in ("raw", "axes", "necklaces", "symmetric", "bracelets")]


def _trim(P):
    while P and P[-1] == 0:
        P.pop()
    return P


def _eval(P, x):
    y = 0
    for c in reversed(P):
        y = x*y+c
    return y


def _remainder(P, B):
    R = P[:]
    while len(R) >= len(B):
        k = len(R)-len(B)
        t = R[-1]/B[-1]
        for i, c in enumerate(B):
            R[k+i] -= t*c
        _trim(R)
    return R


def _variation(chain, x):
    signs = [v > 0 for p in chain if (v := _eval(p, x))]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def _nonnegative(poly, lo, hi):
    """Sign at the left and count roots of odd multiplicity in the interior."""
    P = _trim(list(map(Q, poly)))
    if not P:
        return True
    # Divide out nonnegative factors at the endpoints.
    for x, sign in ((lo, 1), (hi, -1)):
        while not _eval(P, x):
            q = [P[-1]]
            for c in reversed(P[1:-1]):
                q.append(c+x*q[-1])
            P = [sign*t for t in q[::-1]]
    if _eval(P, lo) < 0 or _eval(P, hi) < 0:
        return False
    odd_count, direction = 0, 1
    while len(P) > 1:
        chain = [P, [i*P[i] for i in range(1, len(P))]]
        while (r := _remainder(*chain[-2:])):
            chain.append([-x for x in r])
        # Distinct-root counts for P,gcd(P,P'),... alternate to count
        # odd-multiplicity roots once and even-multiplicity roots zero times.
        odd_count += direction*(_variation(chain, lo)-_variation(chain, hi))
        direction *= -1
        P = chain[-1]
    return odd_count == 0


def _fraction(x):
    if _vec(x, 2) and x[1] > 0:
        return Q(*x)
    return None


def _moments(d, z):
    return [Q(a+b*z, d["divisor"]) for a, b in d["corrected"]]


def _mixture(d, z, mix):
    if z is None or abs(z) > 1 or not _rows(mix, 4, 8):
        return None
    m = [Q(0)]*5
    H = Q(0)
    for x1, x2, w1, w2 in mix:
        if min(x2, w1, w2) <= 0:
            return None
        x, w = Q(x1, x2), Q(w1, w2)
        if not any(l <= x <= h for l, h in d["bands"]):
            return None
        if x >= d["bands"][1][0]:
            H += w
        for i in range(5):
            m[i] += w*x**i
    return H if m == _moments(d, z) else None


def _bound(d, c, low):
    if not _vec(c, 6) or c[5] <= 0:
        return None
    for indicator, (l, h) in enumerate(d["bands"]):
        f = c[:5]
        f[0] -= indicator*c[5]
        if not _nonnegative([-x for x in f] if low else f, l, h):
            return None
    return (min if low else max)(sum(q*v for q, v in zip(c[:5], _moments(d, z)))/c[5]
                                 for z in (-1, 1))


def _optical(a, record, d):
    key = record["answer"]
    def same(name):
        return _fraction(a.get(name)) == _fraction(key[name])
    q = a.get("poly") == key["poly"]
    checks = [a.get("variance") == key["variance"], q and same("old"), q and same("gap"),
              same("low"), same("high")]
    pairs = []
    for side in ("lo", "hi"):
        low = side == "lo"
        h = _mixture(d, _fraction(a.get("z"+side)), a.get("mix"+side))
        bound = _bound(d, a.get("d"+side), low)
        witness = h is not None and (h <= Q(9, 20) if low else h >= Q(11, 20))
        cert = bound is not None and (bound >= Q(39, 100) if low else bound <= Q(3, 5))
        pairs.append((witness, cert, witness and cert and h == bound == _fraction(a.get("low" if low else "high"))))
    for pair in zip(*pairs):
        checks.extend(pair)
    return checks


def _tray(a, record, d):
    key = record["answer"]
    n, moves = d["n"], d["moves"]
    start = sum(1 << (p+n*l) for l, ps in enumerate(d["prior"]) for p in ps)
    goal = sum(1 << (i*n) for i in range(4))
    limit = 1 << (4*n)

    def branches(B, j):
        masks = [0, 0]
        while B:
            bit = B & -B
            B -= bit
            u, p = divmod(bit.bit_length()-1, n)
            q = (p+moves[j][1+u % 2]) % n
            target = 1 << (u*n+q)
            masks[d["marks"][q]] |= target
            if u < 2 and q == d["spot"]:
                masks[0] |= target << (2*n)
        return [x for x in masks if x]

    def valid(rows, maximum):
        return (_rows(rows, 2) and len(dict(rows)) == len(rows) and
                all(0 < B < limit and B & ~goal and 0 <= v <= maximum for B, v in rows))

    def policy_cost(rows):
        if not valid(rows, len(moves)-1):
            return None
        actions = dict(rows)
        reached = {}

        def visit(B, b):
            if b < 0:
                return 23
            if not B & ~goal:
                return 0
            if B not in actions:
                return 23
            if B in reached:
                return reached[B]
            reached[B] = 23
            j = actions[B]
            c = moves[j][0]
            reached[B] = c+max(visit(C, b-c) for C in branches(B, j))
            return reached[B]

        bill = visit(start, 22)
        return bill if bill <= 22 and len(reached) == len(rows) else None

    def refutes(rows, lower):
        if not (_int(lower) and 16 <= lower <= key["bill"] and valid(rows, 100)):
            return False
        costs = dict(rows)
        return (costs.get(start, -1) >= lower-1 and
                all(move[0] > b or any(costs.get(C, -1) >= b-move[0] for C in branches(B, j))
                    for B, b in rows for j, move in enumerate(moves)))

    bill = policy_cost(a.get("policy"))
    cost = bill is not None and bill == a.get("bill")
    lower = a.get("lower")
    proof = refutes(a.get("refute"), lower)
    checks = [a.get(k) == key[k] for k in ("full", "stock", "original", "exposed")]
    return checks+[a.get("failure") in record["failures"], a.get("opening") == key["opening"],
                   bill is not None, cost, cost and bill == key["bill"],
                   proof, proof and lower == key["bill"]]


def grade(task, answer):
    _check_id(task)
    record = TRUTH[task]
    if (not _record(answer) or not answer.keys() <= record["answer"].keys() or
            len(json.dumps(answer, separators=(",", ":"))) > MAX_BYTES):
        answer = {}
    fn = {"R04": _language, "R05": _optical, "R06": _tray}[task]
    results = fn(answer, record, _input(task))
    weights = WEIGHTS[task]
    if sum(weights) != 100 or len(weights) != len(results) or any(type(ok) is not bool for ok in results):
        raise RuntimeError("bad rubric")
    checks = {f"s{i:02}": ok for i, ok in enumerate(results, 1)}
    points = sum(w for w, ok in zip(weights, results) if ok)
    return dict(score=points/100, complete=all(results), checks=checks)


def main(argv):
    if argv == ["ids"]:
        print(json.dumps(ids()))
    elif len(argv) == 2 and argv[0] == "packet":
        sys.stdout.buffer.write(packet(argv[1]).encode("utf8"))
    elif len(argv) == 2 and argv[0] == "grade":
        answer = decode(sys.stdin.buffer.read(MAX_BYTES+1))
        print(json.dumps(grade(argv[1], answer), sort_keys=True))
    else:
        raise SystemExit("usage: tasks.py ids | (packet|grade) TASK")


if __name__ == "__main__":
    main(sys.argv[1:])
