"""Run the reviewed client and observer only on the exposed controls fixture.

No hidden inputs, network, unusual permissions, or modifications to the instrument.
"""
from contextlib import contextmanager
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[5]
APP = ROOT / "evaluation" / "recall" / "application"
sys.path.insert(0, str(APP))

from controls import exposed, read, write, digest, compact, verify, grade


@contextmanager
def fixture(case):
    with TemporaryDirectory() as td:
        base = Path(td).resolve()
        folder = base / "input"
        folder.mkdir()
        root = base / "run"
        key = "control"
        src = folder / (key + ".json")
        write(src, case)
        write(folder / "slots.json", {key: digest(src.read_bytes())})
        proc = subprocess.Popen(
            [sys.executable, "-IBS", APP / "observe.py", folder, key, root],
            cwd=base, stdout=subprocess.PIPE, text=True)
        try:
            assert proc.stdout.readline().strip() == "Ready"
            def ask(*args, body="", lost=False):
                program = [sys.executable, "-IBS", "ask.py", *args]
                desk = root / "desk"
                if lost:
                    # Simulate the consumer closing its output channel while
                    # the command is pending. The investigator receives no bytes.
                    p = subprocess.Popen(program, cwd=desk, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                    p.stdout.close()
                    return p.wait(timeout=8), p.stderr.read()
                return subprocess.run(program, cwd=desk, capture_output=True, timeout=8,
                                      input=body.encode() if isinstance(body, str) else body)

            assert b"Q8 | " in ask("start").stdout
            yield ask, root, proc
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=8)


def main():
    case = exposed()
    wanted = dict.fromkeys(case["questions"])
    wanted["Q1"] = ["740", "R01"]
    with fixture(case) as (ask, root, proc):
        failed, err = ask("open", "R01", lost=True)
        assert failed and b"BrokenPipe" in err, (failed, err)
        # A second common failure case is a command refused locally. The JSON
        # transport expands one-byte quotation marks to two.
        request = 'print("' + 'x' * 8170 + '")'
        oversize = ask("calc", body=request)
        prediction = compact(wanted)
        finish = ask("finish", body=prediction)
        assert b"received" in finish.stdout and proc.wait(timeout=8) == 0
        record = read(root / "run.json")
        result = verify(record, case, "control")
        got = grade(wanted, result["answer"], set(result["delivered"]))
        print("Broken-pipe open exit", failed, "bytes read by consumer", 0)
        print("Calc input bytes", len(request.encode()), "exit", oversize.returncode, "error", oversize.stderr.decode().strip())
        print("Observer command list", [e["request"][0] for e in record["events"]])
        print("Replay", result["status"], result["tokens"], result["delivered"], "graded Q1", got["Q1"])

if __name__ == "__main__":
    main()
