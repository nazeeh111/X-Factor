"""Exact evaluators. All state, including any memo tables, is local to a call."""
from functools import lru_cache
from itertools import combinations


def _tree(n, edges):
    # Component labels after each edge of an (n-1)-edge candidate.
    labels = list(range(n))
    for x, y in edges:
        a, b = labels[x], labels[y]
        if a == b:
            return False
        labels = [a if z == b else z for z in labels]
    return True


def _primitive(group, forest):
    n = group["vertices"]
    extra = ((0, n - 1),) if forest else ()
    return sum(_tree(n, sub + extra)
               for sub in combinations(group["edges"], n - 1 - len(extra)))


def _host(group, signatures):
    n, m = group["vertices"], group["size"]
    best = 0
    for edges in combinations(group["allowed"], m):
        deg = [0] * n
        for i, j in edges:
            deg[i] += 1
            deg[j] += 1
        if min(deg) < group["minimum"] or max(deg) > group["maximum"]:
            continue
        # The bit in position i indexes a tree, one bitset per edge.
        seen = [0] * m
        count = 0
        for sub in combinations(range(m), n - 1):
            if _tree(n, (edges[k] for k in sub)):
                flag = 1 << count
                for k in sub:
                    seen[k] |= flag
                count += 1
        if not count:
            continue
        if signatures is None:
            best = max(best, count)
            continue
        tp, fp, tq, fq = signatures
        for i, e in enumerate(edges):
            for j, f in enumerate(edges):
                if e[0] in f or e[1] in f:
                    continue
                a = (seen[i] & seen[j]).bit_count()
                b = seen[i].bit_count() - a
                c = seen[j].bit_count() - a
                d = count - a - b - c
                score = a * tp * tq + b * tp * fq + c * fp * tq + d * fp * fq
                best = max(best, score)
    return best


def _math(node, g, p):
    if node in ("vke", "txr", "vdb", "okp"):
        return _primitive(g, False)
    if node in ("sgu", "cwm", "jay", "nlc"):
        return _primitive(g, True)
    if node == "gmx":
        return p["vke"] * p["jay"] + p["sgu"] * p["vdb"]
    if node == "frd":
        return p["sgu"] * p["jay"]
    if node == "bci":
        return p["txr"] * p["nlc"] + p["cwm"] * p["okp"]
    if node == "yvb":
        return p["cwm"] * p["nlc"]
    if node == "dqp":
        return p["gmx"] * p["bci"]
    if node == "hzu":
        return p["gmx"] * p["yvb"] + p["frd"] * p["bci"]
    if node == "oom":
        return p["bci"] * p["jay"] + p["yvb"] * p["vdb"]
    if node == "exl":
        return p["yvb"] * p["jay"]
    if node == "ijn":
        return p["gmx"] * p["oom"]
    if node == "rkq":
        return p["gmx"] * p["exl"] + p["frd"] * p["oom"]
    if node == "lwb":
        return _host(g, None)
    if node == "eps":
        return _host(g, (p["dqp"], p["hzu"], p["ijn"], p["rkq"]))
    raise KeyError(node)


def _rates(g):
    q = g["bin"]
    feasible = []
    for x in range(g["low"], g["high"] + 1):
        for b in range(g["pedestal"] + 1):
            if all((t * f * x + 1000 * b) // (1000 * q) == code
                   for t, f, code in g["rows"]):
                feasible.append(x)
                break
    return feasible


def _schedule(g, lo, hi, dead, size=None, uniform=False):
    starts = g["starts"]
    best_count = best_live = best_score = 0

    def visit(i, ready, n, live, first, second, common):
        nonlocal best_count, best_live, best_score
        if size is not None and n + len(starts) - i < size:
            return
        if i == len(starts) or n == size:
            if size is None:
                best_count = max(best_count, n)
            elif n == size:
                best_live = max(best_live, live)
                best_score = max(best_score, live * second - first * first)
            return
        visit(i + 1, ready, n, live, first, second, common)
        start = starts[i]
        if start < ready:
            return
        upper = min(hi, g["end"] - start - dead)
        for t in range(lo, upper + 1):
            if uniform and common and t != common:
                continue
            stamp = 2 * start + t
            visit(i + 1, start + t + dead, n + 1, live + t,
                  first + t * stamp, second + t * stamp * stamp, t)

    visit(0, 0, 0, 0, 0, 0, 0)
    return best_count, best_live, best_score


def _science(node, g, p):
    if node in ("nxe", "arw"):
        return min(_rates(g))
    if node in ("peb", "sjh"):
        return max(_rates(g))
    if node in ("imu", "uqx"):
        return len(_rates(g))
    if node == "gzk":
        return (g["late"] - g["early"]) // (g["stop"] - g["start"])
    if node == "xfa":
        return sum(r * r for r in g["residuals"]) // len(g["residuals"])
    if node == "vri":
        return (g["pixels"] * g["bits"] + g["speed"] - 1) // g["speed"]
    if node == "keg":
        return p["imu"] * p["uqx"]
    if node in ("nes", "qzj"):
        a, b = g["response"][int(node == "qzj")]
        return a * p["nxe"] + b * p["arw"]
    if node in ("ohm", "mbr"):
        a, b = g["response"][int(node == "mbr")]
        return a * p["peb"] + b * p["sjh"] + 1000 * p["gzk"]
    if node == "uld":
        s = min(p["nes"], p["qzj"])
        t = 1
        while (s * t) ** 2 < g["snr"] ** 2 * (
                1000 * (s + 1000 * p["gzk"]) * t + 1000000 * p["xfa"]):
            t += 1
        return t
    if node == "ivn":
        return 1000 * g["ceiling"] // max(p["ohm"], p["mbr"])
    if node == "jck":
        return _schedule(g, p["uld"], p["ivn"], p["vri"])[0]
    if node in ("rrs", "fde", "pva"):
        result = _schedule(g, p["uld"], p["ivn"], p["vri"], p["jck"],
                           uniform=node == "fde")
        return result[1 if node == "rrs" else 2]
    raise KeyError(node)


def _ceil_div(n, d):
    return (n + d - 1) // d


def _cut(g, aw, ah, bw, bh, mode):
    # Adding one grid cell to each dimension absorbs a separator at a split.
    w, h = g["width"] + 1, g["height"] + 1
    a, b, c, d = aw + 1, ah + 1, bw + 1, bh + 1

    if mode in ("wta", "spu"):
        if mode == "spu":
            w, h, a, b, c, d = h, w, b, a, d, c
        return max(min(i * (h // b), ((w - i * a) // c) * (h // d))
                   for i in range(w // a + 1))

    @lru_cache(None)
    def frontier(x, y):
        candidates = {(0, 0)}
        if a <= x and b <= y:
            candidates.add((1, 0))
        if c <= x and d <= y:
            candidates.add((0, 1))
        for i in range(2, x // 2 + 1):
            candidates.update((u + r, v + s) for u, v in frontier(i, y)
                              for r, s in frontier(x - i, y))
        for j in range(2, y // 2 + 1):
            candidates.update((u + r, v + s) for u, v in frontier(x, j)
                              for r, s in frontier(x, y - j))
        kept = []
        for pair in sorted(candidates, reverse=True):
            if not kept or pair[1] > kept[-1][1]:
                kept.append(pair)
        return kept

    return max(min(pair) for pair in frontier(w, h))


def _engineering(node, g, p):
    if node in ("jvt", "dwn"):
        return max(g["widths"]) + g["margin"]
    if node in ("xuz", "efr"):
        return max(g["heights"]) + g["margin"]
    if node in ("lab", "pij"):
        return g["leaves"] * g["caliper"] + g["glue"]
    if node == "qvp":
        return min(g["along"])
    if node == "wge":
        return min(g["across"])
    if node == "vhw":
        return g["span"] // g["intervals"]
    if node in ("bdo", "vsy"):
        width, spine = ("jvt", "lab") if node == "bdo" else ("dwn", "pij")
        return _ceil_div(2000 * (p[width] + g["flap"]) + p[spine],
                         p["vhw"] * p["qvp"])
    if node in ("krc", "tji"):
        height = "xuz" if node == "krc" else "efr"
        return _ceil_div(1000 * (p[height] + 2 * g["turn"]),
                         p["vhw"] * p["wge"])
    if node == "rhn":
        return p["bdo"] * p["krc"]
    if node == "pcq":
        return p["vsy"] * p["tji"]
    if node == "lkb":
        return p["rhn"] + p["pcq"]
    if node == "mwl":
        return g["width"] * g["height"] // p["lkb"]
    if node in ("wta", "spu", "uyx"):
        return _cut(g, p["bdo"], p["krc"], p["vsy"], p["tji"], node)
    raise KeyError(node)


def answer(field, node_id, group, parents):
    """Compute one exact integer from just its group and its named parents."""
    solve = {"math": _math, "science": _science, "engineering": _engineering}
    return solve[field](node_id, group, parents)
