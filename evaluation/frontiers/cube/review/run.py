"""Reproduce on a single CPU from this directory. No network or dependencies."""
from pathlib import Path
import hashlib
import os
import resource
import subprocess
import sys
import time

from tempfile import TemporaryDirectory
import shutil

ROOT = Path(__file__).resolve().parent

packet = "2e1a8d13133619f792843d606ee1fe35008cd9854d948dc6dc0d3a7bc42922c5"
inputs = {
    "frozen.cpp": "c1a22089aa94ddf2ef80413258fde8545d2690dda74559829d58b081638557cc",
    "frozen.md": "30f80555b16a50f24f800f8ec5181783b8d74eccbd622c4b9e3ea6e8386a47bb",
    "requirements.md": "6f7b784741d611d2ddeadf9820e3c1d1e2899c7ded5a3c510cca0e92382469d3",
    "literature-bound.md": "fbb50da9179c23869c4561ea745d331a5e5c9cc8c3c5988dec3867c88a4320f2",
}
def prepare():
    saved = {"frozen.md": ROOT/"frozen.txt", "requirements.md": ROOT/"requirements.md",
             "frozen.cpp": ROOT.parent/"verify.cpp",
             "literature-bound.md": ROOT.parents[2]/"discovery-and-transfer/discovery/literature-bound.md"}
    for fn, digest in inputs.items():
        if hashlib.sha256(saved[fn].read_bytes()).hexdigest() != digest:
            raise SystemExit(f"Unexpected packet input {fn}")
        shutil.copyfile(saved[fn], fn)
    for name in ("parity.cpp", "local.cpp", "compare.cpp", "audit_output.py"):
        shutil.copyfile(ROOT/name, name)

def stats():
    a = resource.getrusage(resource.RUSAGE_CHILDREN)
    return (time.monotonic(), a.ru_utime + a.ru_stime,
            a.ru_maxrss * (1 if sys.platform == "darwin" else 1024))

def stage(name):
    src = {"reference": "frozen", "parity": "parity", "compare": "compare", "local":"local", "ubsan": "frozen"}[name]
    args = [os.environ.get("CXX", "c++"), "-std=c++17", "-O3"]
    if name == "ubsan":
        args[-1:] = ["-O2", "-fsanitize=undefined", "-fno-sanitize-recover=undefined",
                     "-fno-omit-frame-pointer"]
    if name == "compare":
        args.append("-Wno-return-type")  # renamed original main is never called
    subprocess.run(args + [src + ".cpp", "-o", name], check=True)
    command = ["./" + name]
    if name == "parity":
        command.append("--export")
    print("running", *command, flush=True)
    t, cpu, _ = stats()
    with open(name+".log","w") as log, open(name+".time","w") as timing:
        r = subprocess.run(command, stdout=log, stderr=timing, timeout=4200)
        end, used, peak = stats()
        print("exit",r.returncode,"elapsed_s",round(end-t,3),
              "cpu_s",round(used-cpu,3),"children_peak_rss_bytes",peak,file=timing)
    print(Path(name+".time").read_text(), end="", flush=True)
    r.check_returncode()
    if name == "parity":
        expected = (ROOT/"orbits.sha256").read_text().split()[0]
        if hashlib.sha256(Path("orbits.txt").read_bytes()).hexdigest() != expected:
            print("Orbit export order differs. The exact set comparison is decisive.")
    if name == "compare":
        subprocess.run([sys.executable,"-B","-S","audit_output.py"],check=True)
    if name == "ubsan" and Path("reference.log").exists():
        if Path("ubsan.log").read_bytes() != Path("reference.log").read_bytes():
            raise SystemExit("Different output with UBSan")
        print("UBSan and reference standard output are identical", flush=True)
    if peak > 1_000_000_000:
        raise SystemExit("Exceeded 1 GB child peak memory")

def main():
    stages = sys.argv[1:] or ["reference", "local", "parity", "compare", "ubsan"]
    if "compare" in stages and not {"reference","parity"}.issubset(stages[:stages.index("compare")]):
        raise SystemExit("Run reference and parity before compare in the same invocation")
    cwd = Path.cwd()
    with TemporaryDirectory() as work:
        try:
            os.chdir(work)
            prepare()
            for goal in stages:
                stage(goal)
        finally:
            os.chdir(cwd)


if __name__ == "__main__":
    main()
