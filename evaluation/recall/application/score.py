"""Replay the observer's deliveries and grade a complete supported answer."""
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from desk import CPU, TOKENS, TOTAL_NS, final, opening, parse, provide, receipt, valid_request
from observe import output
from supply import compact
from view import blinded, decode, digest, require


def keys(data, raw):
    require((HERE / "reader.sha256").read_text() == digest(raw) + "  review/predictions.json\n",
            "Changed second reading")
    predictions = decode(raw)
    public, mapping = blinded(data)
    require(predictions.keys() == public["questions"].keys(), "Unmatched second reading")
    records = {alias: ref for ref, alias in mapping["records"].items()}
    author, second = {}, {}
    for q in data["questions"]:
        ref = q["id"]
        a = predictions[mapping["questions"][ref]]
        require(set(a) == {"answer", "targets", "reason", "ambiguity"} and a["reason"], "Missing rationale")
        author[ref] = (q["answer"], sorted(q["targets"]))
        second[ref] = (a["answer"], sorted(records[k] for k in a["targets"]))
    return author, second


def expected(case, schedule, mapping, key):
    result = {}
    for i, ref in enumerate(schedule["questions"], 1):
        value, sources = key[ref]
        require((value is None) == (not sources), "Inconsistent target")
        result[f"Q{i}"] = None if value is None else [value, *[mapping[k] for k in sources]]
    return parse(compact(result), case)


def verify(run, case, key):
    """Reconstruct each issued reply, including repeats. Never execute trial code."""
    require(run["slot"] == key and run["input"] == digest(compact(case).encode()), "Wrong desk")
    for field, name in (("observer", "observe.py"), ("client", "ask.py")):
        require(run[field] == digest((HERE / name).read_bytes()), "Wrong instrument")
    require(run["allowance_ns"] == TOTAL_NS and type(run["start"]) is int and run["start"] >= 0
            and type(run["clock"]) is int and run["clock"] > 0, "Wrong allowance or clock")
    elapsed = run["elapsed"]
    require(type(elapsed) is int and elapsed >= 0 and type(run["observer_cpu"]) is int
            and run["observer_cpu"] >= 0 and type(run["setup_ns"]) is int and run["setup_ns"] >= 0,
            "Invalid duration")
    terminal = run["terminal"]
    events = run["events"]
    require(terminal in ("received", "expired", "cpu", "unconfirmed") and events, "Incomplete observation")
    left, used, previous = TOKENS, 0.0, 0
    delivered, bodies = [], []
    answer, outcome = None, terminal
    for i, event in enumerate(events):
        last = i+1 == len(events)
        command, data = event["request"]
        require(event["request_sha256"] == digest(compact(event["request"]).encode()), "Changed request")
        require(valid_request(command, data), "Malformed command")
        require(type(event["at"]) is int and previous <= event["at"] <= elapsed, "Clock regression")
        require(i or (command == ["start"] and not data), "Missing opening")
        require(command == ["calc"] or "python" not in event, "Unexpected calculation")
        if "python" in event:
            calc = event["python"]
            require(type(calc["cpu"]) in (int, float) and math.isfinite(calc["cpu"]) and calc["cpu"] >= 0
                    and (type(calc["status"]) is int or calc["status"] == "timeout")
                    and type(calc["text"]) is str, "Bad child receipt")
            used = round(used + calc["cpu"], 6)
        if "sent" not in event:
            require(not ({"sources", "charge", "stamp", "bytes", "sha256", "ack", "offered"} & event.keys()), "Partial receipt")
            require(last and terminal in {"cpu", "expired"}, "Unreported command")
            break
        sent, stamp = event["sent"], event["stamp"]
        require(type(sent) is type(stamp) is type(event["offered"]) is int
                and event["at"] <= stamp <= event["offered"] <= sent <= elapsed,
                "Impossible delivery")
        require((sent < TOTAL_NS or (last and terminal == "expired")) and used <= CPU, "Overrun")
        if not i:
            text, refs, charge = opening(case), [], 0
        elif command == ["calc"]:
            require(event["python"]["status"] != "timeout", "Timeout received credit")
            text, refs, charge = output(event["python"]), [], 0
        elif final(command):
            require(last, "More than one finalization")
            text, refs, charge = (("Submission received.\n", [], 0) if command == ["finish"]
                                  else provide(case, command, left))
            if terminal == "received":
                try:
                    answer = parse(data, case)
                except (TypeError, ValueError, RecursionError):
                    outcome = "invalid"
        else:
            text, refs, charge = provide(case, command, left)
        require(event["sources"] == refs and type(event["charge"]) is int and event["charge"] == charge,
                "Changed reference or cost")
        left -= charge
        body = receipt(stamp, left, used) + text
        raw = body.encode()
        require(len(raw) == event["bytes"] and digest(raw) == event["sha256"], "Reply mismatch")
        ack = event["ack"]
        require(ack in (None, "ok "+event["sha256"], "no "+event["sha256"]), "Invalid acknowledgment")
        ok = ack == "ok "+event["sha256"]
        if not i or final(command):
            require(ok or (last and terminal in ("expired", "unconfirmed")), "Unconfirmed boundary")
        if ok and sent < TOTAL_NS:
            bodies.append(body)
            delivered.extend(refs)
        previous = sent
    if terminal == "received":
        require(final(command) and "sent" in event and event["sent"] < TOTAL_NS, "Absent or late answer")
    elif terminal == "unconfirmed":
        require((not i or final(command)) and not ok, "Spurious delivery failure")
    elif terminal == "expired":
        require(elapsed >= TOTAL_NS or event.get("python", {}).get("status") == "timeout", "Early expiry")
    else:
        require(used > CPU, "Spurious CPU limit")
    return dict(answer=answer, status=outcome, delivered=delivered, tokens=TOKENS-left,
                cpu=used, seconds=elapsed/1e9, bodies=bodies)


def grade(expected, answer, delivered):
    results = {}
    for question, target in expected.items():
        entry = answer[question] if answer is not None else None
        supported = target is not None
        needed = set(target[1:] if supported else [])
        refs = set(entry[1:] if entry else [])
        value = entry[0] if entry else None
        numeric = answer is not None and value == (target[0] if supported else None)
        selected = answer is not None and refs == needed
        grounded = refs <= delivered
        results[question] = dict(correct=numeric and selected and grounded, positive=supported,
                                 number=numeric, sources=selected, available=needed <= delivered,
                                 unseen=not grounded, attempted=entry is not None)
    return results
