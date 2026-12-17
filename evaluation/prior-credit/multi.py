"""Compare two separate reads and a combined read of the same six-entry closed ledger.

Use the published source comparison. Alternate which strategy goes first. Repeat
both file orders in both positions. Verify every original gain and every revised
gain before counting an observation. Measure CLI processes and stdout, excluding
fixture creation, parsing, token counting and caller-side reconciliation.
"""
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from replay import ROOT, need, replay


def observe(work, sources, combined, encoder):
    groups = [sources] if combined else [[f] for f in sources]
    readings, size, tokens, cpu, wall = [], 0, 0, 0., 0.

    def clock():
        r = resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime + r.ru_stime

    for subset in groups:
        command = [sys.executable, "-B", "-S", ROOT/"research", "--trace", "run"]
        command.extend(item for filename in subset for item in ("--against", filename))
        before, tic = clock(), monotonic()
        call = subprocess.run(command, cwd=work, stdin=subprocess.DEVNULL, capture_output=True, check=True)
        wall += monotonic() - tic
        cpu += clock() - before
        readings.append(json.loads(call.stdout))
        size += len(call.stdout)
        if encoder:
            tokens += len(encoder.encode_ordinary(call.stdout.decode()))

    inputs = {r["input_sha256"] for page in readings
              for r in (page["post_run_assessments"] if combined else [page["post_run_assessment"]])}
    need(len(inputs) == 2 and all(len(r["findings"]) == 6 and r["remaining"] == 0 for r in readings),
         "Wrong evidence")
    accepted = []
    for i, rows in enumerate(zip(*(r["findings"] for r in readings), strict=True)):
        old = [row["prior_work"] for row in rows]
        current = [row["post_run"] for row in rows]
        match = min(current, key=lambda x:x["baseline"]["metric"]["value"])
        gain = int(match["signed_gain"])
        need(all(row["attempt"] == i+1 and row["state"] == "current" for row in rows) and
             all(r["baseline"]["metric"]["value"] == 255 and int(r["signed_gain"]) == gain+8 for r in old)
             and match["relation"] == "prior_implies_candidate"
             and match["baseline"]["metric"]["value"] == 247 and match["priority"] == "unestablished",
             "Different inference")
        accepted.append(gain)
    return dict(combined=combined, calls=len(groups), cpu=round(cpu, 6), elapsed=round(wall, 6),
                stdout_bytes=size, tokens=tokens if encoder else None, signed_gains=accepted)


def measure(work, encoder=None):
    with redirect_stdout(io.StringIO()):
        replay(work)
    def snapshot():
        return {f.name:sha256(f.read_bytes()).hexdigest() for f in (work/"run").iterdir() if f.is_file()}
    state = snapshot()
    files = [HERE/"review.json", work/"opening.json"]
    for i in range(4):
        pair = files[::-1] if i >= 2 else files
        for combined in ([False,True] if i%2==0 else [True,False]):
            result = observe(work, pair, combined, encoder)
            need(state == snapshot(), "Run changed")
            print(json.dumps(dict(block=i+1, first=pair[0].stem, **result)), flush=True)


if __name__ == "__main__":
    encoder = None
    if sys.argv[1:] == ["--tokens"]:
        import tiktoken
        encoder = tiktoken.get_encoding("o200k_base")
    elif sys.argv[1:]:
        raise SystemExit("Use --tokens for optional o200k_base counts.")
    with TemporaryDirectory() as temp:
        measure(Path(temp).resolve(), encoder)
