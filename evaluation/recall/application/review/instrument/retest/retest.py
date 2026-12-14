"""Additional checks on exposed data only, using the production client and observer."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from check_delivery import (APP, compact, digest, exposed, fixture, grade, read, verify, write)
from controls import TOTAL_NS, check_prices, rejects
from seal import cases

def result(root, proc, case):
    assert proc.wait(timeout=8) == 0
    record = read(root / "run.json")
    close = read(root / "done.json")
    assert close == {"slot":"control", "digest":digest((root / "run.json").read_bytes())}
    return record, verify(record, case, "control")

def interrupted_opening(case):
    with TemporaryDirectory() as td:
        base = Path(td).resolve()
        src = base / "control.json"
        write(src, case)
        write(base / "slots.json", {"control": digest(src.read_bytes())})
        root = base / "run"
        with subprocess.Popen([sys.executable, "-IBS", APP / "observe.py", base, "control", root],
                              cwd=base, stdout=subprocess.PIPE, text=True) as proc:
            try:
                assert proc.stdout.readline().strip() == "Ready"
                with subprocess.Popen([sys.executable, "-IBS", "ask.py", "start"], cwd=root / "desk",
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE) as client:
                    client.stdout.close()
                    assert client.wait(timeout=8) != 0
                    assert b"BrokenPipe" in client.stderr.read()
                record, replay = result(root, proc, case)
                assert replay["status"] == "unconfirmed" and not replay["bodies"] and replay["answer"] is None
                print("Interrupted start", replay["status"], "replies credited", len(replay["bodies"]))
            finally:
                if proc.poll() is None:
                    proc.terminate()

def failed_final(case):
    empty = dict.fromkeys(case["questions"])
    with fixture(case) as (ask, root, proc):
        desk = root / "desk"
        with subprocess.Popen([sys.executable, "-IBS", "ask.py", "finish"], cwd=desk,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as client:
            client.stdout.close()
            client.stdin.write(compact(empty).encode())
            client.stdin.close()
            assert client.wait(timeout=8) != 0 and b"BrokenPipe" in client.stderr.read()
        record, replay = result(root, proc, case)
        assert replay["status"] == "unconfirmed"
        assert not any(v["correct"] for v in grade(empty, replay["answer"], set()).values())
        assert ask("finish", body=compact(empty)).returncode != 0
        print("Interrupted valid finish", replay["status"], "credits 0, retry refused")
        record["terminal"] = "received"
        rejects(verify, record, case, "control")

def sizing(case):
    answer = compact(dict.fromkeys(case["questions"]))
    with fixture(case) as (ask, root, proc):
        body = 'print("ok")\n#'
        # Deliberately expand the transport through valid backslashes.
        body += chr(92) * (8187-len(body))
        assert b"Python exit 0\nok\n" in ask("calc", body=body).stdout
        assert b"Invalid command" in ask("calc", body=body+" ").stdout
        assert b"Invalid command" in ask("calc", body=b"\xff").stdout
        assert b"received" in ask("finish", body=answer.ljust(8185)).stdout
        record, replay = result(root, proc, case)
        assert replay["status"] == "received" and len(record["events"]) == 5
        assert all(e["request"] == [["refused","input"], ""] for e in record["events"][2:4])
        assert record["events"][1]["python"]["status"] == 0
        print("8192 bytes accepted despite JSON expansion, 8193 and invalid UTF-8 logged as refused")
        for ack in (None, "no "+record["events"][-1]["sha256"], "ok "+"0"*64):
            altered = deepcopy(record)
            altered["events"][-1]["ack"] = ack
            rejects(verify, altered, case, "control")
    with fixture(case) as (ask, root, proc):
        assert b"Invalid command" in ask("finish", body=answer.ljust(8186)).stdout
        record, replay = result(root, proc, case)
        assert replay["status"] == "invalid" and replay["answer"] is None
        assert record["events"][-1]["request"] == [["refused","finish"], ""]
        assert ask("finish", body=answer).returncode != 0
        print("Oversize finish", replay["status"], "retry refused")

def missing_and_late(case):
    wanted = dict(dict.fromkeys(case["questions"]), Q1=["740", "R01"])
    with fixture(case) as (ask, root, proc):
        assert b"R01 | " in ask("open", "R01").stdout
        assert b"received" in ask("finish", body=compact(wanted)).stdout
        record, replay = result(root, proc, case)
    for ack in (None, "no "+record["events"][1]["sha256"], "ok "+record["events"][1]["sha256"]):
        altered = deepcopy(record)
        altered["events"][1]["ack"] = ack
        replay = verify(altered, case, "control")
        q1 = grade(wanted, replay["answer"], set(replay["delivered"]))["Q1"]
        assert q1["correct"] == bool(ack and ack.startswith("ok "))
        assert replay["tokens"] == 512
    for idx in (0,1,2):
        altered = deepcopy(record)
        altered.update(terminal="expired", elapsed=TOTAL_NS)
        altered["events"] = altered["events"][:idx+1]
        altered["events"][idx]["sent"] = TOTAL_NS
        replay = verify(altered, case, "control")
        assert replay["answer"] is None and len(replay["bodies"]) == idx
        assert replay["delivered"] == (["R01"] if idx == 2 else [])
        assert replay["tokens"] == (512 if idx else 0)
    print("Missing, negative and positive evidence acknowledgments distinguished, all deadline boundaries passed")

def price(case):
    changed = deepcopy(case)
    for row in changed["costs"].values():
        row[0] = 1
    check_prices([changed], [changed["costs"]])
    # Empty schedule guarantees an early return even if prices are accepted.
    # No invocation of seal.code or any study input.
    try:
        cases(([], [], [], [changed["costs"]]))
    except ValueError as ex:
        assert str(ex) == "Incorrect token counts"
        print("One-token fixture rejected at pre-staging price pin")
    else:
        raise AssertionError("Incorrect token counts accepted")

if __name__ == "__main__":
    example = exposed()
    price(example)
    interrupted_opening(example)
    failed_final(example)
    sizing(example)
    missing_and_late(example)
