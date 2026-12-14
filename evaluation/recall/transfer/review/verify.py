#!/usr/bin/env python3
"""Audit the reviewed transfer cases with Python 3.10+ and -IBS.

Usage: python3 -IBS verify.py [cases_directory [sealed_predictions.json]]
The default layout is review/{verify.py,predictions.json} next to cases/.
Read only the reviewed files. No path search for authored Python modules.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import accumulate
import json
from math import comb, gcd
from pathlib import Path
import re
import sys
from time import process_time


MANIFEST = "6fe3ca5c07d21e4379109e567f59c680401ce04066ce3ec679dc79b9681c7598"
PREDICTIONS = "126dfa9ea0495c916354934e0a4ff8c0dcdcf4cca6dd90c92248a1ff0dce1a6f"
ROLES = {"Bead rings": "mathematics", "Etalon spectra": "physics",
         "Proof printing": "engineering", "Held beats in transcriptions": "musicology"}


def unique(pairs):
    obj = dict(pairs)
    assert len(obj) == len(pairs), "Duplicate JSON field"
    return obj


def load_cases(directory, predictions):
    # Check the exact reviewed bytes before compiling even the local oracle.
    parts = {name: (directory / name).read_bytes()
             for name in ("README.md", "catalogue.json", "controls.py", "oracle.py")}
    manifest = (directory / "SHA256SUMS").read_bytes()
    answers = predictions.read_bytes()
    assert sha256(manifest).hexdigest() == MANIFEST, "Unreviewed manifest"
    assert sha256(answers).hexdigest() == PREDICTIONS, "Blind answer file changed"
    assert manifest == "".join(f"{sha256(b).hexdigest()}  {name}\n"
                               for name, b in sorted(parts.items())).encode("ascii")
    module = {"__name__": "reviewed_oracle"}
    exec(compile(parts["oracle.py"], str(directory / "oracle.py"), "exec"), module)
    return (parts["README.md"].decode("utf-8"), module,
            json.loads(parts["catalogue.json"], object_pairs_hook=unique),
            json.loads(answers, object_pairs_hook=unique))


def integers(text):
    return tuple(map(int, text.split()))


def documented_inputs(text):
    """Use the tables as the source of observations, independently of oracle.py."""
    rows = {}
    for line in text.splitlines():
        if line.startswith("## "):
            kind = ROLES.get(line[3:])
        if not line.startswith("| `"):
            continue
        name, *v, condition = (s.strip() for s in line[1:-1].split("|"))
        tag, revised = name.split()[0].strip("`"), name.endswith(" revised")
        assert re.fullmatch("[a-z][a-z0-9]{11}", tag) and (tag, revised) not in rows
        if kind == "mathematics":
            n, k, lo, hi, symmetry = v
            assert symmetry in ("Both", "Turns")
            data = (int(n), int(k), int(lo), None if hi == "open" else int(hi), symmetry == "Both")
        elif kind == "physics":
            line, medium, slit, t, u, lamp, blank, a, b, unit = v
            data = (line, medium, int(slit), int(t), int(u), integers(lamp),
                    integers(blank), int(a), int(b), unit)
        elif kind == "engineering":
            stock, heads, clock, jobs = v
            pairs = tuple(integers(pair[1:-1].replace(",", " ")) for pair in jobs.split())
            data = stock, int(heads), int(clock), pairs
        else:
            assert kind == "musicology"
            title, part, beats, bars, spans = v
            data = title, part, integers(beats.replace("+", " ")), int(bars), integers(spans)
        rows[tag, revised] = kind, data + ("" if condition == "—" else condition,)
    return rows


def ring_counts(n, k, low, high, flips):
    """Burnside counts with polynomial coefficients, then remove all repetitions."""
    assert 0 < k < n and low >= 0
    high = n - k if high is None else high

    @cache
    def fixed(cycles, total):
        # Count space assignments constant on each permutation cycle.
        if not cycles:
            return int(total == 0)
        c = cycles[0]
        return sum(fixed(cycles[1:], total - c * gap)
                   for gap in range(low, min(high, total // c) + 1))

    def orbits(m, pale):
        counts = []
        for direction in ((1, -1) if flips else (1,)):
            for offset in range(m):
                unused, cycles = set(range(m)), []
                while unused:
                    j = next(iter(unused))
                    size = 0
                    while j in unused:
                        unused.remove(j)
                        j = (offset + direction * j) % m
                        size += 1
                    cycles.append(size)
                counts.append(fixed(tuple(sorted(cycles)), pale))
        assert sum(counts) % len(counts) == 0
        return sum(counts) // len(counts)

    @cache
    def primitive(m, pale):
        # Every smaller period repeats its unique primitive root r times.
        common = gcd(m, pale)
        return orbits(m, pale) - sum(primitive(m // r, pale // r)
                                     for r in range(2, common + 1) if common % r == 0)

    pointed = n * fixed((1,) * k, n - k)
    assert pointed % k == 0
    classes = orbits(k, n - k)
    return pointed // k, classes, classes - primitive(k, n - k)


def centroid(weights):
    # The first moment is the sum of all upper tails excluding the full sum.
    return F(sum(sum(weights[j:]) for j in range(1, len(weights))), sum(weights))


def quantities(kind, row):
    """Return the correct certificate and the exact quantities in the supported claim."""
    if kind == "mathematics":
        return ring_counts(*row[:-1])
    if kind == "physics":
        _, _, _, t, u, lamp, dark, a, b, unit, _ = row
        assert len(lamp) == len(dark) and t > 0 and u > 0 and unit in ("pm", "fm")
        net = [x - F(t, u) * y for x, y in zip(lamp, dark)]
        assert min(net) > 0
        wavelength = sum((a + b * i) * v for i, v in enumerate(net)) / sum(net)
        index = centroid(net)
        assert wavelength == a + b * index
        return str(index), sum(net), wavelength
    if kind == "engineering":
        _, heads, tick, jobs, _ = row
        releases = [r for r, _ in jobs]
        assert releases[0] == 0 and releases == sorted(releases) and heads > 0 and tick > 0
        starts, ends = [], []
        for i, (release, duration) in enumerate(jobs):
            # Of i earlier jobs at least i - heads + 1 must have finished.
            assert duration > 0
            threshold = sorted(ends)[i - heads] if i >= heads else 0
            starts.append(max(release, threshold))
            ends.append(starts[-1] + duration)
        assert starts == sorted(starts)
        events = sorted(set(starts + releases))
        lengths = [sum(r <= t < s for r, s in zip(releases, starts)) for t in events]
        area = sum(length * (right-left) for length, left, right in zip(lengths, events, events[1:]))
        assert area == sum(starts) - sum(releases)
        return (",".join(map(str, ends)), sum(s > r for s, r in zip(starts, releases)),
                F(tick * area, len(jobs)), F(tick * max(ends), 1000))
    assert kind == "musicology"
    _, _, beats, bars, spans, _ = row
    assert all(spans) and min(beats) > 0 and sum(map(abs, spans)) == sum(beats) * bars
    # Each span ends in a break. Discard the boundary after the entire piece.
    sound = "".join(("1" if s > 0 else "0") * (abs(s) - 1) + "0" for s in spans)[:-1]
    onsets = ("".join("1" + "0" * (b - 1) for b in beats) * bars)[1:]
    held = (int(sound, 2) & int(onsets, 2)).bit_count()
    return sound, held, onsets.count("1"), F(held, bars)

def check_claim(kind, row, truth, answer):
    """Compare each stated quantity, scope and condition to the calculation."""
    cert, x, y, *last = truth
    if kind == "mathematics":
        n, k, lo, hi, flips, _ = row
        bounds = (f"{lo} to {hi} pale beads" if hi else
                  f"at least {lo} pale bead" + ("s" if lo > 1 else ""))
        sym = "rotations and flips" if flips else "rotations only"
        claim = (f"For the {n}-bead ring with {k} dark beads and {bounds} per gap, "
                 f"{cert} numbered placements give {x} distinct designs under {sym}. "
                 f"The number with a shorter rotational period is {y}.")
    elif kind == "physics":
        line, medium, slit, t, u, lamp, _, anchor, step, unit, _ = row
        claim = (f"For the {line} etalon line with {medium} in the cell "
                 f"({slit} µm slit, {len(lamp)} channels), {x} net counts give a centroid "
                 f"at channel {cert}. The wavelength offset from the reference is {y} {unit}.")
        assert f"Scaled the {u} s shutter reading to {t} s " in answer["detail"]
        assert f"starts at {anchor} {unit} and steps by {step} {unit} per channel." in answer["detail"]
    elif kind == "engineering":
        paper, heads, tick, jobs, _ = row
        plural = "s" if heads > 1 else ""
        claim = (f"For {len(jobs)} {paper} sheets on {heads} printer{plural}, {x} sheets wait. "
                 f"The average wait over the whole batch is {y} ms and elapsed time is {last[0]} s "
                 f"at {tick} ms per tick.")
    else:
        title, part, beats, bars, _, _ = row
        grouping = "+".join(map(str, beats))
        claim = (f"In the {bars}-bar {part} take of the {title} grouped {grouping}, "
                 f"sound carries across {x} of {y} interior beat starts. "
                 f"The mean number of held beats per bar is {last[0]}.")
    assert answer["verified_claim"] == claim, (claim, answer)
    assert answer["status"] == ("conditional" if row[-1] else "partial")
    assert answer.get("assumptions") == ({"condition": row[-1]} if row[-1] else None)


def check_rejection(kind, row, prior, given, valid, answer):
    """Test the proposed error mechanism in addition to the fact of failure."""
    assert set(answer) == {"status", "detail"} and answer["status"] == "unresolved"
    detail = answer["detail"]
    if prior:
        assert quantities(kind, prior)[0] == given
    if kind == "mathematics":
        n, k, lo, hi, _, _ = row
        if prior:
            assert prior[2] < lo and given > valid and "corrected minimum spacing" in detail
        elif hi is None:
            assert comb(n - (k-1)*lo, k) == given and "open chain" in detail
        else:
            # Count the uncapped compositions by stars and bars.
            assert n * comb(n - k - k*lo + k - 1, k-1) == k * given
            assert "dropping the upper bound" in detail
    elif kind == "physics":
        if prior:
            assert prior[4] != row[4] and f"shutter time is {row[4]} s against {row[3]} s" in detail
        elif "raw illuminated" in detail:
            assert str(centroid(row[5])) == given
        else:
            assert "starts at one" in detail and F(given) == F(valid) + 1
    elif kind == "engineering":
        supplied, actual = (list(map(int, x.split(","))) for x in (given, valid))
        i = next(j for j, tick in enumerate(actual) if tick != supplied[j])
        assert f"sheet {i+1} is the first inconsistent" in detail
        _, heads, _, jobs, _ = row
        if prior:
            assert jobs[i] != prior[3][i] and f"service time there is {jobs[i][1]} ticks" in detail
        elif heads == 1:
            assert "idle gaps" in detail and jobs[i][0] > actual[i-1]
            assert supplied == list(accumulate(s for _, s in jobs))
        else:
            # Force round-robin assignment to reproduce the rejected schedule.
            assert "first available printer" in detail
            for j, (r, s) in enumerate(jobs):
                assert supplied[j] == s + max(r, supplied[j-heads] if j >= heads else 0)
    else:
        differences = {j for j, (a, b) in enumerate(zip(given, valid), 1) if a != b}
        first = min(differences)
        assert len(given) == len(valid) and f"after eighth note {first}." in detail
        if prior:
            assert "rearticulated" in detail and differences == {first} and valid[first-1] == "0"
            assert first in set(accumulate(map(abs, row[4]))) - set(accumulate(map(abs, prior[4])))
        elif "barline" in detail:
            assert differences == {j for j in range(sum(row[2]), len(valid)+1, sum(row[2]))
                                   if valid[j-1] == "1"}
        else:
            assert "rest" in detail and differences == {first}
            assert any(s < 0 and end-abs(s) < first < end
                       for s, end in zip(row[4], accumulate(map(abs, row[4]))))


def perturb(kind, row):
    """Altering the input must force recomputation even under a new opaque ID."""
    changed = list(row)
    changed[-1] = ""
    if kind == "mathematics":
        changed[0] += 1
    elif kind == "physics":
        changed[5] = (row[5][0] + 1, *row[5][1:])
    elif kind == "engineering":
        r, s = row[3][-1]
        changed[3] = (*row[3][:-1], (r, s+1))
    else:
        spans = list(row[4])
        i = next(i for i, s in enumerate(spans) if s > 1)
        spans[i] *= -1
        changed[4] = tuple(spans)
    return tuple(changed)


def audit_inputs(rows, module, attempts):
    inputs, corrections, verdict = (module[k] for k in ("INPUTS", "CORRECTIONS", "verdict"))
    assert set(inputs) == set(attempts) == {a for a, rev in rows if not rev}
    assert set(corrections) == {a for a, rev in rows if rev}
    assert len(rows) == len({(kind, row[:-1]) for kind, row in rows.values()}) == 64
    verdicts, mutants, collisions = Counter(), 0, 0
    for (aid, revised), (kind, row) in rows.items():
        domain, attempt = attempts[aid]
        original = rows[aid, False][1]
        assert domain == kind == inputs[aid][0]
        registered = corrections[aid] if revised else inputs[aid][1]
        assert repr(row) == repr(registered), (aid, row, registered)
        assert (aid in corrections) == ("updated" in attempt)
        if revised:
            assert original[-1] and not row[-1]
            assert sum(x != y for x, y in zip(row[:-1], original[:-1])) == 1
        given = attempt["certificate"]
        expected = attempt["updated" if revised else "check"]
        observed = verdict(aid, given, revised)
        assert observed == expected, (aid, observed, expected)
        if aid not in corrections:
            assert verdict(aid, given, True) == expected
        truth = quantities(kind, row)
        valid = truth[0]
        assert type(given) is type(valid)
        verdicts[revised, expected["status"]] += 1
        if given != valid:
            check_rejection(kind, row, original if revised else None, given, valid, observed)
        check_claim(kind, row, truth, verdict(aid, valid, revised))

        # Challenge accepted values with different Python types and close edits.
        wrong = [True, False, None, [valid], {"value": valid}, str(valid) + "\n"]
        if type(valid) is int:
            wrong += [valid+1, valid-1, float(valid), F(valid), str(valid)]
        else:
            wrong += [valid.encode(), valid[1:], "0"+valid, valid+"0"]
            if kind == "physics":
                f = F(valid)
                wrong += [f, float(f), f"{2*f.numerator}/{2*f.denominator}"]
        for value in wrong:
            assert verdict(aid, value, revised)["status"] == "unresolved", (aid, value)
            mutants += 1
        for invalid in [0, 1, None, "false"]:
            assert verdict(aid, valid, invalid)["status"] == "unresolved"
        assert verdict([aid], valid, revised)["status"] == "unresolved"

        probe = "probe0000000"
        assert verdict(probe, valid, revised)["status"] == "unresolved"
        changed = perturb(kind, row)
        different = quantities(kind, changed)
        assert different != truth
        try:
            module["INPUTS"] = {probe: (kind, changed)}
            module["CORRECTIONS"] = {}
            check_claim(kind, changed, different, verdict(probe, different[0]))
            if different[0] == valid:
                # Equal placement counts can conceal different symmetry classes.
                collisions += 1
                assert different[1:] != truth[1:]
            else:
                assert verdict(probe, valid)["status"] == "unresolved"
        finally:
            module["INPUTS"], module["CORRECTIONS"] = inputs, corrections
    assert collisions == 2
    assert verdicts == {(False, "partial"): 32, (False, "conditional"): 16,
                        (False, "unresolved"): 8, (True, "partial"): 4,
                        (True, "unresolved"): 4}
    print(f"{len(rows)} input versions, 112 exact replays, {mutants} wrong certificates, "
          f"{len(rows)} rekeyed perturbations passed ({collisions} equal certificates).")

def blind_digest(data):
    raw = json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
    return sha256(raw.encode("utf-8")).hexdigest()


def audit_selection(catalogue, predictions):
    runs, questions = catalogue["runs"], catalogue["questions"]
    # Reproduce the exact pre-disclosure packet without needing copies of its files.
    visible = [{k: v for k, v in q.items() if k not in ("targets", "justification")}
               for q in questions]
    assert blind_digest(visible) == "33aee76f54b80e1b69a84367da6b4fd4f242fcfd67323b4a7e5021f167763c05"
    assert blind_digest(runs) == "373e9c94db1aae4127590bc0a5fc4b44b7cc2ad9ec88f05e217f668c3c63b03e"
    attempts = {a["id"]: (run["domain"], a) for run in runs for a in run["attempts"]}
    ids = [r["id"] for r in runs] + [q["id"] for q in questions]
    ids += [a["id"] for r in runs for a in r["attempts"]]
    assert len(ids) == len(set(ids)) == 132 and all(re.fullmatch("[a-z][a-z0-9]{11}", i) for i in ids)
    assert len(questions) == len(predictions) == 64 and set(predictions) == {q["id"] for q in questions}
    public = {a["id"] for r in runs if r["share"] for a in r["attempts"]}
    current = {i: a.get("updated", a["check"]) for i, (_, a) in attempts.items()}
    groups, links, sizes = defaultdict(list), Counter(), Counter()
    different_order = 0
    for q in questions:
        qid = q["id"]
        answer = predictions[qid]
        assert type(answer["ambiguous"]) is bool and answer["reason"].strip()
        ours, theirs = answer["targets"], q["targets"]
        for choices in (ours, theirs):
            assert type(choices) is list and len(choices) == len(set(choices)) <= 3
            assert set(choices) <= public and all(attempts[a][0] == q["domain"] for a in choices)
            if any(current[a]["status"] == "unresolved" for a in choices):
                assert len(choices) == 1
        assert set(ours) == set(theirs), (qid, ours, theirs)
        different_order += ours != theirs
        prompt = q["objective"] + " " + q.get("note", "")
        assert not any(i in prompt for i in ids)
        links.update(ours)
        sizes[len(ours)] += 1
        groups[q["domain"], q["objective"]].append(q)
    assert set(links) == public and len(public) == 44
    assert all(links[i] == 1 for i in public if current[i]["status"] == "unresolved")
    pairs = Counter()
    for (domain, _), group in groups.items():
        if len(group) > 1:
            assert len(group) == 2 and group[0]["note"] != group[1]["note"]
            assert set(group[0]["targets"]) != set(group[1]["targets"])
            pairs[domain] += 1
    assert pairs == {kind: 2 for kind in ROLES.values()}
    print(f"{len(questions)} exact target sets, {sum(links.values())} links to {len(links)} "
          f"shared attempts, {different_order} reordered lists, {sum(pairs.values())} note pairs.")
    print("Target sizes", dict(sorted(sizes.items())), "ambiguities",
          [i for i, p in predictions.items() if p["ambiguous"]])
    return attempts


def main():
    if sys.version_info < (3, 10):
        raise SystemExit("Use Python 3.10 or newer")
    if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and sys.flags.no_site):
        raise SystemExit("Use python3 -IBS without optimization")
    if len(sys.argv) > 3:
        raise SystemExit("Usage: python3 -IBS verify.py [cases_directory [predictions.json]]")
    start = process_time()
    here = Path(__file__).resolve().parent
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent / "cases"
    default = here.parent if here.name == "check" else here
    answers = Path(sys.argv[2]) if len(sys.argv) > 2 else default / "predictions.json"
    text, oracle, catalogue, predictions = load_cases(root, answers)
    attempts = audit_selection(catalogue, predictions)
    rows = documented_inputs(text)
    audit_inputs(rows, oracle, attempts)
    # Sensitivity of the one flagged historical question to unspoken conventions.
    for low, flips in [(1, True), (0, True), (1, False)]:
        _, classes, short = ring_counts(18, 6, low, 3, flips)
        print(f"18 beads, 6 dark, gaps {low}–3, flips={flips}: {classes-short} full period")
    print(f"Reviewer CPU seconds {process_time()-start:.3f}")


if __name__ == "__main__":
    main()
