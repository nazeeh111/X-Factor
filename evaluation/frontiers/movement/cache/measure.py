"""Time one clean build and matched pairs. Preserve all attempts, including failures."""
from hashlib import sha256
from pathlib import Path
import json
import resource
import subprocess
import sys
from time import monotonic


def cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def run(name, command):
    start, before = monotonic(), cpu()
    path = Path(name + ".log")
    with path.open("xb") as f:
        p = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
    record = dict(name=name, command=command, exit=p.returncode, cpu=cpu()-before,
                  elapsed=monotonic()-start)
    with open("times.jsonl", "a") as out:
        print(json.dumps(record), file=out)
    print(name, p.returncode, record["cpu"], record["elapsed"], flush=True)
    p.check_returncode()


if __name__ == "__main__":
    b = sys.argv[1]
    if b == "build":
        for v in ("gen0", "ver0", "gen1", "ver1"):
            run("build-" + v, ["c++", "-O3", "-std=c++17", v+".cpp", "-o", v])
    elif b in ("30", "32"):
        for idx, n in enumerate("0110" if b == "30" else "1001"):
            tag = b+"-"+str(idx)+"-"+n
            tree = "ball-"+tag+".tree"
            run("g"+tag, ["./gen"+n, "input.txt", b, tree])
            if Path(tree).read_bytes() != Path(b+".tree").read_bytes():
                raise ValueError("Generator disagreed with frozen tree")
            run("v"+tag, ["./ver"+n, "input.txt", b, tree])
    elif b == "37":
        op, v = sys.argv[2:]
        if op not in ("gen", "ver") or v not in ("0", "1"):
            raise ValueError("Use gen or ver with 0 or 1")
        tree = b+".tree"
        run(op+b+"-"+v, ["./"+op+v, "input.txt", b, tree])
        print(tree, sha256(Path(tree).read_bytes()).hexdigest())
    else:
        raise ValueError("Use build, 30, 32 or 37")
