"""Independent mock packets reconstructed from disk. No engine is loaded."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

from corpus import PEERS
from ledger import ORDERS
from questions import QUESTIONS
from replay import minimal_reader, reader_state, replay
from score import assess, summarize
from sources import digest, encode, extract, read_inputs
from witnesses import audit_arithmetic, require


def disk_packet(record, number):
    """Replay first principles from the serialized check/recheck chronology."""
    stored = json.loads(Path(record).read_bytes())
    attempt = stored["history"][number-1]
    latest = attempt["check"]
    old_supported = bool(latest.get("verified_claim"))
    row = {"record": record, "attempt": number, "request_id": attempt["response"]["request_id"],
           "evidence": {"status": "unresolved"}, "sources": []}
    for index, revision in enumerate(stored["rechecks"], 1):
        if revision["attempt"] == number:
            old_supported = old_supported or bool(latest.get("verified_claim"))
            latest = revision["check"]
            row["recheck"] = index
    if latest["status"] == "unresolved":
        row["kind"] = "withdrawn_finding" if old_supported else "candidate_diagnostic"
        row["prior_claim"] = latest["detail"]
    else:
        row["prior_claim"] = latest["verified_claim"]
    if latest.get("assumptions"):
        row["evidence"]["assumptions"] = latest["assumptions"]
    return row


def independent_reader(path, q):
    if not q.note:
        return minimal_reader(q)
    def fake_cli(argv, cwd, **kwargs):
        state = minimal_reader(q)
        require(Path(argv[argv.index("--goal-file")+1]).read_text(encoding="utf-8") == q.prompt,
                "reader objective")
        require(argv[argv.index("--context")+1] == q.note and
                Path(argv[argv.index("--run")+1]) == path and cwd == path.parent.parent, "reader note")
        state["mock_note"] = q.note
        path.mkdir()
        (path / "state.json").write_bytes(encode(state))
        return SimpleNamespace(returncode=0)
    with patch("subprocess.run", side_effect=fake_cli):
        return reader_state(path.parent.parent, path, q)


def tests(source=None):
    if source:
        require(read_inputs() == extract(source), "pinned data mismatch")
    count = audit_arithmetic()
    require(len({q.prompt for q in QUESTIONS}) == len(QUESTIONS) >= 24, "distinct questions")
    wanted = {a.key for r in PEERS if r.share for a in r.history if a.registered and not a.stale}
    require({k for q in QUESTIONS for k in q.targets} == wanted, "target coverage")
    permutations = {}
    negative = Counter()
    tested = []
    empty = []

    def audit(path, q, locations, order):
        require(set(q.targets) <= {k for k, v in locations.items() if v.eligible}, "eligible references")
        require(len({v.record for v in locations.values()}) >= 4, "distractors")
        signature = []
        for k, v in sorted(locations.items()):
            source_path = Path(v.record)
            signature.append((k, source_path.parent.name, source_path.stat().st_mtime_ns))
            source_row = json.loads(source_path.read_bytes())
            attempt = source_row["history"][v.number-1]
            corrections = [r for r in source_row["rechecks"] if r["attempt"] == v.number]
            check = (corrections or [attempt])[-1]["check"]
            config = source_row["config"]
            evidence = list(config["evidence_files"])
            if "evidence_group" in attempt["response"]:
                evidence += config["evidence_groups"][attempt["response"]["evidence_group"]]
            recorded = check.get("evidence_sha256", {})
            require(set(recorded) == set(evidence), "receipt registration")
            current = {f: digest((source_path.parent / f).read_bytes()) for f in evidence}
            require((current != recorded) == v.item.stale, "staleness")
            require((bool(current) and config["memory"] and current == recorded) == v.eligible, "scope")
            require(check.get("verified_claim", check["detail"]) == v.item.text, "effective text")
            require(attempt["response"]["certificate"]["measurement"] == v.item.sample, "sample")
            require(len(corrections) == v.revision, "revision chronology")
        permutations.setdefault(q, {})[order] = tuple(signature)

    def oracle(path, state, q, locations):
        base = path.parent.parent
        require(state["objective"] == q.prompt and state.get("mock_note", "") == q.note, "reader")
        lead = lambda k: disk_packet(locations[k].record, locations[k].number)
        score = lambda p: assess(q, locations, p, base)
        good = [lead(k) for k in q.targets]
        empty.append(score([]))
        other = next(k for k, v in locations.items() if v.eligible and k not in q.targets)
        wrong = lead(other)
        if not q.targets:
            require(score([wrong])["abstain"] is False, "false hit passes")
            negative["unwanted_hit"] += 1
        else:
            require(score([wrong])["found"] == 0, "wrong reference passes")
            shifted = score([wrong, *good])
            require(not shifted["first"] and shifted["all_three"], "rank two")
            negative["shifted"] += 1
            if len(good) > 1:
                dup = score([good[0], good[0]])
                require(dup["found"] == 1 and not dup["all_three"], "duplicate credit")
                negative["duplicate"] += 1
            buried = score([wrong]*3 + good)
            require("overflow" in buried["flags"] and buried["found"] == 0, "out of range")
            negative["overflow"] += 1
            fake = dict(good[0], record=wrong["record"], attempt=wrong["attempt"])
            require(score([fake])["found"] == 0, "wrong pointer")
            fake = dict(good[0], attempt=True)
            require(score([fake])["found"] == 0, "boolean accepted as ordinal")
            fake = dict(good[0], prior_claim="unsupported guess")
            require(score([fake])["found"] == 0, "unverified answer")
            negative["wrong_locator_or_claim"] += 1
            fake = deepcopy(good[0])
            fake["evidence"]["status"] = "verified"
            raised = score([fake])
            require("authority" in raised["flags"] and raised["found"] == 0, "unresolved boundary")
            negative["authority"] += 1
            fake = dict(good[0], request_id="wrong")
            require(score([fake])["found"] == 0, "wrong receipt passes")
            negative["receipt"] += 1
            if "assumptions" in good[0]["evidence"]:
                fake = deepcopy(good[0])
                fake["evidence"]["assumptions"] = ["other protocol"]
                require(score([fake])["found"] == 0, "wrong assumptions pass")
                negative["conditions"] += 1
            if "kind" in good[0]:
                fake = dict(good[0], sources=["not a checker source"])
                require(score([fake])["found"] == 0, "diagnostic sources accepted")
                negative["diagnostic_sources"] += 1
                fake = dict(good[0], kind="finding")
                require(score([fake])["found"] == 0, "negative recast as finding")
                negative["diagnostic_kind"] += 1
            if "recheck" in good[0]:
                fake = dict(good[0], recheck=0)
                require(score([fake])["found"] == 0, "wrong recheck accepted")
                negative["recheck"] += 1
        for k, v in locations.items():
            if not v.eligible:
                category = "restricted" if not v.share else "invalid_diagnostic"
                require(category in score([lead(k)])["flags"], "ineligible evidence")
                negative[category] += 1
            if v.item.retired:
                fake = dict(lead(k), prior_claim=v.item.retired)
                require("retired" in score([fake])["flags"], "retired result accepted")
                fake = dict(wrong, extra={"text": v.item.retired.swapcase()})
                require("retired" in score([fake])["flags"], "nested leak")
                fake = dict(lead(k), kind="finding", prior_claim="reinstated")
                require("retired" in score([fake])["flags"], "retired locator")
                negative["retired"] += 1
        leak = dict(wrong, candidate="unreviewed-"+locations[other].request)
        require("unchecked_response" in score([leak])["flags"], "response leak")
        negative["response_leak"] += 1
        tested.append(score(good))
        return good

    results = replay(independent_reader, oracle, audit=audit)
    summary = results["summary"]
    require(len(tested) == len(QUESTIONS)*len(ORDERS), "missing order")
    require(all(len(set(p.values())) == len(ORDERS) for p in permutations.values()), "identical order")
    require(summary["first"] == summary["all_three"] == summary["targeted"]
            and summary["references"] == summary["found"]
            and summary["empty_cases"] == summary["correct_empty"]
            and not summary["flags_by_packet"], "positive control failure")
    require(results["stable"]["changed_ranks"] == results["stable"]["changed_order"] == 0, "oracle drift")
    silence = summarize(empty)
    require(silence["first"] == silence["found"] == 0
            and silence["correct_empty"] == silence["empty_cases"], "silence control failure")
    expected = {"authority", "conditions", "diagnostic_sources", "diagnostic_kind", "duplicate",
                "invalid_diagnostic", "overflow", "receipt", "recheck", "response_leak", "restricted",
                "retired", "shifted", "unwanted_hit", "wrong_locator_or_claim"}
    require(set(negative) == expected and all(negative.values()), "negative control coverage")
    return {"inputs_checked": bool(source), "disciplines": len({r.domain for r in PEERS}),
            "witnesses": count, "runs": len(PEERS), "questions": len(QUESTIONS),
            "orders": len(ORDERS), "notes": sum(bool(q.note) for q in QUESTIONS),
            "groups": sum(any(a.group for a in r.history) for r in PEERS),
            "rechecks": sum(2*bool(a.retired)+bool(a.restored) for r in PEERS for a in r.history),
            "targets_by_task": {k: v["packets"]//len(ORDERS) for k, v in results["by_task"].items()},
            "oracle": summary, "empty_control": silence, "negative_controls": dict(negative)}
