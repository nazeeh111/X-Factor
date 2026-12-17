"""Local adversarial controls on exposed development inputs only."""
from copy import deepcopy
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from assignment import assign, METHODS
from desk import TOTAL_NS, parse, provide
from score import grade, verify
from supply import check_prices, compact, line, read, write
from view import digest, evidence, require


def rejects(operation, *args):
    try:
        operation(*args)
    except (TypeError, ValueError):
        return
    raise AssertionError("Invalid input accepted")


def exposed():
    bank = read(HERE.parent / "confirmation/catalogue.json")
    items = [evidence(r["objective"], a.get("updated", a["check"]), "updated" in a)
             for r in bank["runs"] if r.get("share", True) for a in r["attempts"]]
    records = {f"R{i:02d}": item for i, item in enumerate(items[:12], 1)}
    qs = {f"Q{i}": {"objective": q["objective"]} for i, q in enumerate(bank["questions"][:8], 1)}
    # Artificial token prices force exact boundary conditions.
    costs = {k: [512, digest(line(k, v).encode())] for k, v in records.items()}
    return dict(order=list(records), records=records, questions=qs, costs=costs,
                suggestions={k: ["R02", "R03"] for k in qs})


def open_desk(path, example, key, interrupt=False):
    folder = path / "input"
    folder.mkdir()
    root = path / "session"
    write(folder / (key+".json"), example)
    write(folder / "slots.json", {key: digest((folder / (key+".json")).read_bytes())})
    process = subprocess.Popen([sys.executable, "-IBS", HERE / "observe.py", folder, key, root],
                               cwd=path, stdout=subprocess.PIPE, text=True)
    try:
        require(process.stdout.readline().strip() == "Ready", "Observer failed to start")

        def ask(*args, body=""):
            return subprocess.check_output([sys.executable, "-IBS", "ask.py", *args],
                                           input=body, text=True, timeout=90, cwd=root / "desk")

        require("Q8 | " in ask("start"), "Missing question")
        if interrupt:
            with subprocess.Popen([sys.executable, "-IBS", "ask.py", "open", "R01"], cwd=root / "desk",
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE) as failed:
                failed.stdout.close()
                require(failed.wait(timeout=90) != 0, "Interrupted consumer succeeded")
            require("Python exit 0" in ask("calc", body="print(42)" + " "*8170), "Valid request lost")
            require("Invalid command" in ask("calc", body=" "*8193), "Unlogged client rejection")
            require("received" in ask("finish", body=compact(dict(dict.fromkeys(example["questions"]),
                                                                Q1=["1", "R01"]))), "No receipt")
            require(process.wait(timeout=30) == 0, "Observer did not close")
            return read(root / "run.json")
        require("R02 | " in ask("suggest", "Q1"), "Missing suggestion")
        require("Python exit 0\n42\n" in ask("calc", body="print(6*7)"), "Calculation failed")
        require("Python exit 1" in ask("calc", body="raise ValueError('control')"), "Unlogged failure")
        require("R01 | " in ask("open", "R01", "R01", "R08"), "No delivery")
        require("0 evidence tokens" in ask("open", "R03"), "Excess delivery")
        submission = dict.fromkeys(example["questions"])
        submission["Q1"] = ["7/8", "R01", "R02"]
        submission["Q2"] = ["5", "R12"]
        require("received" in ask("finish", body=compact(submission)), "Missing receipt")
        require(process.wait(timeout=30) == 0, "Observer did not close")
        return read(root / "run.json")
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait()


def controls():
    groups = {f"q{i}": str(i%4) for i in range(64)}
    schedule = assign(groups)
    require(len(schedule) == 96 and schedule == assign(dict(reversed(list(groups.items())))), "Unstable order")
    for i, row in enumerate(schedule):
        pair = schedule[-1-i]
        require(row["session"] == pair["session"] and row["method"] == pair["method"]
                and row["questions"] == pair["questions"][::-1] and row["block"] != pair["block"],
                "Missing pair")
        require(sorted(groups[k] for k in row["questions"]) == sorted("0123"*2), "Unmatched subjects")
    for block in (0, 1):
        for name in METHODS:
            refs = [q for r in schedule if r["method"] == name and r["block"] == block for q in r["questions"]]
            require(len(refs) == len(set(refs)) == 64, "Unbalanced exposure")
    case = exposed()
    check_prices([case], [case["costs"]])
    changed = deepcopy(case)
    changed["records"]["R01"], changed["records"]["R02"] = case["records"]["R02"], case["records"]["R01"]
    rejects(check_prices, [changed], [case["costs"]])
    for k in ("R99", "invalid"):
        require(not provide(case, ["open", k], 2048)[1], "Unlisted source")
    require(provide(case, ["open", "R01"], 511) == provide(case, ["find", "zzzz"], 511),
            "Uncharged disclosure at limit")
    require(provide(case, ["open", "R01", "R03"], 1023)[1:] == (["R01"], 512), "Split record")
    word = case["records"]["R01"]["title"].split()[0].swapcase()
    require(provide(case, ["find", word], 512)[1] == ["R01"], "Literal search failed")
    require(provide(case, ["suggest", "Q1", "1", "1"], 512)[1] == ["R03"], "Wrong offset")
    for raw in ("", "null", "{}", '{"Q1":null,"Q1":null}', "NaN", "1e999"):
        rejects(parse, raw, case)
    empty = dict.fromkeys(case["questions"])
    for entry in ([1, "R01"], ["2/4", "R01"], ["-0", "R01"], ["1/0", "R02"], [],
                  ["7", "R01", "R01"], ["7", "R99"], ["1.5", "R01"], ["5"], True):
        rejects(parse, compact(dict(empty, Q1=entry)), case)

    with TemporaryDirectory() as td:
        record = open_desk(Path(td).resolve(), case, "control")
    result = verify(record, case, "control")
    require(result["delivered"] == ["R02", "R03", "R01", "R01"] and result["tokens"] == 2048, "Wrong debit")
    expected = dict(empty, Q1=["7/8", "R02", "R01"], Q2=["5", "R12"])
    checks = grade(expected, result["answer"], set(result["delivered"]))
    require(checks["Q1"]["correct"] and not checks["Q2"]["correct"] and checks["Q2"]["unseen"],
            "Ungrounded answer or wrong set")
    require(not grade(expected, dict(empty, Q1=["7/8", "R01"]), {"R01"})["Q1"]["correct"],
            "Incomplete sources")
    require(sum(a["correct"] for a in grade(expected, empty, set()).values()) == 6, "Null control")
    require(not any(a["correct"] for a in grade(expected, None, set()).values()), "Failure obtained points")
    rejects(verify, record, changed, "control")
    rejects(verify, record, case, "different")
    for index, field, value in [(1, "charge", 0), (1, "sources", ["R09"]), (1, "sha256", "0"*64),
                                (1, "at", -1), (-1, "sent", TOTAL_NS), (2, "request", [["status"], ""]),
                                (1, "request", [["suggest", "Q1", "1"], ""]),
                                (-1, "request", [["finish"], compact(empty)])]:
        altered = deepcopy(record)
        altered["events"][index][field] = value
        rejects(verify, altered, case, "control")
    for field in ("client", "input", "observer", "start", "allowance_ns", "elapsed"):
        rejects(verify, dict(record, **{field: -5}), case, "control")
    rejects(verify, dict(record, events=record["events"][:-1]), case, "control")
    expired = dict(record, events=record["events"][:-1], terminal="expired", elapsed=TOTAL_NS)
    require(verify(expired, case, "control")["answer"] is None, "Early receipt on expiry")
    with TemporaryDirectory() as td:
        interrupted = open_desk(Path(td).resolve(), case, "control", interrupt=True)
    lost = verify(interrupted, case, "control")
    require(lost["tokens"] == 512 and not lost["delivered"] and len(interrupted["events"]) == 5,
            "An interrupted delivery must cost tokens and supply no citation")
    target = dict(empty, Q1=["1", "R01"])
    require(not grade(target, lost["answer"], set(lost["delivered"]))["Q1"]["correct"], "Lost evidence credited")
    print("Broken pipe, near-limit and oversized requests accounted for.")
    print("Matched schedule, live client, failed command, token boundary, grading and altered receipts checked.")


if __name__ == "__main__":
    controls()
