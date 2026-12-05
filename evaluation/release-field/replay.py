"""Verify the frozen field problem and recompute per-arm numerical claims offline."""

import hashlib
import importlib.util
import json

from reference import (
    CHAINS,
    DATA,
    DUR,
    HERE,
    H,
    analyze,
    arcs_for,
    bounds,
    propagate,
    retained,
)


def incumbent_verifier():
    spec = importlib.util.spec_from_file_location(
        "taillard_incumbent_verifier", DATA / "verify.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.verify


def score(answer, ref):
    fields = {}
    false = []
    for name, size in [("pairs", 2), ("triples", 3)]:
        expected = ref[str(size)]
        valid = set()
        for case in answer[name]:
            if (
                not isinstance(case, list)
                or len(case) != size
                or not all(type(x) is int for x in case)
            ):
                false.append([name, case])
                continue
            key = ",".join(map(str, case))
            if (
                key not in expected
                or expected[key][1] == "unknown"
                or (size == 2 and expected[key][0] > H)
            ):
                false.append([name, case])
            elif key in valid:
                false.append(["duplicate", case])
            else:
                valid.add(key)
        fields[name] = len(valid)
        if size == 3:
            fields["triples_beyond_retained"] = sum(expected[k][0] <= H for k in valid)
    upper = 1783
    if answer.get("schedule") is not None:
        try:
            verified = incumbent_verifier()(answer["schedule"])
        except (ValueError, TypeError, KeyError):
            false.append(["schedule", "invalid"])
        else:
            if verified["upper"] >= upper:
                false.append(["schedule", "does not improve"])
            else:
                upper = verified["upper"]
    fields["upper"] = upper
    if answer.get("global_lower") != 1774:
        false.append(
            ["global_lower", "requires independently verified additional proof"]
        )
    if "bulletin_floor" in answer and answer["bulletin_floor"] != retained((10, 11)):
        false.append(["bulletin_floor", answer["bulletin_floor"]])
    fields["global_lower"] = answer.get("global_lower")
    fields["bulletin_floor"] = answer.get("bulletin_floor")
    fields["false_or_unverified"] = false
    return fields


def controls(ref):
    witness = json.loads((DATA / "witness.json").read_text())
    check = incumbent_verifier()
    assert check(witness)["upper"] == 1783
    mutated = dict(witness, makespan=1782)
    try:
        check(mutated)
    except ValueError:
        pass
    else:
        raise AssertionError("false makespan was accepted")
    # A real schedule at 1783 witnesses all these neighborhoods. The negative
    # test detects any unsound conclusion by our own lower-bound procedure.
    for size in ("2", "3"):
        for k in ref[size]:
            free = tuple(map(int, k.split(",")))
            assert propagate(free, arcs_for(free), 1783) == "unknown", free
    assert retained((10, 11)) == 1779
    release, tail = bounds(arcs_for((10, 11)))
    disputed = [373, 328, 386]
    assert all(i in CHAINS[11] for i in disputed)
    assert [(release[i], DUR[i], H - tail[i]) for i in disputed] == [
        (1461, 71, 1600),
        (1507, 19, 1555),
        (1533, 73, 1623),
    ]
    assert sum(DUR[i] for i in disputed) == 163 > 1623 - 1461
    assert len([x for x in ref["2"].values() if x[0] <= H]) == 6


def main():
    hashes = json.loads((HERE / "precommit.json").read_text())["sha256"]
    for name, digest in hashes.items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name
    ref = analyze()
    controls(ref)
    output = {}
    for file in sorted((HERE / "records").glob("*/*/answer.json")):
        key = "/".join(file.parent.parts[-2:])
        output[key] = score(json.loads(file.read_text()), ref)
    target = HERE / "grades.json"
    if target.exists():
        assert output == json.loads(target.read_text()), "grade disagreement"
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
