"""Local deterministic checks. Run with python3 -IBS controls.py."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import hashlib
import json
import re
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
import oracle

# Normalize the descriptive titles, never the opaque run ids.
SHEETS = {"amber": (1, 2, 5, 7, 8), "cyan": (8, 7, 4, 2, 1), "rose": (6, 3, 2, 5, 7)}
OPTIONS = {
    "lattice": ("cap ruling", "lower", "higher"),
    "optics": ("lamp preset", "daylight", "tungsten"),
    "coating": ("coupon face", "matte", "glossy"),
    "script": ("unclear sign", "consonant", "vowel"),
}


def normalize(profile):
    if profile[0] != "optics":
        return profile
    colors = {v: k for k, v in SHEETS.items()}
    return ("optics",) + tuple(colors[vector] for vector in profile[1:])


def independent(family, mark, raw):
    """Recompute both the certificate and the quantities without oracle algorithms."""
    kind = family[0]
    if kind == "lattice":
        _, b, t = family
        assert type(raw) is int and raw > 0
        I = B = 0
        for y in range(raw+1):
            left, right = mark*y, b*(raw-y) + (mark+t)*y
            for x in range(min(mark, 0), max(b, mark+t)+1):
                lifted = raw*x
                if left <= lifted <= right:
                    if y in (0, raw) or lifted in (left, right):
                        B += 1
                    else:
                        I += 1
        return B, dict(B=B, I=I)
    if kind == "optics":
        assert len(raw) == 5 and all(type(x) is int and x > 0 for x in raw)
        weights = [prod(SHEETS[sheet][i] for sheet in family[1:]) for i in range(5)]
        numerators = [raw[i]*weights[i] for i in range(5)]
        high = max(numerators)
        assert numerators.count(high) == 1
        peak = min(440+50*i for i, value in enumerate(numerators) if value == high)
        return peak, dict(peak=peak, P=F(sum(numerators), 8**(len(family)-1)))
    if kind == "coating":
        assert len(raw) == 25 and all(type(x) is int and x > 3 for x in raw)
        _, height, width, frame = family
        assert not frame or (height == width == 3)
        prefix = [[0]*6 for _ in range(6)]
        for row in range(5):
            for col in range(5):
                prefix[row+1][col+1] = (raw[5*row+col] + prefix[row+1][col]
                                        + prefix[row][col+1] - prefix[row][col])
        scores = {}
        for r, c in product(range(6-height), range(6-width)):
            total = (prefix[r+height][c+width] - prefix[r][c+width]
                     - prefix[r+height][c] + prefix[r][c])
            if frame:
                total -= raw[5*(r+1)+c+1]
            scores[r+1, c+1] = total
        best = max(scores.values())
        tops = [cell for cell, value in scores.items() if value == best]
        assert len(tops) == 1
        r, c = min(tops)
        return 5*(r-1)+c, dict(M=F(best, height*width-int(frame)), row=r, col=c)
    assert kind == "script" and set(raw) == {"C", "V"}
    # Explicitly enumerate legal cut sequences from the opposite end to the oracle DP.
    frontier = [(0, 0)]
    count, low = 0, len(raw)
    while frontier:
        start, pieces = frontier.pop()
        if start == len(raw):
            count += 1
            low = min(low, pieces)
        else:
            for stop in range(start+1, min(start+3, len(raw))+1):
                if stop == start+1 or raw[start:stop] in family[1:]:
                    frontier.append((stop, pieces+1))
    return low, dict(N=count, K=low)


def selected(family, choice, readings):
    assert len(readings) == (2 if choice else 1)
    if choice:
        _, first, second = OPTIONS[family[0]]
        assert choice in (first, second) and readings[0] != readings[1]
        if family[0] == "lattice":
            assert readings[0] < readings[1]
        if family[0] == "script":
            assert len(readings[0]) == len(readings[1])
            assert [(a, b) for a, b in zip(*readings) if a != b] == [("C", "V")]
        return readings[int(choice == second)]
    return readings[0]


def distance(family, cert, target):
    if family[0] == "coating":
        r1, c1 = divmod(cert-1, 5)
        r2, c2 = divmod(target-1, 5)
        return abs(r1-r2) + abs(c1-c2)
    return abs(cert-target)


def compute(rule, data, keys):
    """Formulas on the exposed quantities only, in semantic order."""
    def column(field):
        return [v[field] for v in data]
    x = data[0]
    if rule == "error":
        return sum(column("gap"))
    if rule == "closed":
        return x["B"]+x["I"]
    if rule == "double":
        return 4*x["I"]+x["B"]-3
    if rule == "reflect":
        return x["B"]-4
    if rule == "inside":
        return sum(column("I"))
    if rule == "join":
        return sum(column("I"))+sum(column("B"))-10
    if rule == "noncorner":
        return sum(column("I"))+sum(column("B"))-4*len(data)
    if rule == "area":
        return F(2*sum(column("I"))+sum(column("B")), 2)-len(data)
    if rule == "share":
        return F(x["I"], sum(column("I")))
    if rule == "energy":
        return 8*x["P"]
    if rule == "cover":
        return F(3, 4)*x["P"]
    if rule == "power":
        return sum(column("P"))
    if rule == "contrast":
        return max(column("P"))-min(column("P"))
    if rule == "exposure":
        return 4*x["P"]+7*data[1]["P"]
    if rule == "mean_light":
        return sum(column("P"))/len(data)
    if rule == "light_share":
        return x["P"]/sum(column("P"))
    if rule == "peak":
        return sum(v["peak"]*v["P"] for v in data)/sum(column("P"))
    def size(key):
        _, h, w, skip = key[0]
        return h*w-int(skip)
    if rule == "volume":
        return size(keys[0])*x["M"]/500
    if rule == "polish":
        return x["M"]-3
    if rule == "mean_difference":
        return max(column("M"))-min(column("M"))
    if rule == "pool":
        return sum(size(k)*d["M"] for k, d in zip(keys, data))/sum(map(size, keys))
    if rule == "bond":
        return sum(column("M"))
    if rule == "travel":
        return sum(column("row"))+sum(column("col"))-2*len(data)
    if rule == "long":
        return x["N"]-1
    if rule == "pairs":
        return x["N"]**2-x["N"]
    if rule == "joint":
        return prod(column("N"))
    if rule == "shortest":
        return sum(column("K"))
    if rule == "each_long":
        return prod(k-1 for k in column("N"))
    if rule == "pick":
        return sum(column("N"))
    if rule == "any_long":
        return prod(column("N"))-1
    raise AssertionError(rule)


PLAN = {
    'a3zo2g2jln': ('power', ((('optics', 'amber'), 1, 'daylight'), (('optics', 'cyan', 'rose'), 1, 'tungsten'))),
    'a8lmmhqufz': ('closed', ((('lattice', 9, 5), -2, 'lower'),)),
    'au0tfv6h2l': ('energy', ((('optics', 'amber', 'rose'), 2, ''),)),
    'azzlpczd8y': ('error', ((('coating', 2, 3, False), 35, ''), (('coating', 3, 2, False), 30, ''))),
    'c3mxndtfi5': ('polish', ((('coating', 2, 2, False), 25, ''),)),
    'ci3lq191bc': ('mean_light', ((('optics', 'amber', 'cyan'), 3, ''), (('optics', 'cyan'), 3, 'daylight'), (('optics', 'cyan', 'rose'), 3, ''))),
    'dcik0mjojx': ('polish', ((('coating', 3, 3, False), 40, ''),)),
    'dcsujiau8q': ('peak', ((('optics', 'amber'), 4, 'tungsten'), (('optics', 'amber', 'cyan'), 5, ''), (('optics', 'cyan', 'rose'), 5, 'daylight'))),
    'eh285td5qg': ('mean_difference', ((('coating', 2, 3, False), 25, 'matte'), (('coating', 3, 2, False), 25, ''))),
    'em6t4xkw0v': ('power', ((('optics', 'amber'), 2, ''), (('optics', 'amber', 'cyan'), 2, 'daylight'), (('optics', 'cyan', 'rose'), 2, ''))),
    'enlp2tcfr7': ('inside', ((('lattice', 11, 5), 3, 'higher'), (('lattice', 11, 7), 3, ''))),
    'fp28z46443': ('reflect', ((('lattice', 11, 5), -3, ''),)),
    'gukfmksm14': ('error', ((('script', 'CV', 'CVC'), 'handle', ''), (('script', 'CV', 'VCV'), 'belly', ''))),
    'gwxxu0do11': ('share', ((('lattice', 9, 7), 3, 'lower'), (('lattice', 11, 5), 3, 'lower'), (('lattice', 11, 7), 3, ''))),
    'gxj1rbyo2r': ('pool', ((('coating', 2, 3, False), 25, 'matte'), (('coating', 3, 2, False), 25, ''), (('coating', 3, 3, False), 25, 'matte'))),
    'h9fj23hcuk': ('double', ((('lattice', 11, 7), 1, 'higher'),)),
    'i1wzqm6f50': ('volume', ((('coating', 2, 3, False), 20, ''),)),
    'ijw8yar63y': ('area', ((('lattice', 9, 5), -3, ''), (('lattice', 11, 5), -3, ''), (('lattice', 11, 7), -3, ''))),
    'im0g8rukdj': ('any_long', ((('script', 'CV', 'VCV'), 'handle', 'consonant'), (('script', 'VC', 'CVC'), 'neck', ''), (('script', 'VC', 'VCV'), 'handle', 'vowel'))),
    'jalwrs326o': ('noncorner', ((('lattice', 9, 5), -2, 'lower'), (('lattice', 9, 7), -2, ''), (('lattice', 11, 5), -2, 'higher'))),
    'kemtdxsxm4': ('error', ((('lattice', 9, 5), 3, ''), (('lattice', 9, 7), 2, ''))),
    'khdvmc9aov': ('pool', ((('coating', 3, 2, False), 35, ''), (('coating', 3, 3, False), 40, ''), (('coating', 3, 3, True), 35, 'glossy'))),
    'kp6gf5ouw0': ('joint', ((('script', 'VC', 'CVC'), 'shoulder', ''), (('script', 'CV', 'VCV'), 'shoulder', ''))),
    'lcmkrdqnu8': ('mean_difference', ((('coating', 3, 3, False), 40, ''), (('coating', 3, 3, True), 40, 'matte'))),
    'lr7w09zmti': ('joint', ((('script', 'CV', 'CVC'), 'belly', 'vowel'), (('script', 'VC', 'CVC'), 'belly', 'vowel'))),
    'ltq21m3qa9': ('polish', ((('coating', 3, 3, True), 35, 'glossy'),)),
    'm2ds13n51s': ('joint', ((('script', 'CV', 'CVC'), 'base', ''), (('script', 'CV', 'VCV'), 'base', ''), (('script', 'VC', 'CVC'), 'base', 'vowel'))),
    'mfgeoqi8qc': ('cover', ((('optics', 'cyan'), 4, ''),)),
    'ntorez81en': ('pairs', ((('script', 'VC', 'CVC'), 'shoulder', ''),)),
    'nvbdg3u0k7': ('volume', ((('coating', 3, 2, False), 20, 'glossy'),)),
    'nzehu5betn': ('pairs', ((('script', 'VC', 'VCV'), 'base', ''),)),
    'oqblnod5lf': ('long', ((('script', 'CV', 'CVC'), 'belly', 'vowel'),)),
    'p86dkl22l1': ('joint', ((('script', 'VC', 'CVC'), 'base', 'vowel'), (('script', 'VC', 'VCV'), 'base', ''))),
    'pezby683bu': ('inside', ((('lattice', 11, 5), 2, ''), (('lattice', 11, 7), 2, ''))),
    'pitd1tz1qt': ('closed', ((('lattice', 9, 7), 2, ''),)),
    'psz2780aa4': ('cover', ((('optics', 'amber'), 4, 'tungsten'),)),
    'px5a0x7edh': ('error', ((('optics', 'cyan'), 5, ''), (('optics', 'amber'), 6, ''))),
    'qgnj8r8tzp': ('cover', ((('optics', 'cyan'), 5, ''),)),
    'ren7pq9o0z': ('bond', ((('coating', 2, 3, False), 20, ''), (('coating', 3, 2, False), 20, 'glossy'), (('coating', 3, 3, True), 20, ''))),
    'rwurev3z5g': ('power', ((('optics', 'amber'), 5, ''), (('optics', 'cyan', 'rose'), 5, 'daylight'))),
    's52pwx9arc': ('closed', ((('lattice', 11, 9), -1, ''),)),
    's76o5mndtn': ('each_long', ((('script', 'CV', 'CVC'), 'shoulder', 'consonant'), (('script', 'CV', 'VCV'), 'shoulder', ''), (('script', 'VC', 'CVC'), 'shoulder', ''))),
    'sgcskcfqqw': ('noncorner', ((('lattice', 9, 5), 1, ''), (('lattice', 9, 7), 1, ''), (('lattice', 11, 7), 1, 'higher'))),
    'souct1uprp': ('power', ((('optics', 'amber'), 2, ''), (('optics', 'amber', 'cyan'), 2, 'tungsten'), (('optics', 'cyan', 'rose'), 2, ''))),
    't7ihe6dp5a': ('join', ((('lattice', 9, 5), -1, ''), (('lattice', 9, 7), -1, 'higher'))),
    't9scby2wp2': ('inside', ((('lattice', 11, 5), -2, 'higher'), (('lattice', 11, 5), -3, ''), (('lattice', 11, 7), -2, ''))),
    'ul8o878al5': ('inside', ((('lattice', 11, 5), -3, ''), (('lattice', 11, 7), -3, ''))),
    'uvvwlyjfar': ('light_share', ((('optics', 'amber'), 1, 'daylight'), (('optics', 'cyan'), 1, ''), (('optics', 'amber', 'cyan'), 1, ''))),
    'ux7jeto20q': ('mean_difference', ((('coating', 2, 3, False), 40, ''), (('coating', 3, 2, False), 40, ''))),
    'vgtpeduqdc': ('energy', ((('optics', 'cyan', 'rose'), 5, 'daylight'),)),
    'vnqhlrjo0n': ('pick', ((('script', 'CV', 'CVC'), 'base', ''), (('script', 'VC', 'CVC'), 'base', 'vowel'), (('script', 'VC', 'VCV'), 'base', ''))),
    'vp9cynbipo': ('contrast', ((('optics', 'amber'), 3, ''), (('optics', 'amber', 'cyan'), 3, ''))),
    'wbk53wd10m': ('closed', ((('lattice', 9, 5), -3, ''),)),
    'wlrsfmw4cj': ('shortest', ((('script', 'CV', 'CVC'), 'belly', 'vowel'), (('script', 'VC', 'CVC'), 'belly', 'consonant'), (('script', 'VC', 'VCV'), 'neck', ''))),
    'xf81olkw2j': ('pairs', ((('script', 'CV', 'VC'), 'neck', ''),)),
    'xjvj78y4ru': ('pool', ((('coating', 3, 2, False), 45, 'matte'), (('coating', 3, 3, False), 45, ''))),
    'xtb6r54klq': ('volume', ((('coating', 2, 3, False), 35, ''),)),
    'xuau7jwo3y': ('shortest', ((('script', 'CV', 'CVC'), 'rim', ''), (('script', 'VC', 'VCV'), 'rim', 'consonant'))),
    'ych0cqoz1z': ('long', ((('script', 'CV', 'VCV'), 'rim', 'vowel'),)),
    'ynumdffi6t': ('long', ((('script', 'CV', 'VCV'), 'belly', ''),)),
    'zbfsosrxrm': ('exposure', ((('optics', 'amber', 'cyan'), 6, 'daylight'), (('optics', 'cyan'), 6, 'tungsten'))),
    'zo7edccfmt': ('pool', ((('coating', 2, 3, False), 30, ''), (('coating', 3, 3, False), 30, 'matte'), (('coating', 3, 3, True), 30, ''))),
    'zp4x1k9vs7': ('travel', ((('coating', 2, 3, False), 25, 'matte'), (('coating', 3, 2, False), 25, ''), (('coating', 3, 3, False), 25, 'glossy'))),
    'zyusrufwgk': ('energy', ((('optics', 'amber', 'cyan'), 3, ''),)),
}

WITNESSES = {
    'au0tfv6h2l': (0, (((11, 17, 9, 9, 12),), ((12, 18, 10, 10, 13),)), ('1245/8', '679/4')),
    'c3mxndtfi5': (0, (((20, 21, 28, 19, 29, 22, 24, 24, 28, 21, 25, 27, 19, 20, 25, 21, 26, 27, 19, 22, 27, 28, 22, 25, 26),), ((21, 22, 29, 20, 30, 23, 25, 25, 29, 22, 26, 28, 20, 21, 26, 22, 27, 28, 20, 23, 28, 29, 23, 26, 27),)), ('91/4', '95/4')),
    'em6t4xkw0v': (1, (((12, 7, 9, 13, 5), (9, 6, 15, 10, 17)), ((13, 8, 10, 14, 6), (9, 6, 15, 10, 17))), ('3513/64', '3577/64')),
    'enlp2tcfr7': (0, ((9, 11), (9, 14)), ('170', '194')),
    'gxj1rbyo2r': (2, (((19, 22, 29, 29, 31, 19, 19, 31, 27, 31, 24, 23, 31, 31, 19, 26, 26, 24, 29, 28, 20, 21, 25, 22, 23), (19, 24, 19, 20, 30, 26, 24, 25, 21, 23, 31, 19, 20, 22, 24, 30, 22, 25, 22, 22, 29, 24, 21, 30, 23)), ((20, 23, 30, 30, 32, 20, 20, 32, 28, 32, 25, 24, 32, 32, 20, 27, 27, 25, 30, 29, 21, 22, 26, 23, 24), (19, 24, 19, 20, 30, 26, 24, 25, 21, 23, 31, 19, 20, 22, 24, 30, 22, 25, 22, 22, 29, 24, 21, 30, 23))), ('584/21', '593/21')),
    'lr7w09zmti': (1, (('CCVCVVVVCVVVCCC', 'CCVCVVVVCVVVCVC'), ('CCVCVVVVCVVVVCC', 'CCVCVVVVCVVVVVC')), ('360', '144')),
    'm2ds13n51s': (1, (('CVCV',), ('CVVC',)), ('600', '240')),
    'pitd1tz1qt': (0, ((10,), (11,)), ('95', '103')),
    'qgnj8r8tzp': (0, (((16, 19, 19, 12, 9),), ((16, 20, 19, 12, 9),)), ('555/16', '1131/32')),
    'rwurev3z5g': (0, (((4, 8, 12, 18, 10),), ((4, 8, 12, 18, 12),)), ('3745/64', '3873/64')),
    's52pwx9arc': (0, ((8,), (11,)), ('92', '122')),
    't9scby2wp2': (2, ((8,), (10,)), ('228', '246')),
    'ux7jeto20q': (1, (((43, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40),), ((44, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40),)), ('3/2', '4/3')),
    'xf81olkw2j': (0, (('CCCVCCVCCVVCV',), ('CCCCCCVVVV',)), ('2862', '2')),
    'xtb6r54klq': (0, (((39, 40, 38, 37, 30, 32, 31, 35, 38, 29, 30, 32, 32, 37, 38, 30, 30, 34, 40, 37, 33, 37, 35, 32, 32),), ((39, 41, 38, 37, 30, 32, 31, 35, 38, 29, 30, 32, 32, 37, 38, 30, 30, 34, 40, 37, 33, 37, 35, 32, 32),)), ('219/500', '11/25')),
    'ynumdffi6t': (0, (('CVVVCVCCVVVCCVC',), ('VVCVCVCCVVVCCVC',)), ('23', '27')),
}


def geometry_text(title):
    foot = int(re.search(r"foot (\d+)|(\d+)-unit foot", title).group(1) or
               re.search(r"(\d+)-unit foot", title).group(1))
    cap = int(re.search(r"cap (\d+)|(\d+)-unit cap", title).group(1) or
              re.search(r"(\d+)-unit cap", title).group(1))
    return ("lattice", foot, cap)


def visible(title, assessment):
    """Read only the permitted view. Return a semantic lookup key and exposed numbers."""
    failed = assessment["status"] == "unresolved"
    text = assessment["detail" if failed else "verified_claim"]

    def digits(pattern):
        return int(re.search(pattern, text).group(1))

    if "foot" in title:
        family = geometry_text(title)
        if "signed offset" in text:
            mark = digits(r"offset of ([+-]\d+)")
        else:
            match = re.search(r"cap starts (\d+) steps? (left|right)", text)
            mark = int(match[1]) * (-1 if match[2] == "left" else 1)
        if failed:
            data = dict(gap=digits(r"by (\d+) lattice"))
        elif "rim contains" in text:
            data = dict(B=digits(r"rim contains (\d+)"), I=digits(r"interior contains (\d+)"))
        else:
            data = dict(B=digits(r"(\d+) (?:border points|on its boundary)"),
                        I=digits(r"(\d+) (?:lattice sites strictly|strictly interior)"))
    elif "glass" in title or "cyan" in title:
        family = ("optics", *re.findall(r"amber|rose|cyan", title))
        mark = digits(r"(\d+) mm")
        if failed:
            data = dict(gap=digits(r"(\d+) nm"))
        else:
            data = dict(P=F(re.search(r"(\d+(?:/\d+)?) mW", text)[1]), peak=digits(r"(\d+) nm"))
    elif "stencil" in title or "square" in title or "frame" in title:
        h, w = map(int, re.findall(r"\d+", title))
        family = ("coating", h, w, "frame" in title)
        mark = digits(r"(?:the |The |nominal thickness )(\d+) µm")
        if failed:
            data = dict(gap=digits(r"(\d+) grid"))
        else:
            data = dict(M=F(re.search(r"(?:peaks at |patch, |averages )(\d+(?:/\d+)?) µm", text)[1]),
                        row=digits(r"row (\d+)"), col=digits(r"column (\d+)"))
    else:
        family = ("script", *re.findall(r"\b[CV]{2,3}\b", title))
        mark = re.search(r"\b(rim|belly|shoulder|neck|base|handle)\b", text)[1]
        if failed:
            data = dict(gap=digits(r"by (\d+) group"))
        else:
            data = dict(N=digits(r"(\d+) (?:distinct ways|possible segmentations|ways\.)"),
                        K=digits(r"(?:uses |is |minimum of )(\d+)"))
    choice = assessment.get("assumptions", {}).get(OPTIONS[family[0]][0], "")
    return (family, mark, choice), data


def check_diagnostic(family, text, cert, actual):
    if family[0] != "coating":
        lower, higher = {"lattice": ("short by", "too large by"),
                         "script": ("understates", "overstates"),
                         "optics": ("below", "above")}[family[0]]
        assert (lower if cert < actual else higher) in text


def check_assessment(title, item, family, mark, choice, readings, revised):
    aid, cert = item["id"], item["certificate"]
    assessment = item["updated" if revised else "check"]
    assert type(cert) is int
    assert assessment == oracle.verdict(aid, cert, revised)
    raw = selected(family, choice, readings)
    actual, reference = independent(family, mark, raw)
    key, extracted = visible(title, assessment)
    assert key == (family, mark, choice)
    if cert != actual:
        assert set(assessment) == {"status", "detail"}
        assert assessment["status"] == "unresolved"
        assert extracted == {"gap": distance(family, cert, actual)}
        check_diagnostic(family, assessment["detail"], cert, actual)
    else:
        assert assessment["status"] == ("conditional" if choice else "partial")
        assert assessment.get("assumptions", {}) == ({OPTIONS[family[0]][0]: choice} if choice else {})
        assert extracted == reference
        if family[0] == "lattice":
            assert assessment["detail"].startswith(f"Height {raw} grid steps.")
        if family[0] == "script":
            assert assessment["detail"].startswith(f"All {len(raw)} signs covered")
    assert all(0 < len(json.dumps(x, ensure_ascii=False) if type(x) is dict else x) <= 350
               for x in assessment.values())
    # A rejected trial still has a mathematically correct possible certificate.
    assert oracle.verdict(aid, actual, revised)["status"] in {"partial", "conditional"}
    for mutation in [False, True, str(actual), float(actual), F(actual), None,
                     [actual], {"value": actual}, actual+1, actual-1, -actual, 10**10]:
        rejected = oracle.verdict(aid, mutation, revised)
        assert rejected["status"] == "unresolved" and "verified_claim" not in rejected
    return key, extracted


def verify_changed(family, before, after):
    assert before != after and len(before) == len(after) == 1
    if family[0] != "lattice":
        assert len(before[0]) == len(after[0])
        assert sum(a != b for a, b in zip(before[0], after[0])) == 1


def check_collection(runs):
    assert len(runs) == len(oracle._PROFILES) == 20
    assert len(oracle._INPUTS) == len(set(oracle._INPUTS.values())) == 100
    assert len(set(row[1:] for row in oracle._INPUTS.values())) == 100
    assert len(set(oracle._PROFILES.values())) == 20
    assert len({r["objective"] for r in runs}) == 20
    assert {x["id"] for r in runs for x in r["attempts"]} == set(oracle._INPUTS)
    profiles, families, register, exposed = set(), set(), {}, {}
    private_slots, domain_of = set(), {}
    tallies = defaultdict(Counter)
    classes = {}
    for run in runs:
        assert type(run["share"]) is bool and len(run["attempts"]) == 5
        domain, title = run["domain"], run["objective"]
        stats = tallies[domain]
        stats["runs"] += 1
        if not run["share"]:
            stats["private"] += 1
            private_slots.add(stats["runs"])
        pkeys = {oracle._INPUTS[item["id"]][0] for item in run["attempts"]}
        assert len(pkeys) == 1
        pk = pkeys.pop()
        assert pk not in profiles
        profiles.add(pk)
        family = normalize(oracle._PROFILES[pk])
        assert family not in families
        families.add(family)
        assert domain_of.setdefault(family[0], domain) == domain
        for item in run["attempts"]:
            aid = item["id"]
            _, mark, choice, original, update = oracle._INPUTS[aid]
            key, values = check_assessment(title, item, family, mark, choice, original, False)
            assert (update is not None) == ("updated" in item)
            base = item["check"]["status"]
            stage = "negative" if base == "unresolved" else base
            if update is not None:
                assert run["share"] and base != "unresolved"
                verify_changed(family, original, update)
                after, current = check_assessment(title, item, family, mark, choice, update, True)
                assert key == after and values != current
                stage = "withdrawn" if item["updated"]["status"] == "unresolved" else "corrected"
                values = current
            else:
                assert item["check"] == oracle.verdict(aid, item["certificate"], True)
            for invalid in [0, 1, 1.0, None, "false"]:
                try:
                    oracle.verdict(aid, item["certificate"], invalid)
                except TypeError:
                    pass
                else:
                    raise AssertionError("non-Boolean revision accepted")
            assert key not in register
            register[key] = (item, update or original, run["share"])
            classes[aid] = stage
            if run["share"]:
                # The two entries below are reconstructed solely from the visible title and latest text.
                exposed[key] = (aid, values)
                stats[stage] += 1
    assert profiles == set(oracle._PROFILES)
    assert len(tallies) == len(private_slots) == len(domain_of) == len(set(domain_of.values())) == 4
    assert len(exposed) == 80
    for stats in tallies.values():
        assert stats["runs"] == 5 and stats["private"] == 1
        assert stats["withdrawn"] == stats["corrected"] == 1
        assert stats["negative"] >= 1 and stats["conditional"] >= 2
    return exposed, register, domain_of, classes


def witness(key, worlds, register):
    """Allow only the missing information to differ. Reproduce every affected visible fact."""
    family, mark, choice = key
    siblings = [(s, entry) for s, entry in register.items() if s[:2] == key[:2]]
    assert len(siblings) <= 1
    hidden = []
    for readings in worlds:
        requested = selected(family, choice, readings)
        _, info = independent(family, mark, requested)
        hidden.append(info)
        if not siblings:
            reason = "missing"
            continue
        (fam, tag, model), (item, old, shared) = siblings[0]
        if not shared:
            reason = "private"
            continue
        if model != choice:
            reason = "condition"
            x = selected(fam, model, old)
            y = selected(fam, model, readings)
            assert independent(fam, tag, x) == independent(fam, tag, y)
            # Conditional details reveal the rise or length for these two domains.
            if fam[0] == "lattice":
                assert x == y
            if fam[0] == "script":
                assert len(x) == len(y)
        else:
            reason = "withdrawal"
            assert item["updated"]["status"] == "unresolved"
            baseline = oracle._INPUTS[item["id"]][3]
            verify_changed(family, baseline, readings)
            before = independent(family, mark, selected(family, choice, old))[0]
            alternative = independent(family, mark, requested)[0]
            assert before == alternative != item["certificate"]
    assert len(hidden) == 2 and hidden[0] != hidden[1]
    return reason, hidden


def alternatives(key, entry, diagnostic):
    """Construct possible replacements for one observation if its record were absent."""
    family, mark, choice = key
    item, readings, shared = entry
    assert shared
    raw = selected(family, choice, readings)
    kind = family[0]
    if diagnostic:
        actual, _ = independent(family, mark, raw)
        if kind == "coating":
            _, h, w, _ = family
            trials = [1+5*r+c for r in range(6-h) for c in range(6-w)]
        elif kind == "optics":
            trials = list(range(440, 641, 50))
        elif kind == "lattice":
            trials = [actual+2, actual+4]
        else:
            trials = range(1, len(raw)+1)
        for trial in trials:
            if trial != actual:
                yield dict(gap=distance(family, trial, actual))
        return
    if kind == "lattice":
        for h in range(3, 22):
            if choice == "lower" and h >= readings[1]:
                continue
            if choice == "higher" and h <= readings[0]:
                continue
            yield independent(family, mark, h)[1]
    elif kind == "optics":
        for j in range(5):
            for increase in (1, 3, 11):
                probe = tuple(x+increase*(i == j) for i, x in enumerate(raw))
                weights = [probe[i]*prod(SHEETS[s][i] for s in family[1:]) for i in range(5)]
                if weights.count(max(weights)) == 1:
                    yield independent(family, mark, probe)[1]
    elif kind == "coating":
        for corner in (0, 4, 20, 24):
            probe = tuple(mark+2*(i == corner) for i in range(25))
            yield independent(family, mark, probe)[1]
    else:
        # Keep the selected interpretation of a disputed letter.
        protected = {i for i, (a, b) in enumerate(zip(readings[0], readings[-1])) if a != b}
        for fill in ("C", "V", "CV", "VC"):
            probe = "".join(x if i in protected else fill[i % len(fill)] for i, x in enumerate(raw))
            if set(probe) == {"C", "V"}:
                yield independent(family, mark, probe)[1]
        for i in range(len(raw)):
            if i not in protected:
                probe = raw[:i]+("V" if raw[i] == "C" else "C")+raw[i+1:]
                if set(probe) == {"C", "V"}:
                    yield independent(family, mark, probe)[1]


def needed(rule, keys, available, index, register):
    baseline = compute(rule, available, keys)
    key = keys[index]
    for changed in alternatives(key, register[key], rule == "error"):
        trial = available.copy()
        trial[index] = changed
        if compute(rule, trial, keys) != baseline:
            return True
    return False


def verify_questions(qs, exposed, register, domain_of, classes):
    assert len(qs) == len(PLAN) == 64
    assert set(PLAN) == {q["id"] for q in qs}
    assert set(WITNESSES) == {q["id"] for q in qs if q["answer"] is None}
    counts = defaultdict(Counter)
    pairs = defaultdict(lambda: defaultdict(list))
    for q in qs:
        qid, domain, ids = q["id"], q["domain"], q["targets"]
        rule, keys = PLAN[qid]
        assert len(set(keys)) == len(keys)
        assert all(domain_of[k[0][0]] == domain for k in keys)
        assert all(0 < len(q[s]) <= 350 for s in ["objective", "note", "justification"])
        assert not any(a in q[s] for a in register_ids for s in ("objective", "note"))
        stats = counts[domain]
        stats[len(ids)] += 1
        pairs[domain][q["objective"]].append((q["note"], q["answer"], frozenset(ids)))
        usable = [k in exposed and ("gap" in exposed[k][1]) == (rule == "error") for k in keys]
        available = [exposed[k][1] if ok else None for k, ok in zip(keys, usable)]
        if not ids:
            assert q["answer"] is None
            missing, worlds, expected = WITNESSES[qid]
            assert [i for i, ok in enumerate(usable) if not ok] == [missing]
            reason, alternatives = witness(keys[missing], worlds, register)
            stats[reason] += 1
            answers = []
            for alternative in alternatives:
                available[missing] = alternative
                answers.append(str(F(compute(rule, available, keys))))
            assert tuple(answers) == expected and answers[0] != answers[1]
            assert all(value in q["justification"] for value in answers)
        else:
            assert all(usable) and len(ids) == len(set(ids)) == len(keys)
            assert set(ids) == {exposed[k][0] for k in keys}
            value = str(F(compute(rule, available, keys)))
            assert q["answer"] == value and q["justification"].endswith(f"Result {value}.")
            # A changed input or failed guess at each omitted slot can actually change the answer.
            for index in range(len(keys)):
                assert needed(rule, keys, available, index, register)
            roles = {classes[a] for a in ids}
            stats["conditional"] += "conditional" in roles
            stats["corrected"] += "corrected" in roles
            stats["rechecked"] += bool(roles & {"corrected", "withdrawn"})
    assert len(counts) == 4
    for domain, stats in counts.items():
        assert all(stats[n] == 4 for n in range(4))
        assert all(stats[reason] == 1 for reason in ("private", "withdrawal", "condition", "missing"))
        assert stats["conditional"] >= 2 and stats["corrected"] >= 1 and stats["rechecked"] >= 2
        groups = [g for g in pairs[domain].values() if len(g) >= 2]
        assert len(groups) >= 3
        assert all(len({note for note, _, _ in g}) == len(g) for g in groups)
        assert all(len({ids for _, _, ids in g}) >= 2 for g in groups)
        assert any(any(r[1] is None for r in g) and any(r[1] is not None for r in g) for g in groups)


def check_seal():
    listed = ["README.md", "catalogue.json", "controls.py", "oracle.py"]
    expected = "".join(hashlib.sha256((root/name).read_bytes()).hexdigest()+"  "+name+"\n"
                       for name in listed)
    assert (root/"SHA256SUMS").read_bytes() == expected.encode("ascii")


if __name__ == "__main__":
    assert __debug__, "Run with assertions enabled"
    data = json.loads((root/"catalogue.json").read_text(encoding="utf-8"))
    runs, qs = data["runs"], data["questions"]
    register_ids = [a["id"] for r in runs for a in r["attempts"]] + [r["id"] for r in runs] + [q["id"] for q in qs]
    assert len(register_ids) == len(set(register_ids)) == 184
    assert all(re.fullmatch(r"[a-z][a-z0-9]{9}", value) for value in register_ids)
    verify_questions(qs, *check_collection(runs))
    check_seal()
    print("Verified 20 studies, 100 trials, 8 amendments, 48 numerical answers, 16 pairs of witnesses and the manifest.")
