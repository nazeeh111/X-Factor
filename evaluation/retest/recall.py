"""Check what the new investigator actually sees before and after a correction."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from compare import ENGINE, GOAL, execute, packets, solve

QUESTIONS = {
    "range": "What is the sharp range for panel 0?",
    "count": "Identify the histogram count for panel 0.",
    "common": "What common interval do panel 0 and panel 1 permit?",
    "storage": "How much storage is needed for panel 0?",
    "other": "Optimize independent timber inventory."
}


def expect(ok, message):
    if not ok:
        raise ValueError(message)


def trial(home):
    root = home/"project"
    root.mkdir()
    props = packets(root)
    cfg = root/"config.json"
    cfg.write_text(json.dumps(dict(json.loads(cfg.read_bytes()), memory=True)))
    writer = root/"research-runs/experiment"
    reader = root/"research-runs/reader"
    cli = ENGINE/"research"
    launch = ["--native", "--knowledge", "project"]
    initial = execute(root, cli, *launch, "--run", reader, "Review the spectroscopy measurements.")
    expect(initial["related"] == [], "Unexpected stored material")
    packet = execute(root, cli, *launch, "--config", cfg, "--run", writer, "--steps", "14", GOAL)

    def respond(q, proposal):
        reply = dict(proposal, request_id=q["request_id"], strategy="Match both moment sums.",
                     claim="Proposed certificate.", sources=["X-HarnessBench spectroscopy, supplied data"])
        return execute(root, ENGINE/"xfactor.py", "submit", writer, "-", "--next", data=reply)

    for proposal in props:
        packet = respond(packet, proposal)

    def inspect(label):
        state = [p/"state.json" for p in (reader, writer)]
        snapshot = [p.read_bytes() for p in state]
        out = {k:execute(root, cli, "--recall", reader, q) for k,q in QUESTIONS.items()}
        expect(snapshot == [p.read_bytes() for p in state], "Search changed the reader or evidence")
        expect(all(row["evidence"]["status"] == "unresolved" for group in out.values()
                   for row in group), "Search overpromoted evidence")
        first = {k:v[0]["attempt"] if v else None for k,v in out.items()}
        print(label, first, flush=True)
        return first, out

    before, _ = inspect("start")
    data = json.loads((root/"0.json").read_bytes())
    data["moment1"] = 210
    (root/"0.json").write_text(json.dumps(data))
    change = execute(root, cli, "--retest", writer)
    expect(change["rechecked"] == [1,2,9], "Wrong correction set")
    after, records = inspect("withdrawal")
    history = json.loads((writer/"state.json").read_bytes())
    traced = {r["attempt"]:r for r in change["findings"]}
    for position,number in enumerate(change["rechecked"],1):
        first = next(r for r in (v[0] for v in records.values() if v) if r["attempt"] == number)
        receipt = execute(root, ENGINE/"xfactor.py", "status", writer, "--attempt", str(number))
        request = history["history"][number-1]["response"]["request_id"]
        for item in (first, receipt, traced[number]):
            expect((item.get("recheck"),item["request_id"]) == (position,request),
                   "Incorrect verdict or submission locator")
    expect(history == json.loads((writer/"state.json").read_bytes()), "Receipt changed research")
    count = solve(data)["count"]
    (root/"storage.json").write_text(json.dumps(dict(n=count)))
    packet = execute(root, cli, "--resume", writer)
    packet = respond(packet, dict(certificate=dict(evidence_group="0",kind="count",value=count)))
    respond(packet, dict(certificate=dict(evidence_group="storage",bytes=8*count), depends_on=[11]))
    revised, updated = inspect("replacement")
    for step in (records, updated):
        for old in ("15337", "122696"):
            expect(old not in " ".join(r["prior_claim"] for results in step.values() for r in results),
                   "Leaked a retired statement")
    common = dict(range=1, common=9, other=None)
    expect(before == dict(common, count=2, storage=10), "Wrong initial leads")
    expect(after == dict(common, count=2, storage=2), "Wrong withdrawal leads")
    expect(records["storage"][0]["kind"] == "withdrawn_finding" and
           records["storage"][0]["affected_attempts"] == [10], "Missing dependency")
    expect(revised == dict(common, count=11, storage=12), "Wrong replacements")
    expect(any(r.get("affected_attempts") == [10] for r in updated["storage"][1:]),
           "The original withdrawal should remain visible")


if __name__ == "__main__":
    with TemporaryDirectory() as work:
        trial(Path(work).resolve())
