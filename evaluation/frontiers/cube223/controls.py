"""Finite arithmetic and graph controls for the corner reductions.

The advertised finite forest bounds are treated as hypotheses here. This
does not replace the C++ proofs of those bounds.
"""
# Orland et al., arXiv:2607.15270v3, Appendix E, as supplied in cube/controls.py.
WORD = (
    "0120314506210650263143210350236210623607406326012632064830263153"
    "2631203623402362016236075063260126320652362013412013261021562102"
    "630210674601206320126048162013512013261021462102630210675601206"
)


def require(test, why):
    if not test:
        raise ValueError(why)


def forest(vertices, n):
    left = set(vertices)
    parts, freq = [], [0] * n
    while left:
        stack, count, incidence = [left.pop()], 0, 0
        while stack:
            x = stack.pop()
            count += 1
            degree = 0
            for i in range(n):
                y = x ^ (1 << i)
                if y not in vertices:
                    continue
                degree += 1
                incidence += 1
                if x < y:
                    freq[i] += 1
                if y in left:
                    left.remove(y)
                    stack.append(y)
            require(degree <= 2, "degree")
        require(incidence == 2 * (count - 1), "cycle")
        parts.append(count)
    return freq, sorted(parts)


def controls():
    p = [0]
    for c in WORD:
        y = p[-1] ^ (1 << int(c))
        require(y not in p and all((x ^ y).bit_count() > 1 for x in p[:-1]), "bad path")
        p.append(y)
    require(len(p) == 192, "record size")
    largest = tests = 0
    for m in range(1, len(p)):
        total_tiny = 0
        for i in range(9):
            k = WORD[:m].count(str(i))
            for side in (0, 1):
                layer = {x for x in p[:m + 1] if (x >> i) & 1 == side}
                freq, parts = forest(layer, 9)
                endpoints = int(p[0] in layer) + int(p[m] in layer)
                require(2 * sum(freq) + k == 2 * len(layer) - endpoints, "incidence")
                tiny = sum(c <= 2 for c in parts)
                require(tiny <= endpoints, "tiny quota")
                total_tiny += tiny
                tests += 1
        if m >= 3:
            require(total_tiny <= 4, "global tiny quota")
            largest = max(largest, total_tiny)
    require(largest == 4, "global quota not sharp on control")
    print("Path prefixes checked", tests, "layer counts. Maximum total small components", largest)
    x = 7595436866968903830
    y = 10850739854311461225
    fixtures = [
        (x, y, y, x, 112, 90, 0),
        (y, 7595436866968905878, x, y, 113, 91, 0),
        (16436761914238886916, 2009982142156315620, 2009946957783179288, 16436761931553227795, 113, 88, 1),
        (16436761931553185794, 2009982142156315620, 2009946923423442968, 16436761931553227795, 113, 85, 1),
        (3333105299317558064, 10492347004698775588, 10492382184775901387, 7944772647455005700, 100, 95, 2),
    ]
    for a, b, c, d, v, e, t in fixtures:
        bits = a | (b << 64) | (c << 128) | (d << 192)
        used, lengths = forest({i for i in range(256) if bits >> i & 1}, 8)
        require(sum(lengths) == v and sum(used) == e, "fixture sizes")
        require(min(used) == used[-1] == t and sum(n <= 2 for n in lengths) <= 2, "fixture split")
        print("Forest control", v, e, "directions", *used, "shortest component", min(lengths))


def reduction(m, lower, kmax):
    # Test the numerical implications of the forest caps and what changes
    # if the newly needed cap is relaxed by one.
    tight = []
    for v in range(lower, 129):
        cap = min(101, v - 14)
        for k in range(kmax + 1):
            for p in range(3):
                twice = 2 * v - k - p
                if twice % 2:
                    continue
                f = twice // 2
                require(f > cap, "upper bound permits the prefix")
                if v == lower and f == cap + 1:
                    tight.append((v, k, p, f))
    require(tight, "one extra edge did not change the arithmetic")
    print("Prefix edges", m, "possible (v,k,p,f) with one extra edge", tight)


def construction():
    """A counterexample to lowering the layer size while keeping the same local cap."""
    p = [2,6,4,12,13,9,1,17,21,23,31,27,26,24]
    q = [x ^ 1 ^ (6 if ((x >> 1) ^ (x >> 2)) & 1 else 0) for x in p]
    require(set(p).isdisjoint(q), "The two paths must be disjoint")
    layer = {8*x+r for r in range(8) for x in (p if r.bit_count()%2 == 0 else q)}
    for active, expected in ((layer,[14]*8), (layer-{192},[13]+[14]*7)):
        uses, sizes = forest(active,8)
        require(sizes==expected and sum(uses)==len(active)-8, "Incorrect product")
        print("Local example", len(active), "vertices", sum(uses), "edges", sizes)
    bits = sum(1 << x for x in layer)
    expected = [10838359358483032470,115902218922390,7608384069219805590,7608434193246819945]
    require(bits==sum(w << (64*i) for i,w in enumerate(expected)), "Mismatch to search witness")


def packet():
    from hashlib import sha256
    import json
    from pathlib import Path
    here = Path(__file__).resolve().parent
    def locate(p):
        if p==".validation/verify113.md":
            return here/"review/assignment.md"
        if p.startswith(".validation/bound224/"):
            return here/Path(p).name
        return here.parents[2]/p
    members=json.loads((here/"review/manifest.log").read_bytes())["files"]
    require(len(members)==9, "Missing packet item")
    for item in members:
        require(sha256(locate(item["path"]).read_bytes()).hexdigest()==item["sha256"],
                "Changed proof or premise "+item["path"])
    print("Reviewed packet digests agree")


if __name__ == "__main__":
    packet()
    controls()
    reduction(224,113,24)
    construction()
