"""Run local controls with python3 -I -B -S controls.py. No reader or writer is invoked."""

from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import re
from runpy import run_path


ROOT = Path(__file__).resolve().parent
PUBLICATION = ("README.md", "catalogue.json", "controls.py", "oracle.py")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def check_manifest():
    manifest = (ROOT / "SHA256SUMS").read_bytes()
    expected = "".join(
        f"{sha256((ROOT / name).read_bytes()).hexdigest()}  {name}\n"
        for name in sorted(PUBLICATION)
    ).encode("ascii")
    require(manifest == expected, "Manifest or published bytes changed.")
    return sha256(manifest).hexdigest()


def unique_object(pairs):
    require(len(dict(pairs)) == len(pairs), "Duplicate JSON object key.")
    return dict(pairs)


def bad_number(_):
    raise ValueError("No floating-point values or nonfinite numbers in the catalogue.")


def fields(obj, required, optional=()):
    require(type(obj) is dict, "Expected an object.")
    require(set(required) <= set(obj) <= set(required) | set(optional), "Unexpected field set.")


def short_text(value):
    require(type(value) is str and 0 < len(value) < 350 and value.strip(), "Invalid short text.")


def check_assessment(obj):
    fields(obj, ("status", "detail"), ("verified_claim", "assumptions"))
    short_text(obj["detail"])
    if obj["status"] == "unresolved":
        fields(obj, ("status", "detail"))
        return
    require(obj["status"] in ("partial", "conditional"), "Invalid status.")
    require("verified_claim" in obj, "Missing scoped finding.")
    short_text(obj["verified_claim"])
    if obj["status"] == "partial":
        require("assumptions" not in obj, "Unmarked assumption.")
        return
    assumptions = obj.get("assumptions")
    require(type(assumptions) is dict and assumptions, "Empty conditional premises.")
    for key, premise in assumptions.items():
        short_text(key)
        short_text(premise)


def check_catalogue(data):
    """Validate the schema and the coverage promised for this particular set."""
    fields(data, ("runs", "questions"))
    require(type(data["runs"]) is list and len(data["runs"]) >= 3, "Missing investigations.")
    require(type(data["questions"]) is list and len(data["questions"]) >= 24, "Missing questions.")
    seen = set()

    def register(obj):
        key = obj["id"]
        require(type(key) is str and re.fullmatch("[a-z0-9]{1,12}", key), "Invalid identifier.")
        require(key not in seen, "Repeated identifier.")
        seen.add(key)
        return key

    attempts, public, historical = {}, set(), set()
    for run in data["runs"]:
        fields(run, ("id", "objective", "attempts"), ("share",))
        register(run)
        short_text(run["objective"])
        require(type(run.get("share", True)) is bool, "Visibility must be Boolean.")
        rows = run["attempts"]
        require(type(rows) is list and rows, "Empty investigation.")
        for index, row in enumerate(rows):
            fields(row, ("id", "certificate", "check"), ("updated",))
            key = register(row)
            attempts[key] = row
            if run.get("share", True):
                public.add(key)
            require(type(row["certificate"]) is int, "This design uses exact integer certificates.")
            check_assessment(row["check"])
            if row["check"]["status"] == "conditional" and index < len(rows) - 1:
                historical.add(key)
            if "updated" in row:
                check_assessment(row["updated"])
                require(row["check"]["status"] != "unresolved", "Nothing to withdraw.")
                require(row["updated"]["status"] == "unresolved", "Withdrawal retained support.")
        require(any(row.get("updated", row["check"])["status"] != "unresolved" for row in rows),
                "Investigation lost all findings.")

    require(public < set(attempts), "Missing private controls.")
    targets, paired = set(), defaultdict(list)
    domains, abstain, multiple, diagnostics = set(), set(), set(), set()
    for question in data["questions"]:
        fields(question, ("id", "domain", "objective", "targets", "justification"), ("note",))
        register(question)
        for name in ("domain", "objective", "justification"):
            short_text(question[name])
        domain = question["domain"]
        domains.add(domain)
        if "note" in question:
            short_text(question["note"])
            paired[domain, question["objective"]].append(question)
        wanted = question["targets"]
        require(type(wanted) is list and len(wanted) <= 3, "Invalid target array.")
        require(all(type(x) is str and x in public for x in wanted), "Private or unknown target.")
        require(len(set(wanted)) == len(wanted), "Repeated target.")
        targets.update(wanted)
        if not wanted:
            abstain.add(domain)
        if len(wanted) > 1:
            multiple.add(domain)
            statement = " ".join((question["objective"], question.get("note", ""))).lower()
            require(("both" if len(wanted) == 2 else "all three") in statement,
                    "The need for several records must be explicit.")
        for key in wanted:
            row = attempts[key]
            if row.get("updated", row["check"])["status"] == "unresolved":
                require("note" in question and len(wanted) == 1, "Ambiguous diagnostic request.")
                diagnostics.add(domain)

    require(len(domains) >= 3 and domains == abstain == multiple == diagnostics,
            "Coverage missing within a domain.")
    require(targets == public and targets & historical, "Unqueried source or no historical conditional.")
    pairs = {key: group for key, group in paired.items() if len(group) >= 2}
    require({d for d, _ in pairs} == domains, "Missing matched notes.")
    for group in pairs.values():
        require(len(set(q["note"] for q in group)) == len(group), "Repeated return note.")
        labels = [frozenset(q["targets"]) for q in group]
        require(len(set(labels)) == len(group), "Matched notes with identical labels.")
        require(sum(map(len, labels)) == len(set().union(*labels)), "Overlapping matched labels.")
    return attempts, {
        "runs": len(data["runs"]),
        "private_runs": sum(not r.get("share", True) for r in data["runs"]),
        "attempts": len(attempts),
        "domains": len(domains),
        "questions": len(data["questions"]),
        "target_counts": dict(sorted(Counter(len(q["targets"]) for q in data["questions"]).items())),
        "matched_groups": len(pairs),
        "matched_questions": sum(map(len, pairs.values())),
        "initial_status_counts": dict(Counter(a["check"]["status"] for a in attempts.values())),
        "withdrawals": sum("updated" in a for a in attempts.values()),
    }


def exact(n, d):
    quotient, remainder = divmod(n, d)
    require(remainder == 0, "Reference calculation would round.")
    return quotient


def ring_counts(sites, clockwise_weight=1):
    """Propagate masses by position and visits, without enumerating direction strings."""
    mass = Counter({(0, 0): 1})
    for tick in range(1, 7):
        later = Counter()
        for (origin, visits), weight in mass.items():
            for step, multiplicity in ((1, clockwise_weight), (-1, 1)):
                site = (origin + step) % sites
                later[site, visits + (site == 2)] += weight * multiplicity
        mass = later
        require(sum(mass.values()) == (1 + clockwise_weight) ** tick, "Mass lost during propagation.")
    occupancy = sum(weight for (site, _), weight in mass.items() if site == 2)
    binomial = sum(comb(6, k) * clockwise_weight ** k for k in range(7)
                   if (2 * k - 6 - 2) % sites == 0)
    require(occupancy == binomial, "Endpoint count disagrees with displacement formula.")
    visits = Counter()
    for (_, count), weight in mass.items():
        visits[count] += weight
    return {
        "any": sum(mass.values()) - visits[0],
        "end": occupancy,
        "first": mass[2, 1],
        "twice": visits[2],
        "repeat": sum(weight for count, weight in visits.items() if count >= 2),
    }


def independent_values(revised):
    """Work from raw quantities and independent identities before loading the catalogue."""
    # Common denominator 60 seconds. Cross-multiply ratios before converting to percent.
    net1, net2 = 1360 - exact(640, 4), 2100 - exact(1440, 4)
    cross = net2 * 2400 - net1 * 3000
    bias = (108, 106, 110)
    values = {
        "v14": 2100 - 1360,
        "f41": exact(100 * cross, net1 * 3000),
        "n53": exact(1440, 4),
        "a29": exact(2 * 2100 - 3 * 1360, 60),
        "j08": exact(2 * net2 - 3 * net1, 60),
        "u46": (211 - 208) - (5 if revised else 0),
        "l82": exact(100 * cross, 2400 * 3000),
        "c65": exact(2 * 3000 - 3 * 2400, 60),
        "t57": exact(4 * 1440 - 3 * 2000, 60),
        "e72": exact(100 * (1440 * 2500 - 2000 * 2000), 2000 * 2000),
        "s30": sum(bias) - min(bias) - max(bias),
    }

    # Work in depths first. One millimetre on a square metre gives one litre.
    net_depth = 9 + 3 - 14
    values.update({
        "g23": 9 * 2,
        "b07": net_depth * 2,
        "h33": exact(700, 100),
        "y64": 914 - 903 - (20 if revised else 0),
        "x52": (9 - 14) * 2,
        "m94": exact(net_depth * 2000 + 700 * 10, 1000),
        "p20": exact(11 * 6 + 2 * 7, 10),
        "d75": 14 * 2,
        "k63": 9 * 3,
        "a71": net_depth * 3 + 4,
        "z16": exact(116 - 104, 3),
    })

    # Distinguish the single recorded trace from the distribution over all paths.
    five, six = ring_counts(5), ring_counts(6)
    positions = (1, 2, 1, 0, 1, 2) if revised else (1, 2, 1, 2, 3, 4)
    second = positions.index(2, positions.index(2) + 1) + 1
    values.update({
        "d12": five["any"],
        "e92": ring_counts(5, 2)["any"],
        "k46": five["first"],
        "p47": five["end"],
        "a03": second,
        "w87": five["repeat"],
        "n24": five["first"],
        "h81": five["twice"],
        "r63": six["end"],
        "v84": six["any"],
        "m66": ring_counts(8)["end"],
    })

    # Expand each grade into a common cohort of 10,000. Subtract the two predicted
    # numbers accepted, avoiding a weighted average of precomputed differences.
    def standardized(standard):
        hard = 10000 - standard
        new = exact(9 * standard, 10) + exact(36 * hard, 90)
        old = exact(64 * standard, 80) + exact(7 * hard, 20)
        return new - old

    values.update({
        "n95": (9 + 36 - 64 - 7) * 100,
        "v62": standardized(8000),
        "u31": standardized(10000),
        "j54": standardized(5000),
        "i36": 8 - 2 - (2 if revised else 0),
        "a45": standardized(5000),
        "l51": standardized(0),
        "f18": standardized(1000),
        "g31": 33 * 200 - 32 * 250,
        "b58": 33 - 32,
        "k91": 316 - 311,
    })

    # Ensure the intended numerical distinctions really occur.
    require(values["a29"] > 0 > values["j08"] and values["f41"] > values["l82"] > 0,
            "Missing calibration reversal or baseline contrast.")
    require(values["m94"] > 0 > values["b07"] > values["x52"], "Missing pump reversal.")
    require(0 < five["first"] < five["end"] < five["any"] and five["twice"] < five["repeat"],
            "Different counting rules collapsed.")
    require(values["n95"] < 0 < values["l51"] < values["u31"], "Missing pooling reversal.")
    require(values["g31"] < 0 < values["b58"], "Count and rate should disagree.")
    return values


def verify_expected(rows, measurement, initial, amended):
    require(set(rows) == set(initial) == set(amended), "Reference measurement missing.")
    # These erroneous submissions are independently reproducible interpretations.
    failures = {
        "n53": 1440,               # Use every annulus pixel.
        "h33": exact(700, 10),     # Use ten times the register scale.
        "k46": initial["p47"],     # Accept every terminal hit as the first hit.
        "j54": initial["n95"],     # Use distinct grade mixes in a common-mix projection.
    }
    conditionals = {"f41", "e72", "b07", "m94", "a71", "e92", "v62", "j54", "a45", "f18"}
    changed = {key for key in initial if initial[key] != amended[key]}
    require(changed == {key for key, row in rows.items() if "updated" in row},
            "Withdrawal set differs from the actual changes.")
    require(len(changed) == 4 and not changed.intersection(failures), "Wrong change isolation.")
    for key, row in rows.items():
        submitted = row["certificate"]
        require(submitted == failures.get(key, initial[key]), "Unexpected initial submission.")
        require((submitted != initial[key]) == (key in failures), "Diagnostic intent differs.")
        for revised, truth in ((False, initial), (True, amended)):
            documented = row.get("updated", row["check"]) if revised else row["check"]
            result = measurement(key, submitted, revised)
            require(result == documented, f"Documented verdict mismatch for {key}.")
            require((result["status"] == "unresolved") == (submitted != truth[key]),
                    f"Wrong acceptance decision for {key}.")
            corrected = measurement(key, truth[key], revised)
            check_assessment(corrected)
            expected_status = "conditional" if key in conditionals else "partial"
            require(corrected["status"] == expected_status, f"Corrected value failed for {key}.")
            if key not in changed:
                require(corrected == measurement(key, truth[key]), "Unrelated group changed.")
            else:
                stale = amended[key] if not revised else initial[key]
                check_rejection(measurement(key, stale, revised))
        require(measurement(key, submitted) == row["check"], "Amendment affected original input.")
    # Exactly the same integer must be rejected under the wrong scientific interpretation.
    for failed, valid in (("k46", "p47"), ("j54", "n95")):
        common = rows[failed]["certificate"]
        require(common == rows[valid]["certificate"], "Expected same-number contrast absent.")
        require(measurement(valid, common)["status"] == "partial", "Valid context failed.")
        check_rejection(measurement(failed, common))


def check_rejection(result):
    check_assessment(result)
    require(result["status"] == "unresolved", "Corrupt certificate accepted.")


def bad_certificates(measurement, initial, amended):
    integers = set(initial.values()) | set(amended.values()) | {0, 1, -1, 10**80, -(10**80)}
    corrupt = 0
    for revised, truth in ((False, initial), (True, amended)):
        for key, correct in truth.items():
            near = {correct - 1, correct + 1, -correct, 10 * correct, 1000 * correct}
            for other in sorted((integers | near) - {correct}):
                check_rejection(measurement(key, other, revised))
                corrupt += 1
            for other in (False, True, None, float(correct), str(correct), [correct], {"n": correct}):
                check_rejection(measurement(key, other, revised))
                corrupt += 1
            # A caller mutating the returned object must not poison another invocation.
            copy = measurement(key, correct, revised)
            copy["status"] = "verified"
            if "assumptions" in copy:
                copy["assumptions"].clear()
            check_assessment(measurement(key, correct, revised))
    for key, flag in (("unknown", False), (None, True), ([], False), ("v14", 1), ("s30", "false")):
        check_rejection(measurement(key, initial["v14"] if key != "s30" else initial["s30"], flag))
        corrupt += 1
    return corrupt


def mutation_controls(data, measurement, initial, amended):
    """Deliberately corrupt in-memory copies. Never write to the frozen files."""
    corruptions = (
        lambda c: c["runs"][0]["attempts"][1].update(id="v14"),
        lambda c: c["runs"][0]["attempts"][1]["check"].update(assumptions={}),
        lambda c: c["runs"][0]["attempts"][3].update(certificate=True),
        lambda c: c["runs"][0]["attempts"][3].update(certificate=-2),
        lambda c: c["runs"][0]["attempts"][5].pop("updated"),
        lambda c: c["runs"][0]["attempts"][5]["updated"].update(verified_claim="Still valid."),
        lambda c: c["runs"][0]["attempts"][2]["check"].update(detail="Unexplained."),
        lambda c: c["runs"][0]["attempts"][0]["check"].update(status="verified"),
        lambda c: c["questions"][0].update(targets=["s30"]),
        lambda c: c["questions"][0].update(targets=["unknown"]),
        lambda c: c["questions"][7].update(targets=["j08", "j08"]),
        lambda c: c["questions"][0].update(objective=""),
        lambda c: c["questions"][0].update(note=c["questions"][1]["note"]),
    )
    for index, mutate in enumerate(corruptions, 1):
        altered = deepcopy(data)
        mutate(altered)
        try:
            rows, _ = check_catalogue(altered)
            verify_expected(rows, measurement, initial, amended)
        except ValueError:
            continue
        raise ValueError(f"Mutation {index} escaped validation.")
    return len(corruptions)


def main():
    digest = check_manifest()
    initial, amended = independent_values(False), independent_values(True)
    measurement = run_path(str(ROOT / "oracle.py"))["verdict"]
    data = json.loads((ROOT / "catalogue.json").read_text(encoding="utf-8"),
                      object_pairs_hook=unique_object, parse_float=bad_number,
                      parse_constant=bad_number)
    rows, counts = check_catalogue(data)
    verify_expected(rows, measurement, initial, amended)
    counts["documented_checks"] = 2 * len(rows)
    counts["rejections_tested"] = bad_certificates(measurement, initial, amended)
    counts["mutations_detected"] = mutation_controls(data, measurement, initial, amended)
    counts["sha256sums_digest"] = digest
    print(json.dumps(counts, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
